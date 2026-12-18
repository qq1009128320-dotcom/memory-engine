# 记忆引擎 (Memory Engine) 统一配置
# 加载顺序: 环境变量 > .env 文件 > 默认值

import json
import logging
import math
import os
import re
import sys
from collections.abc import Mapping
from dataclasses import dataclass
from importlib.metadata import PackageNotFoundError
from importlib.metadata import version as _distribution_version
from pathlib import Path
from typing import TypeGuard
from urllib.parse import urlsplit, urlunsplit

from dotenv import load_dotenv

# ---------------------------------------------------------------------------
# 自动加载 .env 与数据目录解析
# ---------------------------------------------------------------------------
# 加载顺序：先 cwd/.env 与 ROOT/.env（使 MEMORY_HOME 等能生效），再计算
# DATA_DIR，最后加载 DATA_DIR/.env（若与前面路径不同）。均 override=False，
# 环境变量优先。

ROOT = Path(__file__).parent

# 发行版本号：优先读取已安装 distribution 元数据，源码检出/未安装时回退到当前版本
try:
    VERSION = _distribution_version("memory-engine-mcp")
except PackageNotFoundError:
    VERSION = "2.3.0"


# 实际存在并尝试加载的 .env 路径（供 check_config 在 POSIX 下检查权限）
LOADED_ENV_FILES: list[Path] = []


def _load_env_file(path: Path) -> bool:
    """加载单个 .env 文件（不存在时静默跳过；不覆盖已有环境变量）。

    返回该 .env 文件是否存在；存在即纳入已加载路径，供权限检查使用。
    """
    if not path.is_file():
        return False
    try:
        load_dotenv(path, override=False)
    except Exception:
        pass  # .env 解析失败不应阻断配置加载
    return True


def _env_flag(name: str, default: bool = False, env: Mapping[str, str] | None = None) -> bool:
    """解析布尔环境变量：1/true/yes/on（忽略大小写与空白）为真。"""
    source = os.environ if env is None else env
    raw = source.get(name)
    if raw is None:
        return default
    return raw.strip().lower() in ("1", "true", "yes", "on")


def _default_user_data_dir(env: Mapping[str, str] | None = None) -> Path:
    """平台用户可写数据目录（pip/wheel 安装后无源码 schema.sql 时使用）。"""
    source = os.environ if env is None else env
    if os.name == "nt":
        base = (source.get("LOCALAPPDATA") or "").strip()
        base_path = Path(base).expanduser() if base else Path.home() / "AppData" / "Local"
        return base_path / "memory-engine"
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "memory-engine"
    xdg = (source.get("XDG_DATA_HOME") or "").strip()
    base_path = Path(xdg).expanduser() if xdg else Path.home() / ".local" / "share"
    return base_path / "memory-engine"


def _resolve_data_dir(root: Path | None = None, env: Mapping[str, str] | None = None) -> Path:
    """解析数据目录。

    规则（兼容旧部署/测试）：
    1) MEMORY_HOME 显式设置（strip 后非空）时使用该目录；
    2) 否则若 ROOT/schema.sql 存在（源码检出或 Docker /app 旧布局），使用 ROOT；
    3) 否则（pip/wheel 安装到 site-packages）回退到平台用户可写目录。
    """
    source = os.environ if env is None else env
    memory_home = (source.get("MEMORY_HOME") or "").strip()
    if memory_home:
        return Path(memory_home).expanduser()
    root_path = ROOT if root is None else Path(root)
    if (root_path / "schema.sql").exists():
        return root_path
    return _default_user_data_dir(source)


# 步骤 1: 先加载 cwd/.env 与 ROOT/.env（使 MEMORY_HOME 等数据目录配置生效）
_cwd_env = (Path.cwd() / ".env").resolve()
_root_env = (ROOT / ".env").resolve()
_loaded_env_files: set[Path] = set()
for _env_file in (_cwd_env, _root_env):
    if _env_file not in _loaded_env_files:
        _loaded_env_files.add(_env_file)
        if _load_env_file(_env_file):
            LOADED_ENV_FILES.append(_env_file)

