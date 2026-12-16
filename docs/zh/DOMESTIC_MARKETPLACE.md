# 国内市场上架与提交清单（Memory Engine）

> 适用版本：v2.3.0（2026-12-15）  
> 仓库：<https://github.com/qq1009128320-dotcom/memory-engine>（已确认 public，可匿名访问）  
> PyPI 发行名：`memory-engine-mcp`（安装后命令为 `memory-engine`；原 `memory-engine` 已被第三方占用）。**截至 2026-12-15，`memory-engine-mcp` 在 PyPI 尚未发布（访问为 404）**，发布前请以本地 `pip install .` 为主路径。  
> 调研时间：2026-12-15。平台规则与审核门槛可能变化，**所有上架/提交以对应平台页面实际要求为准**。

> **重要：以下所有账号登录、实名/企业认证、Token 配置与点击“提交/发布”的操作，必须由项目维护者本人使用自己的账号完成，助手无法代替登录或提交。**

本清单分为：分批计划（Batch 0 / 1 / 2）、首批 ModelScope MCP 广场上架材料与步骤、第二批需账号/审核渠道、暂缓渠道与原因、账号/决策事项、发布后验证与发现清单。

---

## 1. 分批计划（Batch 0 / 1 / 2）

| 批次 | 范围 | 前置条件 / 阻塞 | 状态 |
|---|---|---|---|
| **Batch 0：立即可用（零审核）** | 本地 MCP 配置接入（Trae CN、Qoder CN、WorkBuddy、CodeBuddy 等）；仓库分发三平台技能文件 `platforms/skills/memory-engine/{workbuddy,trae,qoder}/SKILL.md` 与 Trae 项目技能 `.trae/skills/memory-engine/SKILL.md`；`python scripts/package_skills.py` 生成 `dist/skills/*.zip`；WorkBuddy 本地【上传技能】导入 ZIP；Trae 在 设置 > 技能与命令 上传单个 `SKILL.md`/zip 或使用项目技能 | 无需平台账号与审核；用户需先本地安装 `pip install .` 并配置 `memory-engine --transport stdio` | 已有可交付物；待本机实测记录 |
| **Batch 1：首批公开发现** | ModelScope MCP 广场（托管类型“仅本地可用”）；PyPI 发布 `memory-engine-mcp` 2.3.0；GitHub 仓库保持 public | ModelScope：维护者本人登录提交，是否实名、图标尺寸/格式与审核周期以页面为准；PyPI：维护者账号 + API Token/Trusted Publishing（当前 404 未发布；发布是 uvx 指引的前置条件，对 ModelScope“仅本地可用”托管类型为可选项） | GitHub public 已确认；ModelScope 与 PyPI 待维护者执行 |
| **Batch 2：需认证/审核渠道** | WorkBuddy 开放平台 Skill 上架；Qoder 开放平台技能（发布中心 open.qoder.cn）；Trae MCP 市场（无公开第三方提交入口，待确认）；CodeBuddy 插件后续评估；Qoder 插件/连接器**不纳入**；其他暂缓渠道 | WorkBuddy：个人实名/企业认证；Qoder 技能：发布者认证/实名 + 自测报告/审核（审核周期未确认）；其他规则以平台页面为准 | 待账号/认证与审核；Qoder 插件/连接器明确不做 |

---

## 2. 首批：ModelScope MCP 广场（魔搭）

ModelScope MCP 广场支持自助创建 MCP 服务，是首批公开可发现的入口。本项目的 MCP 服务为本地 stdio/本地 HTTP 运行，数据存本机 SQLite/FAISS，因此托管类型应选择 **“仅本地可用”**（平台会跳过自动部署检测）。GitHub 仓库已确认 public（<https://github.com/qq1009128320-dotcom/memory-engine>）。

### 2.1 可直接复制的基础信息

