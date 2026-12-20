# 国内平台上架提交材料包（Memory Engine v2.3.0）

> 适用版本：v2.3.0（`pyproject.toml` 版本 `2.3.0`，背景整理日期 2026-12-15，非发布日期）
>
> 仓库：<https://github.com/qq1009128320-dotcom/memory-engine>（public；尚未创建 GitHub Release 与 `v2.3.0` tag）
>
> 核查日期：2026-12-16；**2026-12-18 状态补充**：截至 2026-12-18 仍未认证、未提交、未审核、未发布，最新阻塞项、逐渠道状态、本地校验记录与完整待办见 [DOMESTIC_LAUNCH_CHECKLIST.md](DOMESTIC_LAUNCH_CHECKLIST.md)。平台规则可能变化，所有字段、审核流程与门槛以对应平台页面实际要求为准。
>
> **重要：本材料包仅准备文案、路径与模板，尚未完成任何平台认证、提交、审核、发布，也未发布 PyPI 包或创建 GitHub Release。所有登录、认证、上传、提交与发布必须由维护者本人使用本人账号完成。**
>
> CI 状态：当前 CI 仍为失败（本地 mypy 类型修复已完成待推送/复跑，**仍需推送后复核 CI**）；本材料包不宣称 CI 已通过。

本材料包与 [DOMESTIC_MARKETPLACE.md](DOMESTIC_MARKETPLACE.md)（上架计划与渠道卡片）、[DOMESTIC_LAUNCH_CHECKLIST.md](DOMESTIC_LAUNCH_CHECKLIST.md)（2026-12-18 上架准备核查清单与本地校验记录）、[DOMESTIC_CLIENTS.md](DOMESTIC_CLIENTS.md)（客户端接入步骤）配套使用。

---

## 1. 公共材料（所有渠道通用）

| 项目 | 内容 | 路径 / 说明 |
|---|---|---|
| 仓库 | `https://github.com/qq1009128320-dotcom/memory-engine` | 已确认 public，可匿名访问 |
| 版本 | `2.3.0` | `pyproject.toml` 为 `2.3.0`；仅 WorkBuddy 技能 frontmatter 含 `version: 2.3.0`（Trae / Qoder 技能无 `version` 字段）；`CHANGELOG.md` 已改为正式条目 `## [v2.3.0] - 2026-12-18`；已创建 `v2.3.0` tag 与 GitHub Release（附 sdist/wheel 构建产物），PyPI 仍未发布 |
| 开源协议 | MIT | [LICENSE](../../LICENSE) |
| 工具数量 | 24 个 MCP 工具 | 覆盖 Memory Tree、偏好、纠错、知识图谱；stdio / Streamable HTTP |
| 安装命令 | 当前主路径：仓库根目录 `pip install .`（安装后命令为 `memory-engine`） | PyPI 发行名 `memory-engine-mcp` **截至 2026-12-16 尚未发布（404）**；发布后才可用 `pip install memory-engine-mcp` 与 `uvx --from memory-engine-mcp memory-engine --transport stdio`。原 `memory-engine` 在 PyPI 已被第三方占用，**请勿执行 `pip install memory-engine`** |
| 图标与演示素材 | `assets/icon.png`（512×512 PNG）、`assets/icon.svg`（矢量源文件）、`assets/demo.gif`（演示 GIF） | [assets/icon.png](../../assets/icon.png)、[assets/demo.gif](../../assets/demo.gif) |
| 隐私 / 安全 / 许可 | 本地存储、无遥测、可选脚本外发说明；漏洞报告流程；MIT | [PRIVACY.md](../../PRIVACY.md)、[SECURITY.md](../../SECURITY.md)、[LICENSE](../../LICENSE) |
| 文档 | README（中英文）、国内客户端接入指南、上架计划、提交材料包 | [README.md](../../README.md)、[DOMESTIC_CLIENTS.md](DOMESTIC_CLIENTS.md)、[DOMESTIC_MARKETPLACE.md](DOMESTIC_MARKETPLACE.md) |
| 本地 MCP 配置样例 | JSON 客户端配置、DSH cordis patch YAML | [examples/clients/](../../examples/clients/) |
| 项目级配置文件 | Trae / Qoder / CodeBuddy / WorkBuddy / Kimi Code / Qwen Code | [`.trae/mcp.json`](../../.trae/mcp.json)、[`.mcp.json`](../../.mcp.json)、[`.workbuddy/mcp.json`](../../.workbuddy/mcp.json)、[`.kimi-code/mcp.json`](../../.kimi-code/mcp.json)、[`.qwen/settings.json`](../../.qwen/settings.json) |
| 技能打包 | 三平台源文件与打包脚本 | 源文件 `platforms/skills/memory-engine/{workbuddy,trae,qoder}/SKILL.md`；执行 `python scripts/package_skills.py` 生成 `dist/skills/*.zip`。**干净克隆后 `dist/` 不存在（被 `.gitignore` 忽略），提交前须先在本地执行该命令生成** |
| 本地验证 | 客户端配置/技能包/stdio 冒烟校验与回归测试（运行前先安装 dev 依赖：`pip install -r requirements-dev.txt`，脚本解析 YAML 需要 PyYAML，Python 3.10 还需 tomli） | `python scripts/verify_market_readiness.py`（可选 `--skip-stdio`）、`python -m pytest tests/test_domestic_docs.py tests/test_skills_packaging.py -q` |

