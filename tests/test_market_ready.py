"""任务 16: 市场化就绪核心契约测试。

覆盖：
- schema_data.SCHEMA_SQL 与 schema.sql 一致，schema.sql 缺失/为空时的回退与报错
- _init_db 在无 schema.sql 时仍能创建 DATA_DIR 并建全部表
- _get_embedding_model 本地优先 / 联网回退 / 离线报错 / 下载失败保留原因
- 24 个 MCP 工具 annotations 完整性与关键语义
- observability.Metrics 使用 config.METRICS_PATH（自动创建父目录、utf-8）
- PID 锁文件不可写时的清晰报错
"""

import asyncio
import json
import os
import sqlite3
import sys
import types
from pathlib import Path

import pytest

import config
import memory_server as ms
import observability
import schema_data

PROJECT_ROOT = Path(__file__).resolve().parent.parent

EXPECTED_TABLES = {
    "memory_tree_chunks",
    "preference_memory",
    "error_memory",
    "entities",
    "relationships",
    "sync_status",
}

READ_ONLY_TOOLS = {
    "memory_tree_search",
    "memory_tree_fetch",
    "memory_tree_vector_search",
    "memory_tree_summary",
    "memory_reindex_status",
    "memory_stats",
    "memory_health",
    "memory_search",
    "preference_search",
    "preference_list",
    "error_check",
    "error_list",
    "entity_search",
    "graph_query",
}

DESTRUCTIVE_TOOLS = {
    "memory_tree_delete",
    "error_delete",
    "preference_disable",
}


def _query_tables(sql: str) -> set[str]:
    conn = sqlite3.connect(":memory:")
    try:
        conn.executescript(sql)
        rows = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        ).fetchall()
        return {row[0] for row in rows}
    finally:
        conn.close()


def _file_tables(db_path: Path) -> set[str]:
    conn = sqlite3.connect(str(db_path))
    try:
        rows = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        ).fetchall()
        return {row[0] for row in rows}
    finally:
        conn.close()


# ---------------------------------------------------------------------------
# schema_data / _init_db
# ---------------------------------------------------------------------------


def test_schema_data_matches_schema_sql():
    schema_sql_path = PROJECT_ROOT / "schema.sql"
    if not schema_sql_path.exists():
        pytest.skip("installed layout without schema.sql")
    assert schema_data.SCHEMA_SQL == schema_sql_path.read_text(encoding="utf-8")


def test_load_schema_sql_falls_back_when_schema_file_missing(tmp_path):
    missing = tmp_path / "missing-schema.sql"
    sql = ms._load_schema_sql(missing)

    assert sql == schema_data.SCHEMA_SQL
    assert EXPECTED_TABLES <= _query_tables(sql)


def test_load_schema_sql_falls_back_when_schema_file_empty(tmp_path):
    empty = tmp_path / "schema.sql"
    empty.write_text("  \n\t\n", encoding="utf-8")

    assert ms._load_schema_sql(empty) == schema_data.SCHEMA_SQL


def test_load_schema_sql_raises_when_schema_data_empty(tmp_path, monkeypatch):
    fake_module = types.ModuleType("schema_data")
    fake_module.SCHEMA_SQL = "   "
    monkeypatch.setitem(sys.modules, "schema_data", fake_module)

    missing = tmp_path / "missing-schema.sql"
    with pytest.raises(RuntimeError) as exc:
        ms._load_schema_sql(missing)

    message = str(exc.value)
    assert str(missing) in message
    assert "schema_data.SCHEMA_SQL" in message


def test_load_schema_sql_raises_when_schema_data_unimportable(tmp_path, monkeypatch):
    monkeypatch.setitem(sys.modules, "schema_data", None)

    missing = tmp_path / "missing-schema.sql"
    with pytest.raises(RuntimeError) as exc:
        ms._load_schema_sql(missing)

    assert "无法加载数据库 schema" in str(exc.value)


def test_init_db_falls_back_without_schema_file_and_creates_data_dir(tmp_path, monkeypatch):
    data_dir = tmp_path / "nested" / "memory-data"
    db_path = data_dir / "db" / "memory.db"
    missing_schema = tmp_path / "missing-schema.sql"

    test_pool = ms._ConnectionPool(str(db_path), max_size=2)
    monkeypatch.setattr(ms, "DATA_DIR", data_dir)
    monkeypatch.setattr(ms, "DB_PATH", db_path)
    monkeypatch.setattr(ms, "SCHEMA_FILE", missing_schema)
    monkeypatch.setattr(ms, "_conn_pool", test_pool)

    try:
        ms._init_db()
        assert data_dir.is_dir()
        assert db_path.is_file()
    finally:
        test_pool.close_all()

    assert EXPECTED_TABLES <= _file_tables(db_path)


# ---------------------------------------------------------------------------
# _get_embedding_model
# ---------------------------------------------------------------------------


