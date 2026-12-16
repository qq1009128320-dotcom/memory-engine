# LLM JSON 配置示例

本目录提供 `run_extraction.py` / `summary_tree.py` 使用的大模型 JSON 配置示例（均不含真实密钥）。

## 使用方式

1. 复制任一示例到数据目录（默认自动加载 `<DATA_DIR>/llm-config.json`），或用环境变量指定路径：

   ```powershell
   # Windows PowerShell
   $env:LLM_CONFIG_FILE = "e:\path\to\llm-config.dashscope.json"
   ```

   ```bash
   # Linux / macOS
   export LLM_CONFIG_FILE="~/llm-config.dashscope.json"
   ```

2. 通过环境变量或 `.env` 提供 API Key（示例中省略了 `api_key`，也可在 JSON 中写入 `"api_key"`）：

   ```dotenv
   # DeepSeek（默认 provider）
   DEEPSEEK_API_KEY=sk-your-deepseek-key
   # 或统一使用
   LLM_API_KEY=sk-your-key-here
   ```

3. 运行脚本，例如：

   ```bash
   python run_extraction.py --text "用户: 帮我查腾讯的研发费用"
   python summary_tree.py
   ```

## 配置优先级

**环境变量/.env > LLM JSON 配置文件 > provider 预设 > 内置默认值**

- 环境变量逐项覆盖 JSON 字段（例如同时配置 JSON `model` 与 `LLM_MODEL` 时以 `LLM_MODEL` 为准）。
- 旧变量 `DEEPSEEK_API_KEY` / `DEEPSEEK_BASE_URL` 在 `provider=deepseek`（或未显式指定 provider）时继续生效；`DEEPSEEK_BASE_URL` 不会影响其他 provider。
- JSON 字段：`provider`、`base_url`、`endpoint`、`api_key`、`model`、`timeout`、`max_tokens`、`max_retries`、`retry_delay`。
- 各字段也可用对应环境变量覆盖：`LLM_PROVIDER`、`LLM_BASE_URL`、`LLM_ENDPOINT`、`LLM_API_KEY`、`LLM_MODEL`、`LLM_TIMEOUT`、`LLM_MAX_TOKENS`、`LLM_MAX_RETRIES`、`LLM_RETRY_DELAY`。

## 示例文件

| 文件 | 说明 |
| --- | --- |
| `llm-config.deepseek.json` | DeepSeek（默认 provider，默认模型 `deepseek-chat`；可按账号可用模型覆盖，以官方文档为准） |
| `llm-config.dashscope.json` | 阿里云百炼 DashScope（`qwen-plus`；API Key 用 `DASHSCOPE_API_KEY` 或 `LLM_API_KEY`） |
| `llm-config.openai-compatible.json` | OpenAI 兼容服务 / Ollama 本地示例（必须显式设置 `base_url` 与 `model`；Ollama 通常可用任意占位 Key，如 `ollama`） |

更多 provider（OpenAI、Moonshot、Zhipu、SiliconFlow 等）的环境变量写法见仓库根目录 `.env.example`。