### 1.1 通用文案（可直接复制）

**中文描述**：

> 为 AI Agent 提供四层持久记忆的本地优先 MCP 服务：记忆树向量检索、偏好学习、纠错记忆与知识图谱；SQLite + FAISS 本地存储，24 个工具，支持 stdio/HTTP。

**英文描述**：

> Local-first MCP server that gives AI agents four-layer persistent memory: a FAISS-backed memory tree, learned preferences, error memory, and a knowledge graph — 24 tools over stdio and Streamable HTTP, stored locally with SQLite + FAISS.

**标签建议**：记忆、知识管理、开发工具、MCP；可选英文标签：`mcp`、`agent-memory`、`memory`、`faiss`、`knowledge-graph`、`sqlite`、`local-first`。

**定位边界（所有渠道保持一致）**：本地优先、数据存本机、无遥测；MCP server 不调用外部 LLM/API（仅首次 embedding 从 Hugging Face 下载约 90MB 模型，可设置 `EMBEDDING_LOCAL_ONLY=1` 离线使用）；不提供云端托管；不宣称未实现的重型部署（Milvus/PostgreSQL/Redis）或性能基准数字。

### 1.2 通用本地 MCP 配置（stdio）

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

> 使用前需先安装：当前执行 `pip install .`（安装后提供 `memory-engine` 命令）；PyPI 发布后才可用 `pip install memory-engine-mcp` 或 `uvx --from memory-engine-mcp` 方式。

---

## 2. ModelScope MCP 广场（Batch 1）

- 官方入口：<https://modelscope.cn/mcp>
- 创建文档：<https://www.modelscope.cn/docs/mcp/create>（【官方已核实】）
- 核实状态：字段、公开选项、“仅本地可用”行为【官方已核实】；是否强制实名、图标校验细节、审核周期【未核实】。

### 2.1 可直接复制的字段建议表

| 字段 | 建议填写内容 | 说明 / 核实状态 |
|---|---|---|
| 英文名（`mcp_server_name`） | `memory-engine`（若页面为单字段“英文名称”，则填 `qq1009128320-dotcom/memory-engine`；若拆分为所有者 + 名称，则名称填 `memory-engine`，最终 MCP 服务 ID 为 `qq1009128320-dotcom/memory-engine`） | 官方创建文档说明英文名称由**所有者与名称**组成 MCP 服务 ID（`owner_name/mcp_server_name`）；字段是否拆分及校验以创建页为准（【官方已核实 / 以创建页为准】） |
| 展示名称 | `Memory Engine` | 简洁英文品牌名 |
| 中文描述 | 见 1.1 中文描述（约 30–100 字） | 准确、不夸大 |
| 英文描述 | 见 1.1 英文描述 | 一句话 / 短段 |
| 分类 / 标签 | 记忆、知识管理、开发工具、MCP；可加 `mcp`、`agent-memory`、`memory`、`faiss`、`knowledge-graph`、`sqlite`、`local-first` | 以页面可选项为准 |
| 服务图标 | `assets/icon.png`（512×512 PNG） | 创建表单将服务图标标为必填；平台要求的尺寸/格式/大小上限未确认，以上传页校验提示为准 |
| GitHub 仓库 | `https://github.com/qq1009128320-dotcom/memory-engine` | 需 public，且根目录 `README.md` 包含使用指引与 MCP 配置（当前 README 已包含）（【官方已核实】） |
| 是否公开 | **公开** | 官方页面仅提供公开选项（【官方已核实】） |
| 所有者 | 维护者本人 ModelScope 账号 / 组织 | 以页面实际选项为准 |
| 托管类型 | **仅本地可用**（不要选“可托管部署”） | 理由与限制见 2.2 |
| 传输方式 | 本地 stdio（`memory-engine --transport stdio`）；也支持本机 HTTP `http://127.0.0.1:8765/mcp` | 以页面字段为准 |
| 开源协议 | MIT | 见 [LICENSE](../../LICENSE) |

