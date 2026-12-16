"""Tests for llm_client.py — unified multi-provider OpenAI-compatible client.

All tests monkeypatch ``httpx.post`` and ``time.sleep``; no network access.
"""

import json
import os

import httpx
import pytest

import config
import llm_client
from config import get_llm_settings, normalize_llm_endpoint

_LLM_ENV_VARS = (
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
    "DEEPSEEK_API_KEY",
    "DEEPSEEK_BASE_URL",
    "OPENAI_API_KEY",
    "DASHSCOPE_API_KEY",
    "MOONSHOT_API_KEY",
    "ZHIPUAI_API_KEY",
    "ZHIPU_API_KEY",
    "SILICONFLOW_API_KEY",
)


@pytest.fixture
def llm_env(monkeypatch, tmp_path):
    """Clear LLM env vars and isolate default DATA_DIR/llm-config.json."""
    for name in _LLM_ENV_VARS:
        monkeypatch.delenv(name, raising=False)
    data_dir = tmp_path / "data"
    monkeypatch.setattr(config, "DATA_DIR", data_dir)
    return data_dir


@pytest.fixture
def sleep_calls(monkeypatch):
    calls: list[float] = []
    monkeypatch.setattr(llm_client.time, "sleep", calls.append)
    return calls


def _response(status_code: int = 200, *, json_data=None, text: str | None = None):
    request = httpx.Request("POST", "https://example.invalid/chat/completions")
    if json_data is not None:
        return httpx.Response(status_code, json=json_data, request=request)
    return httpx.Response(status_code, text=text or "", request=request)


def _ok_response(content: str = "ok"):
    return _response(
        200,
        json_data={"choices": [{"message": {"content": content}}]},
    )


class _PostRecorder:
    def __init__(self, responses):
        self._responses = list(responses)
        self.calls: list[tuple[str, dict]] = []

    def __call__(self, url, **kwargs):
        self.calls.append((url, kwargs))
        item = self._responses.pop(0)
        if isinstance(item, BaseException):
            raise item
        return item


def _fail_post(*args, **kwargs):
    raise AssertionError("httpx.post should not be called")


# ---------------------------------------------------------------------------
# Request construction / defaults
# ---------------------------------------------------------------------------


def test_call_llm_default_deepseek_request(llm_env, monkeypatch):
    monkeypatch.setenv("DEEPSEEK_API_KEY", "sk-deepseek-test-1234567890")
    rec = _PostRecorder([_ok_response("  提取结果  ")])
    monkeypatch.setattr(llm_client.httpx, "post", rec)

    result = llm_client.call_llm("hello")

    assert result == "提取结果"
    assert len(rec.calls) == 1
    url, kwargs = rec.calls[0]
    assert url == "https://api.deepseek.com/v1/chat/completions"
    assert kwargs["headers"] == {
        "Authorization": "Bearer sk-deepseek-test-1234567890",
        "Content-Type": "application/json",
    }
    assert kwargs["json"] == {
        "model": "deepseek-chat",
        "messages": [
            {"role": "system", "content": "你是一个精确的AI助手。"},
            {"role": "user", "content": "hello"},
        ],
        "temperature": 0.3,
        "max_tokens": 2048,
    }
    assert kwargs["timeout"] == 30


def test_explicit_arguments_override_settings_including_falsy_values(llm_env, monkeypatch):
    monkeypatch.setenv("DEEPSEEK_API_KEY", "sk-deepseek-test-1234567890")
    monkeypatch.setenv("LLM_MODEL", "env-model")
    monkeypatch.setenv("LLM_MAX_TOKENS", "4096")
    monkeypatch.setenv("LLM_TIMEOUT", "60")
    monkeypatch.setenv("LLM_MAX_RETRIES", "5")
    monkeypatch.setenv("LLM_RETRY_DELAY", "9")
    rec = _PostRecorder([_ok_response("x")])
    monkeypatch.setattr(llm_client.httpx, "post", rec)

    assert (
        llm_client.call_llm(
            "hi",
            model="arg-model",
            max_tokens=64,
            timeout=5,
            max_retries=0,
            retry_delay=0.0,
        )
        == "x"
    )

    assert len(rec.calls) == 1
    _url, kwargs = rec.calls[0]
    assert kwargs["json"]["model"] == "arg-model"
    assert kwargs["json"]["max_tokens"] == 64
    assert kwargs["timeout"] == 5