| 字段 | 建议填写内容 | 说明 |
|---|---|---|
| GitHub 地址 | `https://github.com/qq1009128320-dotcom/memory-engine` | 已确认仓库为 public；根目录 README 需包含使用指引与 MCP 配置（当前 README 已包含） |
| 英文名（`owner_name` / `mcp_server_name`） | `qq1009128320-dotcom/memory-engine` | 按 `owner/name` 格式填写；若页面拆分字段或要求其它唯一标识格式，以表单校验提示为准 |
| 展示名称 | `Memory Engine` | 简洁英文品牌名 |
| 所有者 | 维护者的 ModelScope 账号 / 组织 | 以页面实际选项为准 |
| 是否公开 | **公开** | 页面仅提供公开选项 |
| 中文描述 | 见下方文案 | 约 30–100 字，吸引人且准确 |
| 英文描述 | 见下方文案 | 一句话/短段 |
| 分类/标签建议 | 记忆、知识管理、开发工具、MCP（另有页面可选项时按需选择） | 标签可加：`mcp`、`agent-memory`、`memory`、`faiss`、`knowledge-graph`、`sqlite`、`local-first` |
| 托管类型 | **仅本地可用**（跳过自动部署检测） | 原因见 2.2；不选择“可托管部署” |
| 服务图标 | **必填**；使用仓库 `assets/icon.png`（512×512 PNG，另有 `assets/icon.svg` 源文件） | 平台要求的图标尺寸/格式未确认，以上传页校验为准 |
| 传输方式 | 本地 stdio（客户端本地拉起 `memory-engine --transport stdio`）；也支持本地 HTTP | 以页面字段为准 |
| 开源协议 | MIT | 见 `LICENSE` |

**中文描述（可直接复制）**：

> 为 AI Agent 提供四层持久记忆的本地优先 MCP 服务：记忆树向量检索、偏好学习、纠错记忆与知识图谱；SQLite + FAISS 本地存储，24 个工具，支持 stdio/HTTP。

**英文描述（可直接复制）**：

> Local-first MCP server that gives AI agents four-layer persistent memory: a FAISS-backed memory tree, learned preferences, error memory, and a knowledge graph — 24 tools over stdio and Streamable HTTP, stored locally with SQLite + FAISS.

### 2.2 为什么托管类型选“仅本地可用”

- 数据（`memory.db`、`faiss.index` 等）仅存储在本机用户数据目录，MCP server 不依赖外部数据库，也不调用外部 LLM/API（仅首次 embedding 时下载模型，可离线禁用）。
- `memory-engine` 典型使用方式是客户端通过 stdio 在本地拉起子进程，或用户在本机启动 `http://127.0.0.1:8765/mcp`；仓库不提供云端托管实例。
- 因此不适用平台自动托管部署（云端无法访问用户本地记忆数据），选“仅本地可用”后平台会跳过自动部署检测；这也与产品“本地优先、无遥测”的隐私定位一致，避免误导用户以为数据会被上传到云端。
- 对“仅本地可用”类型，PyPI 发布不是强制前置条件；但文档中的 `pip install memory-engine-mcp` / `uvx --from memory-engine-mcp` 指引依赖发布。当前 `memory-engine-mcp` 仍为 404 未发布，发布前所有文档以本地 `pip install .`（安装后 command=`memory-engine`）为主路径，配置样例主路径保持 `memory-engine --transport stdio`。

### 2.3 前置条件