# 步骤 2: 计算数据目录
MEMORY_HOME = (os.getenv("MEMORY_HOME") or "").strip()
DATA_DIR = _resolve_data_dir(ROOT, os.environ)

# 步骤 3: 再加载 DATA_DIR/.env（若与前面加载路径不同）
_data_envfile = (DATA_DIR / ".env").resolve()
if _data_envfile not in _loaded_env_files:
    _loaded_env_files.add(_data_envfile)
    if _load_env_file(_data_envfile):
        LOADED_ENV_FILES.append(_data_envfile)

# ---------------------------------------------------------------------------
# 数据库
# ---------------------------------------------------------------------------
# P2-3: 数据库路径配置，ENTERPRISE_MEMORY_DB 和 MEMORY_DB_PATH 兼容

DB_PATH = Path(
    os.getenv("ENTERPRISE_MEMORY_DB")
    or os.getenv("MEMORY_DB_PATH")
    or str(DATA_DIR / "memory.db")
)

# ---------------------------------------------------------------------------
# FAISS 向量索引
# ---------------------------------------------------------------------------
# P2-3: FAISS 索引路径和嵌入模型配置

FAISS_INDEX_PATH = Path(os.getenv("FAISS_INDEX_PATH") or str(DATA_DIR / "faiss.index"))
EMBEDDING_MODEL  = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
# 离线模式：为真时仅从本地缓存加载嵌入模型，不自动联网下载
EMBEDDING_LOCAL_ONLY = _env_flag("EMBEDDING_LOCAL_ONLY")

# ---------------------------------------------------------------------------
# LLM 配置
# ---------------------------------------------------------------------------
# P2-3: LLM API 和模型配置
# 统一、可配置、支持多家 OpenAI 兼容/国产模型服务。
# 优先级：环境变量/.env > LLM JSON 配置文件 > provider 预设 > 内置默认值
# 运行时可通过 get_llm_settings() 动态解析；模块级常量保留为导入时快照以兼容旧代码。

logger = logging.getLogger("memory_engine.config")

DEFAULT_LLM_PROVIDER = "deepseek"
DEFAULT_LLM_TIMEOUT = 30
DEFAULT_LLM_MAX_TOKENS = 2048
DEFAULT_LLM_MAX_RETRIES = 3
DEFAULT_LLM_RETRY_DELAY = 1.0

LLM_TIMEOUT_MIN = 5
LLM_TIMEOUT_MAX = 300
LLM_MAX_TOKENS_MIN = 1
LLM_MAX_TOKENS_MAX = 131072
LLM_MAX_RETRIES_MIN = 0
LLM_MAX_RETRIES_MAX = 10
LLM_RETRY_DELAY_MIN = 0.0
LLM_RETRY_DELAY_MAX = 60.0

_LLM_PROVIDER_ALIASES = {
    "qwen": "dashscope",
    "kimi": "moonshot",
    "glm": "zhipu",
    "custom": "openai-compatible",
    "compatible": "openai-compatible",
}

# provider 预设：base_url 与默认模型
# siliconflow / openai-compatible 无默认模型，必须显式配置 LLM_MODEL / JSON model。
LLM_PROVIDER_PRESETS: dict[str, dict[str, str]] = {
    "deepseek": {
        "base_url": "https://api.deepseek.com",
        "model": "deepseek-chat",
    },
    "openai": {
        "base_url": "https://api.openai.com/v1",
        "model": "gpt-4o-mini",
    },
    "dashscope": {
        "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
        "model": "qwen-plus",
    },
    "moonshot": {
        "base_url": "https://api.moonshot.cn/v1",
        "model": "moonshot-v1-8k",
    },
    "zhipu": {
        "base_url": "https://open.bigmodel.cn/api/paas/v4",
        "model": "glm-4-flash",
    },
    "siliconflow": {
        "base_url": "https://api.siliconflow.cn/v1",
        "model": "",
    },
    "openai-compatible": {
        "base_url": "",
        "model": "",
    },
}

