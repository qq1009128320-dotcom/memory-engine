"""任务 16: CLI / stdio 入口与 HTTP 启动分支测试。

全部 mock 数据库初始化、日志、后台线程、PID 锁与 mcp.run，
不启动真实网络服务、不加载 embedding 模型。
"""

import os
import subprocess
import sys
import threading
import types
from pathlib import Path

import pytest

import config
import log_utils
import memory_server as ms
import observability

PROJECT_ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(autouse=True)
def _clean_progress_env():
    """隔离 stdio 进度条禁用环境变量，避免污染其它测试。"""
    keys = ("HF_HUB_DISABLE_PROGRESS_BARS", "TQDM_DISABLE")
    old = {key: os.environ.get(key) for key in keys}
    for key in keys:
        os.environ.pop(key, None)
    yield
    for key, value in old.items():
        if value is None:
            os.environ.pop(key, None)
        else:
            os.environ[key] = value


class _Recorder:
    """记录 CLI 启动链路中的调用顺序与参数。"""

    def __init__(self):
        self.reset()
        self.lock_result = True
        self.original_run_http_server = None
        self.monkeypatch = None

    def reset(self):
        self.events = []
        self.setup_logging = []
        self.acquire_lock_calls = 0
        self.release_lock_calls = 0
        self.check_config_calls = 0
        self.validate_config_calls = 0
        self.init_db_calls = 0
        self.metrics_thread_calls = 0
        self.wal_threads = []
        self.http_calls = []
        self.mcp_run_calls = []
        self.atexit_callbacks = []


@pytest.fixture
def cli(monkeypatch):
    """构造隔离的 CLI 运行环境，所有外部副作用均替换为记录器。"""
    rec = _Recorder()

    # 隔离 MCP 相关默认配置（模块属性与 config 属性均确定性设置）
    monkeypatch.delenv("MCP_TRANSPORT", raising=False)
    monkeypatch.delenv("MCP_SERVER_HOST", raising=False)
    monkeypatch.delenv("MCP_SERVER_PORT", raising=False)
    monkeypatch.setattr(config, "MCP_TRANSPORT", "http")
    monkeypatch.setattr(config, "MCP_SERVER_HOST", "127.0.0.1")
    monkeypatch.setattr(config, "MCP_SERVER_PORT", 8765)
    monkeypatch.setattr(ms, "MCP_TRANSPORT", ms._INITIAL_MCP_TRANSPORT)
    monkeypatch.setattr(ms, "MCP_SERVER_HOST", ms._INITIAL_MCP_SERVER_HOST)
    monkeypatch.setattr(ms, "MCP_SERVER_PORT", ms._INITIAL_MCP_SERVER_PORT)
    monkeypatch.setattr(ms, "MCP_AUTH_TOKEN", "")
    monkeypatch.setattr(ms, "PID_FILE", Path("test.pid"))

    def fake_setup_logging(**kwargs):
        rec.events.append("setup_logging")
        rec.setup_logging.append(kwargs)

    def fake_check_config():
        rec.events.append("check_config")
        rec.check_config_calls += 1
        return []

    def fake_validate_config():
        rec.events.append("validate_config")
        rec.validate_config_calls += 1

    def fake_acquire_lock():
        rec.events.append("acquire_lock")
        rec.acquire_lock_calls += 1
        return rec.lock_result

    def fake_release_lock():
        rec.release_lock_calls += 1

    def fake_init_db():
        rec.events.append("init_db")
        rec.init_db_calls += 1

    def fake_start_metrics(interval=300):
        rec.events.append("metrics_thread")
        rec.metrics_thread_calls += 1

    class FakeThread:
        def __init__(self, *args, **kwargs):
            self.args = args
            self.kwargs = kwargs
            self.started = False
            rec.wal_threads.append(self)

        def start(self):
            self.started = True
            rec.events.append("wal_thread")

        def is_alive(self):
            return False

    def fake_mcp_run(*args, **kwargs):
        rec.events.append("mcp.run")
        rec.mcp_run_calls.append({"args": args, "kwargs": kwargs})

    def fake_register(callback, *args, **kwargs):
        rec.atexit_callbacks.append(callback)
        return callback

    rec.original_run_http_server = ms._run_http_server

    def fake_run_http_server(*args, **kwargs):
        rec.events.append("run_http")
        rec.http_calls.append({"args": args, "kwargs": kwargs})

    monkeypatch.setattr(log_utils, "setup_logging", fake_setup_logging)
    monkeypatch.setattr(config, "check_config", fake_check_config)
    monkeypatch.setattr(config, "validate_config", fake_validate_config)
    monkeypatch.setattr(ms, "_acquire_lock", fake_acquire_lock)
    monkeypatch.setattr(ms, "_release_lock", fake_release_lock)
    monkeypatch.setattr(ms, "_init_db", fake_init_db)
    monkeypatch.setattr(ms, "_run_http_server", fake_run_http_server)
    monkeypatch.setattr(ms.mcp, "run", fake_mcp_run)
    monkeypatch.setattr(ms.atexit, "register", fake_register)
    monkeypatch.setattr(observability, "start_metrics_persist_thread", fake_start_metrics)
    monkeypatch.setattr(threading, "Thread", FakeThread)

    rec.monkeypatch = monkeypatch
    return rec