- [ ] GitHub 仓库为 **public**，可匿名访问（已确认：<https://github.com/qq1009128320-dotcom/memory-engine>）；README 渲染与安装/配置/隐私政策链接复核：截至 2026-12-16 CI badge 为 failing，待 CI 修复后复核。
- [ ] 仓库根 README 含使用指引与 MCP 配置片段（当前已包含，提交前复核）。
- [ ] 仓库包含国内接入文档与配置样例：`docs/zh/DOMESTIC_CLIENTS.md`、`docs/zh/DOMESTIC_MARKETPLACE.md`、`examples/clients/`、根目录 `.trae/mcp.json` 与 `.mcp.json`。
- [ ] 平台技能包与本地可发现文件：`platforms/skills/memory-engine/{workbuddy,trae,qoder}/SKILL.md`、`.trae/skills/memory-engine/SKILL.md`、`scripts/package_skills.py`（生成的 `dist/skills/*.zip` 可本地导入 WorkBuddy/Trae）。
- [ ] `PRIVACY.md`、`SECURITY.md`、`CHANGELOG.md`、`LICENSE` 可访问且内容与版本一致（v2.3.0）。
- [ ] PyPI 发布为**可选**（“仅本地可用”不强制）：当前 `memory-engine-mcp` 仍为 404 未发布；发布前以本地 `pip install .` 为主路径（安装后 command=`memory-engine`），发布后再使用 `pip install memory-engine-mcp` 与 `uvx --from memory-engine-mcp memory-engine --transport stdio`。注意**不要**发布到已被第三方占用的 `memory-engine`。
- [ ] `examples/clients/` 中 JSON 均可解析、与文档一致（`workbuddy-mcp.json` 含 `"type": "stdio"`）。
- [ ] 图标文件 `assets/icon.png` 有效；ModelScope 服务图标为必填项，尺寸/格式要求以页面校验为准（尺寸未确认）。

### 2.4 提交步骤（维护者本人登录操作）

1. 使用你的账号登录 ModelScope（<https://modelscope.cn/>）。
2. 进入 **MCP 广场**，找到 **创建 MCP 服务** 入口。
3. 按表单填写：
   - GitHub 地址：`https://github.com/qq1009128320-dotcom/memory-engine`
   - 英文名（`owner_name` / `mcp_server_name`）：`qq1009128320-dotcom/memory-engine`
   - 展示名称：`Memory Engine`
   - 所有者：你的账号 / 组织
   - 中文描述、英文描述（复制 2.1 文案）
   - 是否公开：公开（页面仅公开选项）
   - 分类/标签：记忆 / 知识管理 / 开发工具 / MCP
   - 托管类型：**仅本地可用**（平台跳过自动部署检测）
   - 服务图标：上传 `assets/icon.png`（必填；尺寸/格式以页面校验为准）
4. 检查预览信息无误后提交，等待平台审核。
5. 审核通过后，在 MCP 广场列表页/搜索框搜索 `Memory Engine`、`memory-engine` 或仓库标识，确认条目公开可见、图标与文案正确、链接可跳转。
6. 记录实际审核结果与任何页面反馈；若页面要求补充材料（如实名信息、协议确认），按页面提示由维护者本人完成。

### 2.5 提交前检查清单

- [ ] README 与安装文档将本地安装 `pip install .` 作为当前主路径（安装后命令 `memory-engine`），并明确“PyPI 尚未发布（404）；发布后使用 `pip install memory-engine-mcp` / uvx”，同时明确“勿安装旧名 `memory-engine`”。
- [ ] README/文档中包含可直接复制的 stdio JSON 配置与 HTTP `url` 配置。
- [ ] 有隐私政策链接（`PRIVACY.md`）与安全说明（`SECURITY.md`），且与实现一致（本地存储、无遥测、首次模型下载说明）。
- [ ] 版本号统一为 `2.3.0`（README、CHANGELOG、配置文档一致；三平台 SKILL.md 与 `deploy.sh` 版本一致）。
- [ ] 仓库 URL 可访问、无 404；上传图标文件有效（平台尺寸/格式要求以上传页为准）。
- [ ] 工具数量表述为 24 个，与实际注册一致。
- [ ] 中文文档链接可达：`docs/zh/DOMESTIC_CLIENTS.md`、`docs/zh/DOMESTIC_MARKETPLACE.md`。
- [ ] 标签/分类不夸大（不写未实现的 Heavy 部署、云托管等）。

### 2.6 未确认点（以页面实际为准）