# provider 对应的 API Key 环境变量回退顺序（LLM_API_KEY 永远最优先）
LLM_PROVIDER_ENV_KEYS: dict[str, tuple[str, ...]] = {
    "deepseek": ("DEEPSEEK_API_KEY",),
    "openai": ("OPENAI_API_KEY",),
    "dashscope": ("DASHSCOPE_API_KEY",),
    "moonshot": ("MOONSHOT_API_KEY",),
    "zhipu": ("ZHIPUAI_API_KEY", "ZHIPU_API_KEY"),
    "siliconflow": ("SILICONFLOW_API_KEY",),
    "openai-compatible": (),
}

_LLM_JSON_FIELDS = (
    "provider",
    "base_url",
    "endpoint",
    "api_key",
    "model",
    "timeout",
    "max_tokens",
    "max_retries",
    "retry_delay",
)
# JSON 中同时接受小写规范键及对应大写环境变量风格键（LLM_PROVIDER -> provider 等）
_LLM_JSON_KEY_ALIASES = {
    **{field: field for field in _LLM_JSON_FIELDS},
    **{f"llm_{field}": field for field in _LLM_JSON_FIELDS},
}


def normalize_provider(provider: str | None) -> str:
    """归一化 LLM_PROVIDER：小写、别名映射；未知 provider 按 openai-compatible 处理。"""
    raw = (provider or "").strip().lower()
    if not raw:
        return DEFAULT_LLM_PROVIDER
    raw = _LLM_PROVIDER_ALIASES.get(raw, raw)
    if raw not in LLM_PROVIDER_PRESETS:
        logger.warning(
            "未知 LLM_PROVIDER=%s，按 openai-compatible 处理（支持: %s）",
            provider,
            ", ".join(sorted(LLM_PROVIDER_PRESETS)),
        )
        return "openai-compatible"
    return raw


@dataclass
class LLMSettings:
    """一次解析得到的 LLM 配置快照（每次调用 get_llm_settings() 重新解析）。"""

    provider: str = DEFAULT_LLM_PROVIDER
    base_url: str = ""
    endpoint: str = ""
    api_key: str = ""
    model: str = ""
    timeout: int | float = DEFAULT_LLM_TIMEOUT
    max_tokens: int = DEFAULT_LLM_MAX_TOKENS
    max_retries: int = DEFAULT_LLM_MAX_RETRIES
    retry_delay: float = DEFAULT_LLM_RETRY_DELAY


class ConfigValidationError(ValueError):
    """配置校验失败（区分核心配置错误 core_errors 与可选 LLM 配置错误 llm_errors）。"""

    def __init__(
        self,
        errors: list[str],
        *,
        llm_errors: list[str] | None = None,
        core_errors: list[str] | None = None,
    ) -> None:
        self.errors = list(errors)
        self.llm_errors = list(llm_errors or [])
        self.core_errors = list(core_errors or [])
        error_msg = "配置校验失败:\n" + "\n".join(f"  - {e}" for e in self.errors)
        super().__init__(error_msg)


def _is_finite_number(value: object) -> TypeGuard[int | float]:
    """是否有限数值（拒绝 bool、字符串、NaN/Inf）。"""
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(value)
    )


def _coerce_integer_setting(value: object) -> int | None:
    """接受 int 或整数值 float，拒绝 bool/非有限/非整数/其他类型。"""
    if not _is_finite_number(value):
        return None
    if isinstance(value, int):
        return value
    if float(value).is_integer():
        return int(value)
    return None