def test_mcp_server_exposes_package_version():
    assert config.VERSION == "2.3.0"
    assert ms.mcp.version == config.VERSION


# ---------------------------------------------------------------------------
# 默认 / HTTP 启动分支
# ---------------------------------------------------------------------------


def test_main_defaults_to_http_and_acquires_lock(cli):
    ms.main([])

    assert cli.events == [
        "setup_logging",
        "acquire_lock",
        "check_config",
        "validate_config",
        "init_db",
        "metrics_thread",
        "wal_thread",
        "run_http",
    ]
    assert cli.acquire_lock_calls == 1
    assert cli.check_config_calls == 1
    assert cli.validate_config_calls == 1
    assert cli.init_db_calls == 1
    assert cli.metrics_thread_calls == 1
    assert len(cli.wal_threads) == 1
    assert cli.wal_threads[0].started is True
    assert cli.wal_threads[0].kwargs.get("daemon") is True
    assert cli.mcp_run_calls == []
    assert cli.http_calls == [
        {"args": (), "kwargs": {"host": "127.0.0.1", "port": 8765, "token": None}}
    ]


def test_main_http_exits_when_lock_unavailable(cli, capsys):
    cli.lock_result = False

    with pytest.raises(SystemExit) as exc:
        ms.main([])

    assert exc.value.code == 1
    assert cli.acquire_lock_calls == 1
    assert cli.init_db_calls == 0
    assert cli.http_calls == []
    captured = capsys.readouterr()
    assert "已有实例在运行" in captured.err


def test_main_passes_cli_host_and_port_to_http_server(cli):
    ms.main(["--host", "0.0.0.0", "--port", "9999"])

    assert cli.http_calls == [
        {"args": (), "kwargs": {"host": "0.0.0.0", "port": 9999, "token": None}}
    ]
    assert cli.acquire_lock_calls == 1


def test_main_warns_but_starts_on_llm_only_config_errors(cli, caplog):
    llm_error = "LLM_MAX_TOKENS 无效: 0（需为 1..131072 的正整数）"

    def fake_validate_config_llm_only():
        cli.events.append("validate_config")
        cli.validate_config_calls += 1
        raise config.ConfigValidationError(
            [llm_error], llm_errors=[llm_error], core_errors=[]
        )

    cli.monkeypatch.setattr(config, "validate_config", fake_validate_config_llm_only)
    with caplog.at_level("WARNING", logger="memory_engine"):
        ms.main([])

    assert cli.validate_config_calls == 1
    assert cli.init_db_calls == 1
    assert len(cli.http_calls) == 1
    assert len(cli.wal_threads) == 1
    logs = "\n".join(record.getMessage() for record in caplog.records)
    assert "LLM 配置告警" in logs
    assert "LLM_MAX_TOKENS" in logs


