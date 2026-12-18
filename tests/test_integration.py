"""
集成测试 — 端到端记忆引擎流程。
"""

import os
import sys
import tempfile
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
os.environ.setdefault("DEEPSEEK_API_KEY", "test-key")
os.environ.setdefault("MEMORY_DB_PATH", "")
os.environ.setdefault(
    "FAISS_INDEX_PATH", str(Path(tempfile.gettempdir()) / "test_faiss.index")
)


@pytest.fixture
def engine(monkeypatch, tmp_path):
    """完整的记忆引擎环境（FAISS）。"""
    import importlib
    import sqlite3

    db_path = tmp_path / "int_test.db"
    os.environ["MEMORY_DB_PATH"] = str(db_path)
    os.environ["FAISS_INDEX_PATH"] = str(tmp_path / "test.index")

    conn = sqlite3.connect(str(db_path))
    conn.executescript(open(PROJECT_ROOT / "schema.sql", encoding="utf-8").read())
    conn.commit()
    conn.close()

    import config
    monkeypatch.setattr(config, "DB_PATH", db_path)
    importlib.reload(config)

    import memory_server
    legacy_pool = getattr(memory_server, "_conn_pool", None)  # reload 会遗弃旧池，需手动关闭
    importlib.reload(memory_server)
    try:
        if legacy_pool is not None:
            legacy_pool.close_all()
    except Exception:
        pass
    yield memory_server


class TestFullMemoryFlow:
    """完整记忆流程。"""

    def test_ingest_search_extract(self, engine):
        """端到端：录入 → 搜索 → 提取事实。"""
        from memory_server import (
            entity_add,
            error_log,
            memory_search,
            memory_tree_ingest,
            memory_tree_search,
            preference_add,
        )

        # 1. 录入企业数据
        memory_tree_ingest("test:flow", "财务政策", "研发支出全部费用化。周期上月25日至本月25日。", source_type="manual")
        memory_tree_ingest("test:flow", "差旅制度", "一线城市800元/天。交通实报实销。", source_type="manual")

        # 2. 搜索（SQLite 关键词检索，向量检索使用 FAISS）
        results = memory_tree_search("研发支出")
        assert len(results) >= 1, f"整合搜索应有结果, 实际: {len(results)}"

        # 3. 模拟 Agent 被纠正 → 记录
        preference_add(category="field_alias", condition="金额查询", rule="用 amt_jpy 不用 base_amt")
        error_log("financial_query", "field_selection", "用了 base_amt", "应该用 amt_jpy", "minor")
        entity_add(type="client", name="腾讯科技", aliases='["腾讯","Tencent"]')

        # 4. 综合检索
        result = memory_search("腾讯")
        assert "preferences" in result or "graph" in result or "memory_tree" in result

    def test_error_upgrade_flow(self, engine):
        """错误升级：同错 3 次 → 自动转偏好规则。"""
        from memory_server import error_log, preference_search

        desc = "integration_upgrade_" + os.urandom(4).hex()
        for i in range(3):
            r = error_log("int_test", "scope_error", desc, "应使用结算月而非自然月", "minor")
            assert r.get("upgraded_to_preference", False) is (i >= 2)

        # 验证偏好已自动创建
        prefs = preference_search("结算月")
        assert any("结算月" in p["rule"] for p in prefs)

    def test_entity_relationship_flow(self, engine):
        """实体关系：添加实体 → 建立关系 → 图谱查询。"""
        from memory_server import entity_add, entity_link, graph_query

        entity_add(type="person", name="王经理")
        entity_add(type="department", name="市场部")
        entity_add(type="client", name="大客户A")

        entity_link("王经理", "市场部", "works_in", "person", "department")
        entity_link("王经理", "大客户A", "manages", "person", "client")

        result = graph_query("王经理")
        assert len(result["outgoing_relations"]) == 2
        relations = [r["relation"] for r in result["outgoing_relations"]]
        assert "works_in" in relations
        assert "manages" in relations

    def test_preference_lifecycle(self, engine):
        """偏好生命周期：添加 → 搜索 → 禁用 → 确认已禁用。"""
        import uuid

        from memory_server import (
            preference_add,
            preference_disable,
            preference_list,
            preference_search,
        )

        tag = str(uuid.uuid4())[:8]
        r = preference_add(category="format", condition=f"test_{tag}", rule=f"规则_{tag}")

        # 搜索应找到
        results = preference_search(tag)
        assert any(r["id"] == res["id"] for res in results)

        # 禁用
        preference_disable(r["id"])

        # 确认已禁用
        active = preference_list()
        assert not any(p["id"] == r["id"] for p in active)

    def test_memory_stats_reflects_changes(self, engine):
        """stats 应反映数据变化。"""
        from memory_server import memory_stats, memory_tree_ingest, preference_add

        s1 = memory_stats()
        memory_tree_ingest("test:stats", "新文档", "内容", source_type="manual")
        preference_add(category="naming", condition="test", rule="stats_rule")
        s2 = memory_stats()

        assert s2["memory_tree_chunks"] > s1["memory_tree_chunks"]
        assert s2["preferences"] > s1["preferences"]