def validate_llm_settings(settings: LLMSettings) -> list[str]:
    """校验 LLM 数值设置，返回错误信息列表（空列表表示通过）。

    范围：timeout 5..300、max_tokens 1..131072、max_retries 0..10、retry_delay 0..60。
    非有限浮点（NaN/Inf）、布尔值、字符串、非整数均视为非法。
    """
    errors: list[str] = []

    timeout = settings.timeout
    if not _is_finite_number(timeout):
        errors.append(
            f"LLM_TIMEOUT 无效: {timeout!r}（需为 {LLM_TIMEOUT_MIN}..{LLM_TIMEOUT_MAX} 秒）"
        )
    elif timeout < LLM_TIMEOUT_MIN:
        errors.append(f"LLM_TIMEOUT 过小: {timeout}s（建议 >= 10s）")
    elif timeout > LLM_TIMEOUT_MAX:
        errors.append(f"LLM_TIMEOUT 过大: {timeout}s（建议 <= 300s）")

    max_tokens = _coerce_integer_setting(settings.max_tokens)
    if max_tokens is None or not (
        LLM_MAX_TOKENS_MIN <= max_tokens <= LLM_MAX_TOKENS_MAX
    ):
        errors.append(
            f"LLM_MAX_TOKENS 无效: {settings.max_tokens!r}（需为 "
            f"{LLM_MAX_TOKENS_MIN}..{LLM_MAX_TOKENS_MAX} 的正整数）"
        )

    max_retries = _coerce_integer_setting(settings.max_retries)
    if max_retries is None or not (
        LLM_MAX_RETRIES_MIN <= max_retries <= LLM_MAX_RETRIES_MAX
    ):
        errors.append(
            f"LLM_MAX_RETRIES 无效: {settings.max_retries!r}（需为 "
            f"{LLM_MAX_RETRIES_MIN}..{LLM_MAX_RETRIES_MAX}）"
        )

    retry_delay = settings.retry_delay
    if not _is_finite_number(retry_delay) or not (
        LLM_RETRY_DELAY_MIN <= retry_delay <= LLM_RETRY_DELAY_MAX
    ):
        errors.append(
            f"LLM_RETRY_DELAY 无效: {retry_delay!r}（需为 "
            f"{int(LLM_RETRY_DELAY_MIN)}..{int(LLM_RETRY_DELAY_MAX)} 秒）"
        )

    return errors


def _env_text(source: Mapping[str, str], name: str) -> str | None:

    raw = source.get(name)
    if raw is None:
        return None
    value = str(raw).strip()
    return value or None


def _json_text(config: Mapping[str, object], key: str) -> str | None:
    value = config.get(key)
    if value is None:
        return None
    if not isinstance(value, str):
        logger.warning(
            "LLM 配置项 %s 应为字符串，已忽略（实际类型: %s）",
            key,
            type(value).__name__,
        )
        return None
    value = value.strip()
    return value or None


def get_llm_config_path(env: Mapping[str, str] | None = None) -> Path:
    """返回实际解析的 LLM JSON 配置路径（LLM_CONFIG_FILE 优先，否则 DATA_DIR/llm-config.json）。"""
    source = os.environ if env is None else env
    explicit_path = _env_text(source, "LLM_CONFIG_FILE")
    if explicit_path:
        return Path(explicit_path).expanduser()
    return Path(DATA_DIR) / "llm-config.json"


def _llm_config_contains_api_key(path: Path) -> bool:
    """判断 LLM JSON 配置文件是否包含非空 api_key（容错读取，不抛异常）。"""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError, ValueError):
        return False
    if not isinstance(data, dict):
        return False
    if "api_key" in data:
        value: object = data["api_key"]
    else:
        value = None
        for key, candidate in data.items():
            if _LLM_JSON_KEY_ALIASES.get(str(key).strip().lower()) == "api_key":
                value = candidate
                break
    return isinstance(value, str) and bool(value.strip())


def _load_llm_file_config(env: Mapping[str, str]) -> dict[str, object]:
    """读取 LLM JSON 配置文件；缺失/非法 JSON/非对象均安全回退为空配置。"""
    explicit_path = _env_text(env, "LLM_CONFIG_FILE")
    path = get_llm_config_path(env)
    if not explicit_path and not path.exists():
        return {}
    if not path.is_file():
        if explicit_path:
            logger.warning("LLM 配置文件不存在或不是文件: %s（已忽略）", path)
        return {}
    try:
        raw_text = path.read_text(encoding="utf-8")
    except OSError as exc:
        logger.warning("读取 LLM 配置文件失败: %s (%s)（已忽略）", path, exc)
        return {}
    try:
        data = json.loads(raw_text)
    except (json.JSONDecodeError, ValueError) as exc:
        logger.warning("LLM 配置文件不是合法 JSON: %s (%s)（已忽略）", path, exc)
        return {}
    if not isinstance(data, dict):
        logger.warning("LLM 配置文件顶层必须是 JSON 对象: %s（已忽略）", path)
        return {}

    # 小写规范键优先
    result: dict[str, object] = {}
    for field in _LLM_JSON_FIELDS:
        if field in data:
            result[field] = data[field]
    for key, value in data.items():
        if key in result:
            continue
        mapped = _LLM_JSON_KEY_ALIASES.get(str(key).strip().lower())
        if mapped and mapped not in result:
            result[mapped] = value
    return result


