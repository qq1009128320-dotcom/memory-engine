"""
Shared LLM client — used by run_extraction.py and summary_tree.py.

Supports any OpenAI-compatible Chat Completions endpoint (DeepSeek, OpenAI,
DashScope, Moonshot, Zhipu, SiliconFlow, or custom OpenAI-compatible).
Configuration is resolved dynamically on each call via config.get_llm_settings().

Eliminates duplicated call_llm() functions.

P2-5 修复: 添加自动重试机制，指数退避。
P1-⑩ 修复: 添加 Jitter（随机抖动）避免惊群效应。
P1-⑪ 修复: 限制响应体大小，防止内存爆炸。
"""
import logging
import random
import time

import httpx

from config import (
    LLM_PROVIDER_ENV_KEYS,
    LLMSettings,
    get_llm_settings,
    normalize_llm_endpoint,
    validate_llm_settings,
)
from log_utils import redact_sensitive

logger = logging.getLogger("memory_engine.llm_client")

# P1-⑪: 响应体最大长度限制（防止超大响应占用过多内存）
_MAX_RESPONSE_LENGTH = 50000


class LLMError(RuntimeError):
    """Raised when LLM API call fails."""

    pass


def _missing_api_key_message(provider: str) -> str:
    if provider == "deepseek":
        return (
            "DEEPSEEK_API_KEY 未设置（也可使用 LLM_API_KEY 或 LLM 配置文件 api_key）；"
            "请检查 .env 文件"
        )
    env_keys = LLM_PROVIDER_ENV_KEYS.get(provider, ())
    hints = " / ".join((*env_keys, "LLM_API_KEY"))
    return f"{hints} 未设置（provider={provider}）；请检查 .env 文件或 LLM 配置文件 api_key"


def _redacted_text(text: str | None, limit: int | None = None) -> str:
    redacted = redact_sensitive(text or "")
    if limit is not None:
        return redacted[:limit]
    return redacted


def _response_body_summary(response: httpx.Response, limit: int) -> str:
    try:
        raw_text = response.text or ""
    except Exception:
        raw_text = ""
    return _redacted_text(raw_text, limit)


def _extract_message_content(data: object) -> str:
    if not isinstance(data, dict):
        raise LLMError("LLM API 响应格式错误: 顶层 JSON 不是对象")
    choices = data.get("choices")
    if not isinstance(choices, list) or not choices:
        raise LLMError("LLM API 响应格式错误: 缺少 choices")
    first_choice = choices[0]
    if not isinstance(first_choice, dict):
        raise LLMError("LLM API 响应格式错误: choices[0] 不是对象")
    message = first_choice.get("message")
    if not isinstance(message, dict):
        raise LLMError("LLM API 响应格式错误: 缺少 message")
    if "content" not in message:
        raise LLMError("LLM API 响应格式错误: 缺少 message.content")
    content = message.get("content")
    if not isinstance(content, str):
        raise LLMError("LLM API 响应格式错误: message.content 不是字符串")
    return content.strip()


