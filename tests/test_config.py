"""
Tests for config.py — configuration loading and validation.
"""

import json
import os

# Ensure project root is importable
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


class TestDefaultValues:
    """Test that default config values are loaded correctly."""

    def test_default_db_path(self, monkeypatch):
        """Default DB_PATH should be memory.db in project root."""
        # Remove env override
        monkeypatch.delenv("MEMORY_DB_PATH", raising=False)
        monkeypatch.delenv("DEEPSEEK_API_KEY", raising=False)

        import importlib

        import config
        importlib.reload(config)

        assert config.DB_PATH.name == "memory.db"

    def test_default_faiss_index_path(self, monkeypatch):
        """Default FAISS_INDEX_PATH should be faiss.index in project root."""
        monkeypatch.delenv("FAISS_INDEX_PATH", raising=False)
        monkeypatch.delenv("DEEPSEEK_API_KEY", raising=False)

        import importlib

        import config
        importlib.reload(config)

        assert config.FAISS_INDEX_PATH.name == "faiss.index"

    def test_default_llm_model(self, monkeypatch):
        """Default LLM model is deepseek-chat."""
        monkeypatch.delenv("LLM_MODEL", raising=False)
        monkeypatch.delenv("DEEPSEEK_API_KEY", raising=False)

        import importlib

        import config
        importlib.reload(config)

        assert config.LLM_MODEL == "deepseek-chat"

    def test_default_max_memory_rows(self, monkeypatch):
        """Default MAX_MEMORY_ROWS is 100."""
        monkeypatch.delenv("MAX_MEMORY_ROWS", raising=False)
        monkeypatch.delenv("DEEPSEEK_API_KEY", raising=False)

        import importlib

        import config
        importlib.reload(config)

        assert config.MAX_MEMORY_ROWS == 100

    def test_default_llm_timeout(self, monkeypatch):
        """Default LLM_TIMEOUT is 30."""
        monkeypatch.delenv("LLM_TIMEOUT", raising=False)
        monkeypatch.delenv("DEEPSEEK_API_KEY", raising=False)

        import importlib

        import config
        importlib.reload(config)

        assert 10 <= config.LLM_TIMEOUT <= 120  # Reasonable timeout range

    def test_default_mcp_server_name(self, monkeypatch):
        """Default MCP server name."""
        monkeypatch.delenv("MCP_SERVER_NAME", raising=False)
        monkeypatch.delenv("DEEPSEEK_API_KEY", raising=False)

        import importlib

        import config
        importlib.reload(config)

        assert config.MCP_SERVER_NAME == "Memory Engine"


class TestEnvOverride:
    """Test that environment variables override defaults."""

    def test_env_overrides_db_path(self, monkeypatch):
        """MEMORY_DB_PATH env var should override default."""
        monkeypatch.setenv("MEMORY_DB_PATH", "/custom/path/mydb.db")
        monkeypatch.setenv("DEEPSEEK_API_KEY", "test-key")

        import importlib

        import config
        importlib.reload(config)

        # Path 在不同平台会归一化分隔符（Windows 为 \），按 Path 语义比较
        assert config.DB_PATH == Path("/custom/path/mydb.db")

    def test_env_overrides_llm_model(self, monkeypatch):
        """LLM_MODEL env var should override default."""
        monkeypatch.setenv("LLM_MODEL", "deepseek-v3")
        monkeypatch.setenv("DEEPSEEK_API_KEY", "test-key")

        import importlib

        import config
        importlib.reload(config)

        assert config.LLM_MODEL == "deepseek-v3"

    def test_env_overrides_max_rows(self, monkeypatch):
        """MAX_MEMORY_ROWS env var should override default."""
        monkeypatch.setenv("MAX_MEMORY_ROWS", "50")
        monkeypatch.setenv("DEEPSEEK_API_KEY", "test-key")

        import importlib

        import config
        importlib.reload(config)

        assert config.MAX_MEMORY_ROWS == 50

    def test_env_overrides_faiss_index_path(self, monkeypatch):
        """FAISS_INDEX_PATH env var should override."""
        monkeypatch.setenv("FAISS_INDEX_PATH", "/custom/path/test.index")
        monkeypatch.setenv("DEEPSEEK_API_KEY", "test-key")

        import importlib

        import config
        importlib.reload(config)

        # Path 在不同平台会归一化分隔符（Windows 为 \），按 Path 语义比较
        assert config.FAISS_INDEX_PATH == Path("/custom/path/test.index")

    def test_env_overrides_llm_base_url(self, monkeypatch):
        """DEEPSEEK_BASE_URL env var should override."""
        monkeypatch.setenv("DEEPSEEK_BASE_URL", "https://custom.api.com")
        monkeypatch.setenv("DEEPSEEK_API_KEY", "test-key")

        import importlib

        import config
        importlib.reload(config)

        assert config.LLM_BASE_URL == "https://custom.api.com"


