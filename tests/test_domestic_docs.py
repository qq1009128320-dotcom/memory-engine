"""国内文档、DSH 样例与统一 LLM 配置的回归测试。

覆盖：
- DSH cordis patch YAML 结构（- insert: 包装、id/name/config、stdio / streamable-http 字段）
- examples/llm/*.json 与 examples/clients/*.json 样例可解析
- README / PRIVACY / DOMESTIC_CLIENTS / DOMESTIC_MARKETPLACE / .env.example 关键口径
- 现用 Markdown 本地相对链接有效（排除构建缓存目录）
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from urllib.parse import unquote

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
CLIENTS_DIR = ROOT / "examples" / "clients"
LLM_DIR = ROOT / "examples" / "llm"
DSH_STDIO_YAML = CLIENTS_DIR / "deepseek-harness.yaml"
DSH_HTTP_YAML = CLIENTS_DIR / "deepseek-harness-http.yaml"

ROOT_DOCS = (
    ROOT / "README.md",
    ROOT / "PRIVACY.md",
    ROOT / "SKILL.md",
    ROOT / "CHANGELOG.md",
    ROOT / "CONTRIBUTING.md",
    ROOT / "SECURITY.md",
)
DOC_DIRS = (
    ROOT / "docs",
    ROOT / "examples",
    ROOT / "platforms",
    ROOT / ".trae",
)
EXCLUDED_PARTS = {".git", ".pytest_cache", "dist", "venv", ".testenv"}

_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+[\"'][^\"']*[\"'])?\)")
_REF_LINK_RE = re.compile(r"^\s*\[[^\]]+\]:\s*(\S+)", re.MULTILINE)
_NEGATION_RE = re.compile(
    r"不|无|未|没有|避免|非|勿|\bno\b|\bnot\b|\bnever\b|\bwithout\b|\bavoid\b",
    re.IGNORECASE,
)


def _iter_markdown_files() -> list[Path]:
    files = [path for path in ROOT_DOCS if path.is_file()]
    for base in DOC_DIRS:
        if not base.exists():
            continue
        for path in base.rglob("*.md"):
            if any(part in EXCLUDED_PARTS for part in path.parts):
                continue
            files.append(path)
    return sorted(set(files))


def _strip_fenced_code(text: str) -> str:
    lines: list[str] = []
    fence: str | None = None
    for line in text.splitlines():
        stripped = line.lstrip()
        if fence is None:
            if stripped.startswith("```") or stripped.startswith("~~~"):
                fence = stripped[:3]
                continue
            lines.append(line)
        elif stripped.startswith(fence):
            fence = None
    return "\n".join(lines)


def _local_link_path(target: str) -> str | None:
    target = target.strip()
    if target.startswith("<") and target.endswith(">"):
        target = target[1:-1].strip()
    if not target or target.startswith("#") or target.startswith("//"):
        return None
    if re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", target):
        return None
    if any(ch in target for ch in "<>{}"):
        return None
    path_part = target.split("#", 1)[0].split("?", 1)[0]
    return unquote(path_part) if path_part else None


@pytest.mark.parametrize(
    ("path", "transport"),
    [(DSH_STDIO_YAML, "stdio"), (DSH_HTTP_YAML, "streamable-http")],
)
def test_dsh_yaml_uses_top_level_insert_structure(path: Path, transport: str):
    data = yaml.safe_load(path.read_text(encoding="utf-8"))

    assert isinstance(data, list) and len(data) == 1
    wrapper = data[0]
    assert isinstance(wrapper, dict)
    assert set(wrapper) == {"insert"}

    entries = wrapper["insert"]
    assert isinstance(entries, list) and len(entries) == 1
    entry = entries[0]
    assert entry["id"] == "mcp-memory"
    assert entry["name"] == "@deepseek-ai/dsh-mcp-client"

    config = entry["config"]
    assert config["serverName"] == "memory"
    assert config["transport"] in {"stdio", "streamable-http"}
    assert config["transport"] == transport

    if transport == "stdio":
        assert config["command"] == "memory-engine"
        assert config["args"] == ["--transport", "stdio"]
        assert "url" not in config
    else:
        assert config["url"] == "http://127.0.0.1:8765/mcp"
        assert "command" not in config
        assert "args" not in config


@pytest.mark.parametrize("path", [DSH_STDIO_YAML, DSH_HTTP_YAML])
def test_dsh_samples_common_text_guards(path: Path):
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()

    assert any(line.rstrip() == "- insert:" for line in lines)
    assert not any(line.startswith("- id:") for line in lines)
    assert "已安装发行包 memory-engine-mcp" not in text
    assert "需先安装 memory-engine-mcp" not in text
    assert "404" in text and "pip install ." in text
    assert "developer preview" in text
    for token in (
        "cordis.patch.yml",
        "dsh web --patch",
        "mcp__memory__memory_stats",
        "mcp__memory__memory_health",
        "npx @deepseek-ai/dsh web",
        "id（mcp-memory）",
        "serverName（memory）",
    ):
        assert token in text, f"{path.name} 缺少说明: {token}"


def test_dsh_stdio_sample_documents_runtime_notes():
    text = DSH_STDIO_YAML.read_text(encoding="utf-8")
    for token in (
        "transport: stdio",
        "command: memory-engine",
        "args: ['--transport', 'stdio']",
        "cwd: !!js process.cwd()",
        "HF_ENDPOINT",
        "config.env",
        "toolCallTimeoutMs",
        "90MB",
        "DSH_*",
    ):
        assert token in text, f"stdio 样例缺少: {token}"


def test_dsh_http_sample_documents_endpoint_and_auth():
    text = DSH_HTTP_YAML.read_text(encoding="utf-8")
    for token in (
        "transport: streamable-http",
        "url: http://127.0.0.1:8765/mcp",
        "127.0.0.1 --port 8765",
        "MCP_AUTH_TOKEN",
        "MCP_TOKEN",
        "Authorization:",
        "!!js",
    ):
        assert token in text, f"HTTP 样例缺少: {token}"


def test_examples_llm_json_configs():
    expected = {
        "llm-config.deepseek.json": ("deepseek", "https://api.deepseek.com", "deepseek-chat"),
        "llm-config.dashscope.json": (
            "dashscope",
            "https://dashscope.aliyuncs.com/compatible-mode/v1",
            "qwen-plus",
        ),
        "llm-config.openai-compatible.json": (
            "openai-compatible",
            "http://127.0.0.1:11434/v1",
            "qwen2.5:7b",
        ),
    }
    allowed_keys = {
        "provider",
        "base_url",
        "endpoint",
        "api_key",
        "model",
        "timeout",
        "max_tokens",
        "max_retries",
        "retry_delay",
    }
    readme = (LLM_DIR / "README.md").read_text(encoding="utf-8")
    for filename, (provider, base_url, model) in expected.items():
        assert filename in readme, f"examples/llm/README.md 未引用 {filename}"
        data = json.loads((LLM_DIR / filename).read_text(encoding="utf-8"))
        assert data["provider"] == provider
        assert data["base_url"] == base_url
        assert data["model"] == model
        assert set(data) <= allowed_keys
    for token in ("LLM_CONFIG_FILE", "环境变量/.env > LLM JSON 配置文件 > provider 预设 > 内置默认值"):
        assert token in readme


def test_examples_clients_json_parse():
    json_files = sorted(CLIENTS_DIR.glob("*.json"))
    assert len(json_files) >= 7
    for path in json_files:
        data = json.loads(path.read_text(encoding="utf-8"))
        assert isinstance(data, dict), path.name
    for path in (ROOT / ".trae" / "mcp.json", ROOT / ".mcp.json"):
        data = json.loads(path.read_text(encoding="utf-8"))
        assert isinstance(data, dict)


def test_readme_documents_unified_llm_and_dsh():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for token in (
        "LLM_PROVIDER",
        "LLM_BASE_URL",
        "LLM_ENDPOINT",
        "LLM_API_KEY",
        "LLM_MODEL",
        "LLM_TIMEOUT",
        "LLM_MAX_TOKENS",
        "LLM_MAX_RETRIES",
        "LLM_RETRY_DELAY",
        "LLM_CONFIG_FILE",
        "DEEPSEEK_BASE_URL",
        "deepseek-chat",
        "examples/llm",
        "FEISHU_ENABLED",
        "Cordis patch config sample",
        "Cordis patch 配置样例",
        "- insert:",
        "cordis.patch.yml",
        "dsh web --patch",
        "mcp__memory__memory_stats",
        "mcp__memory__memory_health",
    ):
        assert token in readme, f"README.md 缺少: {token}"
    for forbidden in (
        "LLM_BASE_URL is not read",
        "FEISHU_APP_ID",
        "FEISHU_APP_SECRET",
        "已安装发行包 memory-engine-mcp",
    ):
        assert forbidden not in readme, f"README.md 残留旧表述: {forbidden}"


def test_env_example_matches_unified_llm_config():
    text = (ROOT / ".env.example").read_text(encoding="utf-8")
    for token in (
        "LLM_PROVIDER",
        "LLM_API_KEY",
        "LLM_BASE_URL",
        "LLM_ENDPOINT",
        "LLM_MODEL",
        "LLM_CONFIG_FILE",
        "FEISHU_ENABLED",
    ):
        assert token in text
    assert "FEISHU_APP_ID" not in text
    assert "FEISHU_APP_SECRET" not in text


def test_domestic_clients_documents_llm_config_and_dsh():
    text = (ROOT / "docs" / "zh" / "DOMESTIC_CLIENTS.md").read_text(encoding="utf-8")
    for token in (
        "可选脚本 LLM 配置",
        "LLM_PROVIDER",
        "DASHSCOPE_API_KEY",
        "MOONSHOT_API_KEY",
        "ZHIPUAI_API_KEY",
        "SILICONFLOW_API_KEY",
        "examples/llm",
        "DEEPSEEK_BASE_URL",
        "DeepSeek 默认模型说明",
        "deepseek-chat",
        "- insert:",
        "cordis.patch.yml",
        "dsh web --patch",
        "npx @deepseek-ai/dsh web",
        "mcp__memory__memory_stats",
        "mcp__memory__memory_health",
        "streamable-http",
        "http://127.0.0.1:8765/mcp",
        "config.env",
        "toolCallTimeoutMs",
        "MCP_TOKEN",
        "自定义插件索引",
        "developer preview",
    ):
        assert token in text, f"DOMESTIC_CLIENTS.md 缺少: {token}"
    for forbidden in ("已安装发行包 memory-engine-mcp", "需先安装 memory-engine-mcp"):
        assert forbidden not in text


def test_privacy_and_marketplace_are_synced():
    privacy = (ROOT / "PRIVACY.md").read_text(encoding="utf-8")
    for token in (
        "LLM_PROVIDER",
        "LLM_BASE_URL",
        "LLM_ENDPOINT",
        "LLM_CONFIG_FILE",
        "DeepSeek by default",
        "LLM provider endpoint",
        "examples/llm",
        "用户配置的 LLM provider",
    ):
        assert token in privacy, f"PRIVACY.md 缺少: {token}"
    assert "DeepSeek API (or the endpoint configured via" not in privacy
    assert "does not call external LLM" in privacy

    marketplace = (ROOT / "docs" / "zh" / "DOMESTIC_MARKETPLACE.md").read_text(encoding="utf-8")
    for token in (
        "自定义插件索引",
        "没有官方插件索引",
        "cordis patch",
        "developer preview",
    ):
        assert token in marketplace, f"DOMESTIC_MARKETPLACE.md 缺少: {token}"
    dsh_check_lines = [
        line
        for line in marketplace.splitlines()
        if line.startswith("- [") and "DeepSeek Harness" in line
    ]
    assert dsh_check_lines, "DOMESTIC_MARKETPLACE.md 缺少 DSH 实测检查项"
    assert all(line.startswith("- [ ]") for line in dsh_check_lines), "DSH 实测检查项应保持未勾选"


def test_dsh_documentation_end_to_end_keywords():
    docs = (
        ROOT / "README.md",
        ROOT / "docs" / "zh" / "DOMESTIC_CLIENTS.md",
        ROOT / "docs" / "en" / "QUICKSTART.md",
        ROOT / "docs" / "en" / "ARCHITECTURE.md",
    )
    combined = "\n".join(path.read_text(encoding="utf-8") for path in docs)
    for token in (
        "- insert:",
        "cordis.patch.yml",
        "--patch",
        "npx @deepseek-ai/dsh web",
        "mcp__memory__memory_stats",
        "mcp__memory__memory_health",
        "http://127.0.0.1:3080",
        "developer preview",
        "尚未在真实 DSH 环境",
        "not yet been end-to-end tested",
        "自定义插件索引",
        'experimental "custom plugin indexes"',
    ):
        assert token in combined, f"DSH 文档缺少关键说明: {token}"


REMOVED_ASSETS = (
    "migrate_add_faiss_id.py",
    "setup.sh",
    "sync_all.sh",
    "scripts/demo.sh",
    "scripts/demo_record.py",
    "docs/deploy-key-setup.md",
)
REMOVED_VARS = ("FEISHU_APP_ID", "FEISHU_APP_SECRET", "LLM_BASE_URL is not read")


def test_active_docs_have_no_removed_assets_or_old_vars():
    offenders: list[str] = []
    for md_path in _iter_markdown_files():
        if md_path.name == "CHANGELOG.md":
            continue
        text = md_path.read_text(encoding="utf-8")
        for token in (*REMOVED_ASSETS, *REMOVED_VARS, "已安装发行包 memory-engine-mcp"):
            if token in text:
                offenders.append(f"{md_path.relative_to(ROOT)} -> {token}")
    assert not offenders, "现用文档仍残留已删文件/旧变量:\n" + "\n".join(offenders)


def test_docs_do_not_claim_official_plugin_marketplace():
    offenders: list[str] = []
    paths = [*_iter_markdown_files(), *sorted(CLIENTS_DIR.glob("*.yaml"))]
    for path in paths:
        text = path.read_text(encoding="utf-8")
        for lineno, line in enumerate(text.splitlines(), 1):
            lowered = line.lower()
            if "官方插件市场" in line or "official plugin marketplace" in lowered:
                if not _NEGATION_RE.search(line):
                    offenders.append(f"{path.relative_to(ROOT)}:{lineno}: {line}")
    assert not offenders, "文档出现肯定式官方插件市场宣称:\n" + "\n".join(offenders)


def test_active_markdown_local_links_resolve():
    broken: list[str] = []
    for md_path in _iter_markdown_files():
        text = _strip_fenced_code(md_path.read_text(encoding="utf-8"))
        targets = _LINK_RE.findall(text) + _REF_LINK_RE.findall(text)
        for target in targets:
            rel = _local_link_path(target)
            if rel is None:
                continue
            candidate = (md_path.parent / rel).resolve()
            if not candidate.exists():
                broken.append(f"{md_path.relative_to(ROOT)} -> {target}")
    assert not broken, "Markdown 本地链接失效:\n" + "\n".join(broken)


@pytest.mark.parametrize(
    ("project_config", "example_config"),
    [
        (ROOT / ".workbuddy" / "mcp.json", CLIENTS_DIR / "workbuddy-mcp.json"),
        (ROOT / ".kimi-code" / "mcp.json", CLIENTS_DIR / "kimi-code-mcp.json"),
        (ROOT / ".qwen" / "settings.json", CLIENTS_DIR / "qwen-settings.json"),
    ],
)
def test_project_level_client_configs_match_examples(project_config: Path, example_config: Path):
    """仓库内项目级客户端配置须存在、可解析，且 mcpServers.memory-engine 与 examples 样例一致。"""
    assert project_config.is_file(), f"缺少项目级配置: {project_config.relative_to(ROOT)}"
    config = json.loads(project_config.read_text(encoding="utf-8"))
    example = json.loads(example_config.read_text(encoding="utf-8"))
    assert isinstance(config, dict), f"{project_config.relative_to(ROOT)} 顶层应为 JSON 对象"
    assert "mcpServers" in config, f"{project_config.relative_to(ROOT)} 缺少 mcpServers"
    assert "memory-engine" in config["mcpServers"], (
        f"{project_config.relative_to(ROOT)} 缺少 mcpServers.memory-engine"
    )
    server = config["mcpServers"]["memory-engine"]
    assert server == example["mcpServers"]["memory-engine"], (
        f"{project_config.relative_to(ROOT)} 与 {example_config.relative_to(ROOT)} 的 "
        "mcpServers.memory-engine 不一致"
    )
    assert server["command"] == "memory-engine"
    assert server["args"] == ["--transport", "stdio"]
