# 国内客户端接入指南（Memory Engine）

> 适用版本：v2.3.0（2026-12-15）
>
> PyPI 发行名：`memory-engine-mcp`（安装后命令仍为 `memory-engine`；截至 2026-12-16 尚未发布到 PyPI，访问为 404，发布前请使用本地安装 `pip install .`）
>
> 仓库：<https://github.com/qq1009128320-dotcom/memory-engine>
>
> 调研时间：2026-12-15（2026-12-16 补充 DSH cordis patch `- insert:` 结构与端到端说明、官方文档链接、项目级配置对应关系与本地验证范围）。客户端版本迭代较快，文中标注“未确认 / 以客户端实际版本为准 / 待实测”的路径与规则，请先在你本机的客户端中确认后再操作。

本指南面向国内常用 MCP 客户端与平台（Trae CN、Qoder CN、WorkBuddy、CodeBuddy、Kimi Code、Qwen Code、豆包工作、DeepSeek Harness），提供可直接复制的配置、安装与排障步骤。配置样例集中在 [`examples/clients/`](../../examples/clients/)，仓库根目录已提供项目级配置 `.trae/mcp.json`、`.mcp.json`、`.workbuddy/mcp.json`、`.kimi-code/mcp.json`、`.qwen/settings.json`（与对应样例的对应关系见 1.1 节）；三平台技能包（WorkBuddy / Trae / Qoder）说明见第 4 节；上架提交材料包见 [`DOMESTIC_SUBMISSION_KIT.md`](DOMESTIC_SUBMISSION_KIT.md)。

---

## 1. 总览

| 平台 | 配置位置 | 是否需信任/开关 | 传输 | 来源/状态 |
|---|---|---|---|---|
| Trae CN | 项目级 `.trae/mcp.json`；或 设置 > MCP 手动粘贴 JSON（全局路径未确认，以实际版本为准） | 需在设置中开启“项目级 MCP” | stdio / HTTP | 首批零审核 |
| Qoder CN | 用户级 `~/.qoder-cn/mcp.json`；项目级 `.mcp.json`；Qoder CLI `qoder mcp add ...` | 保存后重启客户端 | stdio / HTTP | 首批零审核；开放平台插件/连接器需审核（后续） |
| WorkBuddy（腾讯） | 用户级 `~/.workbuddy/mcp.json`；项目级 `<项目>/.workbuddy/mcp.json` | 保存后在连接器面板点击 **Trust** | stdio / HTTP | 首批零审核；开放平台 Skill 上架需认证与审核（第二批） |
| CodeBuddy（腾讯） | 项目级 `.mcp.json`；用户级 `~/.codebuddy/.mcp.json` | 保存后重启客户端 | stdio / HTTP | 首批零审核；插件系统后续 |
| Kimi Code | 用户级 `~/.kimi-code/mcp.json`；项目级 `.kimi-code/mcp.json` | 保存后重启客户端 | stdio | 附带 |
| Qwen Code | 用户级 `~/.qwen/settings.json`；项目级 `.qwen/settings.json` 的 `mcpServers` 字段 | 保存后重启客户端 | stdio | 附带 |
| 豆包工作 | UI：插件 → 添加自定义插件 → STDIO | UI 确认/启用 | stdio | 附带 |
| DeepSeek Harness（DSH） | cordis patch YAML（`- insert:` 条目；`$DSH_HOME/profiles/<name>/cordis.patch.yml` 或 `$DSH_HOME/cordis.patch.yml`，或 `dsh web --patch "<file>"`；使用 `@deepseek-ai/dsh-mcp-client`） | 重启 DSH | stdio / streamable-http | Cordis patch 配置样例/附带（官方开源 Agent 运行时，developer preview）；DeepSeek 官方无公开第三方插件市场/官方索引（截至 2026-12-15） |
| ModelScope MCP 广场 | 广场展示/发现页（“仅本地可用”托管类型） | 按页面提示 | 本地（以页面说明为准） | 首批公开可发现入口；上架见 [DOMESTIC_MARKETPLACE.md](DOMESTIC_MARKETPLACE.md) |

> 说明：上表中的“首批零审核”指在这些客户端里通过本地配置文件接入 MCP 服务不需要向平台提交插件/连接器审核；但若要通过 Qoder 开放平台、WorkBuddy 开放平台等渠道上架插件/技能/连接器，需要单独的账号认证与人工审核，见 [DOMESTIC_MARKETPLACE.md](DOMESTIC_MARKETPLACE.md)。

### 1.1 项目级配置与官方入口 / 文档

仓库根目录新增/已有的项目级配置文件与 [`examples/clients/`](../../examples/clients/) 样例对应关系如下（新增的 `.workbuddy/mcp.json`、`.kimi-code/mcp.json`、`.qwen/settings.json` 与对应样例 `mcpServers.memory-engine` 内容一致）：

| 客户端 | 项目级配置文件 | 对应样例 | 官方入口 / 文档 |
|---|---|---|---|
| Trae CN | `.trae/mcp.json`（另有项目技能 `.trae/skills/memory-engine/SKILL.md`） | [`trae.mcp.json`](../../examples/clients/trae.mcp.json) | <https://www.trae.cn/> · <https://docs.trae.ai/> |
| Qoder CN | `.mcp.json` | [`qoder-mcp.json`](../../examples/clients/qoder-mcp.json) | <https://docs.qoder.cn/developers/quickstart> · <https://open.qoder.cn> |
| WorkBuddy（腾讯） | `.workbuddy/mcp.json` | [`workbuddy-mcp.json`](../../examples/clients/workbuddy-mcp.json) | <https://www.workbuddy.cn/> · <https://open.workbuddy.cn/> |
| CodeBuddy（腾讯） | `.mcp.json` | [`codebuddy-mcp.json`](../../examples/clients/codebuddy-mcp.json) | <https://www.codebuddy.cn/> |
| Kimi Code | `.kimi-code/mcp.json` | [`kimi-code-mcp.json`](../../examples/clients/kimi-code-mcp.json) | <https://www.kimi.com/code/> · <https://www.kimi.com/code/docs/> |
| Qwen Code | `.qwen/settings.json` | [`qwen-settings.json`](../../examples/clients/qwen-settings.json) | <https://www.alibabacloud.com/help/zh/model-studio/qwen-code> · <https://github.com/QwenLM/qwen-code> |
| 豆包工作 | 无项目级文件（UI 添加自定义插件 STDIO） | [`examples/clients/`](../../examples/clients/) 通用 stdio JSON | <https://www.doubao.com/work/docs/zh-cn/articles/705018132598-plugins> |
| DeepSeek Harness（DSH） | 无项目级 mcp.json（使用 cordis patch YAML） | [`deepseek-harness.yaml`](../../examples/clients/deepseek-harness.yaml) · [`deepseek-harness-http.yaml`](../../examples/clients/deepseek-harness-http.yaml) | <https://github.com/deepseek-ai/deepseek-harness> |