class TestCheckConfig:
    """Test configuration validation."""

    def test_missing_api_key_detected(self, monkeypatch):
        """check_config should report missing DEEPSEEK_API_KEY."""
        monkeypatch.setenv("DEEPSEEK_API_KEY", "")
        monkeypatch.setenv("SKIP_API_KEY_CHECK", "")  # Ensure check is not skipped

        import importlib

        import config
        # Patch load_dotenv to prevent .env from overriding the empty API key
        with patch.object(config, 'load_dotenv'):
            importlib.reload(config)

        missing = config.check_config()
        assert len(missing) >= 1
        assert any("DEEPSEEK_API_KEY" in m for m in missing)

    def test_api_key_present_no_missing(self, monkeypatch):
        """check_config should return empty when key is set."""
        monkeypatch.setenv("DEEPSEEK_API_KEY", "sk-test-key-123")

        import importlib

        import config
        importlib.reload(config)

        missing = config.check_config()
        assert missing == []

    def test_api_key_not_set_at_all(self, monkeypatch):
        """When DEEPSEEK_API_KEY is not set, check_config reports missing.

        P3-⑧ 修复: 直接检查 check_config 的 API key 检测逻辑。
        """
        import config
        # 临时清空 LLM_API_KEY 和 SKIP_API_KEY_CHECK
        original_key = config.LLM_API_KEY
        original_skip = os.getenv("SKIP_API_KEY_CHECK")
        config.LLM_API_KEY = ""
        monkeypatch.delenv("SKIP_API_KEY_CHECK", raising=False)
        try:
            missing = config.check_config()
            assert len(missing) >= 1, "Expected missing API key to be detected"
            assert any("DEEPSEEK_API_KEY" in m for m in missing)
        finally:
            config.LLM_API_KEY = original_key
            if original_skip:
                monkeypatch.setenv("SKIP_API_KEY_CHECK", original_skip)