def _coerce_number(raw: object, *, integer_only: bool) -> int | float | None:
    if isinstance(raw, bool):
        return None
    if isinstance(raw, int):
        return raw
    if isinstance(raw, float):
        if not math.isfinite(raw):
            return None
        if integer_only and not raw.is_integer():
            return None
        return int(raw) if raw.is_integer() else raw
    text = str(raw).strip()
    if not text:
        return None
    try:
        if integer_only:
            return int(text)
        value = float(text)
    except ValueError:
        if not integer_only:
            return None
        try:
            value = float(text)
        except ValueError:
            return None
        if not math.isfinite(value) or not value.is_integer():
            return None
        return int(value)
    if not math.isfinite(value):
        return None
    return int(value) if value.is_integer() else value


def _resolve_number(
    env: Mapping[str, str],
    env_name: str,
    json_config: Mapping[str, object],
    json_key: str,
    default: int | float,
    *,
    integer_only: bool,
) -> int | float:
    env_raw = _env_text(env, env_name)
    if env_raw is not None:
        raw: object = env_raw
        origin = f"环境变量 {env_name}"
    else:
        json_raw = json_config.get(json_key)
        if json_raw is None or (isinstance(json_raw, str) and not json_raw.strip()):
            return default
        raw = json_raw
        origin = f"JSON 配置 {json_key}"
    parsed = _coerce_number(raw, integer_only=integer_only)
    if parsed is None:
        logger.warning(
            "%s 配置无效: %r（来源: %s），回退默认值 %r",
            env_name,
            raw,
            origin,
            default,
        )
        return default
    if integer_only:
        return int(parsed)
    return parsed


def _validate_http_url(url: str, label: str):
    parsed = urlsplit(url)
    if parsed.scheme.lower() not in ("http", "https") or not parsed.netloc:
        raise ValueError(f"{label} 无效（需为 http:// 或 https:// 地址）: {url!r}")
    return parsed


def normalize_llm_endpoint(base_url: str | None, endpoint: str | None = None) -> str:
    """规范化 OpenAI 兼容 Chat Completions endpoint URL。

    规则：
    1) 显式提供完整 endpoint（LLM_ENDPOINT）时直接使用并校验 http/https；
    2) 否则规范化 base_url：去空白/去尾斜杠；
       - 已以 /chat/completions 结尾：直接使用；
       - 路径最后一段为 v<数字>（如 v1、compatible-mode/v1、api/paas/v4）：追加 /chat/completions；
       - 否则追加 /v1/chat/completions。
    """
    endpoint_text = (endpoint or "").strip()
    if endpoint_text:
        _validate_http_url(endpoint_text, "LLM_ENDPOINT")
        return endpoint_text

    base_text = (base_url or "").strip().rstrip("/")
    if not base_text:
        raise ValueError(
            "LLM_BASE_URL 未设置：请配置 LLM_BASE_URL / LLM_ENDPOINT，"
            "或使用带默认地址的 LLM_PROVIDER"
        )
    parsed = _validate_http_url(base_text, "LLM_BASE_URL")
    normalized_path = parsed.path.rstrip("/")
    if normalized_path.lower().endswith("/chat/completions"):
        final_path = normalized_path
    else:
        last_segment = normalized_path.rsplit("/", 1)[-1] if normalized_path else ""
        if re.fullmatch(r"v\d+", last_segment, flags=re.IGNORECASE):
            final_path = f"{normalized_path}/chat/completions"
        else:
            final_path = f"{normalized_path}/v1/chat/completions"
    if not final_path.startswith("/"):
        final_path = "/" + final_path
    return str(urlunsplit((parsed.scheme, parsed.netloc, final_path, parsed.query, "")))