@pytest.mark.parametrize(
    ("llm_errors", "core_errors"),
    [
        ([], ["MAX_CONTENT_LENGTH 过小: 10"]),
        (
            ["LLM_TIMEOUT 过小: 1s（建议 >= 10s）"],
            ["MAX_CONTENT_LENGTH 过小: 10"],
        ),
    ],
)
def test_main_exits_on_core_config_errors(cli, caplog, llm_errors, core_errors):
    def fake_validate_config_core():
        cli.events.append("validate_config")
        cli.validate_config_calls += 1
        raise config.ConfigValidationError(
            [*llm_errors, *core_errors],
            llm_errors=llm_errors,
            core_errors=core_errors,
        )

    cli.monkeypatch.setattr(config, "validate_config", fake_validate_config_core)
    with caplog.at_level("ERROR", logger="memory_engine"):
        with pytest.raises(SystemExit) as exc:
            ms.main([])

    assert exc.value.code == 1
    assert cli.init_db_calls == 0
    assert cli.http_calls == []
    logs = "\n".join(record.getMessage() for record in caplog.records)
    assert "配置校验失败" in logs


# ---------------------------------------------------------------------------
# stdio 分支
# ---------------------------------------------------------------------------


def test_stdio_transport_skips_lock_and_runs_mcp_stdio(cli):
    ms.main(["--transport", "stdio"])

    assert cli.events == [
        "setup_logging",
        "check_config",
        "validate_config",
        "init_db",
        "metrics_thread",
        "wal_thread",
        "mcp.run",
    ]
    assert cli.acquire_lock_calls == 0
    assert cli.init_db_calls == 1
    assert cli.http_calls == []
    assert len(cli.mcp_run_calls) == 1
    assert cli.mcp_run_calls[0] == {
        "args": (),
        "kwargs": {"transport": "stdio", "show_banner": False},
    }
    assert os.environ["HF_HUB_DISABLE_PROGRESS_BARS"] == "1"
    assert os.environ["TQDM_DISABLE"] == "1"


def test_env_transport_stdio_and_cli_override(cli, monkeypatch):
    monkeypatch.setenv("MCP_TRANSPORT", "stdio")

    ms.main([])
    assert cli.acquire_lock_calls == 0
    assert len(cli.mcp_run_calls) == 1
    assert cli.mcp_run_calls[0]["kwargs"] == {"transport": "stdio", "show_banner": False}

    cli.reset()
    monkeypatch.setenv("MCP_TRANSPORT", "stdio")
    ms.main(["--transport", "http"])
    assert cli.acquire_lock_calls == 1
    assert cli.mcp_run_calls == []
    assert cli.http_calls == [
        {"args": (), "kwargs": {"host": "127.0.0.1", "port": 8765, "token": None}}
    ]


def test_cli_transport_overrides_http_env_to_stdio(cli, monkeypatch):
    monkeypatch.setenv("MCP_TRANSPORT", "http")

    ms.main(["--transport", "stdio"])

    assert cli.acquire_lock_calls == 0
    assert len(cli.mcp_run_calls) == 1
    assert cli.mcp_run_calls[0]["kwargs"] == {"transport": "stdio", "show_banner": False}


# ---------------------------------------------------------------------------
# build_arg_parser
# ---------------------------------------------------------------------------


def test_build_arg_parser_defaults_and_overrides(cli):
    parser = ms.build_arg_parser()

    defaults = parser.parse_args([])
    assert (defaults.transport, defaults.host, defaults.port) == (
        "http",
        "127.0.0.1",
        8765,
    )

    explicit = parser.parse_args(
        ["--transport", "stdio", "--host", "0.0.0.0", "--port", "9001"]
    )
    assert (explicit.transport, explicit.host, explicit.port) == (
        "stdio",
        "0.0.0.0",
        9001,
    )