class TestDataDirAndMarketConfig:
    """数据目录解析、新配置项与旧布局兼容（隔离 reload，测试后恢复全局状态）。"""

    def test_memory_home_overrides_all_default_paths(self, monkeypatch, tmp_path):
        import importlib

        import dotenv

        import config
        home = tmp_path / "memory-home"
        try:
            with monkeypatch.context() as m:
                m.setattr(dotenv, "load_dotenv", lambda *a, **k: False)
                m.setenv("MEMORY_HOME", f"  {home}  ")
                for var in (
                    "ENTERPRISE_MEMORY_DB",
                    "MEMORY_DB_PATH",
                    "FAISS_INDEX_PATH",
                    "MEMORY_PID_FILE",
                    "PID_FILE",
                ):
                    m.delenv(var, raising=False)
                importlib.reload(config)
                assert config.MEMORY_HOME == str(home)
                assert config.DATA_DIR == home
                assert config.DB_PATH == home / "memory.db"
                assert config.FAISS_INDEX_PATH == home / "faiss.index"
                assert config.PID_FILE == home / ".memory_server.pid"
                assert config.METRICS_PATH == home / ".metrics.json"
        finally:
            importlib.reload(config)

    def test_pid_file_memory_pid_file_takes_priority_over_pid_file(self, monkeypatch, tmp_path):
        import importlib

        import dotenv

        import config
        primary = tmp_path / "primary.pid"
        alias = tmp_path / "alias.pid"
        try:
            with monkeypatch.context() as m:
                m.setattr(dotenv, "load_dotenv", lambda *a, **k: False)
                m.setenv("MEMORY_HOME", str(tmp_path / "home"))
                m.setenv("MEMORY_PID_FILE", str(primary))
                m.setenv("PID_FILE", str(alias))
                importlib.reload(config)
                assert config.PID_FILE == primary
        finally:
            importlib.reload(config)

    def test_pid_file_alias_env_var_works_when_memory_pid_file_unset(
        self, monkeypatch, tmp_path
    ):
        import importlib

        import dotenv

        import config
        alias = tmp_path / "alias.pid"
        try:
            with monkeypatch.context() as m:
                m.setattr(dotenv, "load_dotenv", lambda *a, **k: False)
                m.setenv("MEMORY_HOME", str(tmp_path / "home"))
                m.delenv("MEMORY_PID_FILE", raising=False)
                m.setenv("PID_FILE", str(alias))
                importlib.reload(config)
                assert config.PID_FILE == alias
        finally:
            importlib.reload(config)

    def test_pid_file_defaults_to_data_dir_when_both_envs_unset(
        self, monkeypatch, tmp_path
    ):
        import importlib

        import dotenv

        import config
        home = tmp_path / "home"
        try:
            with monkeypatch.context() as m:
                m.setattr(dotenv, "load_dotenv", lambda *a, **k: False)
                m.setenv("MEMORY_HOME", str(home))
                m.delenv("MEMORY_PID_FILE", raising=False)
                m.delenv("PID_FILE", raising=False)
                importlib.reload(config)
                assert config.PID_FILE == home / ".memory_server.pid"
        finally:
            importlib.reload(config)

    def test_pid_file_relative_path_kept_as_relative(self, monkeypatch, tmp_path):
        import importlib

        import dotenv

        import config
        try:
            with monkeypatch.context() as m:
                m.setattr(dotenv, "load_dotenv", lambda *a, **k: False)
                m.setenv("MEMORY_HOME", str(tmp_path / "home"))
                m.delenv("MEMORY_PID_FILE", raising=False)
                m.setenv("PID_FILE", "relative.pid")
                importlib.reload(config)
                assert config.PID_FILE == Path("relative.pid")
                assert not config.PID_FILE.is_absolute()
        finally:
            importlib.reload(config)

    def test_default_data_dir_keeps_legacy_root_layout(self, monkeypatch):
        import importlib

        import dotenv

        import config
        if not (config.ROOT / "schema.sql").exists():
            pytest.skip("repo checkout layout without schema.sql")
        try:
            with monkeypatch.context() as m:
                m.setattr(dotenv, "load_dotenv", lambda *a, **k: False)
                m.delenv("MEMORY_HOME", raising=False)
                for var in (
                    "ENTERPRISE_MEMORY_DB",
                    "MEMORY_DB_PATH",
                    "FAISS_INDEX_PATH",
                    "MEMORY_PID_FILE",
                    "PID_FILE",
                ):
                    m.delenv(var, raising=False)
                importlib.reload(config)
                assert config.DATA_DIR == config.ROOT
                assert config.DB_PATH == config.ROOT / "memory.db"
                assert config.FAISS_INDEX_PATH == config.ROOT / "faiss.index"
                assert config.PID_FILE == config.ROOT / ".memory_server.pid"
                assert config.METRICS_PATH == config.ROOT / ".metrics.json"
        finally:
            importlib.reload(config)

    def test_resolve_data_dir_helper_fallback_when_no_schema_sql(self, tmp_path):
        import config
        legacy_root = tmp_path / "legacy"
        legacy_root.mkdir()
        (legacy_root / "schema.sql").write_text("-- schema", encoding="utf-8")
        env = {
            "LOCALAPPDATA": str(tmp_path / "localappdata"),
            "XDG_DATA_HOME": str(tmp_path / "xdg"),
        }
        assert config._resolve_data_dir(legacy_root, env) == legacy_root

        modern_root = tmp_path / "site-packages"
        modern_root.mkdir()
        result = config._resolve_data_dir(modern_root, env)
        if os.name == "nt":
            assert result == Path(env["LOCALAPPDATA"]) / "memory-engine"
        elif sys.platform == "darwin":
            assert result == Path.home() / "Library" / "Application Support" / "memory-engine"
        else:
            assert result == Path(env["XDG_DATA_HOME"]) / "memory-engine"

    def test_resolve_data_dir_explicit_memory_home(self, tmp_path):
        import config
        env = {"MEMORY_HOME": f" {tmp_path / 'custom'} "}
        assert config._resolve_data_dir(tmp_path, env) == tmp_path / "custom"

    @pytest.mark.parametrize(
        ("value", "expected"),
        [
            ("1", True),
            ("true", True),
            ("TRUE", True),
            (" yes ", True),
            ("on", True),
            ("0", False),
            ("false", False),
            ("off", False),
            ("no", False),
            ("", False),
        ],
    )
    def test_env_flag_parsing(self, value, expected):
        import config
        assert config._env_flag("EMBEDDING_LOCAL_ONLY", env={"EMBEDDING_LOCAL_ONLY": value}) is expected

    def test_env_flag_missing_uses_default(self):
        import config
        assert config._env_flag("EMBEDDING_LOCAL_ONLY", env={}) is False
        assert config._env_flag("EMBEDDING_LOCAL_ONLY", default=True, env={}) is True

    def test_embedding_local_only_and_transport_reload(self, monkeypatch):
        import importlib

        import dotenv

        import config
        try:
            with monkeypatch.context() as m:
                m.setattr(dotenv, "load_dotenv", lambda *a, **k: False)
                m.delenv("EMBEDDING_LOCAL_ONLY", raising=False)
                m.delenv("MCP_TRANSPORT", raising=False)
                importlib.reload(config)
                assert config.EMBEDDING_LOCAL_ONLY is False
                assert config.MCP_TRANSPORT == "http"

                m.setenv("EMBEDDING_LOCAL_ONLY", "Yes")
                m.setenv("MCP_TRANSPORT", "  STDIO ")
                importlib.reload(config)
                assert config.EMBEDDING_LOCAL_ONLY is True
                assert config.MCP_TRANSPORT == "stdio"

                m.delenv("MCP_TRANSPORT", raising=False)
                m.setenv("MCP_TRANSPORT", "")
                importlib.reload(config)
                assert config.MCP_TRANSPORT == "http"
        finally:
            importlib.reload(config)

    def test_load_env_file_respects_existing_env_and_skips_missing(self, tmp_path):
        import config

        env_file = tmp_path / ".env"
        env_file.write_text(
            "MEMORY_ENGINE_TEST_FLAG=from-file\nMEMORY_ENGINE_TEST_NEW=new-value\n",
            encoding="utf-8",
        )
        keys = ("MEMORY_ENGINE_TEST_FLAG", "MEMORY_ENGINE_TEST_NEW")
        old = {key: os.environ.get(key) for key in keys}
        os.environ["MEMORY_ENGINE_TEST_FLAG"] = "from-env"
        os.environ.pop("MEMORY_ENGINE_TEST_NEW", None)
        try:
            assert config._load_env_file(env_file) is True
            assert os.environ["MEMORY_ENGINE_TEST_FLAG"] == "from-env"
            assert os.environ["MEMORY_ENGINE_TEST_NEW"] == "new-value"
            assert config._load_env_file(tmp_path / "missing.env") is False
        finally:
            for key, value in old.items():
                if value is None:
                    os.environ.pop(key, None)
                else:
                    os.environ[key] = value

    def test_env_loading_order_cwd_then_data_dir(self, monkeypatch, tmp_path):
        import importlib

        import dotenv

        import config

        cwd_dir = tmp_path / "work"
        cwd_dir.mkdir()
        home = tmp_path / "memory-home"
        home.mkdir()
        (cwd_dir / ".env").write_text("MEMORY_HOME=placeholder\n", encoding="utf-8")
        (home / ".env").write_text("LOG_LEVEL=DEBUG\n", encoding="utf-8")
        saved = {key: os.environ.get(key) for key in ("MEMORY_HOME", "LOG_LEVEL")}
        recorded: list[tuple[Path, bool]] = []

        def fake_load_dotenv(dotenv_path=None, override=False, **kwargs):
            path = Path(dotenv_path).resolve()
            recorded.append((path, override))
            if path == (cwd_dir / ".env").resolve():
                os.environ["MEMORY_HOME"] = str(home)
            elif path == (home / ".env").resolve():
                os.environ["LOG_LEVEL"] = "DEBUG"
            return True

        try:
            with monkeypatch.context() as m:
                m.chdir(cwd_dir)
                m.setattr(dotenv, "load_dotenv", fake_load_dotenv)
                m.delenv("MEMORY_HOME", raising=False)
                m.delenv("LOG_LEVEL", raising=False)
                for var in (
                    "ENTERPRISE_MEMORY_DB",
                    "MEMORY_DB_PATH",
                    "FAISS_INDEX_PATH",
                    "MEMORY_PID_FILE",
                    "PID_FILE",
                ):
                    m.delenv(var, raising=False)
                importlib.reload(config)
                assert config.DATA_DIR == home
                assert config.LOG_LEVEL == "DEBUG"
                expected = []
                for candidate in (cwd_dir / ".env", config.ROOT / ".env", home / ".env"):
                    resolved = candidate.resolve()
                    if resolved.is_file() and resolved not in expected:
                        expected.append(resolved)
                assert [path for path, _ in recorded] == expected
                assert all(override is False for _, override in recorded)
                assert config.LOADED_ENV_FILES == expected
        finally:
            for key, value in saved.items():
                if value is None:
                    os.environ.pop(key, None)
                else:
                    os.environ[key] = value
            importlib.reload(config)

    @pytest.mark.skipif(
        os.name == "nt", reason="POSIX .env permission bits are not available on Windows"
    )
    def test_check_config_checks_all_loaded_env_files_permissions(self, monkeypatch, tmp_path):
        import importlib

        import dotenv

        import config

        cwd_dir = tmp_path / "work"
        cwd_dir.mkdir()
        home = tmp_path / "memory-home"
        home.mkdir()
        cwd_env = (cwd_dir / ".env").resolve()
        data_env = (home / ".env").resolve()
        cwd_env.write_text("MEMORY_HOME=placeholder\n", encoding="utf-8")
        data_env.write_text("LOG_LEVEL=DEBUG\n", encoding="utf-8")
        os.chmod(cwd_env, 0o600)
        os.chmod(data_env, 0o600)
        try:
            with monkeypatch.context() as m:
                m.chdir(cwd_dir)
                m.setattr(dotenv, "load_dotenv", lambda *a, **k: False)
                m.setenv("MEMORY_HOME", str(home))
                m.setenv("DEEPSEEK_API_KEY", "sk-test-key-123")
                m.delenv("SKIP_API_KEY_CHECK", raising=False)
                importlib.reload(config)

                expected_loaded = []
                for candidate in (cwd_env, (config.ROOT / ".env").resolve(), data_env):
                    if candidate.is_file() and candidate not in expected_loaded:
                        expected_loaded.append(candidate)
                assert config.LOADED_ENV_FILES == expected_loaded
                assert cwd_env in config.LOADED_ENV_FILES
                assert data_env in config.LOADED_ENV_FILES

                problems = config.check_config()
                assert not any(".env 文件权限过宽" in p for p in problems)

                os.chmod(cwd_env, 0o644)
                os.chmod(data_env, 0o644)
                problems = config.check_config()
                perm_problems = [p for p in problems if ".env 文件权限过宽" in p]
                cwd_problems = [p for p in perm_problems if str(cwd_env) in p]
                data_problems = [p for p in perm_problems if str(data_env) in p]
                assert len(cwd_problems) == 1
                assert len(data_problems) == 1
                assert len(config.LOADED_ENV_FILES) == len(set(config.LOADED_ENV_FILES))
                assert all(
                    any(str(env_path) in p for env_path in expected_loaded)
                    for p in perm_problems
                )
        finally:
            os.chmod(cwd_env, 0o600)
            os.chmod(data_env, 0o600)
            importlib.reload(config)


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
def llm_settings_env(monkeypatch, tmp_path):
    """清理 LLM 相关环境变量并隔离默认 DATA_DIR/llm-config.json。"""
    import config

    for name in _LLM_ENV_VARS:
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setattr(config, "DATA_DIR", tmp_path / "data")
    return tmp_path