- **服务图标尺寸/格式**：创建表单将服务图标标为必填，但平台要求的尺寸、格式、大小上限未确认，以上传页校验提示为准（仓库已准备 512×512 PNG 与 SVG 源文件）。
- **是否要求实名认证**：截至 2026-12-15 未确认 ModelScope 创建 MCP 服务是否强制个人实名或组织认证；以页面提示/审核反馈为准。
- **审核周期**：未确认具体时长，以提交后页面状态与通知为准。
- **英文名字段**：页面字段为 `owner_name` / `mcp_server_name`（或等效拆分），格式以表单校验提示为准。
- **是否需要 MCP 自检/协议校验报告**：未确认；如平台要求，可补充本地 stdio/HTTP 冒烟测试记录。
- **是否要求额外托管说明**：本项目选择“仅本地可用”，若表单要求填写安装/启动命令，使用本地安装 `pip install .` 后的 `memory-engine --transport stdio`（PyPI 发布后可用 `pip install memory-engine-mcp` 或 `uvx --from memory-engine-mcp memory-engine --transport stdio`），详见 `docs/zh/DOMESTIC_CLIENTS.md`。
- **PyPI 现状**：`memory-engine-mcp` 截至 2026-12-15 仍为 404（未发布）；发布对“仅本地可用”托管类型是可选项，但 uvx 指引依赖发布。

### 2.7 首批其他可发现入口（无需审核）

- 仓库根目录已提供 `.trae/mcp.json` 与 `.mcp.json`：用户克隆/打开仓库后，可在 Trae CN、Qoder CN、CodeBuddy 等项目级 MCP 客户端中直接发现（前提：已完成本地安装 `pip install .`）。
- 仓库自带 `.trae/skills/memory-engine/SKILL.md`（Trae 项目技能）与 `platforms/skills/memory-engine/{workbuddy,trae,qoder}/SKILL.md`；用户可运行 `python scripts/package_skills.py` 生成 `dist/skills/*.zip`，按 `docs/zh/DOMESTIC_CLIENTS.md` 第 4 节在 WorkBuddy（上传技能）或 Trae（设置 > 技能与命令）本地导入，无需审核。
- README 的“国内平台接入 / Domestic Clients”章节与 `docs/zh/` 文档可被搜索引擎与 GitHub 索引。
- 各客户端本地配置接入（用户级/项目级）均为零审核路径，不依赖平台市场上架。

---

## 3. 第二批：需账号/审核的渠道清单与门槛

以下渠道需要平台账号认证、材料准备和人工审核，**属于第二批**；所有规则以平台官方页面为准。

### 3.1 渠道清单