### 2.2 为什么托管类型选“仅本地可用”及限制

- 数据（`memory.db`、`faiss.index` 等）仅存储在本机用户数据目录；MCP server 不依赖外部数据库，也不调用外部 LLM/API（仅首次 embedding 下载模型，可离线禁用）。
- 典型使用方式是客户端通过 stdio 在本地拉起子进程，或用户在本机启动 `http://127.0.0.1:8765/mcp`；仓库不提供云端托管实例。
- 云端无法访问用户本地记忆数据，因此不选“可托管部署”，这也与“本地优先、数据不出本机、无遥测”的隐私定位一致，避免误导用户以为数据会被上传到云端。
- 官方创建文档说明（【官方已核实】）：选“仅本地可用”会**跳过自动部署检测**；平台**工具测试页不支持查看可用工具列表**。这是该托管类型的已知限制，审核/测试时按页面说明处理，必要时补充本地验证结果。
- 对“仅本地可用”类型，PyPI 发布不是强制前置条件；但公开文档中的 `pip install memory-engine-mcp` 与 `uvx --from memory-engine-mcp` 指引依赖发布，发布前统一以本地 `pip install .` 为主路径。

### 2.3 STDIO 配置 JSON

**PyPI 发布前（当前可用方式；需本机先执行 `pip install .`）**：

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

**PyPI 发布后才可用的 uvx 写法（截至 2026-12-16 尚未发布、当前不可用，勿写成已可用）**：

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

**本机 HTTP 写法（可选，需先启动 `memory-engine`）**：

```json
{
  "mcpServers": {
    "memory-engine": {
      "url": "http://127.0.0.1:8765/mcp"
    }
  }
}
```

### 2.4 未确认项（以创建页为准）

- 服务图标尺寸/格式/大小上限：创建表单标为必填，但官方未给出明确规格，以上传页校验提示为准（仓库已准备 512×512 PNG 与 SVG 源文件）。
- 是否要求实名认证或组织认证：**未找到官方依据（【未核实】）**，以创建页/审核反馈为准。
- 审核周期：未确认（【未核实】）。
- 英文名称字段拆分与校验规则：以表单校验提示为准。
- 是否需要 MCP 自检/协议校验报告：未确认；如页面要求，可在安装 dev 依赖（`pip install -r requirements-dev.txt`）后附 `python scripts/verify_market_readiness.py` 的本地运行结果（仅代表本地配置解析、技能包结构与 stdio 冒烟，不代表平台托管测试或客户端 UI 实测）。
- 是否要求填写安装/启动命令：若要求，使用本地 `pip install .` 后的 `memory-engine --transport stdio`（PyPI 发布后才写 `pip install memory-engine-mcp` / `uvx` 方案）。

### 2.5 【需本人操作】

1. 使用本人账号登录 ModelScope。
2. 进入 MCP 广场创建入口（<https://modelscope.cn/mcp>，参考创建文档 <https://www.modelscope.cn/docs/mcp/create>）。
3. 按 2.1 填写字段，上传 `assets/icon.png`，粘贴 2.3 的 STDIO 配置；确认“公开”与“仅本地可用”。
4. 若页面要求令牌、实名信息或额外确认，由本人按页面提示完成。
5. 提交并跟踪审核结果；审核通过后在 MCP 广场搜索 `Memory Engine` / `memory-engine` 核对条目展示、图标、文案、仓库链接与可见性。
6. 记录实际表单差异与审核反馈，由本人回填到 [DOMESTIC_MARKETPLACE.md](DOMESTIC_MARKETPLACE.md) 的未确认项。

---

## 3. WorkBuddy Skill（Batch 2）