def test_explicit_max_retries_zero_overrides_env_and_does_not_retry(
    llm_env, monkeypatch, sleep_calls
):
    monkeypatch.setenv("DEEPSEEK_API_KEY", "sk-deepseek-test-1234567890")
    monkeypatch.setenv("LLM_MAX_RETRIES", "5")
    monkeypatch.setenv("LLM_RETRY_DELAY", "9")
    rec = _PostRecorder([_response(500, text="server error")])
    monkeypatch.setattr(llm_client.httpx, "post", rec)

    with pytest.raises(llm_client.LLMError) as exc_info:
        llm_client.call_llm("hi", max_retries=0, retry_delay=0.0)

    assert len(rec.calls) == 1
    assert sleep_calls == []
    assert "failed after 1 attempts (0 retries)" in str(exc_info.value)


@pytest.mark.parametrize(
    ("kwargs", "expected_fragment"),
    [
        ({"timeout": 0}, "LLM_TIMEOUT"),
        ({"timeout": -1}, "LLM_TIMEOUT"),
        ({"timeout": 4.9}, "LLM_TIMEOUT"),
        ({"timeout": 301}, "LLM_TIMEOUT"),
        ({"timeout": float("nan")}, "LLM_TIMEOUT"),
        ({"timeout": float("inf")}, "LLM_TIMEOUT"),
        ({"max_tokens": 0}, "LLM_MAX_TOKENS"),
        ({"max_tokens": -1}, "LLM_MAX_TOKENS"),
        ({"max_tokens": 131073}, "LLM_MAX_TOKENS"),
        ({"max_tokens": 1.5}, "LLM_MAX_TOKENS"),
        ({"max_tokens": True}, "LLM_MAX_TOKENS"),
        ({"max_retries": -1}, "LLM_MAX_RETRIES"),
        ({"max_retries": 11}, "LLM_MAX_RETRIES"),
        ({"max_retries": 1.5}, "LLM_MAX_RETRIES"),
        ({"max_retries": True}, "LLM_MAX_RETRIES"),
        ({"retry_delay": -0.1}, "LLM_RETRY_DELAY"),
        ({"retry_delay": 60.1}, "LLM_RETRY_DELAY"),
        ({"retry_delay": float("nan")}, "LLM_RETRY_DELAY"),
        ({"retry_delay": float("inf")}, "LLM_RETRY_DELAY"),
    ],
)
def test_invalid_explicit_parameters_raise_llm_error_before_http(
    llm_env, monkeypatch, sleep_calls, kwargs, expected_fragment
):
    monkeypatch.setenv("DEEPSEEK_API_KEY", "sk-deepseek-test-1234567890")
    monkeypatch.setattr(llm_client.httpx, "post", _fail_post)

    with pytest.raises(llm_client.LLMError) as exc_info:
        llm_client.call_llm("hi", **kwargs)

    message = str(exc_info.value)
    assert "LLM 参数无效" in message
    assert expected_fragment in message
    assert sleep_calls == []


@pytest.mark.parametrize(
    ("env_name", "env_value", "expected_fragment"),
    [
        ("LLM_TIMEOUT", "1", "LLM_TIMEOUT"),
        ("LLM_TIMEOUT", "301", "LLM_TIMEOUT"),
        ("LLM_MAX_TOKENS", "0", "LLM_MAX_TOKENS"),
        ("LLM_MAX_TOKENS", "131073", "LLM_MAX_TOKENS"),
        ("LLM_MAX_RETRIES", "11", "LLM_MAX_RETRIES"),
        ("LLM_RETRY_DELAY", "-1", "LLM_RETRY_DELAY"),
        ("LLM_RETRY_DELAY", "61", "LLM_RETRY_DELAY"),
    ],
)
def test_out_of_range_env_settings_raise_llm_error_before_http(
    llm_env, monkeypatch, sleep_calls, env_name, env_value, expected_fragment
):
    monkeypatch.setenv("DEEPSEEK_API_KEY", "sk-deepseek-test-1234567890")
    monkeypatch.setenv(env_name, env_value)
    monkeypatch.setattr(llm_client.httpx, "post", _fail_post)

    with pytest.raises(llm_client.LLMError) as exc_info:
        llm_client.call_llm("hi")

    assert expected_fragment in str(exc_info.value)
    assert sleep_calls == []


@pytest.mark.parametrize(
    "kwargs",
    [
        {"timeout": 5, "max_tokens": 1, "max_retries": 0, "retry_delay": 0},
        {"timeout": 300, "max_tokens": 65536, "max_retries": 0, "retry_delay": 60},
        {"timeout": 30, "max_tokens": 131072, "max_retries": 10, "retry_delay": 60},
    ],
)
def test_boundary_llm_parameters_are_accepted(llm_env, monkeypatch, kwargs):
    monkeypatch.setenv("DEEPSEEK_API_KEY", "sk-deepseek-test-1234567890")
    rec = _PostRecorder([_ok_response("ok")])
    monkeypatch.setattr(llm_client.httpx, "post", rec)

    assert llm_client.call_llm("hi", **kwargs) == "ok"
    _url, sent = rec.calls[0]
    assert sent["timeout"] == kwargs["timeout"]
    assert sent["json"]["max_tokens"] == kwargs["max_tokens"]