def _install_fake_sentence_transformers(monkeypatch, factory):
    """安装假的 sentence_transformers 模块，返回调用记录列表。"""
    calls = []

    class FakeSentenceTransformer:
        def __init__(self, model_name, **kwargs):
            calls.append((model_name, dict(kwargs)))
            self.inner = factory(model_name, kwargs)
            self.model_name = model_name

    module = types.ModuleType("sentence_transformers")
    module.SentenceTransformer = FakeSentenceTransformer
    monkeypatch.setitem(sys.modules, "sentence_transformers", module)
    return calls


@pytest.fixture
def embedding_env(monkeypatch):
    monkeypatch.setattr(ms, "_embedding_model", None)
    monkeypatch.setattr(ms, "EMBEDDING_LOCAL_ONLY", ms._INITIAL_EMBEDDING_LOCAL_ONLY)
    monkeypatch.delenv("EMBEDDING_LOCAL_ONLY", raising=False)
    monkeypatch.setattr(config, "EMBEDDING_LOCAL_ONLY", False)
    yield


def test_embedding_local_hit_uses_local_files_only_once(embedding_env, monkeypatch):
    calls = _install_fake_sentence_transformers(
        monkeypatch, lambda name, kwargs: types.SimpleNamespace(name=name)
    )

    first = ms._get_embedding_model()
    second = ms._get_embedding_model()

    assert first is second
    assert calls == [(ms.EMBEDDING_MODEL, {"local_files_only": True})]


def test_embedding_local_miss_downloads_then_caches(embedding_env, monkeypatch, caplog):
    def factory(name, kwargs):
        if kwargs.get("local_files_only"):
            raise FileNotFoundError("not cached locally")
        return types.SimpleNamespace(name=name, downloaded=True)

    calls = _install_fake_sentence_transformers(monkeypatch, factory)

    with caplog.at_level("INFO", logger="memory_engine"):
        model = ms._get_embedding_model()

    assert model.inner.downloaded is True
    assert len(calls) == 2
    assert calls[0] == (ms.EMBEDDING_MODEL, {"local_files_only": True})
    assert calls[1][0] == ms.EMBEDDING_MODEL
    assert not calls[1][1].get("local_files_only")
    assert any("90MB" in record.getMessage() for record in caplog.records)

    assert ms._get_embedding_model() is model
    assert len(calls) == 2


def test_embedding_local_only_missing_raises_actionable_error(embedding_env, monkeypatch):
    monkeypatch.setattr(config, "EMBEDDING_LOCAL_ONLY", True)

    def factory(name, kwargs):
        raise OSError("offline cache miss")

    calls = _install_fake_sentence_transformers(monkeypatch, factory)

    with pytest.raises(RuntimeError) as exc:
        ms._get_embedding_model()

    message = str(exc.value)
    assert ms.EMBEDDING_MODEL in message
    assert "EMBEDDING_LOCAL_ONLY=0" in message
    assert f"sentence-transformers/{ms.EMBEDDING_MODEL}" in message
    assert "offline cache miss" in message
    assert len(calls) == 1
    assert ms._embedding_model is None


def test_embedding_download_failure_keeps_original_error_and_guidance(
    embedding_env, monkeypatch
):
    def factory(name, kwargs):
        if kwargs.get("local_files_only"):
            raise FileNotFoundError("local cache miss")
        raise ConnectionError("network boom")

    calls = _install_fake_sentence_transformers(monkeypatch, factory)

    with pytest.raises(RuntimeError) as exc:
        ms._get_embedding_model()

    message = str(exc.value)
    assert "network boom" in message
    assert f"sentence-transformers/{ms.EMBEDDING_MODEL}" in message
    assert "EMBEDDING_LOCAL_ONLY=1" in message
    assert len(calls) == 2
    assert ms._embedding_model is None


def test_is_embedding_local_only_reads_runtime_env(embedding_env, monkeypatch):
    assert ms._is_embedding_local_only() is False

    monkeypatch.setenv("EMBEDDING_LOCAL_ONLY", "yes")
    assert ms._is_embedding_local_only() is True

    monkeypatch.setenv("EMBEDDING_LOCAL_ONLY", "0")
    assert ms._is_embedding_local_only() is False


# ---------------------------------------------------------------------------
# 24 工具 annotations
# ---------------------------------------------------------------------------

_ANNOTATION_KEY_ALIASES = {
    "read_only_hint": "readOnlyHint",
    "destructive_hint": "destructiveHint",
    "idempotent_hint": "idempotentHint",
    "open_world_hint": "openWorldHint",
}


def _annotation_dict(tool) -> dict:
    annotations = tool.annotations
    assert annotations is not None, f"{tool.name} 缺少 annotations"
    if isinstance(annotations, dict):
        data = dict(annotations)
    elif hasattr(annotations, "model_dump"):
        data = annotations.model_dump(by_alias=True)
    else:
        data = dict(vars(annotations))
    return {_ANNOTATION_KEY_ALIASES.get(key, key): value for key, value in data.items()}