- 官方入口：WorkBuddy 官网 <https://www.workbuddy.cn/>；开放平台 <https://open.workbuddy.cn/>。
- 核实状态：开放平台认证要求与本地导入入口【官方已核实】；ZIP 上限/审核时长/费用【第三方】。

### 3.1 ZIP 路径与内部结构

- 源文件：`platforms/skills/memory-engine/workbuddy/SKILL.md`
- ZIP 路径（本地生成）：`dist/skills/memory-engine-workbuddy-skill-2.3.0.zip`
- 生成命令：仓库根目录执行 `python scripts/package_skills.py`（干净克隆后 `dist/` 不存在，必须先执行）
- ZIP 内部结构：仅包含 `memory-engine/SKILL.md`（单文件）
- frontmatter 8 个必填字段：
  - `name`：`memory-engine`
  - `display_name`：`Memory Engine 记忆引擎`
  - `display_name_en`：`Memory Engine`
  - `description`：技能描述
  - `description_zh`：中文描述
  - `description_en`：英文描述
  - `version`：`2.3.0`（脚本校验与 `pyproject.toml` 一致）
  - `author`：`Memory Engine Team`
  - 可选：`allowed-tools`、`examples_zh`、`examples_en`
- 体积校验：打包脚本按 WorkBuddy 上限 3MB 校验；**ZIP ≤3MB 与审核约 7 个工作日、1% 费用为第三方信源，官方文档未载明（【第三方】）**，以上传页/开放平台页面为准。

### 3.2 认证门槛（官方已核实内容）

- 开放平台上架 Skill 需完成**个人实名认证或企业认证**（【官方已核实】）；具体认证材料、流程与时效以开放平台页面为准。
- 本地导入技能无需认证与审核（Batch 0）：市场左侧【专家·技能·连接器】→【技能】→ 右上角【添加技能】→【上传技能】，选择 `dist/skills/memory-engine-workbuddy-skill-2.3.0.zip`。

### 3.3 提交流程（提交 → 审核 → 待发布 → 本人点击发布）

1. `【需本人操作】` 登录 WorkBuddy 开放平台（<https://open.workbuddy.cn/>）。
2. `【需本人操作】` 按页面要求完成个人实名认证或企业认证。
3. `【需本人操作】` 在开放平台上传 `dist/skills/memory-engine-workbuddy-skill-2.3.0.zip`。
4. `【需本人操作】` 填写展示名称、中英文描述、图标 `assets/icon.png`、分类/标签等展示素材（以页面字段为准）。
5. `【需本人操作】` 提交审核，等待平台审核结果。
6. `【需本人操作】` 审核通过后状态为待发布，**必须由本人点击“发布”**，市场才会公开可见；未点击发布前不得宣称已发布。
7. `【需本人操作】` 记录实际审核耗时、页面反馈与任何限制，回填第三方未确认信息。

### 3.4 Connector 不适用说明

- WorkBuddy Connector 需要公网可访问的 HTTPS 服务；memory-engine 为本地 stdio / 本机 HTTP（`127.0.0.1`），没有公网 HTTPS 端点，也不提供 OAuth 回调服务，因此**不提交 Connector**。若未来提供托管服务再评估。

### 3.5 未确认项

- 官方文档未载明 ZIP 体积上限与审核时长；第三方资料称 ZIP ≤3MB、审核约 7 个工作日、1% 费用，均标注【第三方】，以平台实际页面为准。
- 认证审核时长、是否需要额外测试资料以开放平台页面为准。

---

## 4. Qoder CN Skill（Batch 2）

- 官方入口：Qoder 国内文档 <https://docs.qoder.cn/developers/quickstart>；发布中心 <https://open.qoder.cn>。
- 核实状态：发布中心流程、发布者认证、市场素材、自测报告与审核测试资料要求来自【官方摘要】；审核周期与本地技能导入入口【未核实】。

### 4.1 ZIP 路径与结构

- 源文件：`platforms/skills/memory-engine/qoder/SKILL.md`
- ZIP 路径（本地生成）：`dist/skills/memory-engine-qoder-skill-2.3.0.zip`
- 生成命令：`python scripts/package_skills.py`（干净克隆后必须先执行）
- ZIP 内部结构：顶层 `SKILL.md`（单文件）
- frontmatter 必填：
  - `name`：`memory-engine-mcp`（原 `memory-engine` 在 Qoder 平台提示已被占用：`extension_canonical_name_conflict`）
  - `description`：**50–300 字**，需包含触发场景、意图与边界；当前 description 已包含“不用于代码库事实检索/联网搜索”
