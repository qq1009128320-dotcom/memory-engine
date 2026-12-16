#!/usr/bin/env python3
"""记忆引擎全面审计（FAISS版本）"""
import json
import os
import sqlite3
import sys
import tempfile
from pathlib import Path

if __name__ == "__main__":
    ROOT = Path(__file__).resolve().parent
    sys.path.insert(0, str(ROOT))
    os.environ.setdefault('DEEPSEEK_API_KEY', os.environ.get('DEEPSEEK_API_KEY', 'test-key'))

    # Temp DB
    fd, tmpdb = tempfile.mkstemp(suffix='.db')
    os.close(fd)
    os.environ['MEMORY_DB_PATH'] = tmpdb
    # P3-⑥ 修复: 设置临时 FAISS 索引路径，避免污染生产索引
    fd_faiss, tmp_faiss = tempfile.mkstemp(suffix='.index')
    os.close(fd_faiss)
    os.unlink(tmp_faiss)  # mkstemp 会创建空文件，空文件会被 read_index 当损坏索引，删除后让 FAISS 视为新索引
    os.environ['FAISS_INDEX_PATH'] = tmp_faiss

    conn = sqlite3.connect(tmpdb)
    conn.executescript(open(ROOT / 'schema.sql').read())
    conn.commit()
    conn.close()

    import importlib

    import config

    importlib.reload(config)

    # 使用 SQLite + FAISS，无需额外 mock
    import memory_server as ms

    importlib.reload(ms)

    from validators import ValidationError

    # Windows GBK 控制台兜底：emoji 输出降级为替换符而非崩溃
    for _s in (sys.stdout, sys.stderr):
        try:
            _s.reconfigure(errors="replace")
        except Exception:
            pass

    passed, failed = 0, 0
    details = []

    def check(name, fn):
        global passed, failed
        try:
            fn()
            passed += 1
        except Exception as e:
            failed += 1
            details.append(f"FAIL {name}: {e}")

    # === 核心功能 ===
    def t1(): r = ms.memory_tree_ingest("audit:1", "核心测试", "功能验证", "manual"); assert r["status"]=="ingested",r
    def t2(): r = ms.memory_tree_search("功能验证"); assert isinstance(r, list)
    def t3(): r = ms.memory_tree_ingest("audit:f", "取回", "123", "manual"); f = ms.memory_tree_fetch(r["id"]); assert f is not None
    def t4(): r = ms.memory_tree_ingest("audit:s", "评分", "内容", "manual"); s = ms.memory_tree_score(r["id"],5.0); assert s.get("status")=="ok",s
    def t5(): r = ms.preference_add("field_alias","条件","规则"); assert r["status"]=="created",r
    def t6(): ms.preference_add("naming","搜索测试","规则"); r = ms.preference_search("搜索测试"); assert len(r)>=1
    def t7(): r = ms.preference_list(); assert len(r)>=2
    def t8(): r = ms.preference_add("field_alias","禁用项","禁用"); ms.preference_disable(r["id"]); a = ms.preference_list(); assert not any(p["id"]==r["id"] for p in a)
    def t9(): r = ms.error_log("audit_t","field_selection","错误","修复","minor"); assert r["status"]=="created"
    def t10():
        desc = f"audit_{os.urandom(4).hex()}"
        r = None
        for _ in range(3):
            r = ms.error_log("audit_up","scope_error",desc,"修正","minor")
        # 第3次调用应触发升级
        assert r is not None and r.get("upgraded_to_preference") is True, r
    def t11(): r = ms.error_list(); assert len(r)>=1
    def t12(): r = ms.entity_add("client","审计实体",'["AE"]'); assert r["status"] in ("created","merged")
    def t13(): r = ms.entity_search("审计实体"); assert len(r)>=1
    def t14():
        ms.entity_add("person","审计人A"); ms.entity_add("department","审计部")
        r = ms.entity_link("审计人A","审计部","works_in","person","department"); assert r["status"]=="created"
    def t15(): r = ms.graph_query("审计人A"); assert "entity" in r
    def t16(): r = ms.memory_search("审计"); assert any(k in r for k in ["memory_tree","preferences","errors","graph"])
    def t17(): r = ms.memory_stats(); assert all(k in r for k in ["memory_tree_chunks","preferences","errors","entities","relationships"])
    def t18(): r = ms.memory_health(); assert r.get("status")=="healthy",r
    def t19(): r = ms.memory_tree_summary(); assert "l0" in r and "l1_groups" in r

    # === 静默错误 ===
    def t20():
        try: ms.preference_add("bad_cat","test","test"); raise AssertionError("expected ValidationError")
        except ValidationError: pass
    def t21():
        try: ms.preference_add("field_alias","","test"); raise AssertionError("expected ValidationError")
        except ValidationError: pass
    def t22():
        try: ms.error_log("t","field_selection","m","c","invalid"); raise AssertionError("expected ValidationError")
        except ValidationError: pass
    def t23():
        try: ms.entity_add("bad_type","name"); raise AssertionError("expected ValidationError")
        except ValidationError: pass
    def t24():
        try: ms.entity_link("a","b","bad_rel"); raise AssertionError("expected ValidationError")
        except ValidationError: pass

    # === 安全 ===
    def t25(): r = ms.entity_search("'; DROP TABLE entities; --"); assert isinstance(r, list)
    def t26():
        stats = json.dumps(ms.memory_stats())
        assert "DEEPSEEK" not in stats
        assert "sk-" not in stats
    def t27():
        r = ms.error_log("test","field_selection","safe","safe","minor")
        assert "sk-" not in str(r)

    # === 数据一致性 ===
    def t28():
        r = ms.memory_tree_ingest("audit:dedup", "重复", "相同", "manual"); assert r["status"]=="ingested"
        r2 = ms.memory_tree_ingest("audit:dedup", "重复", "相同", "manual"); assert r2["status"]=="duplicate",r2
    def t29():
        r = ms.preference_add("naming","一致性","规则"); s = ms.preference_search("一致性")
        assert any(p["id"]==r["id"] for p in s)
    def t30():
        ms.entity_add("client","一致性实体",'[]'); r2 = ms.entity_add("client","一致性实体",'["新别名"]')
        assert r2["status"]=="merged",r2

    for i in range(1,31):
        check(f"test_{i:02d}", globals()[f"t{i}"])

    # Windows: 先关闭连接池再删除临时库，否则文件句柄未释放报 WinError 32
    try:
        ms._conn_pool.close_all()
    except Exception:
        pass
    os.unlink(tmpdb)
    for _p in (tmp_faiss, tmp_faiss + ".tmp"):
        if os.path.exists(_p):
            os.unlink(_p)

    print(f"\n{'='*60}")
    print(f"审计结果: {passed}/30 通过, {failed} 失败")
    print(f"{'='*60}")
    for d in details:
        print(f"  ❌ {d}")
    if failed == 0:
        print("  ✅ 全部通过 — 无静默错误、无空转、无安全漏洞")
