"""打包元数据与依赖声明静态测试（纯静态、快速，不构建 wheel）。

CI 的 wheel 构建与隔离安装 job 会进一步验证 wheel 内容与 entry_points。
"""

import re
import sys
from pathlib import Path

if sys.version_info >= (3, 11):
    import tomllib
else:  # pragma: no cover - Python 3.10 回退到 tomli（见 pyproject dev 依赖）
    import tomli as tomllib

ROOT = Path(__file__).resolve().parent.parent

# 根目录本地验证/审计脚本，不纳入发行模块
LOCAL_TEST_SCRIPTS = {"test_21_tools", "test_capabilities", "audit"}


def _load_pyproject() -> dict:
    with (ROOT / "pyproject.toml").open("rb") as f:
        return tomllib.load(f)


def _parse_requirement(raw: str) -> tuple[str, list[tuple[str, str]]]:
    """将依赖声明解析为 (规范化名称, [(操作符, 版本), ...])，忽略环境标记。"""
    line = raw.split(";", 1)[0].strip()
    match = re.match(r"^([A-Za-z0-9][A-Za-z0-9._-]*)(?:\[[^\]]*\])?\s*(.*)$", line)
    assert match, f"无法解析依赖: {raw!r}"
    name = re.sub(r"[-_.]+", "-", match.group(1)).lower()
    specs: list[tuple[str, str]] = []
    rest = match.group(2).strip()
    if rest:
        for part in rest.split(","):
            part = part.strip()
            spec = re.match(r"^(===|==|!=|~=|>=|<=|>|<)\s*([0-9][0-9A-Za-z.*+!-]*)$", part)
            assert spec, f"无法解析版本约束: {raw!r} -> {part!r}"
            specs.append((spec.group(1), spec.group(2)))
    return name, specs


def _deps_from_pyproject(data: dict) -> dict[str, list[tuple[str, str]]]:
    return dict(_parse_requirement(dep) for dep in data["project"]["dependencies"])


def _deps_from_file(path: Path) -> dict[str, list[tuple[str, str]]]:
    result: dict[str, list[tuple[str, str]]] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        cleaned = line.split("#", 1)[0].strip()
        if not cleaned:
            continue
        name, specs = _parse_requirement(cleaned)
        result[name] = specs
    return result


def test_version_license_and_build_system():
    data = _load_pyproject()
    project = data["project"]

    assert project["name"] == "memory-engine-mcp"
    assert project["version"] == "2.3.0"

    # PEP 639：SPDX license 表达式 + license-files，不再使用已弃用的 license table / classifier
    assert project["license"] == "MIT"
    assert "LICENSE" in project["license-files"]
    assert (ROOT / "LICENSE").is_file()
    assert not any(c.startswith("License ::") for c in project["classifiers"])

    requires = " ".join(data["build-system"]["requires"])
    assert "setuptools>=77.0.3" in requires
    assert data["build-system"]["build-backend"] == "setuptools.build_meta"


def test_console_script_entrypoint():
    scripts = _load_pyproject()["project"]["scripts"]
    assert scripts["memory-engine"] == "memory_server:main"


def test_config_version_matches_pyproject_version():
    import config

    assert config.VERSION == _load_pyproject()["project"]["version"] == "2.3.0"


def test_py_modules_lists_all_top_level_modules():
    data = _load_pyproject()
    setuptools_cfg = data["tool"]["setuptools"]
    modules = setuptools_cfg["py-modules"]

    assert len(modules) == len(set(modules)), "py-modules 存在重复项"
    assert "schema_data" in modules, "schema_data.py 必须纳入发行模块"
    assert "audit" not in modules, "audit.py 为本地审计脚本，不应纳入发行模块"

    expected = {
        path.stem
        for path in ROOT.glob("*.py")
        if path.stem not in LOCAL_TEST_SCRIPTS and not path.name.startswith("test_")
    }
    expected_runtime = expected - {"schema_data"}
    actual_runtime = set(modules) - {"schema_data"}

    assert expected_runtime <= actual_runtime, (
        f"py-modules 遗漏: {sorted(expected_runtime - actual_runtime)}"
    )
    assert actual_runtime <= expected_runtime, (
        f"py-modules 含不存在/非运行时模块: {sorted(actual_runtime - expected_runtime)}"
    )

    # 扁平 py-modules 布局下 package-data 无效，schema 由 schema_data.py 内嵌提供
    assert "package-data" not in setuptools_cfg


def test_requires_python_and_classifiers():
    project = _load_pyproject()["project"]

    match = re.fullmatch(r">=(\d+)\.(\d+)", project["requires-python"].strip())
    assert match, f"requires-python 非法: {project['requires-python']!r}"
    assert (int(match.group(1)), int(match.group(2))) == (3, 10)

    classifiers = set(project["classifiers"])
    for version in ("3.10", "3.11", "3.12", "3.13"):
        assert f"Programming Language :: Python :: {version}" in classifiers


def test_dependency_bounds_aligned_with_verified_env():
    deps = _deps_from_pyproject(_load_pyproject())

    expected = {
        "fastmcp": [(">=", "4.0"), ("<", "5")],
        "uvicorn": [(">=", "0.35"), ("<", "1")],
        "faiss-cpu": [(">=", "1.8"), ("<", "2")],
        "sentence-transformers": [(">=", "3.0"), ("<", "7")],
        "numpy": [(">=", "1.26"), ("<", "3")],
        "cachetools": [(">=", "5.3"), ("<", "9")],
        "huggingface-hub": [(">=", "0.25"), ("<", "3")],
        "httpx": [(">=", "0.28.1"), ("<", "1")],
        "python-dotenv": [(">=", "1"), ("<", "2")],
        "psutil": [(">=", "5.9"), ("<", "8")],
    }
    assert set(deps) == set(expected)
    for name, specs in expected.items():
        assert deps[name] == specs, f"{name} 约束不符: {deps[name]} != {specs}"

    # 全仓未使用 onnxruntime，不应保留无效依赖
    assert "onnxruntime" not in deps

    # 回归保护：已证实不兼容的旧上限必须移除
    faiss_upper = [version for op, version in deps["faiss-cpu"] if op in ("<", "<=")]
    assert all(version not in {"1.7.4", "1.8", "1.8.0"} for version in faiss_upper)
    numpy_upper = [version for op, version in deps["numpy"] if op in ("<", "<=")]
    assert all(version not in {"2", "2.0", "2.0.0"} for version in numpy_upper)


def test_requirements_txt_matches_pyproject():
    py_deps = _deps_from_pyproject(_load_pyproject())
    req_deps = _deps_from_file(ROOT / "requirements.txt")
    assert req_deps == py_deps


def test_dev_dependencies_and_requirements_dev_aligned():
    data = _load_pyproject()
    dev = dict(
        _parse_requirement(dep) for dep in data["project"]["optional-dependencies"]["dev"]
    )

    for required in ("pytest", "pytest-asyncio", "pytest-cov", "ruff", "mypy", "pip-audit", "tomli"):
        assert required in dev, f"dev 依赖缺少 {required}"

    req_dev = _deps_from_file(ROOT / "requirements-dev.txt")
    assert req_dev == dev