class TestUnifiedLLMSettings:
    """统一 LLM 配置：provider 预设、兼容变量、优先级与动态解析。"""

    def test_defaults_with_legacy_deepseek_key(self, llm_settings_env, monkeypatch):
        import config

        monkeypatch.setenv("DEEPSEEK_API_KEY", "legacy-key")
        settings = config.get_llm_settings()

        assert settings.provider == "deepseek"
        assert settings.base_url == "https://api.deepseek.com"
        assert settings.endpoint == ""
        assert settings.api_key == "legacy-key"
        assert settings.model == "deepseek-chat"
        assert settings.timeout == 30
        assert settings.max_tokens == 2048
        assert settings.max_retries == 3
        assert settings.retry_delay == 1.0

    @pytest.mark.parametrize(
        ("raw_provider", "canonical", "base_url", "model"),
        [
            ("openai", "openai", "https://api.openai.com/v1", "gpt-4o-mini"),
            (
                "DashScope",
                "dashscope",
                "https://dashscope.aliyuncs.com/compatible-mode/v1",
                "qwen-plus",
            ),
            (
                "qwen",
                "dashscope",
                "https://dashscope.aliyuncs.com/compatible-mode/v1",
                "qwen-plus",
            ),
            ("moonshot", "moonshot", "https://api.moonshot.cn/v1", "moonshot-v1-8k"),
            ("kimi", "moonshot", "https://api.moonshot.cn/v1", "moonshot-v1-8k"),
            (
                "zhipu",
                "zhipu",
                "https://open.bigmodel.cn/api/paas/v4",
                "glm-4-flash",
            ),
            (
                "glm",
                "zhipu",
                "https://open.bigmodel.cn/api/paas/v4",
                "glm-4-flash",
            ),
            ("siliconflow", "siliconflow", "https://api.siliconflow.cn/v1", ""),
            ("custom", "openai-compatible", "", ""),
            ("compatible", "openai-compatible", "", ""),
            ("openai-compatible", "openai-compatible", "", ""),
            ("unknown-provider", "openai-compatible", "", ""),
        ],
    )
    def test_provider_presets_and_aliases(
        self, llm_settings_env, monkeypatch, raw_provider, canonical, base_url, model
    ):
        import config

        monkeypatch.setenv("LLM_PROVIDER", raw_provider)
        settings = config.get_llm_settings()

        assert settings.provider == canonical
        assert settings.base_url == base_url
        assert settings.model == model

    def test_base_url_precedence_and_legacy_deepseek_scope(
        self, llm_settings_env, monkeypatch
    ):
        import config

        monkeypatch.setenv("DEEPSEEK_API_KEY", "legacy-key")
        monkeypatch.setenv("DEEPSEEK_BASE_URL", "https://legacy.example.com")
        assert config.get_llm_settings().base_url == "https://legacy.example.com"

        monkeypatch.setenv("LLM_BASE_URL", "https://new.example.com/v1")
        assert config.get_llm_settings().base_url == "https://new.example.com/v1"

        # 非 deepseek provider 不应被 DEEPSEEK_BASE_URL 污染
        monkeypatch.setenv("LLM_PROVIDER", "openai")
        monkeypatch.delenv("LLM_BASE_URL", raising=False)
        assert config.get_llm_settings().base_url == "https://api.openai.com/v1"

    def test_endpoint_env_and_json_resolution(self, llm_settings_env, monkeypatch):
        import config

        monkeypatch.setenv("DEEPSEEK_API_KEY", "k")
        monkeypatch.setenv("LLM_ENDPOINT", "https://direct.example.com/chat")
        assert config.get_llm_settings().endpoint == "https://direct.example.com/chat"

        monkeypatch.delenv("LLM_ENDPOINT")
        cfg_file = llm_settings_env / "endpoint.json"
        cfg_file.write_text(
            json.dumps({"endpoint": "https://json-endpoint.example.com/v1"}),
            encoding="utf-8",
        )
        monkeypatch.setenv("LLM_CONFIG_FILE", str(cfg_file))
        assert (
            config.get_llm_settings().endpoint
            == "https://json-endpoint.example.com/v1"
        )

    def test_api_key_priority_chain(self, llm_settings_env, monkeypatch):
        import config

        cfg_file = llm_settings_env / "api-key.json"
        cfg_file.write_text(
            json.dumps({"provider": "openai", "api_key": "json-api-key"}),
            encoding="utf-8",
        )
        monkeypatch.setenv("LLM_CONFIG_FILE", str(cfg_file))
        assert config.get_llm_settings().api_key == "json-api-key"

        monkeypatch.setenv("OPENAI_API_KEY", "provider-env-key")
        assert config.get_llm_settings().api_key == "provider-env-key"

        monkeypatch.setenv("LLM_API_KEY", "unified-env-key")
        assert config.get_llm_settings().api_key == "unified-env-key"

    def test_zhipu_api_key_aliases_priority(self, llm_settings_env, monkeypatch):
        import config

        monkeypatch.setenv("LLM_PROVIDER", "zhipu")
        monkeypatch.setenv("ZHIPU_API_KEY", "zhipu-fallback")
        assert config.get_llm_settings().api_key == "zhipu-fallback"

        monkeypatch.setenv("ZHIPUAI_API_KEY", "zhipu-primary")
        assert config.get_llm_settings().api_key == "zhipu-primary"

        monkeypatch.setenv("LLM_API_KEY", "unified-key")
        assert config.get_llm_settings().api_key == "unified-key"

    def test_get_llm_settings_is_dynamic(self, llm_settings_env, monkeypatch):
        import config

        monkeypatch.setenv("DEEPSEEK_API_KEY", "first-key")
        first = config.get_llm_settings()
        assert first.provider == "deepseek"
        assert first.model == "deepseek-chat"

        monkeypatch.setenv("LLM_PROVIDER", "openai")
        monkeypatch.setenv("LLM_MODEL", "gpt-custom")
        monkeypatch.setenv("LLM_API_KEY", "second-key")
        second = config.get_llm_settings()

        assert second.provider == "openai"
        assert second.model == "gpt-custom"
        assert second.api_key == "second-key"
        assert second.base_url == "https://api.openai.com/v1"
        # 之前的快照不受后续环境变化影响
        assert first.provider == "deepseek"
        assert first.api_key == "first-key"
        assert first.model == "deepseek-chat"

    def test_numeric_settings_parsing(self, llm_settings_env, monkeypatch):
        import config

        monkeypatch.setenv("LLM_TIMEOUT", "45")
        monkeypatch.setenv("LLM_MAX_TOKENS", "1024")
        monkeypatch.setenv("LLM_MAX_RETRIES", "5")
        monkeypatch.setenv("LLM_RETRY_DELAY", "2.5")
        settings = config.get_llm_settings()

        assert settings.timeout == 45
        assert settings.max_tokens == 1024
        assert settings.max_retries == 5
        assert settings.retry_delay == 2.5

    def test_non_numeric_settings_fallback_with_warning(
        self, llm_settings_env, monkeypatch, caplog
    ):
        import config

        monkeypatch.setenv("LLM_TIMEOUT", "not-a-number")
        monkeypatch.setenv("LLM_MAX_TOKENS", "bad-tokens")
        monkeypatch.setenv("LLM_MAX_RETRIES", "many")
        monkeypatch.setenv("LLM_RETRY_DELAY", "soon")
        with caplog.at_level("WARNING", logger="memory_engine.config"):
            settings = config.get_llm_settings()

        assert settings.timeout == 30
        assert settings.max_tokens == 2048
        assert settings.max_retries == 3
        assert settings.retry_delay == 1.0
        assert sum("配置无效" in r.getMessage() for r in caplog.records) >= 4

    def test_out_of_range_values_preserved_for_validate_config(
        self, llm_settings_env, monkeypatch
    ):
        import config

        monkeypatch.setenv("LLM_TIMEOUT", "1")
        monkeypatch.setenv("LLM_MAX_TOKENS", "0")
        monkeypatch.setenv("LLM_MAX_RETRIES", "11")
        monkeypatch.setenv("LLM_RETRY_DELAY", "61")
        settings = config.get_llm_settings()

        assert settings.timeout == 1
        assert settings.max_tokens == 0
        assert settings.max_retries == 11
        assert settings.retry_delay == 61.0

        monkeypatch.setattr(config, "LLM_TIMEOUT", settings.timeout)
        monkeypatch.setattr(config, "LLM_MAX_TOKENS", settings.max_tokens)
        monkeypatch.setattr(config, "LLM_MAX_RETRIES", settings.max_retries)
        monkeypatch.setattr(config, "LLM_RETRY_DELAY", settings.retry_delay)
        with pytest.raises(ValueError) as exc_info:
            config.validate_config()

        message = str(exc_info.value)
        assert "LLM_TIMEOUT 过小: 1s" in message
        assert "LLM_MAX_TOKENS" in message
        assert "LLM_MAX_RETRIES" in message
        assert "LLM_RETRY_DELAY" in message

    def test_validate_config_timeout_upper_bound(self, monkeypatch):
        import config

        monkeypatch.setattr(config, "LLM_TIMEOUT", 301)
        with pytest.raises(ValueError) as exc_info:
            config.validate_config()
        assert "LLM_TIMEOUT 过大: 301s" in str(exc_info.value)

    @pytest.mark.parametrize(
        "kwargs",
        [
            {},
            {"timeout": 5, "max_tokens": 1, "max_retries": 0, "retry_delay": 0},
            {"timeout": 300, "max_tokens": 65536, "max_retries": 10, "retry_delay": 60},
            {"timeout": 30, "max_tokens": 131072, "max_retries": 3, "retry_delay": 0.5},
        ],
    )
    def test_validate_llm_settings_accepts_valid_ranges(self, kwargs):
        import config

        settings = config.LLMSettings(**kwargs)
        assert config.validate_llm_settings(settings) == []

    @pytest.mark.parametrize(
        ("kwargs", "fragment"),
        [
            ({"timeout": 4.9}, "LLM_TIMEOUT 过小"),
            ({"timeout": 0}, "LLM_TIMEOUT 过小"),
            ({"timeout": 301}, "LLM_TIMEOUT 过大"),
            ({"timeout": float("nan")}, "LLM_TIMEOUT 无效"),
            ({"timeout": float("inf")}, "LLM_TIMEOUT 无效"),
            ({"timeout": "30"}, "LLM_TIMEOUT 无效"),
            ({"max_tokens": 0}, "LLM_MAX_TOKENS 无效"),
            ({"max_tokens": 131073}, "LLM_MAX_TOKENS 无效"),
            ({"max_tokens": 1.5}, "LLM_MAX_TOKENS 无效"),
            ({"max_tokens": True}, "LLM_MAX_TOKENS 无效"),
            ({"max_tokens": float("nan")}, "LLM_MAX_TOKENS 无效"),
            ({"max_retries": -1}, "LLM_MAX_RETRIES 无效"),
            ({"max_retries": 11}, "LLM_MAX_RETRIES 无效"),
            ({"max_retries": 2.5}, "LLM_MAX_RETRIES 无效"),
            ({"max_retries": False}, "LLM_MAX_RETRIES 无效"),
            ({"retry_delay": -0.1}, "LLM_RETRY_DELAY 无效"),
            ({"retry_delay": 60.1}, "LLM_RETRY_DELAY 无效"),
            ({"retry_delay": float("nan")}, "LLM_RETRY_DELAY 无效"),
            ({"retry_delay": float("inf")}, "LLM_RETRY_DELAY 无效"),
        ],
    )
    def test_validate_llm_settings_rejects_invalid_values(self, kwargs, fragment):
        import config

        errors = config.validate_llm_settings(config.LLMSettings(**kwargs))
        assert any(fragment in e for e in errors)

    def test_validate_config_separates_llm_and_core_errors(self, monkeypatch):
        import config

        monkeypatch.setattr(config, "LLM_TIMEOUT", 30)
        monkeypatch.setattr(config, "LLM_MAX_TOKENS", 0)
        monkeypatch.setattr(config, "LLM_MAX_RETRIES", 3)
        monkeypatch.setattr(config, "LLM_RETRY_DELAY", 1.0)
        monkeypatch.setattr(config, "MAX_CONCURRENT_REQUESTS", 50)
        monkeypatch.setattr(config, "MAX_CONTENT_LENGTH", 50000)

        with pytest.raises(config.ConfigValidationError) as exc_info:
            config.validate_config()
        exc = exc_info.value
        assert isinstance(exc, ValueError)
        assert exc.llm_errors and not exc.core_errors
        assert any("LLM_MAX_TOKENS" in e for e in exc.llm_errors)
        assert exc.errors == exc.llm_errors

        monkeypatch.setattr(config, "MAX_CONTENT_LENGTH", 10)
        with pytest.raises(config.ConfigValidationError) as exc_info:
            config.validate_config()
        exc = exc_info.value
        assert exc.llm_errors and exc.core_errors
        message = str(exc)
        assert "配置校验失败" in message
        assert "LLM_MAX_TOKENS" in message
        assert "MAX_CONTENT_LENGTH" in message

    def test_unknown_provider_warns_and_falls_back_to_openai_compatible(
        self, llm_settings_env, monkeypatch, caplog
    ):
        import config

        monkeypatch.setenv("LLM_PROVIDER", "some-unknown-provider")
        with caplog.at_level("WARNING", logger="memory_engine.config"):
            settings = config.get_llm_settings()

        assert settings.provider == "openai-compatible"
        messages = [record.getMessage() for record in caplog.records]
        assert any(
            "未知 LLM_PROVIDER" in m and "openai-compatible" in m for m in messages
        )

    def test_reload_with_invalid_numeric_env_falls_back_without_crashing(
        self, monkeypatch, caplog, tmp_path
    ):
        import importlib

        import dotenv

        import config

        try:
            with monkeypatch.context() as m:
                m.setattr(dotenv, "load_dotenv", lambda *a, **k: False)
                m.setenv("DEEPSEEK_API_KEY", "test-key")
                for name in _LLM_ENV_VARS:
                    if name != "DEEPSEEK_API_KEY":
                        m.delenv(name, raising=False)
                # N3: 隔离宿主环境与 <DATA_DIR>/llm-config.json，避免被开发者本机配置干扰
                m.setenv("MEMORY_HOME", str(tmp_path / "memory-home"))
                m.setenv("LLM_CONFIG_FILE", str(tmp_path / "missing-llm-config.json"))
                m.setenv("LLM_TIMEOUT", "not-a-number")
                m.setenv("LLM_MAX_TOKENS", "bad")
                m.setenv("LLM_MAX_RETRIES", "also-bad")
                m.setenv("LLM_RETRY_DELAY", "nope")
                caplog.clear()
                with caplog.at_level("WARNING", logger="memory_engine.config"):
                    importlib.reload(config)

                assert config.LLM_TIMEOUT == 30
                assert config.LLM_MAX_TOKENS == 2048
                assert config.LLM_MAX_RETRIES == 3
                assert config.LLM_RETRY_DELAY == 1.0
                assert config.LLM_MODEL == "deepseek-chat"
                assert sum("配置无效" in r.getMessage() for r in caplog.records) >= 4
        finally:
            importlib.reload(config)

    def test_check_config_default_provider_message_mentions_both_keys(self, monkeypatch):
        import config

        monkeypatch.setattr(config, "LLM_API_KEY", "")
        monkeypatch.setattr(config, "LLM_PROVIDER", "deepseek")
        monkeypatch.delenv("SKIP_API_KEY_CHECK", raising=False)

        problems = config.check_config()

        assert any("DEEPSEEK_API_KEY" in p and "LLM_API_KEY" in p for p in problems)

    def test_check_config_provider_specific_missing_key_message(
        self, monkeypatch, tmp_path
    ):
        import importlib

        import dotenv

        import config

        try:
            with monkeypatch.context() as m:
                m.setattr(dotenv, "load_dotenv", lambda *a, **k: False)
                m.setenv("LLM_PROVIDER", "openai")
                m.setenv("OPENAI_API_KEY", "")
                for name in (
                    "LLM_API_KEY",
                    "DEEPSEEK_API_KEY",
                    "SKIP_API_KEY_CHECK",
                    "LLM_CONFIG_FILE",
                ):
                    m.delenv(name, raising=False)
                # N3: 隔离宿主环境与 <DATA_DIR>/llm-config.json
                m.setenv("MEMORY_HOME", str(tmp_path / "memory-home"))
                m.setenv("LLM_CONFIG_FILE", str(tmp_path / "missing-llm-config.json"))
                importlib.reload(config)

                assert config.LLM_PROVIDER == "openai"
                assert config.LLM_API_KEY == ""
                problems = config.check_config()
                assert any(
                    "OPENAI_API_KEY" in p and "LLM_API_KEY" in p for p in problems
                )
        finally:
            importlib.reload(config)

    @pytest.mark.skipif(
        os.name == "nt", reason="POSIX permission bits are not available on Windows"
    )
    def test_check_config_warns_on_loose_llm_json_permissions(
        self, llm_settings_env, monkeypatch
    ):
        import config

        monkeypatch.setattr(config, "LLM_API_KEY", "sk-test-key")
        cfg_file = llm_settings_env / "private-llm.json"
        cfg_file.write_text(
            json.dumps({"provider": "openai", "api_key": "sk-json-secret"}),
            encoding="utf-8",
        )
        monkeypatch.setenv("LLM_CONFIG_FILE", str(cfg_file))
        os.chmod(cfg_file, 0o600)

        problems = config.check_config()
        assert not any("LLM 配置文件权限过宽" in p for p in problems)

        os.chmod(cfg_file, 0o644)
        problems = config.check_config()
        perm_problems = [p for p in problems if "LLM 配置文件权限过宽" in p]
        assert len(perm_problems) == 1
        assert str(cfg_file) in perm_problems[0]
        assert "chmod 600" in perm_problems[0]

    @pytest.mark.skipif(
        os.name == "nt", reason="POSIX permission bits are not available on Windows"
    )
    def test_check_config_warns_on_default_data_dir_llm_json_permissions(
        self, llm_settings_env, monkeypatch
    ):
        import config

        monkeypatch.setattr(config, "LLM_API_KEY", "sk-test-key")
        data_dir = config.DATA_DIR
        data_dir.mkdir(parents=True, exist_ok=True)
        cfg_file = data_dir / "llm-config.json"
        cfg_file.write_text(json.dumps({"api_key": "sk-json-secret"}), encoding="utf-8")
        os.chmod(cfg_file, 0o644)

        problems = config.check_config()
        assert any(
            "LLM 配置文件权限过宽" in p and str(cfg_file) in p for p in problems
        )

    @pytest.mark.skipif(
        os.name == "nt", reason="POSIX permission bits are not available on Windows"
    )
    def test_check_config_ignores_llm_json_without_api_key_or_missing(
        self, llm_settings_env, monkeypatch
    ):
        import config

        monkeypatch.setattr(config, "LLM_API_KEY", "sk-test-key")
        no_key = llm_settings_env / "no-key.json"
        no_key.write_text(
            json.dumps({"provider": "openai", "model": "gpt"}), encoding="utf-8"
        )
        os.chmod(no_key, 0o644)
        monkeypatch.setenv("LLM_CONFIG_FILE", str(no_key))
        assert not any("LLM 配置文件权限过宽" in p for p in config.check_config())

        missing = llm_settings_env / "missing-llm.json"
        monkeypatch.setenv("LLM_CONFIG_FILE", str(missing))
        assert not any("LLM 配置文件权限过宽" in p for p in config.check_config())

        empty_key = llm_settings_env / "empty-key.json"
        empty_key.write_text(json.dumps({"api_key": "  "}), encoding="utf-8")
        os.chmod(empty_key, 0o644)
        monkeypatch.setenv("LLM_CONFIG_FILE", str(empty_key))
        assert not any("LLM 配置文件权限过宽" in p for p in config.check_config())

    def test_dead_feishu_app_credentials_removed(self):
        import config

        assert not hasattr(config, "FEISHU_APP_ID")
        assert not hasattr(config, "FEISHU_APP_SECRET")