> 说明：以上官方入口/文档链接为 2026-12-16 核对结果，平台文档可能更新；标注“未确认”的路径与规则（如 Trae 全局 MCP 路径、CodeBuddy 用户级路径版本差异、Qoder 本地技能导入入口）仍以客户端实际版本为准，详见第 8 节。
>
> 维护提示：仓库根项目级配置（`.workbuddy/mcp.json`、`.kimi-code/mcp.json`、`.qwen/settings.json`）与 `examples/clients/` 对应样例由测试强制保持一致，修改样例时需同步更新。

---

## 2. 安装与运行前准备

### 2.1 安装方式

要求 **Python 3.10+**。依赖体积较大（`sentence-transformers`、`faiss-cpu` 等），建议预留数 GB 磁盘空间，并尽量安装到**不含空格**的路径（如 `C:\venvs\memory-engine`）。

> **重要（包名与命令名）**：PyPI 发行名为 `memory-engine-mcp`，安装后提供的命令为 `memory-engine`。原发行名 `memory-engine` 在 PyPI 已被第三方占用，**请勿执行 `pip install memory-engine`**，以免误装第三方包。截至 2026-12-15，`memory-engine-mcp` 在 PyPI 尚未发布（页面 404），请先使用**方式二**本地安装 `pip install .`；发布后再使用方式一或方式三。

#### 方式一：PyPI 安装（发布后可用；当前 PyPI 尚未发布，404）

```bash
pip install memory-engine-mcp
# Windows 如遇 PATH 问题可用：
python -m pip install memory-engine-mcp
# 国内网络可使用镜像（示例：清华 TUNA）：
pip install memory-engine-mcp -i https://pypi.tuna.tsinghua.edu.cn/simple
```

#### 方式二：本地源码 / wheel 安装（当前推荐）

```bash
git clone https://github.com/qq1009128320-dotcom/memory-engine.git
cd memory-engine
python -m venv venv
# Windows PowerShell: .\venv\Scripts\Activate.ps1
# macOS / Linux: source venv/bin/activate
pip install .
# 或仅安装依赖后以源码方式运行：
# pip install -r requirements.txt
# python memory_server.py --transport stdio
```

若已有本地构建产物 wheel：

```bash
python -m build
pip install dist/*.whl
```

> 源码检出（目录内存在 `schema.sql`）默认数据目录为项目目录；安装包默认使用系统用户数据目录，详见 2.4 节。两种安装方式都可用 `MEMORY_HOME` 统一指定数据位置。

#### 方式三：uvx 免安装启动（发布后可用，可选）

```bash
uvx --from memory-engine-mcp memory-engine --transport stdio
```

注意：需 PyPI 已发布 `memory-engine-mcp`（当前仍为 404，发布前不可用）；需本机已安装 `uv`/`uvx`；首次运行会下载依赖（可能较慢、需要网络）；客户端配置中若用 uvx 替代 `memory-engine`，应写成：

```json
{
  "mcpServers": {
    "memory-engine": {
      "command": "uvx",
      "args": ["--from", "memory-engine-mcp", "memory-engine", "--transport", "stdio"]
    }
  }
}
```

### 2.2 stdio 与 HTTP 两种传输

- **stdio（推荐给桌面客户端）**：客户端自动拉起子进程 `memory-engine --transport stdio`，通过 stdin/stdout 通信，不开放网络端口，不使用 `MCP_AUTH_TOKEN`，日志输出到 stderr。
- **HTTP（默认传输，兼容旧用法）**：先手动或后台启动 `memory-engine`（默认监听 `127.0.0.1:8765`，端点 `http://127.0.0.1:8765/mcp`），客户端配置 `url`。可选 `MCP_AUTH_TOKEN` 开启 Bearer 鉴权。

通用 stdio 配置（后文各平台均使用此结构）：

```json
{
  "mcpServers": {
    "memory-engine": {
      "command": "memory-engine",
      "args": ["--transport", "stdio"]
    }
  }
}
```

### 2.3 首次模型下载与离线说明

MCP server 本身只读写本地 SQLite/FAISS，不调用外部 LLM/API。唯一由 server 发起的联网行为：**首次需要 embedding 且本地缓存没有 `sentence-transformers/all-MiniLM-L6-v2` 时，自动从 Hugging Face 下载模型（约 90MB，仅首次联网）**。下载失败时工具会返回带指引的错误。

- 首次下载发生在第一次调用需要 embedding 的工具时（如 `memory_tree_ingest`、`memory_tree_vector_search`、`memory_search`）；部分客户端对单次工具调用有超时限制，可能表现为“首个工具调用很慢/超时”。建议先在终端提前联网触发一次，或先完整下载模型（见下）。
- 离线/内网环境：预先下载模型，然后设置 `EMBEDDING_LOCAL_ONLY=1` 禁用运行时下载。

```bash
# 在线机器上预下载一次（任选其一；huggingface-hub 1.x 用 hf，0.x 用 huggingface-cli download ...）
hf download sentence-transformers/all-MiniLM-L6-v2
python -c "from huggingface_hub import snapshot_download; snapshot_download('sentence-transformers/all-MiniLM-L6-v2')"
```

```powershell
# Windows PowerShell 设置环境变量后启动
$env:EMBEDDING_LOCAL_ONLY = "1"
memory-engine --transport stdio
```

部分客户端支持在 MCP 配置中为子进程设置环境变量（字段名/支持情况以客户端为准），例如：

```json
{
  "mcpServers": {
    "memory-engine": {
      "command": "memory-engine",
      "args": ["--transport", "stdio"],
      "env": {
        "EMBEDDING_LOCAL_ONLY": "1"
      }
    }
  }
}
```

> 若 Hugging Face 直连困难：可使用网络代理，或自行评估可信的 `HF_ENDPOINT` 镜像、在可联网机器下载后拷贝 Hugging Face 缓存目录。模型缓存位于你的 Hugging Face / sentence-transformers 缓存目录中。

### 2.4 数据位置与 `MEMORY_HOME`

| 安装类型 | 默认数据目录 |
|---|---|
| 安装包（wheel，目录中无 `schema.sql`） | Windows：`%LOCALAPPDATA%\memory-engine`<br>macOS：`~/Library/Application Support/memory-engine`<br>Linux：`$XDG_DATA_HOME/memory-engine` 或 `~/.local/share/memory-engine` |
| 源码检出 / Docker（旧布局，配置目录含 `schema.sql`） | 项目目录（保持兼容） |

- 可用 `MEMORY_HOME` 指定数据目录；可用 `MEMORY_DB_PATH`、`ENTERPRISE_MEMORY_DB`、`FAISS_INDEX_PATH`、`MEMORY_PID_FILE` / `PID_FILE` 覆盖单个文件路径。
- PID 文件解析优先级：`MEMORY_PID_FILE` > `PID_FILE` > `<DATA_DIR>/.memory_server.pid`（两者同时存在时取 `MEMORY_PID_FILE`；显式传入的相对路径保持当前工作目录语义，不会强制改为相对数据目录）。
- 数据文件：`memory.db`（含 SQLite `-wal`/`-shm`）、`faiss.index`、`.memory_server.pid`（仅 HTTP 模式单实例锁）、`.metrics.json`、可选日志文件。
- `.env` 会从当前工作目录、项目目录、数据目录加载，进程环境变量优先。`.env` 可选，不属于 MCP server 必需项。
- 若客户端以源码方式（`python memory_server.py`）启动，数据默认落在项目目录；若以安装包/uvx 启动，数据默认落在系统用户数据目录。切换安装方式后如“找不到旧数据”，请检查启动方式并可用 `MEMORY_HOME` 指向同一目录。