def get_llm_settings(env: Mapping[str, str] | None = None) -> LLMSettings:
    """按当前环境变量 + JSON 配置文件动态解析 LLM 设置（环境变量优先）。"""
    source = os.environ if env is None else env
    file_config = _load_llm_file_config(source)

    provider_raw = _env_text(source, "LLM_PROVIDER")
    if provider_raw is None:
        provider_raw = _json_text(file_config, "provider")
    provider = normalize_provider(provider_raw)
    preset = LLM_PROVIDER_PRESETS.get(
        provider, LLM_PROVIDER_PRESETS["openai-compatible"]
    )

    base_url = _env_text(source, "LLM_BASE_URL")
    # 旧变量 DEEPSEEK_BASE_URL 仅作用于 deepseek（含未显式指定 provider 的默认情况）
    if base_url is None and provider == "deepseek":
        base_url = _env_text(source, "DEEPSEEK_BASE_URL")
    if base_url is None:
        base_url = _json_text(file_config, "base_url")
    if base_url is None:
        base_url = preset.get("base_url", "")

    endpoint = _env_text(source, "LLM_ENDPOINT")
    if endpoint is None:
        endpoint = _json_text(file_config, "endpoint")
    endpoint = endpoint or ""

    api_key = _env_text(source, "LLM_API_KEY")
    if api_key is None:
        for env_key in LLM_PROVIDER_ENV_KEYS.get(provider, ()):
            candidate = _env_text(source, env_key)
            if candidate:
                api_key = candidate
                break
    if api_key is None:
        api_key = _json_text(file_config, "api_key")
    api_key = api_key or ""

    model = _env_text(source, "LLM_MODEL")
    if model is None:
        model = _json_text(file_config, "model")
    if model is None:
        model = preset.get("model", "")
    model = model or ""

    timeout = _resolve_number(
        source,
        "LLM_TIMEOUT",
        file_config,
        "timeout",
        DEFAULT_LLM_TIMEOUT,
        integer_only=False,
    )
    max_tokens_raw = _resolve_number(
        source,
        "LLM_MAX_TOKENS",
        file_config,
        "max_tokens",
        DEFAULT_LLM_MAX_TOKENS,
        integer_only=True,
    )
    max_retries_raw = _resolve_number(
        source,
        "LLM_MAX_RETRIES",
        file_config,
        "max_retries",
        DEFAULT_LLM_MAX_RETRIES,
        integer_only=True,
    )
    retry_delay_raw = _resolve_number(
        source,
        "LLM_RETRY_DELAY",
        file_config,
        "retry_delay",
        DEFAULT_LLM_RETRY_DELAY,
        integer_only=False,
    )

    return LLMSettings(
        provider=provider,
        base_url=base_url,
        endpoint=endpoint,
        api_key=api_key,
        model=model,
        timeout=timeout,
        max_tokens=int(max_tokens_raw),
        max_retries=int(max_retries_raw),
        retry_delay=float(retry_delay_raw),
    )


# 兼容常量：导入时快照（动态解析请使用 get_llm_settings()）
_initial_llm_settings = get_llm_settings()
LLM_PROVIDER = _initial_llm_settings.provider
LLM_API_KEY = _initial_llm_settings.api_key
LLM_BASE_URL = _initial_llm_settings.base_url
LLM_ENDPOINT = _initial_llm_settings.endpoint
LLM_MODEL = _initial_llm_settings.model
LLM_MAX_TOKENS = _initial_llm_settings.max_tokens
LLM_TIMEOUT = _initial_llm_settings.timeout     # LLM 请求超时（秒），生产建议 >=10
LLM_MAX_RETRIES = _initial_llm_settings.max_retries
LLM_RETRY_DELAY = _initial_llm_settings.retry_delay

# ---------------------------------------------------------------------------
# 飞书集成
# ---------------------------------------------------------------------------
# P2-3: 飞书 API 配置（可选）
# 注：auto_fetch.py 直接读取 os.getenv("FEISHU_ENABLED")；
# 旧的 FEISHU_APP_ID/FEISHU_APP_SECRET 无消费方，已清理。

FEISHU_ENABLED = os.getenv("FEISHU_ENABLED", "1")

