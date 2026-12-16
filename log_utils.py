"""
记忆引擎 — 结构化日志工具（生产级：轮转 + 脱敏 + 结构化）

用法:
    from log_utils import get_logger
    logger = get_logger(__name__)
    logger.info("something happened", extra={"key": "value"})
"""

import json
import logging
import logging.handlers
import re
import sys
from datetime import datetime, timezone

# 敏感字段正则（匹配 API key、token、password 等）
# P2-6: 优化脱敏规则，只匹配长字符串（真实密钥通常较长）
# 增强：添加更多密钥前缀模式，减少误匹配
_SENSITIVE_PATTERNS = [
    # 匹配 key=value 格式，值至少 20 字符（避免误匹配短文本）
    (re.compile(r'(api_key|apikey|secret|password|token|auth)\s*[:=]\s*["\']?([A-Za-z0-9_\-]{20,})', re.IGNORECASE),
     r'\1=***REDACTED***'),
    # sk- 开头的密钥（DeepSeek/OpenAI 等），至少 20 字符
    # P2-6: 增强：只匹配 sk- 后跟连续字母数字的组合
    (re.compile(r'sk-[A-Za-z0-9]{20,}(?![A-Za-z0-9])'),
     'sk-***REDACTED***'),
    # 补充：Bearer token 格式
    (re.compile(r'Bearer\s+[A-Za-z0-9_\-\.]{20,}', re.IGNORECASE),
     'Bearer ***REDACTED***'),
    # P2-6: 新增：其他常见密钥前缀
    (re.compile(r'(ghp_|gho_|ghu_|ghs_|ghr_|github_pat_)[A-Za-z0-9_]{20,}'),
     '***REDACTED***'),
    (re.compile(r'xox[baprs]-[A-Za-z0-9\-]{10,}-[A-Za-z0-9\-]{10,}'),
     '***REDACTED***'),  # Slack tokens
]


def redact_sensitive(text: str) -> str:
    """纯函数：对文本应用敏感信息脱敏规则（供 Filter 与 Formatter 共用）。"""
    for pattern, replacement in _SENSITIVE_PATTERNS:
        text = pattern.sub(replacement, text)
    return text


class SensitiveDataFilter(logging.Filter):
    """自动脱敏日志中的敏感信息。

    注意：Python logging 中父 logger 的 Filter 不会作用于子 logger 传播上来的记录，
    因此该过滤器需挂载在输出 handler 上（见 setup_logging），以覆盖所有子 logger。
    """

    def filter(self, record: logging.LogRecord) -> bool:
        record.msg = redact_sensitive(record.getMessage())
        record.args = ()  # 清空 args 避免二次格式化
        return True


class JsonFormatter(logging.Formatter):
    """将日志记录格式化为单行合法 JSON。

    使用 json.dumps 构造输出，确保消息中的双引号、换行、反斜杠等被正确转义。
    """

    def __init__(self, datefmt: str = "%Y-%m-%dT%H:%M:%S") -> None:
        super().__init__(datefmt=datefmt)
        self.converter = lambda *args: datetime.now(timezone.utc).timetuple()

    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "time": self.formatTime(record, self.datefmt),
            "level": record.levelname,
            "logger": record.name,
            "msg": redact_sensitive(record.getMessage()),
        }
        exc_text = record.exc_text
        if record.exc_info and not exc_text:
            exc_text = self.formatException(record.exc_info)
        if exc_text:
            exc_text = redact_sensitive(exc_text)
            record.exc_text = exc_text
            payload["exc"] = exc_text
        if record.stack_info:
            payload["stack"] = redact_sensitive(self.formatStack(record.stack_info))
        return json.dumps(payload, ensure_ascii=False, separators=(",", ":"))


def setup_logging(
    level: str = "INFO",
    log_file: str = "",
    max_bytes: int = 10 * 1024 * 1024,
    backup_count: int = 5,
) -> None:
    """配置全局日志。支持轮转、脱敏、结构化。

    Args:
        level: 日志级别 (DEBUG|INFO|WARNING|ERROR)
        log_file: 可选文件路径，空则仅输出到 stderr
        max_bytes: 单个日志文件最大字节数（触发轮转）
        backup_count: 保留的历史文件数
    """
    fmt = JsonFormatter(datefmt="%Y-%m-%dT%H:%M:%S")

    root = logging.getLogger("memory_engine")
    root.setLevel(getattr(logging, level.upper(), logging.INFO))
    for handler in list(root.handlers):
        root.removeHandler(handler)
        handler.close()

    # 脱敏过滤器挂到所有输出 handler 上（而非父 logger），
    # 这样 memory_engine.* 子 logger 传播上来的记录也会被脱敏
    sensitive_filter = SensitiveDataFilter()

    # stderr 输出
    console = logging.StreamHandler(sys.stderr)
    console.setFormatter(fmt)
    console.addFilter(sensitive_filter)
    root.addHandler(console)

    # 文件输出（带轮转）
    if log_file:
        file_handler = logging.handlers.RotatingFileHandler(
            log_file, maxBytes=max_bytes, backupCount=backup_count, encoding="utf-8"
        )
        file_handler.setFormatter(fmt)
        file_handler.addFilter(sensitive_filter)
        root.addHandler(file_handler)

    # 抑制第三方库噪音
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("faiss").setLevel(logging.WARNING)
    logging.getLogger("sentence_transformers").setLevel(logging.WARNING)


def get_logger(name: str) -> logging.Logger:
    """获取命名 logger。"""
    return logging.getLogger(f"memory_engine.{name}")


# setup_logging() 由 memory_server.py 入口调用，不在此处自动执行
# 如其他脚本需要，显式调用 setup_logging()