- 体积上限：打包脚本按 Qoder 上限 20MB 校验（本包远小于该上限）。

### 4.2 发布者资料与认证

- 需登录开放平台（<https://open.qoder.cn>）填写发布者资料，并完成实名认证/企业认证（【官方摘要】）。
- 审核周期未确认（【未核实】）。
- 本地技能导入入口未确认（以 Qoder 客户端实际版本为准）。

### 4.3 提交步骤（官方摘要）

1. `【需本人操作】` 登录 Qoder 开放平台，进入发布中心，填写发布者资料并完成实名/企业认证。
2. `【需本人操作】` 进入“我的扩展” → “开始发布”。
3. `【需本人操作】` 上传 `dist/skills/memory-engine-qoder-skill-2.3.0.zip`。
4. `【需本人操作】` 补齐市场展示素材（名称、图标 `assets/icon.png`、描述、截图等，以页面字段为准）。
5. `【需本人操作】` 填写并上传自测报告（必须含真实实测内容与脱敏对话截图，模板见 4.4）。
6. `【需本人操作】` 若提审表单询问是否含 MCP 服务/连接器：本技能包仅含 `SKILL.md`，**不含 MCP 连接器、不含任何平台侧托管凭据**；按官方说明如实填写，**不要虚构凭据或测试账号**。
7. `【需本人操作】` 提交审核；审核通过后自动发布（【官方摘要】）。
8. `【需本人操作】` 记录审核周期与页面反馈，回填未确认项。

### 4.4 自测报告模板（可填写）

> **重要：以下所有场景、预期/实际结果与截图路径均为占位，待本人实测补充与脱敏，不得虚构。仓库内尚未完成 Qoder 客户端实测。**

```markdown
# Memory Engine 技能自测报告（Qoder CN）

- 测试人：（本人姓名 / 账号）
- 测试日期：YYYY-MM-DD
- 客户端版本：Qoder CN（版本号）
- 操作系统：Windows / macOS / Linux（版本）
- 技能包：`memory-engine-qoder-skill-2.3.0.zip`
- 本地 MCP：`memory-engine --transport stdio`（安装方式：pip install . ；PyPI 发布后可写 pip install memory-engine-mcp）
- 自测结论：（通过 / 不通过 + 说明）

## 1. 触发命中（技能是否被正确触发）
- 操作 / 对话示例：（待本人实测填写，例如“帮我把这个项目的长期偏好记下来”）
- 期望行为：（技能被加载并按指引调用 memory 工具）
- 实际结果：（待本人实测填写）
- 对话截图：（待本人实测补充与脱敏）`screenshots/qoder-trigger-01.png`

## 2. 资源读取（技能说明与工具参数理解）
- 操作 / 对话示例：让技能解释或调用 `memory_tree_ingest` / `memory_search` 的参数
- 期望行为：参数与 `SKILL.md` 一致，工具调用成功
- 实际结果：（待本人实测填写）
- 对话截图：（待本人实测补充与脱敏）`screenshots/qoder-resource-01.png`

## 3. 脚本执行（24 个 MCP 工具调用）
- 操作 / 对话示例：调用 `memory_stats` / `memory_health`；写入测试文本后 `memory_search`，再用 `memory_tree_delete` 清理
- 期望行为：返回 JSON 计数正常（新安装为 0），写入/搜索/删除成功
- 实际结果：（待本人实测填写）
- 对话截图：（待本人实测补充与脱敏）`screenshots/qoder-exec-01.png`

## 4. 边界与异常场景
- 场景 A：未配置 MCP 或 `memory-engine` 不在 PATH 时，技能应提示先安装/配置，不编造记忆结果
- 场景 B：首次 embedding 模型下载较慢或离线时，应给出可操作提示
- 场景 C：传入非法参数或空查询时，工具应返回清晰校验信息
- 实际结果：（待本人实测填写）
- 对话截图：（待本人实测补充与脱敏）`screenshots/qoder-edge-01.png`

## 5. 附件清单
- [ ] 脱敏对话截图（至少覆盖上述 4 类场景）
- [ ] 客户端版本与配置截图（可选）
- [ ] 测试记录日志（可选；须去除密钥与个人信息）
```

### 4.5 常见驳回原因（整理自审核要求与经验，非官方完整列表）

