"""
Tests for log_utils.py — 结构化 JSON 日志与全链路脱敏。
"""

import io
import json
import logging
import logging.handlers
import sys

import pytest

from log_utils import JsonFormatter, SensitiveDataFilter, get_logger, setup_logging

_TARGET_LOGGER = "memory_engine"
_SUPPRESSED_LOGGERS = ("httpx", "faiss", "sentence_transformers")


@pytest.fixture
def isolated_logging():
    """保存/恢复 memory_engine logger 及相关第三方 logger 全局状态。"""
    target = logging.getLogger(_TARGET_LOGGER)
    saved_handlers = list(target.handlers)
    saved_level = target.level
    saved_propagate = target.propagate
    saved_filters = list(target.filters)
    saved_levels = {name: logging.getLogger(name).level for name in _SUPPRESSED_LOGGERS}

    # 测试期间摘除原有 handler，避免 setup_logging 清理时影响外部环境
    for handler in saved_handlers:
        target.removeHandler(handler)

    yield target

    for handler in list(target.handlers):
        target.removeHandler(handler)
        handler.close()
    target.filters[:] = saved_filters
    for handler in saved_handlers:
        target.addHandler(handler)
    target.setLevel(saved_level)
    target.propagate = saved_propagate
    for name, level in saved_levels.items():
        logging.getLogger(name).setLevel(level)


def _flush_handlers(logger: logging.Logger) -> None:
    for handler in logger.handlers:
        handler.flush()


def test_child_logger_console_output_is_redacted(isolated_logging, monkeypatch):
    """子 logger 传播到 console handler 的记录必须被脱敏。"""
    stream = io.StringIO()
    monkeypatch.setattr(sys, "stderr", stream)
    setup_logging(level="INFO")

    child = get_logger("llm_client")
    assert child.name == "memory_engine.llm_client"

    secrets = {
        "bearer": "sk-" + "a" * 24,
        "api_key": "b" * 24,
        "token": "c" * 24,
        "github": "ghp_" + "d" * 24,
    }
    child.warning(
        "request failed api_key=%s token=%s Bearer %s %s",
        secrets["api_key"],
        secrets["token"],
        secrets["bearer"],
        secrets["github"],
    )

    output = stream.getvalue()
    for secret in secrets.values():
        assert secret not in output
    assert "api_key=***REDACTED***" in output
    assert "token=***REDACTED***" in output

    lines = output.strip().splitlines()
    assert len(lines) == 1
    payload = json.loads(lines[0])
    assert payload["logger"] == "memory_engine.llm_client"
    assert payload["level"] == "WARNING"
    assert payload["msg"].startswith("request failed ")


def test_file_handler_redacts_propagated_child_records(isolated_logging, tmp_path, monkeypatch):
    """内存与文件 handler 均挂载脱敏过滤器，子 logger 写文件同样脱敏。"""
    monkeypatch.setattr(sys, "stderr", io.StringIO())
    log_file = tmp_path / "memory_engine.log"
    setup_logging(level="INFO", log_file=str(log_file), max_bytes=1024, backup_count=1)

    assert len(isolated_logging.handlers) == 2
    for handler in isolated_logging.handlers:
        assert any(isinstance(f, SensitiveDataFilter) for f in handler.filters)

    child = logging.getLogger("memory_engine.auto_fetch")
    secret = "github_pat_" + "A1b2" * 8
    child.error("sync failed token=%s", secret)
    _flush_handlers(isolated_logging)

    content = log_file.read_text(encoding="utf-8")
    assert secret not in content
    lines = content.strip().splitlines()
    assert len(lines) == 1
    payload = json.loads(lines[0])
    assert payload["logger"] == "memory_engine.auto_fetch"
    assert payload["level"] == "ERROR"
    assert "token=***REDACTED***" in payload["msg"]


def test_json_formatter_escapes_quotes_newlines_and_backslashes(isolated_logging, monkeypatch):
    """消息含双引号、换行、反斜杠、制表符时仍输出单行合法 JSON。"""
    stream = io.StringIO()
    monkeypatch.setattr(sys, "stderr", stream)
    setup_logging(level="INFO")

    child = get_logger("summary_tree")
    message = 'path="C:\\tmp\\a.log"\nnext line\t"引号" \\ end'
    child.info(message)

    lines = stream.getvalue().strip().splitlines()
    assert len(lines) == 1
    payload = json.loads(lines[0])
    assert payload["msg"] == message
    assert set(payload.keys()) == {"time", "level", "logger", "msg"}
    assert payload["level"] == "INFO"
    assert payload["logger"] == "memory_engine.summary_tree"
    assert payload["time"]