### 2.5 可选脚本 LLM 配置（MCP server 本身不需要）

MCP server 只读写本地 SQLite/FAISS，**不调用外部 LLM/API，也不需要任何 LLM API Key**。仓库中的 `run_extraction.py`（事实/偏好提取）与 `summary_tree.py`（分层摘要）是用户手动运行的可选脚本，通过统一的 OpenAI 兼容配置调用 LLM。

- **优先级**：环境变量/`.env` > LLM JSON 配置文件 > provider 预设 > 内置默认值。
- **常用变量**：`LLM_PROVIDER`（默认 `deepseek`）、`LLM_BASE_URL`、`LLM_ENDPOINT`（完整 endpoint 覆盖）、`LLM_API_KEY`、`LLM_MODEL`、`LLM_TIMEOUT`（默认 30，5..300）、`LLM_MAX_TOKENS`（默认 2048，1..131072）、`LLM_MAX_RETRIES`（默认 3，0..10；首次请求后的重试次数，0 表示仅请求一次不重试）、`LLM_RETRY_DELAY`（默认 1.0，0..60）、`LLM_CONFIG_FILE`（未指定时自动加载 `<DATA_DIR>/llm-config.json`）。
- **API Key 回退顺序**：`LLM_API_KEY` > provider 专用变量（`DEEPSEEK_API_KEY` / `OPENAI_API_KEY` / `DASHSCOPE_API_KEY` / `MOONSHOT_API_KEY` / `ZHIPUAI_API_KEY` 或 `ZHIPU_API_KEY` / `SILICONFLOW_API_KEY`；`openai-compatible` 无专用变量）> JSON `api_key` > 空。
- **旧变量兼容**：旧模板里的 `DEEPSEEK_API_KEY`、`DEEPSEEK_BASE_URL` 在 `provider=deepseek`（或未显式指定 provider）时继续生效；`DEEPSEEK_BASE_URL` 不会影响其他 provider。
- **数值校验与告警语义**：`LLM_TIMEOUT` 5..300、`LLM_MAX_TOKENS` 1..131072、`LLM_MAX_RETRIES` 0..10、`LLM_RETRY_DELAY` 0..60；越界或非法值（含 NaN/Inf、非整数）在可选脚本调用 LLM 时于发起 HTTP 前抛出清晰 `LLMError`（`run_extraction.py` 捕获并提示后降级，`summary_tree.py` 回退默认摘要），不会出现原生 ValueError 或负 sleep。MCP server 启动时对仅涉及可选脚本的 LLM 配置越界仅记录 warning 并继续启动（核心配置错误仍阻断启动）；未知 `LLM_PROVIDER` 会告警并按 `openai-compatible` 处理。POSIX 下 `.env` 或含 `api_key` 的 LLM JSON 配置文件权限过宽时会告警，建议 `chmod 600`。
- **国内 provider 示例**（写入 `.env` 或进程环境变量，按需只保留一种；密钥请勿提交）：

```dotenv
# DeepSeek（默认）：默认模型 deepseek-chat 保持兼容，可按账号可用模型覆盖（以 DeepSeek 官方文档为准）
LLM_PROVIDER=deepseek
LLM_API_KEY=sk-your-deepseek-key
LLM_MODEL=deepseek-chat

# 阿里云百炼 DashScope（别名 qwen）
LLM_PROVIDER=dashscope
DASHSCOPE_API_KEY=sk-your-dashscope-key
LLM_MODEL=qwen-plus

# 月之暗面 Moonshot（别名 kimi）
LLM_PROVIDER=moonshot
MOONSHOT_API_KEY=sk-your-moonshot-key
LLM_MODEL=moonshot-v1-8k

# 智谱 Zhipu（别名 glm）
LLM_PROVIDER=zhipu
ZHIPUAI_API_KEY=your-zhipu-key
LLM_MODEL=glm-4-flash

# SiliconFlow（无默认模型，必须显式设置 LLM_MODEL）
LLM_PROVIDER=siliconflow
SILICONFLOW_API_KEY=sk-your-siliconflow-key
LLM_MODEL=deepseek-ai/DeepSeek-V3

# OpenAI 兼容 / Ollama 本地（base_url 与 model 均需显式设置；Ollama 可填占位 Key）
LLM_PROVIDER=openai-compatible
LLM_BASE_URL=http://127.0.0.1:11434/v1
LLM_API_KEY=ollama
LLM_MODEL=qwen2.5:7b
```

