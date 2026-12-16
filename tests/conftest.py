"""
pytest fixtures for memory engine tests.
"""
import os
import sqlite3
import sys
import tempfile
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# 无 faiss-cpu wheel 的平台（如新版 Python）：自动回退到测试 stub（numpy 暴力 L2，结果正确）
try:
    import faiss  # noqa: F401
except ImportError:
    sys.path.insert(0, str(Path(__file__).resolve().parent / "_stubs"))

# 跨平台临时目录（Windows 无 /tmp）
_TMP_DIR = Path(tempfile.gettempdir())


@pytest.fixture(autouse=True, scope="function")
def _setup_env():
    """Set environment variables for the entire test session."""
    os.environ["DEEPSEEK_API_KEY"] = "test-key"
    os.environ.setdefault("FAISS_INDEX_PATH", str(_TMP_DIR / "test_faiss.index"))
    yield


@pytest.fixture
def temp_db(monkeypatch, tmp_path):
    """Create a temporary SQLite database initialized with schema.sql."""
    db_path = tmp_path / "test_memory.db"
    schema_path = PROJECT_ROOT / "schema.sql"

    schema_sql = schema_path.read_text()
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.executescript(schema_sql)
    conn.commit()
    conn.close()

    import importlib

    import config
    # 通过环境变量注入路径后 reload，避免 setattr 被 reload 覆盖
    monkeypatch.setenv("MEMORY_DB_PATH", str(db_path))
    importlib.reload(config)

    yield db_path

    # Windows: 连接池持有 SQLite 文件句柄时删除会报 WinError 32，先关闭连接池
    try:
        import memory_server
        memory_server._conn_pool.close_all()
    except Exception:
        pass  # 模块未导入或已清理
    # P2-8: 清理测试数据（虽然 tmp_path 会自动删除，但确保连接已关闭）
    if db_path.exists():
        db_path.unlink(missing_ok=True)


@pytest.fixture
def cleanup_after_test(temp_db):
    """P2-8: 测试后清理测试数据，防止测试间相互影响。"""
    yield
    # P2-5: 检查文件是否存在，避免 FileNotFoundError
    if not Path(temp_db).exists():
        return

    # 清理测试产生的数据
    # P3-⑦ 修复: 只清理明确的测试前缀，避免误删生产数据
    try:
        conn = sqlite3.connect(str(temp_db))
        conn.execute("DELETE FROM memory_tree_chunks WHERE source LIKE 'test:%' OR source LIKE 'smoke:%' OR source LIKE 'audit:%' OR source LIKE 'int_%' OR source LIKE 'cov:%' OR source LIKE 'flow:%' OR source LIKE 'stats:%' OR source LIKE 'upgrade_%' OR source LIKE 'vector_%' OR source LIKE 'restart_%' OR source LIKE 'dedup_%' OR source LIKE 'flow_%'")
        conn.execute("DELETE FROM preference_memory WHERE condition LIKE '%test%' OR rule LIKE '%test%' OR condition LIKE '%audit_test%'")
        conn.execute("DELETE FROM error_memory WHERE task_type LIKE '%test%' OR task_type LIKE '%int_%' OR task_type LIKE '%upgrade_%' OR task_type LIKE '%cov%'")
        conn.execute("DELETE FROM entities WHERE name LIKE '%test%' OR (scope = 'personal' AND name LIKE '%Test%')")
        conn.execute("DELETE FROM relationships WHERE scope = 'personal' AND (source_id IN (SELECT id FROM entities WHERE name LIKE '%test%' OR name LIKE '%Test%'))")
        conn.commit()
        conn.close()
    except Exception:
        pass  # 测试数据库可能已被删除


@pytest.fixture
def temp_db_conn(temp_db):
    """Return an open SQLite connection to the temp database."""
    conn = sqlite3.connect(str(temp_db))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    yield conn
    conn.close()