def call_llm(
    prompt: str,
    *,
    system_prompt: str = "你是一个精确的AI助手。",
    model: str | None = None,
    max_tokens: int | None = None,
    temperature: float = 0.3,
    timeout: int | float | None = None,
    max_retries: int | None = None,
    retry_delay: float | None = None,
    max_response_length: int = _MAX_RESPONSE_LENGTH,
) -> str:
    """Call configured OpenAI-compatible Chat Completions API and return response text.

    Configuration is resolved on each call via config.get_llm_settings();
    explicit arguments override the resolved settings (using ``is not None``).

    Args:
        prompt: User prompt
        system_prompt: System role instruction
        model: Override resolved settings model
        max_tokens: Override resolved settings max_tokens
        temperature: Sampling temperature (0-1)
        timeout: Override resolved settings timeout in seconds
        max_retries: Override resolved settings retry count after the first attempt
            (0 means a single request with no retries)
        retry_delay: Override resolved settings base retry delay in seconds
        max_response_length: Maximum response length in characters (default 50000)

    Returns:
        LLM response text (truncated if exceeds max_response_length)

    Raises:
        LLMError: If configuration is missing/invalid or API call fails
    """
    settings = get_llm_settings()

    if not settings.api_key:
        raise LLMError(_missing_api_key_message(settings.provider))

    selected_model = model if model is not None else settings.model
    if not selected_model:
        raise LLMError(
            f"LLM_MODEL 未设置：provider={settings.provider} 需要显式配置模型"
            "（环境变量 LLM_MODEL、JSON model 或调用参数 model）"
        )

    selected_max_tokens = max_tokens if max_tokens is not None else settings.max_tokens
    selected_timeout = timeout if timeout is not None else settings.timeout
    selected_max_retries = max_retries if max_retries is not None else settings.max_retries
    selected_retry_delay = retry_delay if retry_delay is not None else settings.retry_delay

    # 合并显式参数后统一校验；任何非法/越界值在发起 HTTP/重试前转为 LLMError
    effective_settings = LLMSettings(
        provider=settings.provider,
        base_url=settings.base_url,
        endpoint=settings.endpoint,
        api_key=settings.api_key,
        model=selected_model,
        timeout=selected_timeout,
        max_tokens=selected_max_tokens,
        max_retries=selected_max_retries,
        retry_delay=selected_retry_delay,
    )
    parameter_errors = validate_llm_settings(effective_settings)
    if parameter_errors:
        raise LLMError("LLM 参数无效: " + "；".join(parameter_errors))

    try:
        endpoint = normalize_llm_endpoint(settings.base_url, settings.endpoint)
    except ValueError as exc:
        raise LLMError(
            f"LLM endpoint 配置无效（provider={settings.provider}）: {exc}"
        ) from exc

    retries = int(selected_max_retries)
    attempts = 1 + retries
    retry_base_delay = float(selected_retry_delay)
    headers = {
        "Authorization": f"Bearer {settings.api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": selected_model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt},
        ],
        "temperature": temperature,
        "max_tokens": int(selected_max_tokens),
    }

    last_exc: Exception | None = None
    for attempt in range(attempts):
        try:
            response = httpx.post(
                endpoint,
                headers=headers,
                json=payload,
                timeout=selected_timeout,
            )
            response.raise_for_status()
            try:
                data = response.json()
            except Exception as exc:
                raise LLMError(
                    f"LLM API 响应不是合法 JSON（{type(exc).__name__}）"
                ) from exc
            content = _extract_message_content(data)
            # P1-⑪: 限制响应长度
            if len(content) > max_response_length:
                logger.warning(
                    "LLM response truncated from %d to %d chars",
                    len(content),
                    max_response_length,
                )
                content = content[:max_response_length]
            return content
        except LLMError:
            raise
        except httpx.HTTPStatusError as e:
            last_exc = e
            status_code = e.response.status_code
            # 5xx 与 429 可重试，其他 4xx 立即失败
            if status_code == 429 or status_code >= 500:
                if attempt < attempts - 1:
                    # P1-⑩ 修复: 添加 Jitter（随机抖动 0-1s）避免惊群效应
                    jitter = random.uniform(0, 1)
                    delay = retry_base_delay * (2 ** attempt) + jitter
                    body_summary = _response_body_summary(e.response, 100)
                    logger.warning(
                        "LLM API HTTP %d, retry %d/%d in %.1fs: %s",
                        status_code,
                        attempt + 1,
                        retries,
                        delay,
                        body_summary or _redacted_text(str(e)),
                    )
                    time.sleep(delay)
                continue
            body_summary = _response_body_summary(e.response, 200)
            raise LLMError(
                f"LLM API HTTP {status_code}: "
                f"{body_summary or _redacted_text(str(e))}"
            ) from e
        except httpx.RequestError as e:
            last_exc = e
            if attempt < attempts - 1:
                # P1-⑩ 修复: 添加 Jitter
                jitter = random.uniform(0, 1)
                delay = retry_base_delay * (2 ** attempt) + jitter
                logger.warning(
                    "LLM API request failed, retry %d/%d in %.1fs: %s",
                    attempt + 1,
                    retries,
                    delay,
                    _redacted_text(str(e)),
                )
                time.sleep(delay)
            continue

    raise LLMError(
        f"LLM API call failed after {attempts} attempts ({retries} retries): "
        f"{_redacted_text(str(last_exc))}"
    ) from last_exc