- JSON 配置键：`provider`、`base_url`、`endpoint`、`api_key`、`model`、`timeout`、`max_tokens`、`max_retries`、`retry_delay`（也兼容 `LLM_*` 大写键）；示例见 [`examples/llm/`](../../examples/llm/README.md)，完整变量表见 [README 环境变量与可选脚本 LLM 配置](../../README.md#environment-variables) 与 `.env.example`。
- **DeepSeek 默认模型说明**：默认 `LLM_MODEL=deepseek-chat` 仅为兼容默认值，文档不保证所有账号均可调用；请通过 `LLM_MODEL`、JSON `model` 或调用参数覆盖为账号当前可用的官方模型名（以 DeepSeek 官方文档为准）。

---

## 3. 各平台接入步骤

> 通用前提：已完成 2.1 安装，终端执行 `memory-engine --help` 能正常输出（若命令行找不到命令，请看第 7 节排障）。编辑配置文件后请保存并**重启客户端**；WorkBuddy 还需点击 **Trust**。平台技能包见第 4 节。

### 3.1 Trae CN

**官方入口/文档**：<https://www.trae.cn/> · <https://docs.trae.ai/>（项目级 MCP 与技能规范来自官方摘要；全局 MCP 路径仍未确认）。

**配置文件**：项目级 `.trae/mcp.json`（放在项目根目录；本仓库根目录已提供该文件，克隆后即可被识别）。也可在 Trae 的 **设置 > MCP** 中手动粘贴 JSON。**全局（用户级）配置文件路径未确认**，请以你所用 Trae CN 版本的实际设置页/文档为准，不要假设固定路径。

**步骤**：

1. 在 Trae CN 设置中开启“项目级 MCP”（开关名称以实际版本为准）。
2. 在项目根目录创建 `.trae/mcp.json`，内容如下（或直接使用仓库根 `.trae/mcp.json`、[`examples/clients/trae.mcp.json`](../../examples/clients/trae.mcp.json)）：

```json
{
  "mcpServers": {
    "memory-engine": {
      "command": "memory-engine",
      "args": ["--transport", "stdio"]
    }
  }
}
```

3. 保存并重启 Trae CN（或刷新 MCP 服务列表）。
4. 让 Agent 调用 `memory_stats` 或 `memory_health` 验证（见第 6 节）。

**注意**：

- `command` 字段不能包含空格或把参数拼成一整串；应写可执行文件名（依赖 PATH）或绝对路径，参数放到 `args` 数组中。
- 如果 `memory-engine` 不在 Trae 子进程的 PATH 中（例如安装在虚拟环境里），把 `command` 改成绝对路径，例如 Windows `C:\\venvs\\memory-engine\\Scripts\\memory-engine.exe`、macOS/Linux `/path/to/venv/bin/memory-engine`；若路径含空格，优先把虚拟环境迁移到无空格目录，减少客户端解析问题。
- 使用 uvx 替代写法时，`command` 填 `uvx`，`args` 填 `["--from", "memory-engine-mcp", "memory-engine", "--transport", "stdio"]`。
- Trae 的 MCP 市场无公开第三方提交入口；本地接入与技能本地导入均无需审核（技能见第 4 节）。

### 3.2 Qoder CN

**官方入口/文档**：<https://docs.qoder.cn/developers/quickstart>（国内文档） · 发布中心 <https://open.qoder.cn>。

**配置文件**：

- 用户级：`~/.qoder-cn/mcp.json`（Windows：`%USERPROFILE%\.qoder-cn\mcp.json`）
- 项目级：项目根目录 `.mcp.json`（本仓库根目录已提供）

**方式 A：编辑 JSON**（用户级或项目级均可，内容同通用 stdio 配置）：

```json
{
  "mcpServers": {
    "memory-engine": {
      "command": "memory-engine",
      "args": ["--transport", "stdio"]
    }
  }
}
```

**方式 B：Qoder CLI**：

```bash
qoder mcp add memory-engine -t stdio -s user -- memory-engine --transport stdio
```

**步骤**：保存/执行命令后重启 Qoder CN；在 MCP 列表确认 `memory-engine` 已连接；调用 `memory_stats` / `memory_health` 验证。

**说明**：Qoder 开放平台的技能走发布中心（open.qoder.cn）提交审核，属第二批；插件形态不建议首批投入（官方要求依赖随包交付且 ZIP ≤20MB、无 Python runtime 变量，本项目 Python 重依赖无法打包）；连接器要求企业认证 + HTTPS + OAuth，本项目首批不做，详见 [DOMESTIC_MARKETPLACE.md](DOMESTIC_MARKETPLACE.md)。本地通过用户级/项目级配置接入属于零审核路径。

### 3.3 WorkBuddy（腾讯）

**官方入口/文档**：<https://www.workbuddy.cn/> · 开放平台 <https://open.workbuddy.cn/>。

**配置文件**：

- 用户级：`~/.workbuddy/mcp.json`（Windows：`%USERPROFILE%\.workbuddy\mcp.json`）
- 项目级：`<项目>/.workbuddy/mcp.json`

**步骤**：

1. 写入配置文件（或使用 [`examples/clients/workbuddy-mcp.json`](../../examples/clients/workbuddy-mcp.json)）。`mcpServers` 条目可包含 `"type": "stdio"`、`command`、`args`、`env`：

```json
{
  "mcpServers": {
    "memory-engine": {
      "type": "stdio",
      "command": "memory-engine",
      "args": ["--transport", "stdio"]
    }
  }
}
```

2. 重启/刷新 WorkBuddy。
3. 打开**连接器面板**，找到 `memory-engine`，点击 **Trust**（不点 Trust 可能导致服务显示但工具不可用）。
4. 让 Agent 调用 `memory_stats` 或 `memory_health` 验证（见第 6 节）。

**说明**：

- 本地配置接入免审核；本地导入 Skill 见第 4.2 节（上传 ZIP 内为 `memory-engine/SKILL.md`）。WorkBuddy 开放平台 Skill 上架属于第二批，需要个人实名/企业认证；官方文档未载明 ZIP 体积上限与审核时长（第三方资料称 ZIP ≤3MB、约 7 个工作日，均以上传页/平台页面为准），详见 [DOMESTIC_MARKETPLACE.md](DOMESTIC_MARKETPLACE.md)。

### 3.4 CodeBuddy（腾讯）

**官方入口/文档**：<https://www.codebuddy.cn/>。

**配置文件**：

- 项目级：项目根目录 `.mcp.json`（本仓库根目录已提供）
- 用户级：`~/.codebuddy/.mcp.json`（Windows：`%USERPROFILE%\.codebuddy\.mcp.json`）

**配置内容**（或使用 [`examples/clients/codebuddy-mcp.json`](../../examples/clients/codebuddy-mcp.json)）：

```json
{
  "mcpServers": {
    "memory-engine": {
      "command": "memory-engine",
      "args": ["--transport", "stdio"]
    }
  }
}
```

**步骤**：保存配置 → 重启 CodeBuddy → 在 MCP/工具列表中确认 `memory-engine` 已连接 → 调用 `memory_stats` / `memory_health` 验证。

**说明**：CodeBuddy 插件系统属于后续规划，当前以本地 MCP 配置接入为主。

### 3.5 Kimi Code

**官方入口/文档**：<https://www.kimi.com/code/> · <https://www.kimi.com/code/docs/>。

**配置文件**：

- 用户级：`~/.kimi-code/mcp.json`
- 项目级：`.kimi-code/mcp.json`

**配置内容**（或使用 [`examples/clients/kimi-code-mcp.json`](../../examples/clients/kimi-code-mcp.json)）：

```json
{
  "mcpServers": {
    "memory-engine": {
      "command": "memory-engine",
      "args": ["--transport", "stdio"]
    }
  }
}
```

**步骤**：保存 → 重启 Kimi Code → 调用 `memory_stats` / `memory_health` 验证。

### 3.6 Qwen Code

**官方入口/文档**：<https://www.alibabacloud.com/help/zh/model-studio/qwen-code> · <https://github.com/QwenLM/qwen-code>。

**配置文件**：

- 用户级：`~/.qwen/settings.json`
- 项目级：`.qwen/settings.json`

在 `settings.json` 顶层加入/合并 `mcpServers` 字段（保留其它已有字段；不要覆盖已有配置）。最小示例（[`examples/clients/qwen-settings.json`](../../examples/clients/qwen-settings.json)）：

```json
{
  "mcpServers": {
    "memory-engine": {
      "command": "memory-engine",
      "args": ["--transport", "stdio"]
    }
  }
}
```

**步骤**：保存 → 重启 Qwen Code → 调用 `memory_stats` / `memory_health` 验证。

### 3.7 豆包工作

**官方入口/文档**：<https://www.doubao.com/work/docs/zh-cn/articles/705018132598-plugins>（插件帮助）；豆包开放平台插件说明 <https://open.doubao.com/document/plugin-docs-center/getting-started/what-is-plugin>。

豆包工作当前通过界面添加自定义插件/MCP 服务，**以客户端实际版本的 UI 文案为准**：

1. 打开豆包工作的 插件（Plugins）界面。
2. 选择 **添加自定义插件**。
3. 类型选择 **STDIO**（本地进程）。
4. 填写：
   - `command`：`memory-engine`
   - `args`：`--transport`、`stdio`（分两个参数填写/添加）
   - 若界面支持粘贴 JSON，则使用与通用配置相同的结构：

```json
{
  "mcpServers": {
    "memory-engine": {
      "command": "memory-engine",
      "args": ["--transport", "stdio"]
    }
  }
}
```

5. 保存并启用，随后调用 `memory_stats` / `memory_health` 验证。

### 3.8 DeepSeek Harness（DSH）

**官方入口/文档**：<https://github.com/deepseek-ai/deepseek-harness>（官方开源仓库，developer preview）。

**事实边界（2026-12-15/16 调研）**：

- DeepSeek 官方聊天/开放平台**未发现公开的第三方插件/MCP/技能市场**，也**没有官方插件索引**；因此本仓库**不宣称**“DeepSeek 官方插件市场上架”，也不宣称存在官方 MCP 广场入口。DSH 仅提供实验性的“自定义插件索引”（由用户自行添加 JSON 索引 URL），官方明确目前没有官方插件索引。
- **DeepSeek Harness（DSH）** 是 DeepSeek 官方开源的 Agent 运行时（developer preview，字段与路径可能随版本变化）；通过 MCP 客户端插件 `@deepseek-ai/dsh-mcp-client`（`transport` 枚举：`stdio` / `streamable-http`）连接 MCP 服务。memory-engine 的适配完成在**协议兼容**（标准 MCP stdio / streamable-http、工具名 `mcp__<serverName>__<tool>`）与**连接器配置样例/文档**层面；MCP server 本身不调用 LLM、不需要 LLM Key。
- 替代/组合路径：在支持 MCP 的宿主（如 Trae CN / Qoder CN / WorkBuddy / CodeBuddy）中选择 DeepSeek 模型，同时挂载 memory-engine MCP 服务。

**前置条件**：

1. 在仓库根目录执行 `pip install .`（安装后提供 `memory-engine` 命令）。`memory-engine-mcp` 在 PyPI 尚未发布（截至 2026-12-16 访问为 404），发布后才可使用 `pip install memory-engine-mcp`；请勿执行 `pip install memory-engine`（PyPI 同名第三方包）。
2. DSH 不运行包管理器，请确保 `memory-engine` 位于 DSH 进程的 PATH 中，或在 `config.command` 中填写可执行文件绝对路径。
3. 本仓库样例已按官方示例结构核对，但**尚未在真实 DSH 环境完成端到端实测**；DSH 为 developer preview，字段、路径与 CLI 参数请以 DSH 实际版本文档为准。

**cordis patch 结构说明**：DSH 的 cordis patch 顶层必须使用 `- insert:` 包装才能新增条目（裸 `- id:` 仅覆盖已有条目，不会新增）。合并到已有 patch 文件时，将 `insert` 列表中的条目合并进去，不要覆盖文件里已有的其它配置。

#### 方式 A：DSH + stdio（推荐）

样例见 [`examples/clients/deepseek-harness.yaml`](../../examples/clients/deepseek-harness.yaml)：

```yaml
- insert:
    - id: mcp-memory
      name: '@deepseek-ai/dsh-mcp-client'
      config:
        serverName: memory
        transport: stdio
        command: memory-engine
        args: ['--transport', 'stdio']
        # cwd: !!js process.cwd()
        # env: { HF_ENDPOINT: 'https://hf-mirror.com' }
```

字段含义：

| 字段 | 含义 |
|---|---|
| `id` | patch 条目唯一标识（示例 `mcp-memory`） |
| `name` | 使用的 DSH 插件包名：`@deepseek-ai/dsh-mcp-client` |
| `config.serverName` | 注册到 DSH 的 MCP 服务逻辑名（示例 `memory`，工具名为 `mcp__memory__<tool>`） |
| `config.transport` | `stdio` 或 `streamable-http` |
| `config.command` / `args` | stdio 模式下要启动的命令及参数（命令必须在 DSH 进程 PATH 中，或写绝对路径） |
| `config.cwd` / `config.env` | 可选：子进程工作目录与环境变量（`!!js` 表达式可用于动态值，字段名以实际版本为准） |

> **stdio 环境变量提示**：DSH 的 stdio bridge 会在启动子进程前清除凭据样变量与所有 `DSH_*` 变量；如需 `HF_ENDPOINT`（镜像）、Hugging Face 缓存目录等，请写入 `config.env` 而不是依赖父进程环境。首次 embedding 需从 Hugging Face 下载约 90MB 模型，可能超过默认工具调用超时：可先在终端预热（见 2.3 节），或适当提高 `toolCallTimeoutMs`（字段名以实际版本为准）。

#### 方式 B：DSH + streamable-http

先启动 HTTP 服务：`memory-engine --transport http --host 127.0.0.1 --port 8765`（默认端点 `http://127.0.0.1:8765/mcp`）。样例见 [`examples/clients/deepseek-harness-http.yaml`](../../examples/clients/deepseek-harness-http.yaml)：

```yaml
- insert:
    - id: mcp-memory
      name: '@deepseek-ai/dsh-mcp-client'
      config:
        serverName: memory
        transport: streamable-http
        url: http://127.0.0.1:8765/mcp
        # headers:
        #   Authorization: !!js '`Bearer ${process.env.MCP_TOKEN}`'
```

> 若服务端设置了 `MCP_AUTH_TOKEN`，需按 MCP 鉴权要求配置 `Authorization: Bearer <token>` 请求头（上面注释为 `!!js` 表达式示例，从 DSH 进程环境变量 `MCP_TOKEN` 读取，字段名以实际版本为准）；仅本机使用建议保持 `127.0.0.1` 绑定。
>
> stdio 与 HTTP 两个样例共用 `id: mcp-memory` 与 `serverName: memory`：**两者只启用其一**；若需同时启用，请改为不同的 `id` 与 `serverName`（工具名也会随之变为 `mcp__<serverName>__<tool>`）。

#### 端到端步骤（以实际版本文档为准）

1. 加载 patch（任选其一）：
   - **持久化**：将 `- insert:` 条目合并进 `$DSH_HOME/profiles/<name>/cordis.patch.yml`（单 profile）或 `$DSH_HOME/cordis.patch.yml`（全局）；合并 insert 条目，**不要覆盖已有内容**。
   - **临时加载**：`dsh web --patch "<样例或本地 patch 文件路径>"`（以实际 CLI 为准）。
2. 启动 DSH：`npx @deepseek-ai/dsh web`（DSH Web UI 默认 `http://127.0.0.1:3080`，以实际版本为准）。
3. 在对话中调用 `mcp__memory__memory_stats` 或 `mcp__memory__memory_health` 验证连接（见第 6 节）。
4. 如未生效：确认使用了 `- insert:` 包装、未覆盖已有 patch 内容、`memory-engine` 在 DSH 进程 PATH 中、已重启 DSH；参见第 7、8 节。

---

## 4. 平台技能包（WorkBuddy / Trae / Qoder Skill）

除本地 MCP 配置外，仓库提供三平台 Skill 文件与打包脚本。技能正文包含前置依赖、何时调用、24 个工具分类与准确参数、常用示例及边界说明；**技能只是使用指引，实际读写仍由本地 `memory-engine` MCP 服务完成**，使用前请先完成第 2、3 节的安装与 MCP 配置。

### 4.1 文件位置与打包

| 平台 | 源文件 | ZIP 内路径 | frontmatter 要求 |
|---|---|---|---|
| WorkBuddy | `platforms/skills/memory-engine/workbuddy/SKILL.md` | `memory-engine/SKILL.md` | 必填 8 字段：`name`、`display_name`、`display_name_en`、`description`、`description_zh`、`description_en`、`version`、`author`；可选 `allowed-tools`、`examples_zh`、`examples_en` |
| Trae | `platforms/skills/memory-engine/trae/SKILL.md`；仓库另自带项目技能 `.trae/skills/memory-engine/SKILL.md`（与 trae 版同步） | 顶层 `SKILL.md` | 必填 `name`、`description`；可选 `user-invocable`（默认 true）、`disable-model-invocation`（默认 false） |
| Qoder | `platforms/skills/memory-engine/qoder/SKILL.md` | 顶层 `SKILL.md` | 必填 `name`、`description`（建议 50–300 字，含触发场景/意图/边界）；可选 `references/`、`scripts/`、`assets/` |

生成可直接上传的 ZIP（仅标准库，默认输出到被 `.gitignore` 忽略的 `dist/skills/`，重复打包产物字节一致）：

```bash
python scripts/package_skills.py
# 可选指定输出目录：python scripts/package_skills.py --output-dir dist/skills
# 产物：
# dist/skills/memory-engine-workbuddy-skill-2.3.0.zip  （内含 memory-engine/SKILL.md，需小于 3MB）
# dist/skills/memory-engine-trae-skill-2.3.0.zip       （顶层 SKILL.md）
# dist/skills/memory-engine-qoder-skill-2.3.0.zip      （顶层 SKILL.md，需小于 20MB）
```

脚本会校验各平台 frontmatter 必填字段、WorkBuddy `version` 与 `pyproject.toml` 一致以及 ZIP 体积上限（WorkBuddy < 3MB、Qoder < 20MB、Trae 采用 10MB 保守限制），校验失败会报错而不生成产物。

### 4.2 WorkBuddy 本地导入

1. 按第 3.3 节配置本地 MCP 并点击 **Trust**。
2. 打开 WorkBuddy 市场左侧【专家·技能·连接器】→【技能】→ 右上角【添加技能】→【上传技能】，选择 `dist/skills/memory-engine-workbuddy-skill-2.3.0.zip`（ZIP 内为 `memory-engine/SKILL.md`）。
3. 导入后确认技能与 memory 工具均可用（宿主可能给工具名加前缀，以实际工具列表为准）。
4. 说明：本地导入无需审核；WorkBuddy 开放平台 Skill 上架属于第二批（需个人实名/企业认证；ZIP ≤3MB 与约 7 个工作日来自第三方信源、官方文档未载，以上传页为准）。

### 4.3 Trae 技能

- **项目技能目录**：`<workspace>/.trae/skills/{skill_name}/SKILL.md`；本仓库已自带 `.trae/skills/memory-engine/SKILL.md`，打开仓库后确认目录已被信任即可使用。
- **全局技能目录**：Windows `%userprofile%/.trae-cn/skills/{skill_name}/SKILL.md`；macOS/Linux `~/.trae-cn/skills/{skill_name}/SKILL.md`。
- **格式**：SKILL.md 使用 UTF-8；frontmatter 必填 `name`、`description`，可选 `user-invocable`（默认 `true`）、`disable-model-invocation`（默认 `false`）。
- **本地导入**：在 Trae **设置 > 技能与命令** 中上传单个 `SKILL.md` 或包含 `SKILL.md` 的 zip（可用 `dist/skills/memory-engine-trae-skill-2.3.0.zip`）；项目技能需要目录信任。
- **说明**：Trae 的 MCP 市场无公开第三方提交入口；技能本地导入无需审核。

### 4.4 Qoder 技能

- Qoder 技能包要求 ZIP ≤20MB、顶层 `SKILL.md`、frontmatter 必填 `name`、`description`（约 50–300 字，含场景/意图/边界），可选 `references/`、`scripts/`、`assets/`；可用 `dist/skills/memory-engine-qoder-skill-2.3.0.zip`。
- **本地使用**：目前以参考 `platforms/skills/memory-engine/qoder/SKILL.md` 内容并在 Qoder 中按本地技能/工作区方式使用为主（具体本地技能导入入口以 Qoder 客户端实际版本为准）；MCP 本身按第 3.2 节配置。
- **开放平台提交**：通过发布中心（open.qoder.cn）提交技能、自测报告并审核，属于第二批，需要发布者认证/实名，审核周期未确认。
- **Qoder 插件/连接器不入首批**：官方要求插件依赖随包交付且 ZIP ≤20MB、无 Python runtime 变量，memory-engine 的 Python 重依赖无法打包；`uvx`/用户自装 CLI 方案是否过审未确认。连接器需企业认证 + HTTPS + OAuth，亦不做。

---

## 5. 通用 HTTP 模式（所有支持 `url` 的客户端）

HTTP 是 memory-engine 的默认传输，适合需要多客户端共享同一进程、或客户端只支持远程 MCP 的场景。

1. 先启动服务（任选其一）：

```bash
memory-engine
memory-engine --transport http --host 127.0.0.1 --port 8765
# 源码方式：python memory_server.py
```

默认端点：`http://127.0.0.1:8765/mcp`（修改端口后记得同步更新客户端 `url` 中的 `/mcp` 路径）。

2. 客户端配置（样例见 [`examples/clients/http-mcp.json`](../../examples/clients/http-mcp.json)）：

```json
{
  "mcpServers": {
    "memory-engine": {
      "url": "http://127.0.0.1:8765/mcp"
    }
  }
}
```

3. 可选 Bearer 鉴权：服务端设置 `MCP_AUTH_TOKEN`（建议至少 32 字符随机令牌），客户端加请求头：

```json
{
  "mcpServers": {
    "memory-engine": {
      "url": "http://127.0.0.1:8765/mcp",
      "headers": {
        "Authorization": "Bearer <your-token>"
      }
    }
  }
}
```

生成随机令牌示例：

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

**安全提醒**：

- 默认只监听 `127.0.0.1`，仅本机可访问；**不要把未鉴权的 HTTP 端点暴露到公网/局域网**。
- 非回环地址绑定且未设置 `MCP_AUTH_TOKEN` 时，服务启动会打印告警。
- stdio 模式不开放端口，也不使用 `MCP_AUTH_TOKEN`；桌面客户端优先推荐 stdio。
- 同一数据目录在 HTTP 模式下有 PID 单实例锁（`.memory_server.pid`，路径解析优先级见 2.4 节），不要同时启动多个 HTTP 实例指向同一数据目录；stdio 模式不启用 PID 锁。
- 维护脚本（可选）：`scripts/reindex_via_mcp.py` 通过 MCP 重建索引，启动时自动加载 `.env`（导入 `config`），因此 `.env` 中的 `MCP_URL`/`MCP_AUTH_TOKEN` 生效；命令行 `--url` 优先级最高（依次为 `--url` > `MCP_URL` > 默认 `http://127.0.0.1:8765/mcp`），设置 `MCP_AUTH_TOKEN` 时自动携带 `Authorization: Bearer` 请求头；`scripts/daily_backup.py` 默认备份到 `<DATA_DIR>/backups`（优先级 `BACKUP_DIR` 环境变量 > `<DATA_DIR>/backups`），默认保留 30 天（可用 `BACKUP_RETENTION_DAYS` 或 `--retention-days N` 调整，非法环境变量值回退 30 并告警），支持 `--dry-run`（仅打印将备份/清理的动作，不写不删）与 `--help`，清理时仅删除本脚本产物模式（`memory_*.db.gz` / `memory_*.tmp.db` / `faiss_*.index`），不删除共享目录中的无关文件；`cron_extract.py` 仅支持 `--input`（不再有 `--days` 参数）。

---

## 6. 验证接入

1. **确认命令可用**：终端执行 `memory-engine --help`（Windows 也可 `python -m pip show memory-engine-mcp` 确认发行包；本地源码安装同样使用该发行名；`Get-Command memory-engine` 查看 PATH 中的位置）。
2. **重启客户端**：保存配置后完全退出并重新打开客户端（WorkBuddy 在连接器面板点击 **Trust**）。
3. **调用工具**：在对话中让 Agent 调用 `memory_stats` 或 `memory_health`（DSH 中工具名带 `serverName` 前缀，例如 `mcp__memory__memory_stats` / `mcp__memory__memory_health`）。新安装返回计数为 0，例如：

```json
{
  "memory_tree_chunks": 0,
  "preferences": 0,
  "errors": 0,
  "entities": 0,
  "relationships": 0,
  "faiss_indexed": 0
}
```

4. **可选冒烟测试**：让 Agent 调用 `memory_tree_ingest` 写入一小段测试文本 → `memory_search` 搜索相关内容 → `memory_tree_delete` 删除测试记录。首次调用若触发模型下载，可能等待较久。
5. **查看日志**：stdio 模式日志在 stderr；可设置环境变量 `LOG_LEVEL=DEBUG`（以及可选 `LOG_FILE`）排查。stdout 仅用于 MCP 协议，**不要**在启动脚本中向 stdout 打印任何内容。

### 本地验证范围与命令

本地自动化校验可重复执行（不写入仓库文件，临时目录自动清理；不替代客户端 UI 实测）。运行校验脚本前先安装 dev 依赖：`pip install -r requirements-dev.txt`（解析 YAML 需要 PyYAML，Python 3.10 还需 tomli；也可至少执行 `pip install PyYAML`）。

```bash
# 0) 首次运行前安装 dev 依赖（verify_market_readiness.py 解析 YAML 需要 PyYAML，Python 3.10 还需 tomli）
pip install -r requirements-dev.txt

# 1) 生成技能 ZIP（dist/ 被 .gitignore 忽略，干净克隆后必须先执行）
python scripts/package_skills.py

# 2) 本地市场就绪校验：客户端配置解析、技能 ZIP 临时构建校验、stdio 冒烟与 24 工具检查
python scripts/verify_market_readiness.py
# 可选跳过 stdio 冒烟：
python scripts/verify_market_readiness.py --skip-stdio

# 3) 文档与技能打包回归测试
python -m pytest tests/test_domestic_docs.py tests/test_skills_packaging.py -q
```

**验证范围与边界**：

- 本地自动化结构校验通过（配置 JSON/YAML 可解析、`.workbuddy/mcp.json` / `.kimi-code/mcp.json` / `.qwen/settings.json` 与 `examples/clients/` 样例一致、技能 ZIP 名称/内部路径/frontmatter/体积校验、stdio MCP 冒烟与 24 工具列表）**不等同于已在客户端 UI 实测**。
- 仍需用户在本机客户端 UI 中导入配置/技能、点击 **Trust**（如 WorkBuddy）、重启客户端后实测 `memory_stats` / `memory_health`（DSH 为 `mcp__memory__memory_stats` / `mcp__memory__memory_health`），并保存客户端版本、配置路径与脱敏截图。
- 当前仓库不宣称已在任何客户端 UI 完成实测；CI 状态：本地 mypy 修复已完成待推送/复跑，仍需推送后复核 CI（不宣称 CI 已通过）。

---

## 7. 排障

| 现象 | 可能原因 | 处理方式 |
|---|---|---|
| 客户端提示 `command not found` / 启动失败 | `memory-engine` 不在客户端进程的 PATH；或安装的是旧/错误包 | 当前 PyPI 尚未发布时，先在仓库根目录执行 `pip install .`；终端执行 `Get-Command memory-engine`（Windows）或 `which memory-engine`；确认 `pip show memory-engine-mcp` 显示 2.3.0 且安装位置正确；在配置中改用绝对路径；重启终端与客户端 |
| 误装了第三方 `memory-engine` | PyPI 原名称被占用，执行了 `pip install memory-engine` | 卸载第三方包后安装本项目：发布前用源码 `pip install .`（或 `pip install memory-engine-mcp` 发布后）；用 `pip show memory-engine-mcp` 核对 |
| Windows 路径含空格导致启动失败 | `command` 或虚拟环境位于 `C:\Program Files\...`，客户端解析失败 | 把虚拟环境建到无空格路径（如 `C:\venvs\memory-engine`）；JSON 中绝对路径用双反斜杠 `C:\\venvs\\...\\memory-engine.exe`；参数放 `args` 数组 |
| 首个工具调用很慢 / 超时 | 首次触发 Hugging Face 模型下载（约 90MB） | 先在终端联网完成预下载（见 2.3），再重试调用；或设置 `EMBEDDING_LOCAL_ONLY=1` 使用本地缓存模型；确认网络/代理 |
| 模型下载失败、离线环境报错 | 无网络且未缓存模型，或启用了 `EMBEDDING_LOCAL_ONLY=1` 但模型不存在 | 按 2.3 预下载 `sentence-transformers/all-MiniLM-L6-v2`；离线机器可拷贝 HF 缓存目录 |
| stdio 启动后没有任何输出 | 正常现象：stdout 仅输出 MCP 协议 | 由 MCP 客户端拉起使用；日志看 stderr；排查时可设 `LOG_LEVEL=DEBUG`；不要用会向 stdout 打印内容的包装脚本 |
| `port 8765 already in use` / 端口占用 | 已有另一个 memory-engine 或其他程序占用 8765 | 换端口：`memory-engine --port 8766`（或 `MCP_SERVER_PORT=8766`），并同步更新客户端 `url`（保留 `/mcp`） |
| HTTP 请求返回 401 | 服务端启用了 `MCP_AUTH_TOKEN` | 在客户端 `headers` 中加 `Authorization: Bearer <token>`，或取消服务端 token（仅本机调试时） |
| WorkBuddy 显示已连接但工具不可用 | 未在连接器面板点 **Trust** | 打开连接器面板点击 Trust 后重试，必要时重启客户端 |
| DSH 中看不到 `mcp__memory__*` 工具 / patch 不生效 | cordis patch 未用 `- insert:` 包装（裸 `- id:` 仅覆盖已有条目）；或覆盖了已有 patch/未重启/未临时加载 | 将 `- insert:` 条目合并进 `$DSH_HOME/profiles/<name>/cordis.patch.yml` 或 `$DSH_HOME/cordis.patch.yml`（或 `dsh web --patch "<file>"`）；确认 `memory-engine` 在 DSH 进程 PATH 中；重启 DSH 后调用 `mcp__memory__memory_stats` 验证 |
| DSH stdio 子进程缺少 `HF_ENDPOINT`/缓存等变量 | DSH stdio bridge 启动前会清除凭据样变量与所有 `DSH_*` 变量 | 将变量写入 patch 的 `config.env`（见 3.8 节）；镜像与离线下载参考 2.3 节 |
| DSH 首个工具调用超时 | 首次触发 Hugging Face 模型下载（约 90MB） | 先在终端预热模型（见 2.3 节），或适当提高 `toolCallTimeoutMs`（字段名以实际版本为准） |
| DSH HTTP 模式请求返回 401 | 服务端启用了 `MCP_AUTH_TOKEN` | 在 patch 的 `config.headers` 中配置 `Authorization: Bearer <token>`（如 `!!js` 表达式读取 `process.env.MCP_TOKEN`，字段名以实际版本为准） |
| 找不到配置路径 / 客户端不识别配置 | 客户端版本差异（如 Trae 全局 mcp.json 路径未确认、不同客户端设置入口不同） | 优先使用项目级配置（`.trae/mcp.json`、`.mcp.json`、`.workbuddy/mcp.json`）或客户端设置页的 MCP JSON 入口；以客户端实际版本提示为准 |
| 导入 WorkBuddy 技能提示格式错误 | ZIP 内不是 `memory-engine/SKILL.md` 结构，或 frontmatter 缺必填字段 | 使用 `python scripts/package_skills.py` 重新生成 `dist/skills/memory-engine-workbuddy-skill-2.3.0.zip`，确认 ZIP 内含 `memory-engine/SKILL.md` 后重试 |
| 技能已加载但无法调用 memory 工具 | 未配置/未重载本地 MCP，或工具名带宿主前缀 | 按第 3 节配置 `memory-engine --transport stdio` 并重载客户端；以工具列表实际名称为准，若仍无 memory_* 工具先检查 MCP 配置 |
| 找不到 `memory.db` / 怀疑数据丢在别处 | 安装包与源码/Docker 默认数据目录不同 | 安装包在系统用户数据目录（Windows `%LOCALAPPDATA%\memory-engine`），源码/Docker 在项目目录；用 `MEMORY_HOME` 指定统一目录 |
| Windows PowerShell 命令拼接报错 | PowerShell 不支持 `&&` | 使用 `;` 分隔或分行执行 |

---

## 8. 未确认项与版本差异清单

以下内容截至 2026-12-15 尚未完全确认或可能随客户端版本变化，操作时请以客户端/平台实际页面为准：

- **Trae CN**：全局（用户级）MCP 配置文件 `mcp.json` 固定路径官方未写明（未确认）；项目级 `.trae/mcp.json` 已确认且需开启“项目级 MCP”；项目级 MCP 开关名称与 UI 入口以实际版本为准。技能目录与导入方式已确认（见 4.3），MCP 市场无公开第三方提交入口。
- **WorkBuddy**：Trust 按钮位置与名称以实际版本为准；本地导入技能入口为 市场左侧【专家·技能·连接器】→【技能】→ 右上角【添加技能】→【上传技能】；开放平台 Skill 上架需个人实名/企业认证，官方文档未载明 ZIP 体积上限与审核时长（第三方称 ZIP ≤3MB、约 7 个工作日，以上传页/平台页面为准）。
- **Qoder CN**：开放平台技能发布走发布中心（open.qoder.cn），需发布者认证/实名，审核周期未确认；插件的依赖随包交付与 Python runtime 限制使其不纳入首批；连接器需企业认证 + HTTPS + OAuth，暂不做；CLI 子命令参数以本机 `qoder mcp --help` 为准。
- **CodeBuddy**：用户级路径 `~/.codebuddy/.mcp.json`、项目级 `.mcp.json` 以实际版本为准；插件系统后续是否开放待确认。
- **Kimi Code / Qwen Code / 豆包工作**：配置路径与 UI 文案可能随版本变化；豆包工作以界面实际字段为准。
- **DeepSeek Harness（DSH）**：DSH 为 developer preview，cordis patch 字段/路径与 CLI 参数（如 `$DSH_HOME/profiles/<name>/cordis.patch.yml`、`$DSH_HOME/cordis.patch.yml`、`dsh web --patch`、Web UI 默认端口、`toolCallTimeoutMs`、headers `!!js` 表达式）可能随版本变化；本仓库样例已按官方示例结构核对，但尚未在真实 DSH 环境完成端到端实测，以上均以 DSH 实际版本文档为准。DeepSeek 官方聊天/开放平台未发现公开第三方插件/MCP/技能市场且无官方插件索引；DSH 仅提供实验性“自定义插件索引”（用户自行添加 JSON 索引 URL），本仓库不承诺“官方插件市场上架”（截至 2026-12-16）。
- **ModelScope MCP 广场**：服务图标尺寸/格式要求、是否要求实名认证、审核周期、英文名（owner_name/mcp_server_name）表单校验规则以页面表单和审核提示为准，详见 [DOMESTIC_MARKETPLACE.md](DOMESTIC_MARKETPLACE.md)。
- **PyPI 发布状态**：截至 2026-12-15，`memory-engine-mcp` 在 PyPI 仍为 404（尚未发布）。发布前请使用本地 `pip install .`（安装后命令 `memory-engine`）；发布后 `pip install memory-engine-mcp` 与 `uvx --from memory-engine-mcp memory-engine --transport stdio` 才可用。

---

## 9. 相关文档

- [平台技能包源文件 platforms/skills/memory-engine/](../../platforms/skills/memory-engine/)
- [Trae 项目技能 .trae/skills/memory-engine/SKILL.md](../../.trae/skills/memory-engine/SKILL.md)
- [技能打包脚本 scripts/package_skills.py](../../scripts/package_skills.py)
- [国内市场上架与提交清单](DOMESTIC_MARKETPLACE.md)
- [国内平台提交材料包](DOMESTIC_SUBMISSION_KIT.md)
- [配置样例目录 examples/clients/](../../examples/clients/)
- [LLM JSON 配置示例 examples/llm/](../../examples/llm/README.md)
- [English Quick Start](../en/QUICKSTART.md)
- [API Reference（24 个工具）](../en/API_REFERENCE.md)
- [Architecture](../en/ARCHITECTURE.md)
- [Privacy Policy / 隐私政策](../../PRIVACY.md)
- [Security Policy / 安全策略](../../SECURITY.md)
- [Windows 部署指南](../windows-deploy-guide.md)