# ---------------------------------------------------------------------------
# 限制
# ---------------------------------------------------------------------------
# P2-3: 系统限制配置（并发数、内容长度等）

MAX_MEMORY_ROWS       = int(os.getenv("MAX_MEMORY_ROWS", "100"))
MAX_CONCURRENT_REQUESTS = int(os.getenv("MAX_CONCURRENT_REQUESTS", "50"))
MAX_CONTENT_LENGTH    = int(os.getenv("MAX_CONTENT_LENGTH", "50000"))  # 单条内容上限

# ---------------------------------------------------------------------------
# MCP Server
# ---------------------------------------------------------------------------
# P2-3: MCP 服务配置（主机、端口、名称）

MCP_SERVER_NAME = os.getenv("MCP_SERVER_NAME", "Memory Engine")
MCP_SERVER_HOST = os.getenv("MCP_SERVER_HOST", "127.0.0.1")
MCP_SERVER_PORT = int(os.getenv("MCP_SERVER_PORT", "8765"))
# 默认传输方式：http（兼容 Docker/systemd）；可用 --transport 或 MCP_TRANSPORT 覆盖
MCP_TRANSPORT = (os.getenv("MCP_TRANSPORT") or "http").strip().lower() or "http"
# 可选 HTTP Bearer Token 鉴权：空字符串 = 不启用（向后兼容）
MCP_AUTH_TOKEN = os.getenv("MCP_AUTH_TOKEN", "").strip()

# ---------------------------------------------------------------------------
# 日志
# ---------------------------------------------------------------------------
# P2-3: 日志配置（级别、文件、轮转）

LOG_LEVEL          = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE           = os.getenv("LOG_FILE", "")               # 空 = 仅 stderr
LOG_MAX_BYTES      = int(os.getenv("LOG_MAX_BYTES", "10485760"))   # 10 MB 轮转
LOG_BACKUP_COUNT   = int(os.getenv("LOG_BACKUP_COUNT", "5"))       # 保留 5 个历史文件

# ---------------------------------------------------------------------------
# PID 锁文件
# ---------------------------------------------------------------------------
# P2-3: 单实例锁文件，防止多个 memory_server 实例同时运行

# P2-② 修复: 支持 MEMORY_PID_FILE（优先）与 PID_FILE 兼容别名覆盖；
# 相对路径保留旧语义（按当前工作目录解析，不在此处 resolve）
_pid_env = (os.getenv("MEMORY_PID_FILE") or "").strip() or (
    os.getenv("PID_FILE") or ""
).strip()
if _pid_env:
    PID_FILE = Path(_pid_env)
else:
    PID_FILE = DATA_DIR / ".memory_server.pid"

# 指标持久化路径（随数据目录存放，避免安装目录不可写）
METRICS_PATH = DATA_DIR / ".metrics.json"

# ---------------------------------------------------------------------------
# 验证必需配置
# ---------------------------------------------------------------------------

