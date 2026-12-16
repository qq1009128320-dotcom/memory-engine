"""任务 7: 可选 HTTP Bearer Token 鉴权测试。

全部使用内存虚拟 ASGI app 与临时路径，不依赖网络、端口或本地 embedding 模型。
"""

import asyncio
import importlib
import inspect
import json
import os

import pytest

VALID_TOKEN = "s3cr3t-token-for-tests-0123456789"
AUTH_HEADER = ("Authorization", f"Bearer {VALID_TOKEN}")


# ---------------------------------------------------------------------------
# 虚拟 ASGI 下游 app 与调用辅助
# ---------------------------------------------------------------------------


class _DownstreamASGI:
    """记录收到的 scope，并按协议类型返回最小模拟响应。"""

    def __init__(self):
        self.scopes = []

    async def __call__(self, scope, receive, send):
        self.scopes.append(scope)
        scope_type = scope["type"]
        if scope_type == "http":
            await send({
                "type": "http.response.start",
                "status": 200,
                "headers": [(b"content-type", b"application/json")],
            })
            await send({
                "type": "http.response.body",
                "body": b'{"ok":true}',
                "more_body": False,
            })
        elif scope_type == "websocket":
            await send({"type": "websocket.accept"})
        elif scope_type == "lifespan":
            while True:
                message = await receive()
                if message["type"] == "lifespan.startup":
                    await send({"type": "lifespan.startup.complete"})
                elif message["type"] == "lifespan.shutdown":
                    await send({"type": "lifespan.shutdown.complete"})
                    return


def _make_scope(scope_type: str, headers=()) -> dict:
    return {
        "type": scope_type,
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": "POST",
        "scheme": "http",
        "path": "/mcp",
        "raw_path": b"/mcp",
        "query_string": b"",
        "root_path": "",
        "headers": [
            (name.lower().encode("latin-1"), value.encode("latin-1"))
            for name, value in headers
        ],
        "client": ("127.0.0.1", 51234),
        "server": ("127.0.0.1", 8765),
    }


def _run_http(app, headers=()):
    messages = []

    async def receive():
        return {"type": "http.request", "body": b"", "more_body": False}

    async def send(message):
        messages.append(message)

    asyncio.run(app(_make_scope("http", headers), receive, send))

    start = next(
        m for m in messages if m["type"] == "http.response.start"
    )
    body = b"".join(
        m.get("body", b"") for m in messages if m["type"] == "http.response.body"
    )
    response_headers = {
        key.lower().decode("latin-1"): value.decode("latin-1")
        for key, value in start.get("headers", [])
    }
    return start["status"], response_headers, body


def _run_websocket(app, headers=()):
    messages = []

    async def receive():
        return {"type": "websocket.connect"}

    async def send(message):
        messages.append(message)

    asyncio.run(app(_make_scope("websocket", headers), receive, send))
    return messages


def _run_lifespan(app):
    sent = []
    incoming = iter([
        {"type": "lifespan.startup"},
        {"type": "lifespan.shutdown"},
    ])

    async def receive():
        return next(incoming)

    async def send(message):
        sent.append(message)

    asyncio.run(app({"type": "lifespan", "asgi": {"version": "3.0"}}, receive, send))
    return sent


# ---------------------------------------------------------------------------
# 模块夹具：导入 memory_server 并绑定临时 DB / FAISS 路径
# ---------------------------------------------------------------------------