def test_settings_are_resolved_dynamically_per_call(llm_env, monkeypatch):
    monkeypatch.setenv("DEEPSEEK_API_KEY", "sk-deepseek-test-1234567890")
    monkeypatch.setenv("LLM_BASE_URL", "https://one.example.com")
    rec = _PostRecorder([_ok_response("one"), _ok_response("two")])
    monkeypatch.setattr(llm_client.httpx, "post", rec)

    assert llm_client.call_llm("first") == "one"
    monkeypatch.setenv("LLM_BASE_URL", "https://two.example.com/v1")
    monkeypatch.setenv("LLM_MODEL", "model-two")
    assert llm_client.call_llm("second") == "two"

    assert rec.calls[0][0] == "https://one.example.com/v1/chat/completions"
    assert rec.calls[0][1]["json"]["model"] == "deepseek-chat"
    assert rec.calls[1][0] == "https://two.example.com/v1/chat/completions"
    assert rec.calls[1][1]["json"]["model"] == "model-two"


# ---------------------------------------------------------------------------
# Base URL precedence / provider presets / compatibility
# ---------------------------------------------------------------------------


def test_llm_base_url_takes_priority_over_deepseek_base_url(llm_env, monkeypatch):
    monkeypatch.setenv("DEEPSEEK_API_KEY", "sk-deepseek-test-1234567890")
    monkeypatch.setenv("LLM_BASE_URL", "https://new.example.com/v1")
    monkeypatch.setenv("DEEPSEEK_BASE_URL", "https://old.example.com")
    rec = _PostRecorder([_ok_response("ok")])
    monkeypatch.setattr(llm_client.httpx, "post", rec)

    assert llm_client.call_llm("hi") == "ok"
    assert rec.calls[0][0] == "https://new.example.com/v1/chat/completions"


def test_legacy_deepseek_base_url_works_for_default_and_not_pollute_openai(llm_env, monkeypatch):
    monkeypatch.setenv("DEEPSEEK_API_KEY", "sk-deepseek-test-1234567890")
    monkeypatch.setenv("DEEPSEEK_BASE_URL", "https://old.example.com")
    rec = _PostRecorder([_ok_response("deepseek")])
    monkeypatch.setattr(llm_client.httpx, "post", rec)

    assert llm_client.call_llm("hi") == "deepseek"
    assert rec.calls[0][0] == "https://old.example.com/v1/chat/completions"

    monkeypatch.setenv("LLM_PROVIDER", "openai")
    monkeypatch.setenv("OPENAI_API_KEY", "sk-openai-test-1234567890")
    monkeypatch.delenv("DEEPSEEK_API_KEY", raising=False)
    settings = get_llm_settings()
    assert settings.base_url == "https://api.openai.com/v1"
    assert settings.model == "gpt-4o-mini"

    rec2 = _PostRecorder([_ok_response("openai")])
    monkeypatch.setattr(llm_client.httpx, "post", rec2)
    assert llm_client.call_llm("hi") == "openai"
    assert rec2.calls[0][0] == "https://api.openai.com/v1/chat/completions"
    assert rec2.calls[0][1]["json"]["model"] == "gpt-4o-mini"


@pytest.mark.parametrize(
    ("provider", "env_key", "expected_url", "expected_model"),
    [
        (
            "openai",
            "OPENAI_API_KEY",
            "https://api.openai.com/v1/chat/completions",
            "gpt-4o-mini",
        ),
        (
            "dashscope",
            "DASHSCOPE_API_KEY",
            "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions",
            "qwen-plus",
        ),
        (
            "qwen",
            "DASHSCOPE_API_KEY",
            "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions",
            "qwen-plus",
        ),
        (
            "moonshot",
            "MOONSHOT_API_KEY",
            "https://api.moonshot.cn/v1/chat/completions",
            "moonshot-v1-8k",
        ),
        (
            "kimi",
            "MOONSHOT_API_KEY",
            "https://api.moonshot.cn/v1/chat/completions",
            "moonshot-v1-8k",
        ),
        (
            "zhipu",
            "ZHIPUAI_API_KEY",
            "https://open.bigmodel.cn/api/paas/v4/chat/completions",
            "glm-4-flash",
        ),
        (
            "glm",
            "ZHIPU_API_KEY",
            "https://open.bigmodel.cn/api/paas/v4/chat/completions",
            "glm-4-flash",
        ),
        (
            "siliconflow",
            "SILICONFLOW_API_KEY",
            "https://api.siliconflow.cn/v1/chat/completions",
            "deepseek-ai/DeepSeek-V3",
        ),
    ],
)
def test_provider_presets_and_aliases(
    llm_env, monkeypatch, provider, env_key, expected_url, expected_model
):
    monkeypatch.setenv("LLM_PROVIDER", provider)
    monkeypatch.setenv(env_key, "sk-provider-test-1234567890")
    if provider == "siliconflow":
        monkeypatch.setenv("LLM_MODEL", "deepseek-ai/DeepSeek-V3")
    rec = _PostRecorder([_ok_response("ok")])
    monkeypatch.setattr(llm_client.httpx, "post", rec)

    assert llm_client.call_llm("hi") == "ok"
    url, kwargs = rec.calls[0]
    assert url == expected_url
    assert kwargs["json"]["model"] == expected_model