def test_json_formatter_keeps_exception_info_valid_json(isolated_logging, monkeypatch):
    """异常记录仍输出单行合法 JSON，并包含异常堆栈字段。"""
    stream = io.StringIO()
    monkeypatch.setattr(sys, "stderr", stream)
    setup_logging(level="INFO")

    child = get_logger("migrations")
    try:
        raise ValueError('bad "value"\nline2')
    except ValueError:
        child.exception("migration failed")

    lines = stream.getvalue().strip().splitlines()
    assert len(lines) == 1
    payload = json.loads(lines[0])
    assert payload["level"] == "ERROR"
    assert payload["msg"] == "migration failed"
    assert "exc" in payload
    assert "ValueError" in payload["exc"]


def test_exception_output_is_redacted_and_valid_json(isolated_logging, monkeypatch):
    """异常消息含密钥时仍输出合法 JSON，且 exc 字段已脱敏。"""
    stream = io.StringIO()
    monkeypatch.setattr(sys, "stderr", stream)
    setup_logging(level="INFO")

    child = get_logger("llm_client")
    bearer = "sk-" + "e" * 24
    api_key = "f" * 24
    try:
        raise RuntimeError(f"request failed Bearer {bearer} api_key={api_key}")
    except RuntimeError:
        child.exception("llm request failed")

    lines = stream.getvalue().strip().splitlines()
    assert len(lines) == 1
    payload = json.loads(lines[0])
    assert payload["msg"] == "llm request failed"
    assert "exc" in payload
    assert "RuntimeError" in payload["exc"]
    assert bearer not in lines[0]
    assert api_key not in lines[0]
    assert "Bearer sk-***REDACTED***" in payload["exc"]
    assert "api_key=***REDACTED***" in payload["exc"]


def test_json_formatter_redacts_stack_info():
    """stack_info 中的敏感信息在 JSON 格式化时被脱敏。"""
    formatter = JsonFormatter()
    secret = "sk-" + "z" * 24
    record = logging.LogRecord(
        name="memory_engine.test",
        level=logging.ERROR,
        pathname=__file__,
        lineno=1,
        msg="boom",
        args=(),
        exc_info=None,
    )
    record.stack_info = f"Stack (most recent call last):\n  Bearer {secret}"

    payload = json.loads(formatter.format(record))
    assert "stack" in payload
    assert secret not in payload["stack"]
    assert "Bearer sk-***REDACTED***" in payload["stack"]


def test_sensitive_filter_preserves_short_values_and_normal_text():
    """脱敏阈值与规则保持不变，短值/普通文本不被过度替换。"""
    filt = SensitiveDataFilter()
    normal = "api_key=short token=abc sk-short Bearer tiny ghp_small 普通日志 auth=ok"
    record = logging.LogRecord(
        name="memory_engine.test",
        level=logging.INFO,
        pathname=__file__,
        lineno=1,
        msg=normal,
        args=(),
        exc_info=None,
    )
    assert filt.filter(record) is True
    assert record.getMessage() == normal

    record_with_args = logging.LogRecord(
        name="memory_engine.test",
        level=logging.INFO,
        pathname=__file__,
        lineno=2,
        msg="token=%s",
        args=("e" * 24,),
        exc_info=None,
    )
    assert filt.filter(record_with_args) is True
    assert record_with_args.getMessage() == "token=***REDACTED***"
    assert record_with_args.args == ()


def test_setup_logging_configures_levels_and_rotating_handler(
    isolated_logging, tmp_path, monkeypatch
):
    """验证日志级别、第三方噪声抑制与轮转 handler 配置（不构造大文件）。"""
    monkeypatch.setattr(sys, "stderr", io.StringIO())
    log_file = tmp_path / "rotate.log"
    setup_logging(level="WARNING", log_file=str(log_file), max_bytes=512, backup_count=2)

    assert isolated_logging.level == logging.WARNING
    for name in _SUPPRESSED_LOGGERS:
        assert logging.getLogger(name).level == logging.WARNING

    file_handlers = [
        h for h in isolated_logging.handlers if isinstance(h, logging.handlers.RotatingFileHandler)
    ]
    assert len(file_handlers) == 1
    assert file_handlers[0].maxBytes == 512
    assert file_handlers[0].backupCount == 2
    assert file_handlers[0].encoding == "utf-8"
    assert all(isinstance(h.formatter, JsonFormatter) for h in isolated_logging.handlers)

    child = get_logger("migrations")
    child.debug("debug-hidden")
    child.warning("warning-visible")
    _flush_handlers(isolated_logging)

    content = log_file.read_text(encoding="utf-8")
    assert "debug-hidden" not in content
    assert "warning-visible" in content