| 可能驳回原因 | 避免方式 |
|---|---|
| 自测报告缺失或内容空泛、与技能实际行为不符 | 按 4.4 实测填写，附脱敏对话截图；不得虚构 |
| `description` 过短或未写清触发场景/边界，或夸大能力（如宣称代码库事实检索/联网搜索） | 保持 50–300 字，明确只用于 Agent 长期记忆；沿用 skill 源文件 description |
| ZIP 结构不符合要求（非顶层 `SKILL.md`）或包含无关/敏感文件 | 用 `python scripts/package_skills.py` 生成，确认 ZIP 仅含顶层 `SKILL.md` |
| 提审勾选了 MCP 服务但缺少审核测试资料或凭据说明 | 如实说明本技能包不含 MCP 连接器；若平台要求补充本地服务说明，提供安装/启动与本地验证结果，不虚构凭据 |
| 展示素材不完整或版本/描述不一致 | 使用 `assets/icon.png`、统一版本 2.3.0 与文案，补齐市场截图 |

### 4.6 审核测试资料要求

- 自测报告为必交材料之一（【官方摘要】），需包含真实测试过程与脱敏截图。
- 本技能包（`memory-engine-qoder-skill-2.3.0.zip`）**仅含 `SKILL.md`，不含 MCP 连接器**；按平台官方说明处理 MCP 相关字段。若页面要求补充说明，可如实写明：“技能依赖用户本地安装的 `memory-engine` MCP 服务（stdio），无平台侧托管凭据与公网端点”，并附安装命令与本地验证方式。**不要虚构凭据、测试账号或未实测的结果。**
- `【需本人操作】` 完成认证 → 实测并填写自测报告 → 上传 ZIP 与素材 → 提交审核。

---

## 5. 本地客户端接入材料与项目级配置（零审核）

仓库新增/已有以下项目级配置文件，内容与 `examples/clients/` 样例一致（`.workbuddy/mcp.json` 与 `workbuddy-mcp.json` 相同、`.kimi-code/mcp.json` 与 `kimi-code-mcp.json` 相同、`.qwen/settings.json` 与 `qwen-settings.json` 相同；`.trae/mcp.json`、`.mcp.json` 为通用 stdio 配置）：

| 客户端 | 项目级配置（仓库内） | 对应样例 | 官方入口/文档 | 接入与验证步骤 |
|---|---|---|---|---|
| Trae CN | [`.trae/mcp.json`](../../.trae/mcp.json)；项目技能 [`.trae/skills/memory-engine/SKILL.md`](../../.trae/skills/memory-engine/SKILL.md) | [`examples/clients/trae.mcp.json`](../../examples/clients/trae.mcp.json) | <https://www.trae.cn/>、<https://docs.trae.ai/> | 在设置中开启“项目级 MCP”并信任目录，重启后调用 `memory_stats` / `memory_health`；全局 MCP 路径未确认（以实际版本为准） |
| WorkBuddy | [`.workbuddy/mcp.json`](../../.workbuddy/mcp.json) | [`examples/clients/workbuddy-mcp.json`](../../examples/clients/workbuddy-mcp.json) | <https://www.workbuddy.cn/>、<https://open.workbuddy.cn/> | 保存后重启，连接器面板点击 **Trust**，调用工具验证；可本地【上传技能】导入 workbuddy ZIP |
| Qoder CN | [`.mcp.json`](../../.mcp.json) | [`examples/clients/qoder-mcp.json`](../../examples/clients/qoder-mcp.json) | <https://docs.qoder.cn/developers/quickstart>、<https://open.qoder.cn> | 项目 `.mcp.json` 或用户级 `~/.qoder-cn/mcp.json`，或 CLI `qoder mcp add ...`；保存后重启并调用工具验证 |
| CodeBuddy | [`.mcp.json`](../../.mcp.json) | [`examples/clients/codebuddy-mcp.json`](../../examples/clients/codebuddy-mcp.json) | <https://www.codebuddy.cn/> | 保存后重启并调用工具验证；用户级路径 `~/.codebuddy/.mcp.json` 存在版本差异，以实际版本为准 |
| Kimi Code | [`.kimi-code/mcp.json`](../../.kimi-code/mcp.json) | [`examples/clients/kimi-code-mcp.json`](../../examples/clients/kimi-code-mcp.json) | <https://www.kimi.com/code/>、<https://www.kimi.com/code/docs/> | 保存后重启，调用 `memory_stats` / `memory_health` 验证；用户级 `~/.kimi-code/mcp.json` |
| Qwen Code | [`.qwen/settings.json`](../../.qwen/settings.json) | [`examples/clients/qwen-settings.json`](../../examples/clients/qwen-settings.json) | <https://www.alibabacloud.com/help/zh/model-studio/qwen-code>、<https://github.com/QwenLM/qwen-code> | 合并 `mcpServers` 字段（保留已有字段），重启后调用工具验证；用户级 `~/.qwen/settings.json` |
| 豆包工作 | 无项目级文件，使用 UI 添加自定义插件（STDIO） | [examples/clients/](../../examples/clients/) 通用 stdio JSON | <https://www.doubao.com/work/docs/zh-cn/articles/705018132598-plugins> | 插件 → 添加自定义插件 → STDIO；command=`memory-engine`，args=`--transport`、`stdio`；保存启用后调用工具验证 |
| DeepSeek Harness（DSH） | 无项目级 mcp.json，使用 cordis patch 样例 | [`deepseek-harness.yaml`](../../examples/clients/deepseek-harness.yaml)、[`deepseek-harness-http.yaml`](../../examples/clients/deepseek-harness-http.yaml) | <https://github.com/deepseek-ai/deepseek-harness> | 将 `- insert:` 条目合并进 `$DSH_HOME/profiles/<name>/cordis.patch.yml` 或 `$DSH_HOME/cordis.patch.yml`（或 `dsh web --patch` 临时加载），`npx @deepseek-ai/dsh web` 启动后调用 `mcp__memory__memory_stats` / `mcp__memory__memory_health`；DSH 为 developer preview，尚未在真实 DSH 环境端到端实测；DeepSeek 没有官方插件索引，仅实验性“自定义插件索引” |

