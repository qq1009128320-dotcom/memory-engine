#!/usr/bin/env python3
"""打包三平台技能包（WorkBuddy / Trae / Qoder）为可直接上传的 ZIP。

仅使用 Python 标准库：
- 读取 platforms/skills/memory-engine/{platform}/SKILL.md
- 校验各平台 YAML frontmatter 必填字段与体积上限
- 生成确定性 ZIP（固定时间戳与文件权限）：同一输入重复打包字节一致
- 默认输出到仓库根目录 dist/skills（已被 .gitignore 忽略）

用法：
    python scripts/package_skills.py
    python scripts/package_skills.py --output-dir dist/skills
"""

from __future__ import annotations

import argparse
import io
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLATFORMS_DIR = ROOT / "platforms" / "skills" / "memory-engine"

PLATFORMS: tuple[str, ...] = ("workbuddy", "trae", "qoder")

# ZIP 内路径：WorkBuddy 要求 {skill-name}/SKILL.md 目录结构；Trae / Qoder 为顶层 SKILL.md
ZIP_ENTRY_PATHS: dict[str, str] = {
    "workbuddy": "memory-engine/SKILL.md",
    "trae": "SKILL.md",
    "qoder": "SKILL.md",
}

# ZIP 体积上限（字节，严格小于）：WorkBuddy < 3MB、Qoder < 20MB；
# Trae 官方未见明确包体上限，采用 10MB 保守限制。
SIZE_LIMITS: dict[str, int] = {
    "workbuddy": 3 * 1024 * 1024,
    "trae": 10 * 1024 * 1024,
    "qoder": 20 * 1024 * 1024,
}

WORKBUDDY_REQUIRED_FIELDS: tuple[str, ...] = (
    "name",
    "display_name",
    "display_name_en",
    "description",
    "description_zh",
    "description_en",
    "version",
    "author",
)
WORKBUDDY_OPTIONAL_FIELDS: frozenset[str] = frozenset(
    {"allowed-tools", "examples_zh", "examples_en"}
)
TRAE_ALLOWED_FIELDS: frozenset[str] = frozenset(
    {"name", "description", "user-invocable", "disable-model-invocation"}
)
QODER_ALLOWED_FIELDS: frozenset[str] = frozenset({"name", "description"})

# Qoder 官方建议 description 50–300 字（含触发场景/意图/边界）
QODER_DESC_MIN = 50
QODER_DESC_MAX = 300

_NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
_SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.-]+)?$")

# 确定性 ZIP 元数据
_FIXED_DATE_TIME = (2026, 1, 1, 0, 0, 0)
_FIXED_FILE_MODE = 0o100644


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    """解析 SKILL.md 的 YAML frontmatter（仅支持简单 key: value 标量）。"""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError("SKILL.md 必须以 YAML frontmatter (`---`) 开头")

    end_index: int | None = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_index = idx
            break
    if end_index is None:
        raise ValueError("SKILL.md frontmatter 缺少结束分隔符 `---`")

    data: dict[str, str] = {}
    for raw_line in lines[1:end_index]:
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if ":" not in line:
            raise ValueError(f"frontmatter 行格式无效: {raw_line!r}")
        key, value = line.split(":", 1)
        key = key.strip()
        value = value.strip()
        if not key:
            raise ValueError(f"frontmatter 键为空: {raw_line!r}")
        if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
            value = value[1:-1]
        data[key] = value

    body = "\n".join(lines[end_index + 1 :])
    return data, body


def validate_frontmatter(platform: str, data: dict[str, str]) -> None:
    """按平台规范校验 frontmatter，不符合时抛出 ValueError。"""
    if platform == "workbuddy":
        missing = [field for field in WORKBUDDY_REQUIRED_FIELDS if not data.get(field, "").strip()]
        if missing:
            raise ValueError(
                f"WorkBuddy SKILL.md 缺少必填 frontmatter 字段: {', '.join(missing)}"
            )
        allowed = set(WORKBUDDY_REQUIRED_FIELDS) | WORKBUDDY_OPTIONAL_FIELDS
        unknown = sorted(set(data) - allowed)
        if unknown:
            raise ValueError(f"WorkBuddy SKILL.md 含未知 frontmatter 字段: {', '.join(unknown)}")
        if not _NAME_RE.match(data["name"]):
            raise ValueError(f"WorkBuddy SKILL.md name 需为 kebab-case: {data['name']!r}")
        if not _SEMVER_RE.match(data["version"]):
            raise ValueError(f"WorkBuddy SKILL.md version 格式无效: {data['version']!r}")
        return

    if platform == "trae":
        missing = [field for field in ("name", "description") if not data.get(field, "").strip()]
        if missing:
            raise ValueError(f"Trae SKILL.md 缺少必填 frontmatter 字段: {', '.join(missing)}")
        unknown = sorted(set(data) - TRAE_ALLOWED_FIELDS)
        if unknown:
            raise ValueError(f"Trae SKILL.md 含未知 frontmatter 字段: {', '.join(unknown)}")
        if not _NAME_RE.match(data["name"]):
            raise ValueError(f"Trae SKILL.md name 需为 kebab-case: {data['name']!r}")
        for flag in ("user-invocable", "disable-model-invocation"):
            if flag in data and data[flag].lower() not in ("true", "false"):
                raise ValueError(
                    f"Trae SKILL.md {flag} 必须为 true 或 false: {data[flag]!r}"
                )
        return

    if platform == "qoder":
        missing = [field for field in ("name", "description") if not data.get(field, "").strip()]
        if missing:
            raise ValueError(f"Qoder SKILL.md 缺少必填 frontmatter 字段: {', '.join(missing)}")
        unknown = sorted(set(data) - QODER_ALLOWED_FIELDS)
        if unknown:
            raise ValueError(f"Qoder SKILL.md 含未知 frontmatter 字段: {', '.join(unknown)}")
        if not _NAME_RE.match(data["name"]):
            raise ValueError(f"Qoder SKILL.md name 需为 kebab-case: {data['name']!r}")
        desc_len = len(data["description"].strip())
        if not QODER_DESC_MIN <= desc_len <= QODER_DESC_MAX:
            raise ValueError(
                f"Qoder SKILL.md description 长度须为 {QODER_DESC_MIN}-{QODER_DESC_MAX} 字，"
                f"当前 {desc_len} 字"
            )
        return

    raise ValueError(f"未知平台: {platform!r}")