def test_build_arg_parser_follows_config_defaults(cli):
    cli.monkeypatch.setattr(config, "MCP_TRANSPORT", "stdio")
    cli.monkeypatch.setattr(config, "MCP_SERVER_HOST", "0.0.0.0")
    cli.monkeypatch.setattr(config, "MCP_SERVER_PORT", 9100)

    args = ms.build_arg_parser().parse_args([])
    assert (args.transport, args.host, args.port) == ("stdio", "0.0.0.0", 9100)


def test_build_arg_parser_empty_env_transport_defaults_to_http(cli, monkeypatch):
    monkeypatch.setenv("MCP_TRANSPORT", "")

    args = ms.build_arg_parser().parse_args([])
    assert args.transport == "http"


@pytest.mark.parametrize("bad_port", ["not-a-number", "0", "65536", "-1"])
def test_invalid_port_rejected_by_argparse(cli, bad_port):
    with pytest.raises(SystemExit) as exc:
        ms.main(["--port", bad_port])

    assert exc.value.code == 2
    assert cli.events == []


# ---------------------------------------------------------------------------
# _run_http_server
# ---------------------------------------------------------------------------


def test_run_http_server_without_token_disables_banner(cli):
    cli.original_run_http_server(host="127.0.0.1", port=9123, token="")

    assert len(cli.mcp_run_calls) == 1
    assert cli.mcp_run_calls[0] == {
        "args": (),
        "kwargs": {
            "transport": "streamable-http",
            "host": "127.0.0.1",
            "port": 9123,
            "show_banner": False,
        },
    }


def test_run_http_server_defaults_to_module_config(cli):
    cli.monkeypatch.setattr(ms, "MCP_SERVER_HOST", "127.0.0.2")
    cli.monkeypatch.setattr(ms, "MCP_SERVER_PORT", 9555)

    cli.original_run_http_server(token="")

    kwargs = cli.mcp_run_calls[0]["kwargs"]
    assert kwargs["host"] == "127.0.0.2"
    assert kwargs["port"] == 9555


def test_run_http_server_with_token_uses_uvicorn_auth_app(cli):
    uvicorn_calls = []

    def fake_uvicorn_run(app, **kwargs):
        uvicorn_calls.append({"app": app, "kwargs": kwargs})

    fake_uvicorn = types.ModuleType("uvicorn")
    fake_uvicorn.run = fake_uvicorn_run
    cli.monkeypatch.setitem(sys.modules, "uvicorn", fake_uvicorn)

    sentinel_app = object()
    create_calls = []

    def fake_create_asgi_app(token):
        create_calls.append(token)
        return sentinel_app

    cli.monkeypatch.setattr(ms, "create_asgi_app", fake_create_asgi_app)

    cli.original_run_http_server(host="127.0.0.1", port=9124, token="tok-123")

    assert create_calls == ["tok-123"]
    assert uvicorn_calls == [
        {
            "app": sentinel_app,
            "kwargs": {
                "host": "127.0.0.1",
                "port": 9124,
                "lifespan": "on",
                "timeout_graceful_shutdown": 2,
            },
        }
    ]
    assert cli.mcp_run_calls == []


# ---------------------------------------------------------------------------
# stdout 纯净性（导入阶段不产生日志输出）
# ---------------------------------------------------------------------------


def test_import_memory_server_produces_no_stdout(tmp_path):
    env = os.environ.copy()
    python_path = [str(PROJECT_ROOT), str(PROJECT_ROOT / "tests" / "_stubs")]
    existing = env.get("PYTHONPATH")
    if existing:
        python_path.append(existing)
    env["PYTHONPATH"] = os.pathsep.join(python_path)
    env["MEMORY_HOME"] = str(tmp_path / "memory-home")
    env.pop("MCP_TRANSPORT", None)

    proc = subprocess.run(
        [sys.executable, "-c", "import memory_server"],
        cwd=str(PROJECT_ROOT),
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=120,
        check=False,
    )

    assert proc.returncode == 0, proc.stderr
    assert proc.stdout == ""