### 5.1 通用验证命令与范围说明

运行本地验证前先安装 dev 依赖：`pip install -r requirements-dev.txt`（校验脚本解析 YAML 需要 PyYAML，Python 3.10 还需 tomli；也可至少执行 `pip install PyYAML`）。

```bash
# 0) 首次运行前安装 dev 依赖（verify_market_readiness.py 解析 YAML 需要 PyYAML，Python 3.10 还需 tomli）
pip install -r requirements-dev.txt

# 1) 生成可上传的技能 ZIP（dist/ 被 .gitignore 忽略，干净克隆后必须先执行）
python scripts/package_skills.py

# 2) 本地市场就绪校验（客户端配置解析、技能 ZIP 临时构建校验、stdio MCP 冒烟与 24 工具检查）
python scripts/verify_market_readiness.py
# 可选跳过 stdio 冒烟：
python scripts/verify_market_readiness.py --skip-stdio

# 3) 文档与技能打包回归测试
python -m pytest tests/test_domestic_docs.py tests/test_skills_packaging.py -q
```

**验证范围边界**：以上脚本通过仅代表本地自动化结构校验（配置 JSON/YAML 可解析、技能 ZIP 名称/内部路径/frontmatter、stdio 冒烟与 24 工具）通过；**仍需用户在本机客户端 UI 中导入配置/技能、点击 Trust、重启后实测**，并保存客户端版本、配置路径与脱敏截图。不要宣称已在客户端 UI 实测。

---

## 6. 官方来源与核实状态（核查日期：2026-12-16）