def test_all_24_tools_have_complete_annotations():
    tools = asyncio.run(ms.mcp.list_tools())

    assert len(tools) == 24
    assert {tool.name for tool in tools} == set(ms.__all__)

    for tool in tools:
        data = _annotation_dict(tool)
        assert data, f"{tool.name} annotations 为空"
        title = data.get("title")
        assert isinstance(title, str) and title.strip(), f"{tool.name} 缺少 title"
        assert title.isascii(), f"{tool.name} title 应为英文: {title!r}"
        for hint in ("readOnlyHint", "destructiveHint", "idempotentHint", "openWorldHint"):
            assert hint in data, f"{tool.name} 缺少 {hint}"
            assert isinstance(data[hint], bool), f"{tool.name} {hint} 应为 bool"
        assert data["openWorldHint"] is False, f"{tool.name} openWorldHint 应为 False"
        assert data["readOnlyHint"] == (tool.name in READ_ONLY_TOOLS), tool.name
        assert data["destructiveHint"] == (tool.name in DESTRUCTIVE_TOOLS), tool.name


def test_key_tool_annotation_semantics():
    tools = {
        tool.name: _annotation_dict(tool) for tool in asyncio.run(ms.mcp.list_tools())
    }

    for name in READ_ONLY_TOOLS:
        assert tools[name]["readOnlyHint"] is True
        assert tools[name]["destructiveHint"] is False
        assert tools[name]["idempotentHint"] is True

    for name in DESTRUCTIVE_TOOLS:
        assert tools[name]["readOnlyHint"] is False
        assert tools[name]["destructiveHint"] is True

    reindex = tools["memory_tree_reindex"]
    assert reindex["readOnlyHint"] is False
    assert reindex["destructiveHint"] is False
    assert reindex["idempotentHint"] is True

    for name in ("memory_tree_ingest", "preference_add", "error_log", "memory_tree_score"):
        assert tools[name]["readOnlyHint"] is False
        assert tools[name]["destructiveHint"] is False


# ---------------------------------------------------------------------------
# Metrics 持久化路径
# ---------------------------------------------------------------------------


def test_metrics_persist_and_load_use_config_metrics_path(tmp_path, monkeypatch):
    metrics_path = tmp_path / "nested" / "dir" / ".metrics.json"
    monkeypatch.setattr(config, "METRICS_PATH", metrics_path)

    metrics = observability.Metrics()
    metrics.record_request(12.5)
    metrics.record_request(7.5)
    metrics.record_error()
    metrics.record_llm_call()
    metrics.record_llm_error()
    metrics.persist()

    assert metrics_path.is_file()
    payload = json.loads(metrics_path.read_text(encoding="utf-8"))
    assert payload["requests"] == 2
    assert payload["errors"] == 1
    assert payload["llm_calls"] == 1
    assert payload["llm_errors"] == 1
    assert payload["avg_latency_ms"] == 10.0

    restored = observability.Metrics()
    assert restored.request_count == 2
    assert restored.error_count == 1
    assert restored.llm_call_count == 1
    assert restored.llm_error_count == 1


def test_metrics_load_unlocks_before_closing_file(tmp_path, monkeypatch):
    """回归（Linux CI）：fcntl 解锁必须在文件关闭前执行，否则恢复逻辑被静默中断。"""
    metrics_path = tmp_path / ".metrics.json"
    monkeypatch.setattr(config, "METRICS_PATH", metrics_path)

    metrics = observability.Metrics()
    metrics.record_request(10.0)
    metrics.record_error()
    metrics.persist()

    flock_calls: list[str] = []

    def flock(fd: int, operation: str) -> None:
        os.fstat(fd)  # 文件已关闭时抛出 OSError，模拟对已关闭文件加解锁失败
        flock_calls.append(operation)

    fake_fcntl = types.SimpleNamespace(
        flock=flock, LOCK_SH="LOCK_SH", LOCK_EX="LOCK_EX", LOCK_UN="LOCK_UN"
    )
    monkeypatch.setitem(sys.modules, "fcntl", fake_fcntl)

    restored = observability.Metrics()
    assert restored.request_count == 1
    assert restored.error_count == 1
    assert flock_calls == ["LOCK_SH", "LOCK_UN"]


# ---------------------------------------------------------------------------
# PID 锁文件错误提示
# ---------------------------------------------------------------------------


def test_acquire_lock_unwritable_pid_path_has_actionable_error(tmp_path, monkeypatch):
    monkeypatch.delenv("DISABLE_PID_LOCK", raising=False)
    blocker = tmp_path / "pid_is_a_directory"
    blocker.mkdir()
    monkeypatch.setattr(ms, "PID_FILE", blocker)

    with pytest.raises(RuntimeError) as exc:
        ms._acquire_lock()

    message = str(exc.value)
    assert "PID" in message
    assert "MEMORY_PID_FILE" in message
    assert str(blocker) in message


def test_write_lock_file_creates_parent_directory(tmp_path, monkeypatch):
    pid_file = tmp_path / "new-data-dir" / "server.pid"
    monkeypatch.setattr(ms, "PID_FILE", pid_file)

    ms._write_lock_file("12345 678.9")

    assert pid_file.read_text(encoding="utf-8") == "12345 678.9"