def check_config() -> list[str]:
    """检查配置项，返回问题列表（警告级，不阻止启动）。"""
    problems = []
    if not LLM_API_KEY and not os.getenv("SKIP_API_KEY_CHECK"):
        if LLM_PROVIDER == "deepseek":
            problems.append(
                "DEEPSEEK_API_KEY / LLM_API_KEY 未设置 (事实提取和摘要生成需要，"
                "当前 provider=deepseek；请检查 .env 或 LLM 配置文件)"
            )
        else:
            provider_keys = LLM_PROVIDER_ENV_KEYS.get(LLM_PROVIDER, ())
            key_hint = " / ".join((*provider_keys, "LLM_API_KEY"))
            problems.append(
                f"{key_hint} 未设置 (事实提取和摘要生成需要，当前 provider={LLM_PROVIDER}；"
                "请检查 .env 或 LLM 配置文件)"
            )

    # P0-2/m7: 非回环监听且未配置鉴权令牌时返回告警项（不阻断启动）；
    # check_config 只返回 problems，由调用方（memory_server.__main__）统一输出一次日志。
    mcp_host = MCP_SERVER_HOST.strip().lower()
    if mcp_host not in {"127.0.0.1", "localhost", "::1"} and not MCP_AUTH_TOKEN:
        problems.append(
            f"MCP_AUTH_TOKEN 未设置：服务监听非回环地址 {MCP_SERVER_HOST}，"
            "MCP HTTP 端点将无鉴权暴露（建议设置 MCP_AUTH_TOKEN 或改为 127.0.0.1）"
        )
    elif MCP_AUTH_TOKEN and len(MCP_AUTH_TOKEN) < 32:
        problems.append("MCP_AUTH_TOKEN 长度过短，建议使用至少 32 字符的随机令牌")

    # 数据库可写性检查：首次启动时 DB 文件不存在是正常的（由 _init_db 创建）
    db_dir = DB_PATH.parent
    if DB_PATH.exists():
        if not os.access(DB_PATH, os.W_OK):
            problems.append(f"数据库文件不可写: {DB_PATH}")
        elif not os.access(DB_PATH, os.R_OK):
            problems.append(f"数据库文件不可读: {DB_PATH}")
    elif not db_dir.exists():
        problems.append(f"数据库目录不存在: {db_dir}（启动时将尝试创建）")
    elif not os.access(db_dir, os.W_OK):
        problems.append(f"数据库目录不可写: {db_dir}")

    # .env / LLM JSON 配置权限检查仅适用于 POSIX（Windows 无 st_mode 600 语义）
    if os.name != "nt":
        checked_env_files: set[Path] = set()
        for env_path in LOADED_ENV_FILES:
            if env_path in checked_env_files or not env_path.is_file():
                continue
            checked_env_files.add(env_path)
            mode = env_path.stat().st_mode & 0o777
            if mode & 0o077:  # 组/其他用户有任何权限
                problems.append(
                    f".env 文件权限过宽: {env_path}（{mode:o}，建议 600），"
                    f"可能泄露敏感信息，请执行: chmod 600 {env_path}"
                )
        llm_config_path = get_llm_config_path(os.environ)
        if llm_config_path.is_file() and _llm_config_contains_api_key(llm_config_path):
            try:
                llm_mode = llm_config_path.stat().st_mode & 0o777
            except OSError:
                llm_mode = 0
            if llm_mode & 0o077:  # 组/其他用户有任何权限
                problems.append(
                    f"LLM 配置文件权限过宽: {llm_config_path}（{llm_mode:o}，建议 600），"
                    f"可能泄露 API Key，请执行: chmod 600 {llm_config_path}"
                )
    return problems


def validate_config() -> None:
    """启动时校验配置合法性；不合法时 raise ConfigValidationError（ValueError 子类）。

    错误按来源分为 core_errors（核心/服务配置）与 llm_errors（可选 LLM 数值配置）。
    MCP server 启动可仅对 llm_errors 告警而不阻断；调用 LLM 的脚本/客户端严格拒绝。
    """
    core_errors: list[str] = []
    if MAX_CONCURRENT_REQUESTS < 1:
        core_errors.append(f"MAX_CONCURRENT_REQUESTS 无效: {MAX_CONCURRENT_REQUESTS}")
    if MAX_CONTENT_LENGTH < 1000:
        core_errors.append(f"MAX_CONTENT_LENGTH 过小: {MAX_CONTENT_LENGTH}")
    if MAX_CONCURRENT_REQUESTS > 200:
        core_errors.append(
            f"MAX_CONCURRENT_REQUESTS 过大: {MAX_CONCURRENT_REQUESTS}（建议 <= 200）"
        )
    if MAX_CONTENT_LENGTH > 200000:
        core_errors.append(f"MAX_CONTENT_LENGTH 过大: {MAX_CONTENT_LENGTH}（建议 <= 200000）")

    llm_errors = validate_llm_settings(
        LLMSettings(
            timeout=LLM_TIMEOUT,
            max_tokens=LLM_MAX_TOKENS,
            max_retries=LLM_MAX_RETRIES,
            retry_delay=LLM_RETRY_DELAY,
        )
    )
    errors = [*llm_errors, *core_errors]
    if errors:
        raise ConfigValidationError(
            errors, llm_errors=llm_errors, core_errors=core_errors
        )
