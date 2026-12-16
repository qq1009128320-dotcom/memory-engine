"""核心修复回归测试（任务 4: P0-3/P0-4/P1-1/P1-3/P1-11；任务 12: C1/m1/m2/m3）。

全部使用临时数据库、临时目录与 monkeypatch/stub，不依赖网络或本地 embedding 模型。
"""

import importlib
import json
import os
import sqlite3
import sys
import threading
import types
from contextlib import contextmanager
from pathlib import Path

import numpy as np
import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
VECTOR_DIM = 384


def _unit_vec(seed: int) -> np.ndarray:
    vec = np.zeros(VECTOR_DIM, dtype=np.float32)
    vec[seed % VECTOR_DIM] = 1.0
    return vec


def _connect(server) -> sqlite3.Connection:
    conn = sqlite3.connect(str(server.DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn


def _insert_chunk(server, chunk_id: str, title: str, content: str) -> None:
    conn = _connect(server)
    try:
        conn.execute(
            """INSERT INTO memory_tree_chunks
               (id, source, source_type, title, content, content_hash, faiss_id, is_indexed)
               VALUES (?, ?, 'manual', ?, ?, ?, -1, 0)""",
            (chunk_id, f"test:{chunk_id}", title, content, f"hash-{chunk_id}"),
        )
        conn.commit()
    finally:
        conn.close()


class _TrackingRLock:
    """可重入锁包装器：记录持有线程，并提供确定性的竞争观测事件。"""

    def __init__(self):
        self._inner = threading.RLock()
        self._cond = threading.Condition(threading.Lock())
        self._owner = None
        self._depth = 0
        self.entries = 0
        self.waiters: list[str] = []
        self.waiter_started = threading.Event()

    def held_by_current_thread(self) -> bool:
        with self._cond:
            return self._owner is threading.current_thread() and self._depth > 0

    def acquire(self, blocking=True, timeout=-1):
        current = threading.current_thread()
        with self._cond:
            if self._depth > 0 and self._owner is not current:
                self.waiters.append(current.name)
                self.waiter_started.set()
        if timeout >= 0:
            acquired = self._inner.acquire(blocking, timeout)
        else:
            acquired = self._inner.acquire(blocking)
        if acquired:
            with self._cond:
                if self._owner is current:
                    self._depth += 1
                else:
                    self._owner = current
                    self._depth = 1
                self.entries += 1
        return acquired

    def release(self):
        current = threading.current_thread()
        with self._cond:
            if self._owner is current:
                self._depth -= 1
                if self._depth == 0:
                    self._owner = None
        self._inner.release()

    def __enter__(self):
        self.acquire()
        return self

    def __exit__(self, exc_type, exc, tb):
        self.release()
        return False


class _FaultyConn:
    """包装 sqlite3 连接，用于在指定 SQL 或提交时注入故障。"""

    def __init__(
        self,
        conn: sqlite3.Connection,
        fail_execute_keyword: str | None = None,
        fail_commit: bool = False,
    ):
        self._conn = conn
        self._fail_execute_keyword = fail_execute_keyword
        self._fail_commit = fail_commit
        self._saw_write = False

    def execute(self, sql, params=()):
        if self._fail_execute_keyword and self._fail_execute_keyword in sql:
            raise sqlite3.OperationalError(
                f"simulated execute failure on {self._fail_execute_keyword}"
            )
        if "INSERT" in sql.upper() or "UPDATE" in sql.upper():
            self._saw_write = True
        return self._conn.execute(sql, params)

    def commit(self):
        if self._fail_commit and self._saw_write:
            raise sqlite3.OperationalError("simulated commit failure")
        return self._conn.commit()

    def __getattr__(self, name):
        return getattr(self._conn, name)


def _faulty_get_conn(server, fail_execute_keyword=None, fail_commit=False):
    """构造与 _get_conn 事务语义一致但可注入故障的连接上下文管理器工厂。"""

    @contextmanager
    def conn_ctx():
        conn = server._conn_pool.get_conn()
        faulty = _FaultyConn(
            conn,
            fail_execute_keyword=fail_execute_keyword,
            fail_commit=fail_commit,
        )
        try:
            yield faulty
            faulty.commit()
        except BaseException:
            try:
                conn.rollback()
            except Exception:
                pass
            raise
        finally:
            server._conn_pool.return_conn(conn)

    return conn_ctx


@pytest.fixture
def server(tmp_path, monkeypatch):
    """加载绑定到临时 DB / 临时 FAISS 文件的 memory_server 模块。"""
    db_path = tmp_path / "core_fixes.db"
    schema_sql = (PROJECT_ROOT / "schema.sql").read_text(encoding="utf-8")
    conn = sqlite3.connect(str(db_path))
    conn.executescript(schema_sql)
    conn.commit()
    conn.close()

    monkeypatch.setenv("MEMORY_DB_PATH", str(db_path))
    monkeypatch.delenv("ENTERPRISE_MEMORY_DB", raising=False)
    monkeypatch.setenv("FAISS_INDEX_PATH", str(tmp_path / "core_fixes.index"))

    import config
    import memory_server as ms

    importlib.reload(config)
    legacy_pool = getattr(ms, "_conn_pool", None)
    importlib.reload(ms)
    try:
        if legacy_pool is not None:
            legacy_pool.close_all()
    except Exception:
        pass
    ms._init_db()
    yield ms
    try:
        ms._conn_pool.close_all()
    except Exception:
        pass


# ---------------------------------------------------------------------------
# P0-3: 限流信号量不嵌套占用
# ---------------------------------------------------------------------------


class _CountingSemaphore:
    """可观测的限流信号量：超限时立即返回 False（模拟 acquire 超时）。"""

    def __init__(self, limit: int = 1):
        self.limit = limit
        self.current = 0
        self.peak = 0
        self.acquired = 0
        self.rejected = 0
        self._lock = threading.Lock()

    def acquire(self, timeout=None):
        with self._lock:
            if self.current >= self.limit:
                self.rejected += 1
                return False
            self.current += 1
            self.acquired += 1
            self.peak = max(self.peak, self.current)
            return True

    def release(self):
        with self._lock:
            self.current -= 1


def test_memory_search_uses_single_permit(server, monkeypatch):
    sem = _CountingSemaphore(limit=1)
    monkeypatch.setattr(server, "_request_semaphore", sem)

    result = server.memory_search("测试查询")

    assert set(result) == {"memory_tree", "preferences", "errors", "graph"}
    assert all(isinstance(v, list) for v in result.values())
    # 修复前 memory_search 持有 1 个许可，4 个被装饰的子工具再各要 1 个，全部被拒绝
    assert sem.acquired == 1
    assert sem.rejected == 0
    assert sem.peak == 1
    assert sem.current == 0


@pytest.mark.parametrize(
    "call",
    [
        lambda ms: ms.memory_tree_vector_search("x"),
        lambda ms: ms.preference_search("x"),
        lambda ms: ms.error_check(task_description="x"),
        lambda ms: ms.entity_search("x"),
    ],
    ids=["vector_search", "preference_search", "error_check", "entity_search"],
)
def test_child_tools_still_acquire_single_permit(server, monkeypatch, call):
    sem = _CountingSemaphore(limit=1)
    monkeypatch.setattr(server, "_request_semaphore", sem)

    call(server)

    assert sem.acquired == 1
    assert sem.rejected == 0
    assert sem.current == 0


def test_public_tool_exports_unchanged(server):
    assert len(server.__all__) == 24
    assert all(hasattr(server, name) for name in server.__all__)


# ---------------------------------------------------------------------------
# P0-4: reindex / ingest / delete 串行化 + 向量检索一致性
# ---------------------------------------------------------------------------


def test_reindex_serializes_ingest_and_delete(server, monkeypatch):
    _insert_chunk(server, "chunk-1", "初始文档1", "初始内容1")
    _insert_chunk(server, "chunk-2", "初始文档2", "初始内容2")

    monkeypatch.setattr(server, "_embed_text", lambda text: _unit_vec(1))
    started = threading.Event()
    release = threading.Event()

    def fake_embed_texts(texts):
        started.set()
        assert release.wait(timeout=10), "reindex 未在等待 release"
        return np.stack([_unit_vec(i + 1) for i in range(len(texts))])

    monkeypatch.setattr(server, "_embed_texts", fake_embed_texts)

    reindex_result: dict = {}
    ingest_result: dict = {}
    delete_result: dict = {}

    def run_reindex():
        reindex_result.update(server.memory_tree_reindex())

    def run_ingest():
        ingest_result.update(
            server.memory_tree_ingest(
                source="test:concurrent-ingest",
                title="并发新文档",
                content="并发新内容",
            )
        )

    def run_delete():
        delete_result.update(server.memory_tree_delete("chunk-2"))

    t_reindex = threading.Thread(target=run_reindex)
    t_reindex.start()
    assert started.wait(timeout=5), "reindex 未进入 embedding 阶段"

    t_ingest = threading.Thread(target=run_ingest)
    t_delete = threading.Thread(target=run_delete)
    t_ingest.start()
    t_delete.start()

    # reindex 持有 _faiss_write_lock 期间，ingest/delete 应被阻塞且不能修改 DB
    t_ingest.join(timeout=0.3)
    t_delete.join(timeout=0.3)
    assert t_ingest.is_alive(), "ingest 不应在 reindex 持有锁期间完成"
    assert t_delete.is_alive(), "delete 不应在 reindex 持有锁期间完成"
    conn = _connect(server)
    try:
        ids = {r[0] for r in conn.execute("SELECT id FROM memory_tree_chunks").fetchall()}
    finally:
        conn.close()
    assert ids == {"chunk-1", "chunk-2"}

    release.set()
    t_reindex.join(timeout=10)
    t_ingest.join(timeout=10)
    t_delete.join(timeout=10)
    assert not t_reindex.is_alive()
    assert not t_ingest.is_alive()
    assert not t_delete.is_alive()

    assert reindex_result["status"] == "ok"
    assert reindex_result["indexed"] == 2
    assert ingest_result["status"] == "ingested"
    assert delete_result["status"] == "deleted"

    conn = _connect(server)
    try:
        rows = conn.execute(
            "SELECT id, faiss_id, is_indexed FROM memory_tree_chunks ORDER BY id"
        ).fetchall()
    finally:
        conn.close()
    expected_ids = {"chunk-1", ingest_result["id"]}
    assert {r["id"] for r in rows} == expected_ids
    assert all(r["is_indexed"] == 1 for r in rows)
    assert len({r["faiss_id"] for r in rows}) == 2
    assert set(server._faiss_id_map.values()) == expected_ids
    assert set(server._faiss_id_map.keys()) == {r["faiss_id"] for r in rows}
    assert server._next_faiss_id == max(server._faiss_id_map) + 1
    assert server._get_faiss_index().ntotal == len(server._faiss_id_map)


def test_delete_indexed_chunk_with_zero_faiss_id(server, monkeypatch):
    _insert_chunk(server, "zero-1", "零号文档", "零号内容")
    monkeypatch.setattr(
        server, "_embed_texts", lambda texts: np.stack([_unit_vec(1) for _ in texts])
    )
    assert server.memory_tree_reindex()["status"] == "ok"
    assert server._faiss_id_map == {0: "zero-1"}

    result = server.memory_tree_delete("zero-1")

    assert result["status"] == "deleted"
    assert result["faiss_id"] == 0
    assert server._faiss_id_map == {}
    assert server._get_faiss_index().ntotal == 0


def test_ingest_db_failure_rolls_back_faiss_state(server, monkeypatch):
    index = server._get_faiss_index()
    assert index.ntotal == 0
    monkeypatch.setattr(server, "_embed_text", lambda text: _unit_vec(1))

    with monkeypatch.context() as ctx:
        ctx.setattr(
            server,
            "_get_conn",
            _faulty_get_conn(server, fail_execute_keyword="INSERT INTO memory_tree_chunks"),
        )
        with pytest.raises(sqlite3.OperationalError):
            server.memory_tree_ingest(
                source="test:rollback", title="回滚文档", content="回滚内容"
            )

    assert index.ntotal == 0
    assert server._faiss_id_map == {}
    assert server._next_faiss_id == 0
    conn = _connect(server)
    try:
        count = conn.execute(
            "SELECT COUNT(*) FROM memory_tree_chunks WHERE content_hash = ?",
            (server._sha256("回滚内容"),),
        ).fetchone()[0]
    finally:
        conn.close()
    assert count == 0


@pytest.mark.parametrize(
    "failure_mode",
    [
        {"fail_execute_keyword": "UPDATE memory_tree_chunks SET is_indexed"},
        {"fail_commit": True},
    ],
    ids=["step3-update-failure", "commit-failure"],
)
def test_ingest_step3_or_commit_failure_leaves_no_residual_and_retry_succeeds(
    server, monkeypatch, failure_mode
):
    index = server._get_faiss_index()
    monkeypatch.setattr(server, "_embed_text", lambda text: _unit_vec(2))

    with monkeypatch.context() as ctx:
        ctx.setattr(server, "_get_conn", _faulty_get_conn(server, **failure_mode))
        with pytest.raises(sqlite3.OperationalError):
            server.memory_tree_ingest(
                source="test:retry", title="可重试文档", content="可重试内容"
            )

    # 失败后 DB 无残留、内存/磁盘 FAISS 与 fid 状态均回滚
    assert index.ntotal == 0
    assert server._faiss_id_map == {}
    assert server._next_faiss_id == 0
    conn = _connect(server)
    try:
        count = conn.execute(
            "SELECT COUNT(*) FROM memory_tree_chunks WHERE content_hash = ?",
            (server._sha256("可重试内容"),),
        ).fetchone()[0]
    finally:
        conn.close()
    assert count == 0
    assert server.faiss.read_index(str(server.FAISS_INDEX_PATH)).ntotal == 0

    # 故障解除后重试成功，不因残留行被判 duplicate，且 fid 从 0 复用
    retried = server.memory_tree_ingest(
        source="test:retry", title="可重试文档", content="可重试内容"
    )
    assert retried["status"] == "ingested"
    assert index.ntotal == 1
    assert server._faiss_id_map == {0: retried["id"]}
    assert server._next_faiss_id == 1
    conn = _connect(server)
    try:
        row = conn.execute(
            "SELECT id, faiss_id, is_indexed FROM memory_tree_chunks WHERE content_hash = ?",
            (server._sha256("可重试内容"),),
        ).fetchone()
    finally:
        conn.close()
    assert row["id"] == retried["id"]
    assert row["faiss_id"] == 0
    assert row["is_indexed"] == 1
    assert server.faiss.read_index(str(server.FAISS_INDEX_PATH)).ntotal == 1


def test_ingest_save_failure_rolls_back_memory_db_and_retry_succeeds(server, monkeypatch):
    index = server._get_faiss_index()
    monkeypatch.setattr(server, "_embed_text", lambda text: _unit_vec(3))

    real_save = server._save_faiss_index_safe
    save_ntotals: list[int] = []

    def flaky_save(idx, path):
        save_ntotals.append(int(idx.ntotal))
        if len(save_ntotals) == 1:
            raise OSError("simulated disk full")
        real_save(idx, path)

    monkeypatch.setattr(server, "_save_faiss_index_safe", flaky_save)

    with pytest.raises(OSError, match="simulated disk full"):
        server.memory_tree_ingest(
            source="test:save-fail", title="落盘失败文档", content="落盘失败内容"
        )

    assert index.ntotal == 0
    assert server._faiss_id_map == {}
    assert server._next_faiss_id == 0
    conn = _connect(server)
    try:
        count = conn.execute(
            "SELECT COUNT(*) FROM memory_tree_chunks WHERE content_hash = ?",
            (server._sha256("落盘失败内容"),),
        ).fetchone()[0]
    finally:
        conn.close()
    assert count == 0
    assert save_ntotals == [1, 0]
    assert server.faiss.read_index(str(server.FAISS_INDEX_PATH)).ntotal == 0

    retried = server.memory_tree_ingest(
        source="test:save-fail", title="落盘失败文档", content="落盘失败内容"
    )
    assert retried["status"] == "ingested"
    assert save_ntotals == [1, 0, 1]
    assert index.ntotal == 1
    assert server._faiss_id_map == {0: retried["id"]}
    assert server._next_faiss_id == 1
    assert server.faiss.read_index(str(server.FAISS_INDEX_PATH)).ntotal == 1


def _setup_single_vector_chunk(server, monkeypatch, chunk_id="vec-1"):
    _insert_chunk(server, chunk_id, "向量检索测试", "FAISS语义搜索内容")
    monkeypatch.setattr(
        server, "_embed_texts", lambda texts: np.stack([_unit_vec(7) for _ in texts])
    )
    monkeypatch.setattr(server, "_embed_text", lambda text: _unit_vec(7))
    assert server.memory_tree_reindex()["status"] == "ok"


def test_vector_search_embeds_outside_lock_and_searches_inside_lock(server, monkeypatch):
    _insert_chunk(server, "vec-1", "向量检索测试", "FAISS语义搜索内容")
    monkeypatch.setattr(
        server, "_embed_texts", lambda texts: np.stack([_unit_vec(7) for _ in texts])
    )
    assert server.memory_tree_reindex()["status"] == "ok"

    tracking = _TrackingRLock()
    monkeypatch.setattr(server, "_faiss_write_lock", tracking)

    embed_lock_states: list[bool] = []
    search_lock_states: list[bool] = []
    search_ks: list[int] = []

    def recording_embed(text):
        embed_lock_states.append(tracking.held_by_current_thread())
        return _unit_vec(7)

    index = server._get_faiss_index()
    index_cls = type(index)
    real_search = index_cls.search

    def recording_search(self, queries, k):
        search_lock_states.append(tracking.held_by_current_thread())
        search_ks.append(k)
        return real_search(self, queries, k)

    monkeypatch.setattr(server, "_embed_text", recording_embed)
    monkeypatch.setattr(index_cls, "search", recording_search)

    results = server.memory_tree_vector_search("语义搜索", max_results=5)

    assert results and results[0]["id"] == "vec-1"
    # embedding 在锁外完成，index.search 在 _faiss_write_lock 临界区内执行
    assert embed_lock_states == [False]
    assert search_lock_states == [True]
    # k 在锁内按 index.ntotal 夹紧（当前仅 1 条向量）
    assert search_ks == [1]
    assert tracking.entries >= 2


def test_vector_search_holds_lock_against_concurrent_delete(server, monkeypatch):
    _setup_single_vector_chunk(server, monkeypatch)

    tracking = _TrackingRLock()
    monkeypatch.setattr(server, "_faiss_write_lock", tracking)

    index = server._get_faiss_index()
    index_cls = type(index)
    real_search = index_cls.search
    search_inside = threading.Event()
    release_search = threading.Event()
    search_lock_states: list[bool] = []
    search_ks: list[int] = []

    def blocked_search(self, queries, k):
        search_lock_states.append(tracking.held_by_current_thread())
        search_ks.append(k)
        search_inside.set()
        assert release_search.wait(timeout=10), "release_search 未触发"
        return real_search(self, queries, k)

    monkeypatch.setattr(index_cls, "search", blocked_search)

    real_get_conn = server._get_conn
    delete_db_entered = threading.Event()

    @contextmanager
    def recording_get_conn():
        if threading.current_thread().name == "delete-worker":
            delete_db_entered.set()
        with real_get_conn() as conn:
            yield conn

    monkeypatch.setattr(server, "_get_conn", recording_get_conn)

    search_result: list[dict] = []
    delete_result: dict = {}

    def run_search():
        search_result.extend(server.memory_tree_vector_search("语义搜索", max_results=5))

    def run_delete():
        delete_result.update(server.memory_tree_delete("vec-1"))

    t_search = threading.Thread(target=run_search, name="search-worker")
    t_search.start()
    assert search_inside.wait(timeout=10), "search 未进入 index.search"

    t_delete = threading.Thread(target=run_delete, name="delete-worker")
    t_delete.start()
    assert tracking.waiter_started.wait(timeout=10), "delete 未竞争 _faiss_write_lock"
    assert "delete-worker" in tracking.waiters
    # search 仍在 index.search 中持锁：delete 被挡在临界区外，尚未进入 DB 操作
    assert not delete_db_entered.is_set()
    assert search_lock_states == [True]
    assert search_ks == [1]

    release_search.set()
    t_search.join(timeout=10)
    t_delete.join(timeout=10)
    assert not t_search.is_alive()
    assert not t_delete.is_alive()

    assert isinstance(search_result, list)
    assert delete_result["status"] == "deleted"
    assert server._faiss_id_map == {}
    assert server._get_faiss_index().ntotal == 0


def test_vector_search_holds_lock_against_concurrent_ingest(server, monkeypatch):
    _setup_single_vector_chunk(server, monkeypatch)

    tracking = _TrackingRLock()
    monkeypatch.setattr(server, "_faiss_write_lock", tracking)

    index = server._get_faiss_index()
    index_cls = type(index)
    real_search = index_cls.search
    search_inside = threading.Event()
    release_search = threading.Event()
    search_lock_states: list[bool] = []

    def blocked_search(self, queries, k):
        search_lock_states.append(tracking.held_by_current_thread())
        search_inside.set()
        assert release_search.wait(timeout=10), "release_search 未触发"
        return real_search(self, queries, k)

    monkeypatch.setattr(index_cls, "search", blocked_search)

    real_add = index_cls.add_with_ids
    add_called = threading.Event()
    add_lock_states: list[bool] = []

    def recording_add(self, vectors, ids):
        add_lock_states.append(tracking.held_by_current_thread())
        add_called.set()
        return real_add(self, vectors, ids)

    monkeypatch.setattr(index_cls, "add_with_ids", recording_add)

    ingest_result: dict = {}
    search_result: list[dict] = []

    def run_search():
        search_result.extend(server.memory_tree_vector_search("语义搜索", max_results=5))

    def run_ingest():
        ingest_result.update(
            server.memory_tree_ingest(
                source="test:concurrent-ingest",
                title="并发入库文档",
                content="并发入库内容",
            )
        )

    t_search = threading.Thread(target=run_search, name="search-worker")
    t_search.start()
    assert search_inside.wait(timeout=10), "search 未进入 index.search"

    t_ingest = threading.Thread(target=run_ingest, name="ingest-worker")
    t_ingest.start()
    assert tracking.waiter_started.wait(timeout=10), "ingest 未竞争 _faiss_write_lock"
    assert "ingest-worker" in tracking.waiters
    # search 持锁期间 ingest 不能修改 FAISS 索引
    assert not add_called.is_set()
    assert search_lock_states == [True]

    release_search.set()
    t_search.join(timeout=10)
    t_ingest.join(timeout=10)
    assert not t_search.is_alive()
    assert not t_ingest.is_alive()

    assert ingest_result["status"] == "ingested"
    assert add_lock_states == [True]
    assert any(item["id"] == "vec-1" for item in search_result)

    conn = _connect(server)
    try:
        rows = conn.execute(
            "SELECT id, faiss_id, is_indexed FROM memory_tree_chunks ORDER BY faiss_id"
        ).fetchall()
    finally:
        conn.close()
    assert len(rows) == 2
    assert all(row["is_indexed"] == 1 for row in rows)
    assert set(server._faiss_id_map.values()) == {"vec-1", ingest_result["id"]}
    assert set(server._faiss_id_map.keys()) == {row["faiss_id"] for row in rows}
    assert server._next_faiss_id == max(server._faiss_id_map) + 1
    assert server._get_faiss_index().ntotal == 2


# ---------------------------------------------------------------------------
# P1-1: error_log 严重级别降级与死分支
# ---------------------------------------------------------------------------


def test_error_log_severity_upgrade_rules(server):
    # minor 达到 3 次 -> major，并关联到自动生成的偏好
    desc_minor = "minor 升级测试"
    for _ in range(3):
        r = server.error_log(
            "test_sev_minor", "logic_error", desc_minor, "正确做法", "minor"
        )
    assert r["upgraded_to_preference"] is True
    conn = _connect(server)
    try:
        row = conn.execute(
            "SELECT severity, occurrence_count, is_resolved, resolved_to "
            "FROM error_memory WHERE task_type = ? AND mistake_description = ?",
            ("test_sev_minor", desc_minor),
        ).fetchone()
    finally:
        conn.close()
    assert row["severity"] == "major"
    assert row["occurrence_count"] == 3
    assert row["is_resolved"] == 1
    assert row["resolved_to"] is not None

    # critical 达到 3 次仍是 critical（不再被降级为 major）
    desc_critical = "critical 保持测试"
    for _ in range(3):
        r = server.error_log(
            "test_sev_critical", "scope_error", desc_critical, "正确范围", "critical"
        )
    assert r["upgraded_to_preference"] is True
    conn = _connect(server)
    try:
        row = conn.execute(
            "SELECT severity, occurrence_count, is_resolved "
            "FROM error_memory WHERE task_type = ? AND mistake_description = ?",
            ("test_sev_critical", desc_critical),
        ).fetchone()
    finally:
        conn.close()
    assert row["severity"] == "critical"
    assert row["occurrence_count"] == 3
    assert row["is_resolved"] == 1

    # major 保持 major
    desc_major = "major 保持测试"
    for _ in range(3):
        server.error_log(
            "test_sev_major", "field_selection", desc_major, "正确字段", "major"
        )
    conn = _connect(server)
    try:
        row = conn.execute(
            "SELECT severity, occurrence_count "
            "FROM error_memory WHERE task_type = ? AND mistake_description = ?",
            ("test_sev_major", desc_major),
        ).fetchone()
    finally:
        conn.close()
    assert row["severity"] == "major"
    assert row["occurrence_count"] == 3


# ---------------------------------------------------------------------------
# P1-3: entity_add 损坏别名不静默丢弃
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "corrupt_aliases",
    ["{not-json", '{"alias": "旧别名"}', '"旧别名"', '["合法", 123]'],
)
def test_entity_add_archives_corrupt_aliases(server, corrupt_aliases):
    conn = _connect(server)
    try:
        conn.execute(
            """INSERT INTO entities
               (id, type, name, aliases, properties, scope, metadata)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (
                "ent-corrupt",
                "client",
                "损坏实体",
                corrupt_aliases,
                "{}",
                "personal",
                '{"source": "legacy"}',
            ),
        )
        conn.commit()
    finally:
        conn.close()

    result = server.entity_add(
        type="client", name="损坏实体", aliases='["新别名"]', scope="personal"
    )

    assert result["status"] == "merged"
    assert result["id"] == "ent-corrupt"
    assert result["aliases"] == ["新别名"]
    assert result.get("repaired") is True

    conn = _connect(server)
    try:
        row = conn.execute(
            "SELECT aliases, metadata FROM entities WHERE id = ?", ("ent-corrupt",)
        ).fetchone()
    finally:
        conn.close()
    assert json.loads(row["aliases"]) == ["新别名"]
    metadata = json.loads(row["metadata"])
    assert metadata["legacy_aliases"] == corrupt_aliases
    assert metadata["source"] == "legacy"


def test_entity_add_normal_merge_unchanged(server):
    server.entity_add(type="client", name="正常实体", aliases='["A"]')
    result = server.entity_add(type="client", name="正常实体", aliases='["B"]')

    assert result["status"] == "merged"
    assert set(result["aliases"]) == {"A", "B"}
    assert "repaired" not in result


@pytest.mark.parametrize(
    "bad_aliases",
    ['[{"key": "value"}]', '[["nested"]]', '["ok", 123]'],
)
def test_entity_add_rejects_non_string_new_aliases(server, bad_aliases):
    created = server.entity_add(type="client", name="健康实体", aliases='["旧别名"]')
    assert created["status"] == "created"

    with pytest.raises(server.ValidationError):
        server.entity_add(type="client", name="健康实体", aliases=bad_aliases)

    conn = _connect(server)
    try:
        rows = conn.execute(
            "SELECT aliases, metadata FROM entities WHERE name = ?",
            ("健康实体",),
        ).fetchall()
    finally:
        conn.close()
    assert len(rows) == 1
    assert json.loads(rows[0]["aliases"]) == ["旧别名"]
    assert rows[0]["metadata"] is None


# ---------------------------------------------------------------------------
# P1-11: Windows 跨平台修复
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "name",
    [
        "python",
        "python3",
        "pythonw",
        "python.exe",
        "Python.EXE",
        "python3.15.exe",
        "python3.12",
        "memory_server",
        "memory_server.exe",
    ],
)
def test_is_python_process_name_accepts(server, name):
    assert server._is_python_process_name(name) is True


@pytest.mark.parametrize(
    "name", ["", "notepad.exe", "chrome.exe", "pythonista.exe", "memory_engine"]
)
def test_is_python_process_name_rejects(server, name):
    assert server._is_python_process_name(name) is False


def _make_fake_psutil(proc_name: str):
    class NoSuchProcess(Exception):
        pass

    class AccessDenied(Exception):
        pass

    class Process:
        def __init__(self, pid):
            self.pid = pid

        def name(self):
            return proc_name

        def create_time(self):
            return 1000.0

    return types.SimpleNamespace(
        Process=Process, NoSuchProcess=NoSuchProcess, AccessDenied=AccessDenied
    )


@pytest.mark.parametrize("proc_name", ["python.exe", "python3.15.exe", "python3"])
def test_acquire_lock_blocks_live_python_holder(
    server, tmp_path, monkeypatch, proc_name
):
    pid_file = tmp_path / "server.pid"
    pid_file.write_text("424242 1000.0")
    monkeypatch.setattr(server, "PID_FILE", pid_file)
    monkeypatch.setattr(server, "_pid_alive", lambda pid: True)
    monkeypatch.setitem(sys.modules, "psutil", _make_fake_psutil(proc_name))

    assert server._acquire_lock() is False
    assert pid_file.read_text() == "424242 1000.0"


def test_acquire_lock_overwrites_stale_non_python_process(
    server, tmp_path, monkeypatch
):
    pid_file = tmp_path / "server.pid"
    pid_file.write_text("424242 1000.0")
    monkeypatch.setattr(server, "PID_FILE", pid_file)
    monkeypatch.setattr(server, "_pid_alive", lambda pid: True)
    monkeypatch.setitem(sys.modules, "psutil", _make_fake_psutil("notepad.exe"))

    assert server._acquire_lock() is True
    assert pid_file.read_text().startswith(f"{os.getpid()} ")


def test_auto_fetch_parse_local_dirs_windows_and_posix(monkeypatch):
    import auto_fetch

    # Windows 盘符路径不应被 ":" 拆坏
    assert auto_fetch._parse_local_dirs(r"C:\docs;D:\data;; ", sep=";") == [
        r"C:\docs",
        r"D:\data",
    ]
    # POSIX 下仍兼容 ":"
    assert auto_fetch._parse_local_dirs("/tmp/a:/tmp/b::", sep=":") == [
        "/tmp/a",
        "/tmp/b",
    ]
    # 默认读取环境变量并按 os.pathsep 拆分，过滤空项
    monkeypatch.setenv("AUTO_FETCH_LOCAL_DIRS", os.pathsep.join(["/a", "", "/b"]))
    assert auto_fetch._parse_local_dirs() == ["/a", "/b"]
    monkeypatch.delenv("AUTO_FETCH_LOCAL_DIRS", raising=False)
    assert auto_fetch._parse_local_dirs() == []