| 来源 | URL | 核实状态 |
|---|---|---|
| ModelScope MCP 广场 / 创建文档 | <https://modelscope.cn/mcp>、<https://www.modelscope.cn/docs/mcp/create> | 【官方已核实】字段、公开、“仅本地可用”行为；是否强制实名与审核周期【未核实】 |
| WorkBuddy 官网 / 开放平台 | <https://www.workbuddy.cn/>、<https://open.workbuddy.cn/> | 认证要求与本地导入【官方已核实】；ZIP ≤3MB、审核约 7 个工作日、1% 费用【第三方】 |
| Qoder 国内文档 / 发布中心 | <https://docs.qoder.cn/developers/quickstart>、<https://open.qoder.cn> | 【官方摘要】发布流程、认证、素材、自测报告与审核测试资料；审核周期、本地技能导入入口【未核实】 |
| Trae CN | <https://www.trae.cn/>、<https://docs.trae.ai/> | 【官方摘要】项目级 MCP、技能规范与本地导入；全局 MCP 路径【未核实】 |
| CodeBuddy | <https://www.codebuddy.cn/> | 【官方入口】；用户级路径存在版本差异【未核实】 |
| Kimi Code | <https://www.kimi.com/code/>、<https://www.kimi.com/code/docs/> | 【官方入口 / 官方摘要】 |
| Qwen Code | <https://www.alibabacloud.com/help/zh/model-studio/qwen-code>、<https://github.com/QwenLM/qwen-code> | 【官方已核实】`settings.json` 的 `mcpServers` |
| 豆包工作 | <https://www.doubao.com/work/docs/zh-cn/articles/705018132598-plugins> | 【官方摘要】UI 自定义插件、STDIO 支持 |
| DeepSeek Harness（DSH） | <https://github.com/deepseek-ai/deepseek-harness> | 【官方已核实】开源仓库、developer preview、`@deepseek-ai/dsh-mcp-client`；无官方插件索引、仅实验性“自定义插件索引”；尚未在真实 DSH 环境端到端实测 |
| 官方 MCP 注册表（预览版） | <https://registry.modelcontextprotocol.io/> | 【官方入口 / 预览版，细节未核实】 |
| PyPI | <https://pypi.org/project/memory-engine-mcp/> | 2026-12-16 访问 404（未发布） |
| GitHub Releases | <https://github.com/qq1009128320-dotcom/memory-engine/releases> | 仓库 public；尚未创建 Release / tag |

---

## 7. 用户本人操作清单

> 以下事项均未完成，保持未勾选；登录、认证、上传、提交、发布必须由维护者本人完成。

- [ ] 需本人操作：先安装 dev 依赖 `pip install -r requirements-dev.txt`，完成 `python scripts/package_skills.py` 生成 `dist/skills/*.zip`，并运行 `python scripts/verify_market_readiness.py` 与回归测试留存本地结果
- [ ] 需本人操作：ModelScope 登录 → 创建 MCP 服务（“仅本地可用”）→ 上传图标与字段 → 提交并跟踪审核
- [ ] 需本人操作：WorkBuddy 开放平台登录 → 实名/企业认证 → 上传 Skill ZIP 与素材 → 提交 → 审核通过后点击发布
- [ ] 需本人操作：Qoder 开放平台登录 → 认证 → 本机实测并填写自测报告（不得虚构）→ 上传 Skill ZIP 与素材 → 提交审核
- [ ] 需本人操作：在 Trae CN / Qoder CN / WorkBuddy / CodeBuddy / Kimi Code / Qwen Code / 豆包工作 本机客户端 UI 导入配置与技能、信任/重启并实测，保存脱敏截图与日志
- [ ] 需本人操作：在真实 DSH 环境完成 cordis patch 端到端实测（developer preview，尚未实测）
- [ ] 需本人操作（可选前置）：推送并复核 CI（mypy 修复已完成待推送/复跑）、创建 GitHub Release 与 `v2.3.0` tag、登录 PyPI 发布 `memory-engine-mcp` 后验证 uvx

---

## 8. 可选后续渠道（未核实 / 有前置条件）

- **官方 MCP 注册表（预览版）**：<https://registry.modelcontextprotocol.io/>。前置条件：先发布 npm 或 PyPI 包并使用 GitHub 登录；本项目为 Python 包，需先发布 PyPI `memory-engine-mcp`（当前 404 未发布）。提交 schema、审核机制、对本地 stdio 服务的支持情况均未核实；不宣称已提交。
- **ModelScope Skills 中心**：仅记录为待核实渠道；入口 URL、Skill 规范、ZIP 结构、审核流程均未核实，**不当作已就绪**，需本人登录核实后再评估是否复用三平台技能文件。
- **第三方 marketplace / 第三方插件索引**：schema 与审核规则未核实，仓库不宣称已准备或已提交。
- **Dify GitHub 路径**：Dify 插件体系需按 Dify 规范重写且偏 HTTP/公网服务；从 GitHub 安装/分发的具体要求未核实，仅作为后续评估项。
- **暂缓渠道**（Coze、阿里云百炼、腾讯 CloudBase、腾讯云 MCP 广场、Qoder 插件/连接器等）：原因见 [DOMESTIC_MARKETPLACE.md](DOMESTIC_MARKETPLACE.md) 第 3.5 节。
