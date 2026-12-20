"""三平台技能包（WorkBuddy / Trae / Qoder）与打包脚本测试。

所有打包测试都输出到 tmp_path，不写入仓库 dist/。
"""

from __future__ import annotations

import ast
import importlib.util
import inspect
import json
import zipfile
from pathlib import Path
from types import ModuleType

import pytest

ROOT = Path(__file__).resolve().parent.parent
SKILLS_ROOT = ROOT / "platforms" / "skills" / "memory-engine"
TRAE_PROJECT_SKILL = ROOT / ".trae" / "skills" / "memory-engine" / "SKILL.md"

SKILL_PATHS: dict[str, Path] = {
    "workbuddy": SKILLS_ROOT / "workbuddy" / "SKILL.md",
    "trae": SKILLS_ROOT / "trae" / "SKILL.md",
    "qoder": SKILLS_ROOT / "qoder" / "SKILL.md",
    "trae_project": TRAE_PROJECT_SKILL,
}


def _load_packager() -> ModuleType:
    script = ROOT / "scripts" / "package_skills.py"
    spec = importlib.util.spec_from_file_location("memory_engine_package_skills", script)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


PACKAGER = _load_packager()


def _server_tool_names() -> list[str]:
    """通过 AST 读取 memory_server.__all__，避免测试导入重型 MCP 依赖。"""
    tree = ast.parse((ROOT / "memory_server.py").read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(
            isinstance(target, ast.Name) and target.id == "__all__" for target in node.targets
        ):
            value = ast.literal_eval(node.value)
            assert isinstance(value, list)
            return [item for item in value if isinstance(item, str)]
    raise AssertionError("memory_server.py 未找到 __all__")


def _valid_workbuddy_data() -> dict[str, str]:
    return {
        "name": "memory-engine",
        "display_name": "Memory Engine 记忆引擎",
        "display_name_en": "Memory Engine",
        "description": "desc",
        "description_zh": "中文描述",
        "description_en": "English description",
        "version": PACKAGER._read_project_version(),
        "author": "Memory Engine Team",
    }


def test_server_exports_exactly_24_tools():
    names = _server_tool_names()
    assert len(names) == 24
    assert len(set(names)) == 24
    assert "memory_search" in names
    assert "memory_tree_ingest" in names


def test_skill_files_exist():
    for name, path in SKILL_PATHS.items():
        assert path.is_file(), f"缺少技能文件 {name}: {path}"


def test_frontmatter_matches_each_platform_spec():
    workbuddy_data, workbuddy_body = PACKAGER.parse_frontmatter(
        SKILL_PATHS["workbuddy"].read_text(encoding="utf-8")
    )
    PACKAGER.validate_frontmatter("workbuddy", workbuddy_data)
    for field in PACKAGER.WORKBUDDY_REQUIRED_FIELDS:
        assert workbuddy_data.get(field, "").strip(), f"WorkBuddy 缺少必填字段 {field}"
    assert workbuddy_data["name"] == "memory-engine"
    assert workbuddy_data["display_name"] == "Memory Engine 记忆引擎"
    assert workbuddy_data["version"] == PACKAGER._read_project_version()
    assert workbuddy_data["author"] == "Memory Engine Team"

    for key in ("trae", "trae_project"):
        trae_data, _ = PACKAGER.parse_frontmatter(SKILL_PATHS[key].read_text(encoding="utf-8"))
        PACKAGER.validate_frontmatter("trae", trae_data)
        assert trae_data["name"] == "memory-engine"
        assert trae_data["description"].strip()
        assert trae_data["user-invocable"] == "true"
        assert trae_data["disable-model-invocation"] == "false"

    qoder_data, _ = PACKAGER.parse_frontmatter(SKILL_PATHS["qoder"].read_text(encoding="utf-8"))
    PACKAGER.validate_frontmatter("qoder", qoder_data)
    # Qoder 市场 canonical name "memory-engine" 已被占用（扩展发布接口返回 extension_canonical_name_conflict），改用 memory-engine-mcp
    assert qoder_data["name"] == "memory-engine-mcp"
    assert "不用于代码库事实检索/联网搜索" in qoder_data["description"]
    assert 50 <= len(qoder_data["description"]) <= 300

    assert workbuddy_body.strip()


def test_trae_project_skill_is_synchronized_with_platform_skill():
    platform_text = SKILL_PATHS["trae"].read_text(encoding="utf-8")
    project_text = TRAE_PROJECT_SKILL.read_text(encoding="utf-8")
    assert project_text == platform_text, ".trae/skills 与 platforms trae 版必须保持一致"


def test_platform_skills_share_identical_body_except_client_config_entry():
    """三平台正文除“客户端配置入口”行外保持一致（各平台只保留本平台 MCP 配置入口）。"""
    bodies = {}
    for name, path in SKILL_PATHS.items():
        _, body = PACKAGER.parse_frontmatter(path.read_text(encoding="utf-8"))
        lines = [line for line in body.strip().splitlines() if "客户端配置入口" not in line]
        bodies[name] = "\n".join(lines)
    unique_bodies = set(bodies.values())
    assert len(unique_bodies) == 1, "三平台技能正文除客户端配置入口外应保持一致"


@pytest.mark.parametrize(
    ("platform", "own_hint", "other_hints"),
    [
        ("qoder", "~/.qoder-cn/mcp.json", ("~/.workbuddy/mcp.json", ".trae/mcp.json")),
        ("workbuddy", "~/.workbuddy/mcp.json", ("~/.qoder-cn/mcp.json", ".trae/mcp.json")),
        ("trae", ".trae/mcp.json", ("~/.qoder-cn/mcp.json", "~/.workbuddy/mcp.json")),
    ],
)
def test_platform_skill_only_keeps_own_mcp_config_entry(platform, own_hint, other_hints):
    text = SKILL_PATHS[platform].read_text(encoding="utf-8")
    assert own_hint in text
    for hint in other_hints:
        assert hint not in text, f"{platform} 技能不应再包含站外平台 MCP 配置指引: {hint}"


def test_skills_document_all_tools_and_key_guidance():
    tool_names = _server_tool_names()
    for name, path in SKILL_PATHS.items():
        text = path.read_text(encoding="utf-8")
        missing = [tool for tool in tool_names if tool not in text]
        assert not missing, f"{name} 技能缺少工具说明: {missing}"
        assert "memory-engine" in text
        assert "--transport" in text and "stdio" in text
        assert "uvx --from memory-engine-mcp" in text
        assert "90MB" in text
        assert "900MB" not in text
        assert "HF_ENDPOINT=https://hf-mirror.com" in text
        assert "不用于代码库事实检索" not in text or name == "qoder"


def test_packager_builds_zips_with_expected_names_and_entries(tmp_path):
    paths = PACKAGER.build_skill_zips(tmp_path)

    assert [path.name for path in paths] == [
        "memory-engine-workbuddy-skill-2.3.0.zip",
        "memory-engine-trae-skill-2.3.0.zip",
        "memory-engine-qoder-skill-2.3.0.zip",
    ]
    for platform, path in zip(PACKAGER.PLATFORMS, paths, strict=True):
        assert path.is_file()
        assert path.parent == tmp_path
        assert path.stat().st_size < PACKAGER.SIZE_LIMITS[platform]

        expected_entry = PACKAGER.ZIP_ENTRY_PATHS[platform]
        with zipfile.ZipFile(path) as archive:
            assert archive.namelist() == [expected_entry]
            payload = archive.read(expected_entry)
        source_text = SKILL_PATHS[platform].read_text(encoding="utf-8")
        assert payload == source_text.encode("utf-8")


def test_packager_zip_layout_limits(tmp_path):
    assert PACKAGER.ZIP_ENTRY_PATHS == {
        "workbuddy": "memory-engine/SKILL.md",
        "trae": "SKILL.md",
        "qoder": "SKILL.md",
    }
    assert PACKAGER.SIZE_LIMITS["workbuddy"] == 3 * 1024 * 1024
    assert PACKAGER.SIZE_LIMITS["qoder"] == 20 * 1024 * 1024

    paths = PACKAGER.build_skill_zips(tmp_path)
    for path in paths:
        assert path.stat().st_size < 3 * 1024 * 1024


def test_packager_output_is_deterministic(tmp_path):
    first = PACKAGER.build_skill_zips(tmp_path / "a")
    second = PACKAGER.build_skill_zips(tmp_path / "b")
    assert [p.name for p in first] == [p.name for p in second]
    for left, right in zip(first, second, strict=True):
        assert left.read_bytes() == right.read_bytes()


def test_packager_enforces_size_limits(tmp_path, monkeypatch):
    limits = dict(PACKAGER.SIZE_LIMITS)
    limits["workbuddy"] = 16
    monkeypatch.setattr(PACKAGER, "SIZE_LIMITS", limits)

    with pytest.raises(ValueError, match="workbuddy"):
        PACKAGER.build_skill_zips(tmp_path)
    assert list(tmp_path.glob("*.zip")) == []


@pytest.mark.parametrize(
    ("platform", "mutate", "message"),
    [
        ("workbuddy", lambda d: d.pop("display_name_en"), "缺少必填"),
        ("workbuddy", lambda d: d.update(name="Memory Engine"), "kebab-case"),
        ("workbuddy", lambda d: d.update(version="2.3"), "version"),
        ("workbuddy", lambda d: d.update(extra="x"), "未知"),
        ("trae", lambda d: d.pop("description"), "缺少必填"),
        ("trae", lambda d: d.update({"user-invocable": "yes"}), "true 或 false"),
        ("trae", lambda d: d.update(author="x"), "未知"),
        ("qoder", lambda d: d.pop("name"), "缺少必填"),
        ("qoder", lambda d: d.update(description="太短"), "长度"),
        ("qoder", lambda d: d.update(description="字" * 301), "长度"),
        ("qoder", lambda d: d.update(version="2.3.0"), "未知"),
    ],
)
def test_validate_frontmatter_rejects_invalid_data(platform, mutate, message):
    if platform == "workbuddy":
        data = _valid_workbuddy_data()
    elif platform == "trae":
        data = {
            "name": "memory-engine",
            "description": "本地优先的四层 Agent 持久记忆 MCP 技能。",
            "user-invocable": "true",
            "disable-model-invocation": "false",
        }
    else:
        data = {
            "name": "memory-engine",
            "description": "本地优先的四层 Agent 持久记忆 MCP 技能：" + "在任务开始与纠错时检索和保存记忆。" * 3,
        }
    mutate(data)
    with pytest.raises(ValueError, match=message):
        PACKAGER.validate_frontmatter(platform, data)


def test_packager_default_output_is_repo_dist_and_ignored():
    signature = inspect.signature(PACKAGER.build_skill_zips)
    assert signature.parameters["output_dir"].default == "dist/skills"
    ignored_lines = {
        line.strip()
        for line in (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
    }
    assert "dist/" in ignored_lines


def test_workbuddy_example_uses_stdio_type():
    data = json.loads((ROOT / "examples" / "clients" / "workbuddy-mcp.json").read_text(encoding="utf-8"))
    server = data["mcpServers"]["memory-engine"]
    assert server["type"] == "stdio"
    assert server["command"] == "memory-engine"
    assert server["args"] == ["--transport", "stdio"]


def test_docs_do_not_mention_nonexistent_workbuddy_ai_path():
    for relative in (
        "README.md",
        "docs/zh/DOMESTIC_CLIENTS.md",
        "docs/zh/DOMESTIC_MARKETPLACE.md",
    ):
        text = (ROOT / relative).read_text(encoding="utf-8")
        assert "workbuddy-ai" not in text, f"{relative} 仍残留 ~/.workbuddy-ai 误导路径"