def test_openai_compatible_custom_and_unknown_provider(llm_env, monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "custom")
    monkeypatch.setenv("LLM_BASE_URL", "https://gateway.example.com/v1")
    monkeypatch.setenv("LLM_MODEL", "my-model")
    monkeypatch.setenv("LLM_API_KEY", "sk-custom-test-1234567890")
    settings = get_llm_settings()
    assert settings.provider == "openai-compatible"
    assert settings.api_key == "sk-custom-test-1234567890"

    rec = _PostRecorder([_ok_response("custom")])
    monkeypatch.setattr(llm_client.httpx, "post", rec)
    assert llm_client.call_llm("hi") == "custom"
    assert rec.calls[0][0] == "https://gateway.example.com/v1/chat/completions"
    assert rec.calls[0][1]["json"]["model"] == "my-model"

    monkeypatch.setenv("LLM_PROVIDER", " SomeUnknownProvider ")
    unknown = get_llm_settings()
    assert unknown.provider == "openai-compatible"
    assert unknown.base_url == "https://gateway.example.com/v1"
    assert unknown.model == "my-model"


def test_llm_endpoint_env_overrides_base_url(llm_env, monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "openai")
    monkeypatch.setenv("OPENAI_API_KEY", "sk-openai-test-1234567890")
    monkeypatch.setenv("LLM_BASE_URL", "https://ignored.example.com/v1")
    monkeypatch.setenv(
        "LLM_ENDPOINT", "https://direct.example.com/custom/chat/completions"
    )
    rec = _PostRecorder([_ok_response("direct")])
    monkeypatch.setattr(llm_client.httpx, "post", rec)

    assert llm_client.call_llm("hi") == "direct"
    assert rec.calls[0][0] == "https://direct.example.com/custom/chat/completions"


# ---------------------------------------------------------------------------
# URL normalization
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("base_url", "endpoint", "expected"),
    [
        ("https://api.deepseek.com", None, "https://api.deepseek.com/v1/chat/completions"),
        ("https://api.deepseek.com/", None, "https://api.deepseek.com/v1/chat/completions"),
        ("https://api.deepseek.com/v1", None, "https://api.deepseek.com/v1/chat/completions"),
        ("https://api.deepseek.com/v1/", None, "https://api.deepseek.com/v1/chat/completions"),
        (
            "https://dashscope.aliyuncs.com/compatible-mode/v1",
            None,
            "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions",
        ),
        (
            "https://open.bigmodel.cn/api/paas/v4",
            None,
            "https://open.bigmodel.cn/api/paas/v4/chat/completions",
        ),
        (
            "https://api.deepseek.com/v1/chat/completions",
            None,
            "https://api.deepseek.com/v1/chat/completions",
        ),
        (
            "https://api.deepseek.com/v1/chat/completions/",
            None,
            "https://api.deepseek.com/v1/chat/completions",
        ),
        (
            "https://example.com/api",
            None,
            "https://example.com/api/v1/chat/completions",
        ),
        ("http://127.0.0.1:11434/v1", None, "http://127.0.0.1:11434/v1/chat/completions"),
        (" https://example.com/ ", None, "https://example.com/v1/chat/completions"),
        (
            "https://ignored.example.com",
            "https://custom.example.com/chat",
            "https://custom.example.com/chat",
        ),
        (None, "http://localhost:8080/v1/chat/completions", "http://localhost:8080/v1/chat/completions"),
        ("https://ignored.example.com", "", "https://ignored.example.com/v1/chat/completions"),
    ],
)
def test_normalize_llm_endpoint(base_url, endpoint, expected):
    assert normalize_llm_endpoint(base_url, endpoint) == expected