| 渠道 | 类型 | 已确认规则与门槛（截至 2026-12-15 调研） | 计划与状态 |
|---|---|---|---|
| WorkBuddy（腾讯）开放平台 Skill | Skill 上架 | 本地导入入口已确认：市场左侧【专家·技能·连接器】→【技能】→ 右上角【添加技能】→【上传技能】；`SKILL.md` 必填 8 个 frontmatter 字段：`name`、`display_name`、`display_name_en`、`description`、`description_zh`、`description_en`、`version`、`author`（可选 `allowed-tools`、`examples_zh`、`examples_en`）；`name` 建议 kebab-case（`memory-engine`）、`version: 2.3.0`、`author: Memory Engine Team`；目录结构 `{skill-name}/SKILL.md`，上传 ZIP 建议内为 `memory-engine/SKILL.md`；开放平台上架需个人实名/企业认证。**ZIP ≤3MB 与约 7 个工作日来自第三方信源，官方文档未载，以上传页/平台页面为准** | **第二批**；源文件、打包脚本与本地导入说明已就绪（`platforms/skills/memory-engine/workbuddy/SKILL.md`、`dist/skills/memory-engine-workbuddy-skill-2.3.0.zip`） |
| Qoder CN 开放平台技能 | 技能发布 | 技能包 ZIP ≤20MB、顶层 `SKILL.md`；frontmatter 必填 `name`、`description`（建议 50–300 字，含场景/意图/边界），可选 `references/`、`scripts/`、`assets/`；通过发布中心（open.qoder.cn）提交技能、自测报告并审核；需发布者认证/实名，审核周期未确认 | **第二批**；已准备 `platforms/skills/memory-engine/qoder/SKILL.md` 与 `dist/skills/memory-engine-qoder-skill-2.3.0.zip`，待认证/提交 |
| Qoder CN 开放平台插件 | 插件上架 | 官方要求插件依赖随包交付且 ZIP ≤20MB、无 Python runtime 变量 | **不建议首批投入 / 不纳入首批**（原因见 3.2） |
| Qoder CN 开放平台连接器 | 连接器上架 | 需企业认证 + HTTPS + OAuth | **不纳入首批**（与本地优先定位不匹配，暂不做） |
| CodeBuddy（腾讯）插件 | 插件系统 | 插件体系后续开放，门槛未确认 | 后续/待确认 |
| Trae CN 市场 | MCP 市场 / 技能 | 技能规范已确认：项目 `<workspace>/.trae/skills/{skill_name}/SKILL.md`；全局 Windows `%userprofile%/.trae-cn/skills/{skill_name}/SKILL.md`、macOS/Linux `~/.trae-cn/skills/{skill_name}/SKILL.md`；UTF-8；frontmatter 必填 `name`、`description`，可选 `user-invocable`（默认 true）、`disable-model-invocation`（默认 false）；本地导入在 设置 > 技能与命令 上传单个 `SKILL.md` 或包含 `SKILL.md` 的 zip，项目技能需目录信任；**MCP 市场无公开第三方提交入口** | 本地导入无需审核、已可用（`.trae/skills/memory-engine/SKILL.md`、`dist/skills/memory-engine-trae-skill-2.3.0.zip`）；市场上架不阻塞 |
| DeepSeek Harness（DSH） | 自建索引 / Cordis patch 配置样例 | DSH 为官方开源 Agent 运行时（developer preview），使用 `@deepseek-ai/dsh-mcp-client` 的 cordis patch YAML（顶层 `- insert:` 条目）；**DeepSeek 官方聊天/开放平台未发现公开第三方插件/MCP/技能市场，也无官方插件索引**（截至 2026-12-15/16）。DSH 仅提供实验性“自定义插件索引”（用户自行添加 JSON 索引 URL），官方明确目前没有官方插件索引 | 可选：在文档/自建索引中提供 YAML 配置样例（`examples/clients/deepseek-harness*.yaml`），不做“官方市场上架”承诺；尚未在真实 DSH 环境端到端实测 |

> 说明：Trae 的 MCP 市场无公开第三方提交入口；技能可通过项目目录或 设置 > 技能与命令 本地导入，不需要审核。WorkBuddy 的 Skill 本地导入已可使用（Batch 0），仅“开放平台市场公开发布”需要认证与审核（Batch 2）。

### 3.2 Qoder 插件与连接器：不纳入首批（结论与原因）

- **Qoder 插件不纳入首批**：官方插件规范要求依赖随包交付且 ZIP ≤20MB、无 Python runtime 变量；memory-engine 依赖 Python 运行时与 `sentence-transformers`、`faiss-cpu` 等重依赖，无法随包交付；改用 `uvx` 或要求用户自装 CLI 是否过审未确认。因此不做 Qoder 插件提交；首批以本地 MCP 配置 + 文档 + 技能源文件为主，Qoder 技能按 3.1 作为第二批提交。
- **Qoder 连接器不纳入首批**：需要企业认证 + 公网 HTTPS + OAuth，与 memory-engine“本地优先、数据不出本机、无公网托管”定位不匹配。

---

## 4. 暂缓渠道与原因

| 渠道 | 暂缓原因 |
|---|---|
| Coze（扣子） | 需要公网 HTTPS 回调/托管服务与平台审核；当前定位为本地 stdio/本地 HTTP，不部署公网服务。 |
| 阿里云百炼 | 需要阿里云账号，可能涉及函数计算（FC）计费或注册公网 HTTP 服务；首批暂缓。 |
| 腾讯云 MCP 广场 | 企业级门槛/审核规则未确认，且与 WorkBuddy / CodeBuddy 路径重叠；暂缓。 |
| 腾讯 CloudBase（云开发） | 要求服务不读取用户本地数据/采用云托管形态，与本项目“本地 SQLite/FAISS、数据不出本机”的定位冲突；暂缓。 |
| Dify | 插件体系需按 Dify 规范重写且偏 HTTP-only/公网服务，工作量大；暂缓。 |