@pytest.fixture(scope="module")
def server_module(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("auth")
    tracked = ("MEMORY_DB_PATH", "ENTERPRISE_MEMORY_DB", "FAISS_INDEX_PATH")
    old_env = {key: os.environ.get(key) for key in tracked}
    os.environ["MEMORY_DB_PATH"] = str(tmp / "auth_test.db")
    os.environ.pop("ENTERPRISE_MEMORY_DB", None)
    os.environ["FAISS_INDEX_PATH"] = str(tmp / "auth_test.index")

    import config

    importlib.reload(config)
    import memory_server as ms

    legacy_pool = getattr(ms, "_conn_pool", None)
    importlib.reload(ms)
    try:
        if legacy_pool is not None:
            legacy_pool.close_all()
    except Exception:
        pass

    try:
        yield ms
    finally:
        try:
            ms._conn_pool.close_all()
        except Exception:
            pass
        for key, value in old_env.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value
        importlib.reload(config)


def _count_mcp_tools(mcp_obj) -> int:
    """跨 FastMCP 3.x / 4.x 统计已注册工具数量。"""
    get_tools = getattr(mcp_obj, "get_tools", None)
    if callable(get_tools):
        tools = get_tools()
        if inspect.isawaitable(tools):
            tools = asyncio.run(tools)
        return len(tools)

    list_tools = getattr(mcp_obj, "list_tools", None)
    if callable(list_tools):
        tools = list_tools()
        if inspect.isawaitable(tools):
            tools = asyncio.run(tools)
        return len(list(tools))

    tool_manager = getattr(mcp_obj, "_tool_manager", None)
    if tool_manager is not None and hasattr(tool_manager, "_tools"):
        return len(tool_manager._tools)

    raise AssertionError("无法在当前 FastMCP 版本上统计工具数量")


# ---------------------------------------------------------------------------
# 中间件层：HTTP 鉴权行为
# ---------------------------------------------------------------------------


def test_valid_bearer_token_is_forwarded(server_module):
    downstream = _DownstreamASGI()
    app = server_module.BearerAuthMiddleware(downstream, token=VALID_TOKEN)

    status, _headers, body = _run_http(app, [AUTH_HEADER])

    assert status == 200
    assert body == b'{"ok":true}'
    assert len(downstream.scopes) == 1
    assert downstream.scopes[0]["type"] == "http"


def test_missing_authorization_returns_401(server_module):
    downstream = _DownstreamASGI()
    app = server_module.BearerAuthMiddleware(downstream, token=VALID_TOKEN)

    status, headers, body = _run_http(app)

    assert status == 401
    assert json.loads(body) == {"error": "unauthorized"}
    assert headers["www-authenticate"] == "Bearer"
    assert headers["content-type"] == "application/json"
    assert downstream.scopes == []


@pytest.mark.parametrize(
    "headers",
    [
        [("Authorization", "Basic dXNlcjpwYXNz")],
        [("Authorization", "Token " + VALID_TOKEN)],
        [("Authorization", "Bearer")],
        [("Authorization", "Bearer " + VALID_TOKEN + " extra")],
        [("Authorization", f"Bearer wrong-{VALID_TOKEN}")],
        [("Authorization", f"Bearer {VALID_TOKEN}x")],
        [("Authorization", "")],
        [("X-Api-Key", VALID_TOKEN)],
    ],
    ids=[
        "wrong-scheme-basic",
        "wrong-scheme-token",
        "missing-credentials",
        "extra-token-part",
        "wrong-token-prefix",
        "wrong-token-suffix",
        "empty-header",
        "missing-authorization-other-header",
    ],
)
def test_invalid_authorization_returns_401(server_module, headers):
    downstream = _DownstreamASGI()
    app = server_module.BearerAuthMiddleware(downstream, token=VALID_TOKEN)

    status, response_headers, body = _run_http(app, headers)

    assert status == 401
    assert json.loads(body) == {"error": "unauthorized"}
    assert response_headers["www-authenticate"] == "Bearer"
    assert downstream.scopes == []


def test_empty_configured_token_disables_auth(server_module):
    downstream = _DownstreamASGI()
    app = server_module.BearerAuthMiddleware(downstream, token="")

    status, _headers, body = _run_http(app)

    assert status == 200
    assert body == b'{"ok":true}'
    assert len(downstream.scopes) == 1


def test_middleware_strips_configured_token_and_accepts_case_insensitive_scheme(
    server_module,
):
    downstream = _DownstreamASGI()
    app = server_module.BearerAuthMiddleware(
        downstream, token=f"  {VALID_TOKEN}  "
    )

    status, _headers, _body = _run_http(
        app, [("Authorization", f"bearer {VALID_TOKEN}")]
    )

    assert status == 200
    assert len(downstream.scopes) == 1


def test_token_comparison_uses_hmac_compare_digest(server_module, monkeypatch):
    calls = []

    def fake_compare(presented, expected):
        calls.append((presented, expected))
        return False

    monkeypatch.setattr(server_module.hmac, "compare_digest", fake_compare)
    downstream = _DownstreamASGI()
    app = server_module.BearerAuthMiddleware(downstream, token=VALID_TOKEN)

    status, _headers, _body = _run_http(app, [AUTH_HEADER])

    assert status == 401
    assert calls == [
        (VALID_TOKEN.encode("utf-8"), VALID_TOKEN.encode("utf-8"))
    ]
    assert downstream.scopes == []


# ---------------------------------------------------------------------------
# 中间件层：WebSocket / lifespan 作用域
# ---------------------------------------------------------------------------


def test_authorized_websocket_is_forwarded(server_module):
    downstream = _DownstreamASGI()
    app = server_module.BearerAuthMiddleware(downstream, token=VALID_TOKEN)

    messages = _run_websocket(app, [AUTH_HEADER])

    assert messages and messages[0]["type"] == "websocket.accept"
    assert len(downstream.scopes) == 1
    assert downstream.scopes[0]["type"] == "websocket"


def test_unauthorized_websocket_is_closed(server_module):
    downstream = _DownstreamASGI()
    app = server_module.BearerAuthMiddleware(downstream, token=VALID_TOKEN)

    messages = _run_websocket(app)

    assert messages == [{"type": "websocket.close", "code": 1008}]
    assert downstream.scopes == []


def test_lifespan_scope_passes_through_without_auth(server_module):
    downstream = _DownstreamASGI()
    app = server_module.BearerAuthMiddleware(downstream, token=VALID_TOKEN)

    messages = _run_lifespan(app)

    assert [m["type"] for m in messages] == [
        "lifespan.startup.complete",
        "lifespan.shutdown.complete",
    ]
    assert len(downstream.scopes) == 1
    assert downstream.scopes[0]["type"] == "lifespan"


# ---------------------------------------------------------------------------
# FastMCP ASGI app 构建与工具完整性
# ---------------------------------------------------------------------------


def test_create_asgi_app_fastmcp_compatibility(server_module):
    raw_app = server_module.create_asgi_app(token="")
    assert not isinstance(raw_app, server_module.BearerAuthMiddleware)
    routes = getattr(raw_app, "routes", [])
    assert any(getattr(route, "path", None) == "/mcp" for route in routes)

    protected_app = server_module.create_asgi_app(token=VALID_TOKEN)
    assert isinstance(protected_app, server_module.BearerAuthMiddleware)

    status, headers, _body = _run_http(protected_app)
    assert status == 401
    assert headers["www-authenticate"] == "Bearer"


def test_memory_server_module_import_and_tools_unchanged(server_module):
    assert hasattr(server_module, "mcp")
    assert len(server_module.__all__) == 24
    assert all(hasattr(server_module, name) for name in server_module.__all__)
    assert _count_mcp_tools(server_module.mcp) == 24


# ---------------------------------------------------------------------------
# config.py: MCP_AUTH_TOKEN 读取与校验告警
# ---------------------------------------------------------------------------


def test_config_auth_token_defaults_empty_and_strips(monkeypatch):
    import config

    try:
        with monkeypatch.context() as ctx:
            ctx.delenv("MCP_AUTH_TOKEN", raising=False)
            importlib.reload(config)
            assert config.MCP_AUTH_TOKEN == ""

            ctx.setenv("MCP_AUTH_TOKEN", f"  {VALID_TOKEN}  ")
            importlib.reload(config)
            assert config.MCP_AUTH_TOKEN == VALID_TOKEN
    finally:
        importlib.reload(config)


def test_check_config_warns_non_loopback_without_token(monkeypatch):
    import config

    monkeypatch.setattr(config, "LLM_API_KEY", "test-key")
    monkeypatch.setattr(config, "MCP_SERVER_HOST", "0.0.0.0")
    monkeypatch.setattr(config, "MCP_AUTH_TOKEN", "")

    problems = config.check_config()

    assert any("MCP_AUTH_TOKEN" in problem for problem in problems)
    # 告警不阻断启动
    config.validate_config()


def test_check_config_no_token_warning_when_loopback(monkeypatch):
    import config

    monkeypatch.setattr(config, "LLM_API_KEY", "test-key")
    monkeypatch.setattr(config, "MCP_SERVER_HOST", "127.0.0.1")
    monkeypatch.setattr(config, "MCP_AUTH_TOKEN", "")

    problems = config.check_config()

    assert not any("MCP_AUTH_TOKEN" in problem for problem in problems)


def test_check_config_no_token_warning_when_token_set(monkeypatch):
    import config

    monkeypatch.setattr(config, "LLM_API_KEY", "test-key")
    monkeypatch.setattr(config, "MCP_SERVER_HOST", "0.0.0.0")
    monkeypatch.setattr(config, "MCP_AUTH_TOKEN", VALID_TOKEN)

    problems = config.check_config()

    assert not any("MCP_AUTH_TOKEN" in problem for problem in problems)


@pytest.mark.parametrize("short_token", ["s3cr3t-token", "x" * 31])
def test_check_config_warns_short_token(monkeypatch, short_token):
    import config

    monkeypatch.setattr(config, "LLM_API_KEY", "test-key")
    monkeypatch.setattr(config, "MCP_SERVER_HOST", "0.0.0.0")
    monkeypatch.setattr(config, "MCP_AUTH_TOKEN", short_token)

    problems = config.check_config()

    token_problems = [p for p in problems if "MCP_AUTH_TOKEN" in p]
    assert len(token_problems) == 1
    assert "至少 32 字符" in token_problems[0]
    # 告警不阻断启动
    config.validate_config()


def test_check_config_does_not_duplicate_warning_logging(monkeypatch, caplog):
    import config

    monkeypatch.setattr(config, "LLM_API_KEY", "test-key")
    monkeypatch.setattr(config, "MCP_SERVER_HOST", "0.0.0.0")
    monkeypatch.setattr(config, "MCP_AUTH_TOKEN", "")

    with caplog.at_level("WARNING", logger="memory_engine"):
        problems = config.check_config()

    assert sum("MCP_AUTH_TOKEN" in problem for problem in problems) == 1
    # check_config 只返回问题列表；日志由启动入口统一输出一次，避免重复告警
    assert not [r for r in caplog.records if "MCP_AUTH_TOKEN" in r.getMessage()]