class TestLLMJsonConfigFile:
    """LLM JSON 配置文件加载、环境变量覆盖与安全回退。"""

    def test_explicit_config_file_and_env_override(
        self, llm_settings_env, monkeypatch
    ):
        import config

        cfg_file = llm_settings_env / "llm-config.json"
        cfg_file.write_text(
            json.dumps(
                {
                    "provider": "dashscope",
                    "base_url": "https://json.example.com/v1",
                    "endpoint": "",
                    "api_key": "json-key",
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

        settings = config.get_llm_settings()
        assert settings.provider == "dashscope"
        assert settings.base_url == "https://json.example.com/v1"
        assert settings.api_key == "json-key"
        assert settings.model == "qwen-json"
        assert settings.timeout == 45
        assert settings.max_tokens == 1024
        assert settings.max_retries == 2
        assert settings.retry_delay == 0.25

        monkeypatch.setenv("LLM_PROVIDER", "openai")
        monkeypatch.setenv("LLM_BASE_URL", "https://env.example.com/v1")
        monkeypatch.setenv("LLM_API_KEY", "env-key")
        monkeypatch.setenv("LLM_MODEL", "gpt-env")
        monkeypatch.setenv("LLM_TIMEOUT", "60")
        monkeypatch.setenv("LLM_MAX_TOKENS", "4096")
        monkeypatch.setenv("LLM_MAX_RETRIES", "5")
        monkeypatch.setenv("LLM_RETRY_DELAY", "2.5")

        overridden = config.get_llm_settings()
        assert overridden.provider == "openai"
        assert overridden.base_url == "https://env.example.com/v1"
        assert overridden.api_key == "env-key"
        assert overridden.model == "gpt-env"
        assert overridden.timeout == 60
        assert overridden.max_tokens == 4096
        assert overridden.max_retries == 5
        assert overridden.retry_delay == 2.5

    def test_default_data_dir_config_auto_loaded(self, llm_settings_env, monkeypatch):
        import config

        data_dir = llm_settings_env / "data"
        data_dir.mkdir(parents=True, exist_ok=True)
        (data_dir / "llm-config.json").write_text(
            json.dumps(
                {
                    "provider": "moonshot",
                    "model": "kimi-custom",
                    "timeout": 40,
                    "max_tokens": 512,
                }
            ),
            encoding="utf-8",
        )

        settings = config.get_llm_settings()
        assert settings.provider == "moonshot"
        assert settings.model == "kimi-custom"
        assert settings.timeout == 40
        assert settings.max_tokens == 512
        assert settings.base_url == "https://api.moonshot.cn/v1"

    def test_llm_config_file_expands_user(self, llm_settings_env, monkeypatch):
        import config

        home = llm_settings_env / "home"
        home.mkdir()
        (home / "cfg.json").write_text(
            json.dumps({"model": "from-home"}), encoding="utf-8"
        )
        monkeypatch.setenv("HOME", str(home))
        if os.name == "nt":
            monkeypatch.setenv("USERPROFILE", str(home))
        monkeypatch.setenv("LLM_CONFIG_FILE", "~/cfg.json")

        assert config.get_llm_settings().model == "from-home"

    def test_invalid_json_non_object_and_missing_file_fallback(
        self, llm_settings_env, monkeypatch, caplog
    ):
        import config

        monkeypatch.setenv("DEEPSEEK_API_KEY", "fallback-key")

        bad = llm_settings_env / "bad.json"
        bad.write_text("{not-json", encoding="utf-8")
        monkeypatch.setenv("LLM_CONFIG_FILE", str(bad))
        with caplog.at_level("WARNING", logger="memory_engine.config"):
            settings = config.get_llm_settings()
        assert settings.provider == "deepseek"
        assert settings.model == "deepseek-chat"
        assert settings.base_url == "https://api.deepseek.com"
        assert any("JSON" in r.getMessage() for r in caplog.records)

        caplog.clear()
        non_object = llm_settings_env / "list.json"
        non_object.write_text("[1, 2]", encoding="utf-8")
        monkeypatch.setenv("LLM_CONFIG_FILE", str(non_object))
        with caplog.at_level("WARNING", logger="memory_engine.config"):
            settings = config.get_llm_settings()
        assert settings.model == "deepseek-chat"
        assert any("JSON 对象" in r.getMessage() for r in caplog.records)

        caplog.clear()
        missing = llm_settings_env / "missing.json"
        monkeypatch.setenv("LLM_CONFIG_FILE", str(missing))
        with caplog.at_level("WARNING", logger="memory_engine.config"):
            settings = config.get_llm_settings()
        assert settings.provider == "deepseek"
        assert any("不存在" in r.getMessage() for r in caplog.records)

    def test_json_canonical_lowercase_keys_win_over_env_style_keys(
        self, llm_settings_env, monkeypatch
    ):
        import config

        cfg_file = llm_settings_env / "mixed.json"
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

        settings = config.get_llm_settings()
        assert settings.provider == "openai"
        assert settings.model == "gpt-upper"
        assert settings.timeout == 20