@pytest.mark.parametrize(
    ("base_url", "endpoint"),
    [
        ("", None),
        (None, None),
        ("   ", None),
        ("api.deepseek.com", None),
        ("ftp://example.com", None),
        ("https://example.com", "ftp://example.com/chat"),
        ("https://example.com", "file:///tmp/x"),
        ("https://example.com", "not-a-url"),
    ],
)
def test_normalize_llm_endpoint_rejects_invalid_urls(base_url, endpoint):
    with pytest.raises(ValueError):
        normalize_llm_endpoint(base_url, endpoint)


# ---------------------------------------------------------------------------
# JSON configuration file
# ---------------------------------------------------------------------------


def test_json_config_file_loaded_and_env_overrides_json(llm_env, monkeypatch, tmp_path):
    cfg_file = tmp_path / "my-llm.json"
    cfg_file.write_text(
        json.dumps(
            {
                "provider": "dashscope",
                "base_url": "https://json-base.example.com/v1",
                "api_key": "sk-json-key-1234567890",
                "model": "qwen-json",
                "timeout": 45,
                "max_tokens": 1024,
                "max_retries": 2,
                "retry_delay": 0.25,
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setenv("LLM_CONFIG_FILE", str(cfg_file))

    settings = get_llm_settings()
    assert settings.provider == "dashscope"
    assert settings.base_url == "https://json-base.example.com/v1"
    assert settings.api_key == "sk-json-key-1234567890"
    assert settings.model == "qwen-json"
    assert settings.timeout == 45
    assert settings.max_tokens == 1024
    assert settings.max_retries == 2
    assert settings.retry_delay == 0.25

    rec = _PostRecorder([_ok_response("from-json")])
    monkeypatch.setattr(llm_client.httpx, "post", rec)
    assert llm_client.call_llm("hi") == "from-json"
    url, kwargs = rec.calls[0]
    assert url == "https://json-base.example.com/v1/chat/completions"
    assert kwargs["headers"]["Authorization"] == "Bearer sk-json-key-1234567890"
    assert kwargs["json"]["model"] == "qwen-json"
    assert kwargs["json"]["max_tokens"] == 1024
    assert kwargs["timeout"] == 45

    monkeypatch.setenv("LLM_MODEL", "qwen-env")
    monkeypatch.setenv("LLM_API_KEY", "sk-env-key-1234567890")
    monkeypatch.setenv("LLM_BASE_URL", "https://env-base.example.com/v1")
    monkeypatch.setenv("LLM_TIMEOUT", "60")
    monkeypatch.setenv("LLM_MAX_TOKENS", "4096")
    monkeypatch.setenv("LLM_MAX_RETRIES", "5")
    monkeypatch.setenv("LLM_RETRY_DELAY", "2.5")

    settings2 = get_llm_settings()
    assert settings2.base_url == "https://env-base.example.com/v1"
    assert settings2.api_key == "sk-env-key-1234567890"
    assert settings2.model == "qwen-env"
    assert settings2.timeout == 60
    assert settings2.max_tokens == 4096
    assert settings2.max_retries == 5
    assert settings2.retry_delay == 2.5


def test_default_data_dir_llm_config_auto_loaded(llm_env, monkeypatch):
    llm_env.mkdir(parents=True, exist_ok=True)
    (llm_env / "llm-config.json").write_text(
        json.dumps(
            {
                "provider": "openai",
                "api_key": "sk-auto-key-1234567890",
                "model": "gpt-auto",
            }
        ),
        encoding="utf-8",
    )

    settings = get_llm_settings()
    assert settings.provider == "openai"
    assert settings.api_key == "sk-auto-key-1234567890"
    assert settings.model == "gpt-auto"
    assert settings.base_url == "https://api.openai.com/v1"


def test_llm_config_file_expands_user(llm_env, monkeypatch, tmp_path):
    home = tmp_path / "home"
    home.mkdir()
    (home / "my-llm.json").write_text(
        json.dumps({"model": "home-model"}), encoding="utf-8"
    )
    monkeypatch.setenv("HOME", str(home))
    if os.name == "nt":
        monkeypatch.setenv("USERPROFILE", str(home))
    monkeypatch.setenv("LLM_CONFIG_FILE", "~/my-llm.json")

    assert get_llm_settings().model == "home-model"


def test_invalid_missing_or_non_object_json_config_falls_back(
    llm_env, monkeypatch, tmp_path, caplog
):
    monkeypatch.setenv("DEEPSEEK_API_KEY", "sk-fallback-key-1234567890")

    bad_file = tmp_path / "bad.json"
    bad_file.write_text("{not-json", encoding="utf-8")
    monkeypatch.setenv("LLM_CONFIG_FILE", str(bad_file))
    with caplog.at_level("WARNING", logger="memory_engine.config"):
        settings = get_llm_settings()
    assert settings.provider == "deepseek"
    assert settings.base_url == "https://api.deepseek.com"
    assert settings.model == "deepseek-chat"
    assert any("JSON" in record.getMessage() for record in caplog.records)

    caplog.clear()
    list_file = tmp_path / "list.json"
    list_file.write_text("[1, 2, 3]", encoding="utf-8")
    monkeypatch.setenv("LLM_CONFIG_FILE", str(list_file))
    with caplog.at_level("WARNING", logger="memory_engine.config"):
        settings = get_llm_settings()
    assert settings.provider == "deepseek"
    assert any("JSON 对象" in record.getMessage() for record in caplog.records)

    caplog.clear()
    missing_file = tmp_path / "missing.json"
    monkeypatch.setenv("LLM_CONFIG_FILE", str(missing_file))
    with caplog.at_level("WARNING", logger="memory_engine.config"):
        settings = get_llm_settings()
    assert settings.model == "deepseek-chat"
    assert any("不存在" in record.getMessage() for record in caplog.records)


def test_json_uppercase_env_style_keys_supported(llm_env, monkeypatch, tmp_path):
    cfg_file = tmp_path / "upper.json"
    cfg_file.write_text(
        json.dumps(
            {
                "LLM_PROVIDER": "openai",
                "LLM_MODEL": "gpt-upper",
                "timeout": 20,
                "LLM_TIMEOUT": 99,
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setenv("LLM_CONFIG_FILE", str(cfg_file))

    settings = get_llm_settings()
    assert settings.provider == "openai"
    assert settings.model == "gpt-upper"
    # 小写规范键优先于大写环境变量风格键
    assert settings.timeout == 20


# ---------------------------------------------------------------------------
# API key resolution / error messages
# ---------------------------------------------------------------------------


def test_api_key_alias_priority_and_provider_specific_env(llm_env, monkeypatch):
    monkeypatch.setenv("DEEPSEEK_API_KEY", "sk-deepseek-1234567890")
    assert get_llm_settings().api_key == "sk-deepseek-1234567890"

    monkeypatch.setenv("LLM_API_KEY", "sk-unified-1234567890")
    assert get_llm_settings().api_key == "sk-unified-1234567890"

    monkeypatch.delenv("LLM_API_KEY")
    monkeypatch.setenv("LLM_PROVIDER", "zhipu")
    monkeypatch.setenv("ZHIPU_API_KEY", "zhipu-fallback-key")
    assert get_llm_settings().api_key == "zhipu-fallback-key"

    monkeypatch.setenv("ZHIPUAI_API_KEY", "zhipu-primary-key")
    assert get_llm_settings().api_key == "zhipu-primary-key"

    monkeypatch.setenv("LLM_API_KEY", "unified-priority")
    assert get_llm_settings().api_key == "unified-priority"


def test_openai_compatible_ignores_other_provider_keys_but_uses_json_key(
    llm_env, monkeypatch, tmp_path
):
    monkeypatch.setenv("LLM_PROVIDER", "custom")
    monkeypatch.setenv("OPENAI_API_KEY", "sk-openai-1234567890")
    monkeypatch.setenv("DEEPSEEK_API_KEY", "sk-deepseek-1234567890")
    assert get_llm_settings().api_key == ""

    cfg_file = tmp_path / "compatible.json"
    cfg_file.write_text(
        json.dumps(
            {
                "provider": "openai-compatible",
                "base_url": "https://gateway.example.com/v1",
                "model": "gateway-model",
                "api_key": "sk-json-only-1234567890",
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setenv("LLM_CONFIG_FILE", str(cfg_file))
    assert get_llm_settings().api_key == "sk-json-only-1234567890"


def test_provider_env_key_takes_priority_over_json_api_key(
    llm_env, monkeypatch, tmp_path
):
    cfg_file = tmp_path / "openai.json"
    cfg_file.write_text(
        json.dumps(
            {
                "provider": "openai",
                "model": "gpt-4o-mini",
                "api_key": "json-api-key-1234567890",
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setenv("LLM_CONFIG_FILE", str(cfg_file))
    monkeypatch.setenv("OPENAI_API_KEY", "sk-openai-env-1234567890")

    assert get_llm_settings().api_key == "sk-openai-env-1234567890"


def test_missing_api_key_errors_mention_expected_vars(llm_env, monkeypatch):
    monkeypatch.setattr(llm_client.httpx, "post", _fail_post)

    with pytest.raises(llm_client.LLMError) as exc_info:
        llm_client.call_llm("hi")
    message = str(exc_info.value)
    assert "DEEPSEEK_API_KEY" in message
    assert "LLM_API_KEY" in message

    monkeypatch.setenv("LLM_PROVIDER", "openai")
    monkeypatch.setenv("DEEPSEEK_API_KEY", "sk-deepseek-1234567890")
    with pytest.raises(llm_client.LLMError) as exc_info:
        llm_client.call_llm("hi")
    assert "LLM_API_KEY" in str(exc_info.value)


def test_missing_model_base_and_invalid_endpoint_errors(llm_env, monkeypatch):
    monkeypatch.setattr(llm_client.httpx, "post", _fail_post)

    monkeypatch.setenv("LLM_PROVIDER", "siliconflow")
    monkeypatch.setenv("SILICONFLOW_API_KEY", "sk-siliconflow-1234567890")
    with pytest.raises(llm_client.LLMError) as exc_info:
        llm_client.call_llm("hi")
    assert "LLM_MODEL" in str(exc_info.value)

    monkeypatch.setenv("LLM_PROVIDER", "openai-compatible")
    monkeypatch.setenv("LLM_API_KEY", "sk-compatible-1234567890")
    monkeypatch.setenv("LLM_MODEL", "local-model")
    with pytest.raises(llm_client.LLMError) as exc_info:
        llm_client.call_llm("hi")
    message = str(exc_info.value)
    assert "LLM_BASE_URL" in message or "endpoint" in message.lower()

    monkeypatch.setenv("LLM_BASE_URL", "ftp://bad.example.com")
    with pytest.raises(llm_client.LLMError) as exc_info:
        llm_client.call_llm("hi")
    message = str(exc_info.value)
    assert "endpoint" in message.lower() or "LLM_BASE_URL" in message


# ---------------------------------------------------------------------------
# Retry behavior
# ---------------------------------------------------------------------------


def test_retries_on_429_and_5xx_then_succeeds_with_exponential_backoff(
    llm_env, monkeypatch, sleep_calls
):
    monkeypatch.setenv("DEEPSEEK_API_KEY", "sk-deepseek-1234567890")
    monkeypatch.setattr(llm_client.random, "uniform", lambda _a, _b: 0.0)
    rec = _PostRecorder(
        [
            _response(429, text='{"error":"rate limit"}'),
            _response(503, text='{"error":"unavailable"}'),
            _ok_response("finally"),
        ]
    )
    monkeypatch.setattr(llm_client.httpx, "post", rec)

    assert llm_client.call_llm("hi", max_retries=3, retry_delay=1.0) == "finally"
    assert len(rec.calls) == 3
    assert sleep_calls == [1.0, 2.0]


def test_retries_exhausted_raises_llm_error(llm_env, monkeypatch, sleep_calls, caplog):
    monkeypatch.setenv("DEEPSEEK_API_KEY", "sk-deepseek-1234567890")
    monkeypatch.setattr(llm_client.random, "uniform", lambda _a, _b: 0.0)
    rec = _PostRecorder([_response(500, text="server error")] * 4)
    monkeypatch.setattr(llm_client.httpx, "post", rec)

    with caplog.at_level("WARNING", logger="memory_engine.llm_client"):
        with pytest.raises(llm_client.LLMError) as exc_info:
            llm_client.call_llm("hi", max_retries=3, retry_delay=0.5)

    assert len(rec.calls) == 4
    assert sleep_calls == [0.5, 1.0, 2.0]
    assert "failed after 4 attempts (3 retries)" in str(exc_info.value)
    logs = "\n".join(record.getMessage() for record in caplog.records)
    assert "retry 1/3" in logs
    assert "retry 3/3" in logs


def test_4xx_non_429_fails_fast_without_retry(llm_env, monkeypatch, sleep_calls):
    monkeypatch.setenv("DEEPSEEK_API_KEY", "sk-deepseek-1234567890")
    rec = _PostRecorder([_response(400, text='{"error":"bad request"}')])
    monkeypatch.setattr(llm_client.httpx, "post", rec)

    with pytest.raises(llm_client.LLMError) as exc_info:
        llm_client.call_llm("hi", max_retries=3, retry_delay=1.0)

    assert len(rec.calls) == 1
    assert sleep_calls == []
    assert "HTTP 400" in str(exc_info.value)


def test_request_error_retries_then_raises(llm_env, monkeypatch, sleep_calls):
    monkeypatch.setenv("DEEPSEEK_API_KEY", "sk-deepseek-1234567890")
    monkeypatch.setattr(llm_client.random, "uniform", lambda _a, _b: 0.0)
    rec = _PostRecorder(
        [
            httpx.ConnectError("boom"),
            httpx.ReadTimeout("slow"),
            httpx.ConnectError("still down"),
        ]
    )
    monkeypatch.setattr(llm_client.httpx, "post", rec)

    with pytest.raises(llm_client.LLMError) as exc_info:
        llm_client.call_llm("hi", max_retries=2, retry_delay=1.0)

    assert len(rec.calls) == 3
    assert sleep_calls == [1.0, 2.0]
    assert "failed after 3 attempts (2 retries)" in str(exc_info.value)


def test_max_retries_zero_performs_single_attempt(llm_env, monkeypatch, sleep_calls):
    monkeypatch.setenv("DEEPSEEK_API_KEY", "sk-deepseek-1234567890")
    rec = _PostRecorder([_response(500, text="server error")])
    monkeypatch.setattr(llm_client.httpx, "post", rec)

    with pytest.raises(llm_client.LLMError) as exc_info:
        llm_client.call_llm("hi", max_retries=0, retry_delay=1.0)

    assert len(rec.calls) == 1
    assert sleep_calls == []
    assert "failed after 1 attempts (0 retries)" in str(exc_info.value)


# ---------------------------------------------------------------------------
# Response parsing / truncation / redaction
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "response_kind",
    [
        "non_json",
        "non_object",
        "missing_choices",
        "empty_choices",
        "missing_message",
        "missing_content",
        "non_string_content",
    ],
)
def test_response_parsing_errors_raise_llm_error_without_leaking_body(
    llm_env, monkeypatch, response_kind
):
    monkeypatch.setenv("DEEPSEEK_API_KEY", "sk-deepseek-1234567890")
    raw_body = "<html>SECRET_RAW_RESPONSE_BODY</html>"
    if response_kind == "non_json":
        response = _response(200, text=raw_body)
    elif response_kind == "non_object":
        response = _response(200, json_data=["not", "an", "object"])
    elif response_kind == "missing_choices":
        response = _response(200, json_data={})
    elif response_kind == "empty_choices":
        response = _response(200, json_data={"choices": []})
    elif response_kind == "missing_message":
        response = _response(200, json_data={"choices": [{}]})
    elif response_kind == "missing_content":
        response = _response(200, json_data={"choices": [{"message": {}}]})
    else:
        response = _response(
            200,
            json_data={"choices": [{"message": {"content": 123}}]},
        )
    rec = _PostRecorder([response])
    monkeypatch.setattr(llm_client.httpx, "post", rec)

    with pytest.raises(llm_client.LLMError) as exc_info:
        llm_client.call_llm("hi")

    message = str(exc_info.value)
    assert "LLM API 响应" in message
    assert "SECRET_RAW_RESPONSE_BODY" not in message
    assert len(rec.calls) == 1


def test_response_long_content_truncated_with_warning(llm_env, monkeypatch, caplog):
    monkeypatch.setenv("DEEPSEEK_API_KEY", "sk-deepseek-1234567890")
    rec = _PostRecorder([_ok_response("a" * 50001)])
    monkeypatch.setattr(llm_client.httpx, "post", rec)

    with caplog.at_level("WARNING", logger="memory_engine.llm_client"):
        result = llm_client.call_llm("hi")

    assert len(result) == 50000
    assert any(
        "truncated from 50001 to 50000" in record.getMessage()
        for record in caplog.records
    )


def test_error_body_and_retry_log_are_redacted(llm_env, monkeypatch, caplog, sleep_calls):
    monkeypatch.setenv("DEEPSEEK_API_KEY", "sk-deepseek-1234567890")
    monkeypatch.setattr(llm_client.random, "uniform", lambda _a, _b: 0.0)
    sk_secret = "sk-" + "A" * 24
    api_secret = "B" * 24

    rec = _PostRecorder(
        [
            _response(500, text=f"upstream failure Bearer {sk_secret}"),
            _ok_response("recovered"),
        ]
    )
    monkeypatch.setattr(llm_client.httpx, "post", rec)
    with caplog.at_level("WARNING", logger="memory_engine.llm_client"):
        assert llm_client.call_llm("hi", max_retries=2, retry_delay=0.1) == "recovered"
    logs = "\n".join(record.getMessage() for record in caplog.records)
    assert sk_secret not in logs

    rec2 = _PostRecorder(
        [
            _response(
                400,
                text=f'bad request api_key={api_secret} Bearer {sk_secret}',
            )
        ]
    )
    monkeypatch.setattr(llm_client.httpx, "post", rec2)
    with pytest.raises(llm_client.LLMError) as exc_info:
        llm_client.call_llm("hi")

    message = str(exc_info.value)
    assert sk_secret not in message
    assert api_secret not in message
    assert "***REDACTED***" in message