---

## 5. 账号与决策事项（需维护者本人执行）

### 5.1 PyPI 发布（前置关键路径；当前状态：未发布，404）

- **当前状态（2026-12-15）**：PyPI 上 `memory-engine-mcp` 尚不存在（页面 404）。发布前，用户与文档均以**本地安装 `pip install .`** 为主路径，安装后命令为 `memory-engine`，MCP 配置主路径保持 `memory-engine --transport stdio`（已可本地安装工作）；`pip install memory-engine-mcp` 与 `uvx --from memory-engine-mcp memory-engine --transport stdio` 标注为“发布后可用”。
- 需要：维护者本人的 PyPI 账号、API Token 或配置 Trusted Publishing；建议开启双因素认证（2FA）。
- 发布名称：**`memory-engine-mcp`**（版本 `2.3.0`）；**不要**上传到旧名 `memory-engine`（已被第三方占用）。发布前确认 `pyproject.toml` 已为 `name = "memory-engine-mcp"`，且 `[project.scripts]` 为 `memory-engine = "memory_server:main"`。
- 首次发布建议先检查构建产物内容（包名、版本、入口点、包含的模块/schema 数据）：

```bash
python -m build
twine check dist/*
# 可选：先传 TestPyPI 验证安装（名称在 TestPyPI 可用时）
# twine upload --repository testpypi dist/*
twine upload dist/*
```

- 上传后立即检查 PyPI 项目页：名称 `memory-engine-mcp`、版本 2.3.0、README 渲染、安装命令、console script 说明、图标/链接无误。
- 发布后检查 `pip index versions memory-engine-mcp` 与国内镜像（如清华 TUNA `pip install memory-engine-mcp -i https://pypi.tuna.tsinghua.edu.cn/simple`，镜像同步可能有延迟）；确认 `pip install memory-engine-mcp` 与 `uvx --from memory-engine-mcp memory-engine --transport stdio` 可用后，再更新文档中“发布后可用”的标注。

### 5.2 公开仓库与镜像

- GitHub 仓库 `https://github.com/qq1009128320-dotcom/memory-engine` 已确认 **public**（2026-12-15 复核：README、LICENSE、PRIVACY、SECURITY、docs/zh、examples/clients 均可匿名访问）。
- 可选：创建 GitCode / Gitee 镜像（部分国内平台/用户访问更快；若 ModelScope 页面偏好国内托管可补充镜像链接）。镜像需保持与 GitHub 同步并注明主仓库。

### 5.3 实名 / 企业认证

- ModelScope（首批）：是否需实名以页面实际为准，由维护者本人完成。
- Qoder 开放平台技能（第二批）：发布者认证/实名，审核周期未确认；Qoder 插件**不纳入首批**（原因见 3.2）；连接器需企业认证（暂不做）。
- WorkBuddy 开放平台 Skill（第二批）：个人实名/企业认证；本地导入技能无需审核。
- 其它暂缓渠道的认证暂不投入。

### 5.4 公网服务器 / 域名 / HTTPS / OAuth

- 首批**不做**：不部署公网 HTTP 服务、不购买域名/证书、不实现 OAuth。首批接入全部通过本地 stdio 或本地 `127.0.0.1` HTTP 完成。

### 5.5 图标与文案

- 使用仓库内 `assets/icon.png`（512×512 PNG，`assets/icon.svg` 为矢量源文件）作为各平台图标；ModelScope 服务图标为必填项，但平台要求的尺寸/格式未确认，上传前以各平台页面校验为准。
- 文案以本文件 2.1 节为准，避免宣称未实现的能力（如云托管、Heavy 部署、官方 DeepSeek 插件市场/官方插件索引）。

---

## 6. 发布后验证与发现清单

### 6.1 PyPI 与镜像