def _read_project_version() -> str:
    """从 pyproject.toml 读取版本号（正则解析，无需 tomllib/tomli）。"""
    pyproject = ROOT / "pyproject.toml"
    try:
        text = pyproject.read_text(encoding="utf-8")
    except OSError as exc:
        raise ValueError(f"无法读取 pyproject.toml: {exc}") from exc
    match = re.search(r'(?m)^version\s*=\s*"([^"]+)"\s*$', text)
    if not match:
        raise ValueError("无法从 pyproject.toml 解析 version")
    return match.group(1)


def _build_zip_bytes(arcname: str, text: str) -> bytes:
    """生成确定性 ZIP 字节流（固定时间戳、权限与压缩方式）。"""
    payload = text.encode("utf-8")
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        info = zipfile.ZipInfo(filename=arcname, date_time=_FIXED_DATE_TIME)
        info.compress_type = zipfile.ZIP_DEFLATED
        info.create_system = 3  # Unix，保证跨平台元数据一致
        info.external_attr = _FIXED_FILE_MODE << 16
        zf.writestr(info, payload)
    return buffer.getvalue()


def build_skill_zips(output_dir: str | Path = "dist/skills") -> list[Path]:
    """校验并生成三平台技能包 ZIP，返回生成的路径列表（顺序：workbuddy/trae/qoder）。

    相对 ``output_dir`` 相对仓库根目录解析，避免误写到仓库外；绝对路径按传入值使用。
    """
    out_dir = Path(output_dir)
    if not out_dir.is_absolute():
        out_dir = ROOT / out_dir

    parsed: dict[str, tuple[dict[str, str], str]] = {}
    for platform in PLATFORMS:
        source_path = PLATFORMS_DIR / platform / "SKILL.md"
        if not source_path.is_file():
            raise ValueError(f"缺少技能源文件: {source_path}")
        text = source_path.read_text(encoding="utf-8")
        data, _body = parse_frontmatter(text)
        validate_frontmatter(platform, data)
        parsed[platform] = (data, text)

    version = parsed["workbuddy"][0]["version"]
    project_version = _read_project_version()
    if version != project_version:
        raise ValueError(
            f"WorkBuddy SKILL.md version ({version}) 与 pyproject.toml ({project_version}) 不一致"
        )

    pending: list[Path] = []
    for platform in PLATFORMS:
        _data, text = parsed[platform]
        payload = _build_zip_bytes(ZIP_ENTRY_PATHS[platform], text)
        limit = SIZE_LIMITS[platform]
        if len(payload) >= limit:
            limit_mb = limit / (1024 * 1024)
            raise ValueError(
                f"{platform} 技能包体积 {len(payload)} 字节超出上限（必须小于 {limit_mb:g}MB）"
            )
        pending.append(out_dir / f"memory-engine-{platform}-skill-{version}.zip")

    out_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for platform, target in zip(PLATFORMS, pending, strict=True):
        _data, text = parsed[platform]
        target.write_bytes(_build_zip_bytes(ZIP_ENTRY_PATHS[platform], text))
        written.append(target)
    return written


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="打包 WorkBuddy / Trae / Qoder 平台技能包 ZIP（仅标准库）"
    )
    parser.add_argument(
        "--output-dir",
        default=None,
        help="输出目录（默认仓库根目录 dist/skills；相对路径相对仓库根目录）",
    )
    args = parser.parse_args(argv)
    output_dir = args.output_dir if args.output_dir else "dist/skills"
    paths = build_skill_zips(output_dir)
    for platform, path in zip(PLATFORMS, paths, strict=True):
        size = path.stat().st_size
        print(f"[{platform}] {path} ({size} bytes, 内部路径: {ZIP_ENTRY_PATHS[platform]})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