- [ ] 发布前：在干净虚拟环境 `pip install .` 后 `memory-engine --help` 正常、`pip show memory-engine-mcp` 显示 2.3.0（当前主路径）。
- [ ] 发布后：`pip index versions memory-engine-mcp` 能列出版本 2.3.0。
- [ ] 发布后：全新虚拟环境验证 `python -m venv venv && pip install memory-engine-mcp`，`memory-engine --help` 正常，`pip show memory-engine-mcp` 显示版本 2.3.0；`uvx --from memory-engine-mcp memory-engine --transport stdio` 可用。
- [ ] `pip install memory-engine-mcp -i https://pypi.tuna.tsinghua.edu.cn/simple`（清华镜像检查；同步可能有延迟，若未同步稍后重试或检查其它国内镜像）。
- [ ] PyPI 项目页 README、链接、图片、LICENSE 正常渲染。

### 6.2 ModelScope 与市场发现

- [ ] 在 ModelScope MCP 广场搜索 `Memory Engine` / `memory-engine` / `qq1009128320-dotcom/memory-engine` 能找到条目。
- [ ] 条目展示名、中文/英文描述、所有者、标签、服务图标、仓库链接、可见性（公开）、托管类型“仅本地可用”正确。
- [ ] 按条目中的安装/配置说明，用户能在本机完成本地安装（`pip install .`；PyPI 发布后为 `pip install memory-engine-mcp`）并接入客户端。

### 6.3 国内客户端与技能包实测

- [ ] Trae CN：开启项目级 MCP，项目 `.trae/mcp.json` 生效（或 设置 > MCP 手动 JSON）；调用 `memory_stats` / `memory_health` 成功；项目技能 `.trae/skills/memory-engine/SKILL.md` 或上传 `dist/skills/memory-engine-trae-skill-2.3.0.zip`/单个 `SKILL.md` 本地导入成功（设置 > 技能与命令）。
- [ ] Qoder CN：用户级 `~/.qoder-cn/mcp.json`（及项目 `.mcp.json` / CLI 方式至少验证一种）生效；Qoder 技能（`platforms/skills/memory-engine/qoder/SKILL.md`、`dist/skills/memory-engine-qoder-skill-2.3.0.zip`）待第二批发布中心提交与审核。
- [ ] WorkBuddy：配置（含 `"type": "stdio"`）后点击 **Trust**，工具列表出现且可调用；用 `python scripts/package_skills.py` 生成的 `dist/skills/memory-engine-workbuddy-skill-2.3.0.zip` 在【上传技能】本地导入成功（ZIP 内为 `memory-engine/SKILL.md`）。
- [ ] CodeBuddy：项目/用户配置生效。
- [ ] 附带项抽样验证：Kimi Code、Qwen Code、豆包工作、DeepSeek Harness（cordis patch `- insert:` YAML；尚未在真实 DSH 环境端到端实测，DSH 为 developer preview，按实际版本文档核对）。
- [ ] 记录客户端版本、配置路径与截图/日志，便于更新文档中的“待实测/未确认”项。

### 6.4 版本与内容一致性

- [ ] README、CHANGELOG、docs/zh 文档中的版本号（2.3.0）、PyPI 发行名（`memory-engine-mcp`）、命令名（`memory-engine`）、工具数（24）一致。
- [ ] 所有安装/uvx 命令使用发行名 `memory-engine-mcp`，并区分“发布前本地 `pip install .` 主路径”与“发布后 PyPI/uvx”（仅保留“原名称在 PyPI 被占用、请勿安装旧发行名”的说明性提醒）。
- [ ] 三平台 SKILL.md frontmatter 符合各自规范；Trae 项目技能 `.trae/skills/memory-engine/SKILL.md` 与 `platforms/skills/memory-engine/trae/SKILL.md` 一致；`python scripts/package_skills.py` 产物名称/内部结构/大小符合要求（WorkBuddy 内含 `memory-engine/SKILL.md` 且 < 3MB；Trae/Qoder 为顶层 `SKILL.md`，Qoder < 20MB）。
- [ ] `examples/clients/workbuddy-mcp.json` 含 `"type": "stdio"` 且可解析；文档中无未证实的 WorkBuddy 旧路径残留。
- [ ] 隐私政策（PRIVACY.md）与安全策略（SECURITY.md）链接可达。
