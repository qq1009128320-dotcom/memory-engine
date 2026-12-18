# 国内市场上架计划与待办清单（Memory Engine）

> 文档性质：可执行的上架计划与待办清单（2026-12-16 官方规则核对版）
>
> 适用版本：v2.3.0（`pyproject.toml` 版本 `2.3.0`，背景整理日期 2026-12-15，非发布日期）
>
> **2026-12-18 补充核查**：逐项阻塞项、渠道核实级别、本地校验记录与完整待办清单以 [DOMESTIC_LAUNCH_CHECKLIST.md](DOMESTIC_LAUNCH_CHECKLIST.md) 为准（截至 2026-12-18 仍未认证、未提交、未审核、未发布；本文原有核查日期为 2026-12-16，未逐条改写）。
>
> 仓库：<https://github.com/qq1009128320-dotcom/memory-engine>（已确认 public、可匿名访问；截至 2026-12-16 尚未创建 GitHub Release 与 `v2.3.0` tag）
>
> PyPI 发行名：`memory-engine-mcp`（安装后命令为 `memory-engine`；原 `memory-engine` 已被第三方占用）。**截至 2026-12-16，`memory-engine-mcp` 在 PyPI 尚未发布（访问为 404）**，发布前以本地 `pip install .` 为主路径。
>
> CI 状态：当前 CI 仍为失败（本地 mypy 类型修复已完成待推送/复跑，**仍需推送后复核 CI**）。本文不宣称 CI 已通过。
>
> 核查日期：2026-12-16（2026-12-18 补充见上）。平台规则、字段、审核门槛与时长可能变化，**所有规则与上架/提交要求均以平台实际页面为准**（本文公开页核对仅供参考）。

> **重要：以下所有账号登录、实名/企业认证、Token 配置与点击“提交/发布”的操作，必须由项目维护者本人使用自己的账号完成，助手无法代替登录或提交。截至本文核查日期，尚未完成任何平台的认证、提交、审核或发布，也未发布 PyPI 包或创建 GitHub Release。**

本清单结构：1 现状总览与材料盘点 → 2 无需审核、可立即推进的入口 → 3 需账号认证或人工审核的渠道卡片 → 4 优先执行顺序与验证方式 → 5 需用户本人操作清单 → 6 官方来源与核实状态。

---

## 1. 现状总览与材料盘点

### 1.1 已有材料（仓库内可交付物）

| 类别 | 内容 | 路径 / 说明 |
|---|---|---|
| 文档 | 中英文 README 国内章节、国内客户端接入指南、上架清单、平台提交材料包、隐私/安全/许可、更新日志 | [README.md](../../README.md)、[docs/zh/DOMESTIC_CLIENTS.md](DOMESTIC_CLIENTS.md)、[docs/zh/DOMESTIC_MARKETPLACE.md](DOMESTIC_MARKETPLACE.md)、[docs/zh/DOMESTIC_SUBMISSION_KIT.md](DOMESTIC_SUBMISSION_KIT.md)、[PRIVACY.md](../../PRIVACY.md)、[SECURITY.md](../../SECURITY.md)、[LICENSE](../../LICENSE)、[CHANGELOG.md](../../CHANGELOG.md) |
| 三平台技能源文件 | WorkBuddy / Trae / Qoder 技能源文件与 Trae 项目技能 | `platforms/skills/memory-engine/{workbuddy,trae,qoder}/SKILL.md`、`.trae/skills/memory-engine/SKILL.md`、[platforms/skills/memory-engine/](../../platforms/skills/memory-engine/) |
| 技能 ZIP 生成路径 | 打包脚本（仅标准库、确定性 ZIP） | `python scripts/package_skills.py` → `dist/skills/memory-engine-workbuddy-skill-2.3.0.zip`、`dist/skills/memory-engine-trae-skill-2.3.0.zip`、`dist/skills/memory-engine-qoder-skill-2.3.0.zip`（`dist/` 被 `.gitignore` 忽略，干净克隆需先执行脚本生成，不纳入版本库） |
| 客户端样例配置 | `examples/clients/*.json`（含 `workbuddy-mcp.json` 的 `"type": "stdio"`）、DSH cordis patch YAML 样例 | [examples/clients/](../../examples/clients/)、[deepseek-harness.yaml](../../examples/clients/deepseek-harness.yaml)、[deepseek-harness-http.yaml](../../examples/clients/deepseek-harness-http.yaml) |
| 项目级客户端配置 | Trae / Qoder / CodeBuddy / WorkBuddy / Kimi Code / Qwen Code 的项目级配置文件 | [`.trae/mcp.json`](../../.trae/mcp.json)、[`.mcp.json`](../../.mcp.json)、[`.workbuddy/mcp.json`](../../.workbuddy/mcp.json)、[`.kimi-code/mcp.json`](../../.kimi-code/mcp.json)、[`.qwen/settings.json`](../../.qwen/settings.json) |
| 图标与演示素材 | 服务图标 512×512 PNG、SVG 源文件、演示 GIF | [assets/icon.png](../../assets/icon.png)、assets/icon.svg、[assets/demo.gif](../../assets/demo.gif) |
| 隐私 / 安全 / 许可 | 本地存储、无遥测、可选脚本外部出口说明；MIT 许可 | [PRIVACY.md](../../PRIVACY.md)、[SECURITY.md](../../SECURITY.md)、[LICENSE](../../LICENSE) |
| 上架文案 | 中英文描述、标签建议、可直接复制字段表 | 见 [DOMESTIC_SUBMISSION_KIT.md](DOMESTIC_SUBMISSION_KIT.md) |
| 本地验证脚本与测试 | 市场就绪本地校验脚本；文档与技能打包回归测试 | `scripts/verify_market_readiness.py`、[tests/test_domestic_docs.py](../../tests/test_domestic_docs.py)、[tests/test_skills_packaging.py](../../tests/test_skills_packaging.py) |

### 1.2 缺失材料 / 待补项

- **GitHub Release 与 `v2.3.0` tag 尚未创建**：仓库已 public，但无 Release、无 tag。
- **PyPI 未发布**：`memory-engine-mcp` 访问为 404；发布需要维护者本人的 PyPI 账号、2FA/API Token 或 Trusted Publishing。
- **CI 未绿**：本地 mypy 类型修复已完成待推送/复跑，仍需推送后复核 CI；当前没有可引用的绿色 CI 记录。
- **真实客户端 UI 实测记录与截图未完成**：Trae CN、Qoder CN、WorkBuddy、CodeBuddy、Kimi Code、Qwen Code、豆包工作、DSH 均需本人在本机客户端导入/信任/重启后验证，并保留脱敏截图与日志；仓库仅提供配置样例、技能源文件与本地自动化结构校验，不宣称已在客户端 UI 实测。
- **Qoder 自测报告尚无实测内容**：[DOMESTIC_SUBMISSION_KIT.md](DOMESTIC_SUBMISSION_KIT.md) 中仅提供可填写模板，触发命中/资源读取/脚本执行/边界异常场景与对话截图待本人实测补充与脱敏，不得虚构。
- **部分平台官方规则未确认项**：ModelScope MCP 是否强制实名、服务图标精确尺寸/格式校验、审核周期；WorkBuddy ZIP 体积上限与审核时长（仅有第三方说法）；Trae 全局 MCP 配置路径；Qoder 本地技能导入入口与审核周期；CodeBuddy 用户级路径版本差异；DSH 为 developer preview，字段/路径/CLI 可能变化。

---

## 2. 无需审核、可立即推进的公开可发现入口与本地客户端接入项

| 入口 / 事项 | 前置条件 | 操作要点 | 验证方式 | 当前状态 |
|---|---|---|---|---|
| GitHub 仓库 public / 创建 Release | 仓库已 public；建议先推送并复核 CI | 推送当前提交、创建 `v2.3.0` tag 与 GitHub Release（附安装说明与 CHANGELOG 摘要） | 匿名访问仓库；Releases 页面与 tag 可见 | 仓库 public 已确认；**无 Release / 无 tag（待本人操作）** |
| PyPI 发布 `memory-engine-mcp` | 维护者本人 PyPI 账号 + 2FA（API Token 或 Trusted Publishing） | `python -m build` → `twine check dist/*` → `twine upload dist/*`（勿上传到已被占用的 `memory-engine`） | PyPI 项目页返回 200；`pip index versions memory-engine-mcp`；全新 venv 安装并 `memory-engine --help`；`uvx --from memory-engine-mcp memory-engine --transport stdio` | **未发布（404），待本人操作** |
| 官方 MCP 注册表（预览版） | 需先发布 npm 或 PyPI 包，并使用 GitHub 登录 | 本项目是 Python 包，需先完成 PyPI 发布后再评估；提交 schema、审核流程、是否支持本地 stdio 均未核实，不宣称已提交 | 以注册表官方页面为准 | **前置条件未满足（PyPI 未发布），规则未核实** |
| Trae CN 本地项目技能 / MCP | 本地安装 `pip install .`；设置中开启项目级 MCP、信任目录 | 使用项目 `.trae/mcp.json` 与 `.trae/skills/memory-engine/SKILL.md`；技能本地导入见 设置 > 技能与命令 | 重启后工具列表出现 `memory-engine`，调用 `memory_stats` / `memory_health`；技能被识别 | 零审核、可立即推进；**真实 UI 实测待本人完成** |
| CodeBuddy 本地 MCP 与第三方 marketplace 说明 | 本地安装；项目级 `.mcp.json` | 本地 MCP 零审核；第三方 marketplace 的 schema 与提交规则**未核实，不宣称已准备或已提交** | 重启 CodeBuddy 后调用工具验证 | 本地 MCP 可立即推进；第三方 marketplace 未核实 |
| Kimi Code 本地接入 | 本地安装；`.kimi-code/mcp.json` | 项目级/用户级 `mcp.json` 配置 `memory-engine --transport stdio` | 重启后调用 `memory_stats` / `memory_health` | 零审核、可立即推进；**真实 UI 实测待本人完成** |
| Qwen Code 本地接入 | 本地安装；`.qwen/settings.json` 的 `mcpServers` | 合并 `mcpServers` 字段，保留已有配置 | 重启后调用工具验证 | 零审核、可立即推进；**真实 UI 实测待本人完成** |
| 豆包工作本地接入 | 本地安装 | UI：插件 → 添加自定义插件 → STDIO，command=`memory-engine`，args=`--transport`、`stdio` | UI 启用后调用 `memory_stats` / `memory_health` | 零审核、可立即推进；**真实 UI 实测待本人完成** |
| DeepSeek Harness（DSH）本地接入 | 本地安装 `memory-engine`；DSH 为 developer preview | 使用 `examples/clients/deepseek-harness*.yaml` 的 cordis patch `- insert:` 条目，合并或 `dsh web --patch` 临时加载；`npx @deepseek-ai/dsh web` 启动 | 对话中调用 `mcp__memory__memory_stats` / `mcp__memory__memory_health` | 仅提供 cordis patch 配置样例；DeepSeek 没有官方插件索引，仅实验性“自定义插件索引”；**尚未在真实 DSH 环境端到端实测** |
| 本地技能包打包与导入验证 | `python scripts/package_skills.py` | 生成 `dist/skills/*.zip`；WorkBuddy 本地【上传技能】、Trae 设置 > 技能与命令上传单文件/zip；Qoder 本地导入入口未确认 | 打包脚本校验 frontmatter/体积/内部路径；客户端导入成功并能调用 memory 工具 | 打包可执行；**导入实测待本人完成** |
| 本地自动化验证 | Python 环境已安装依赖；运行校验脚本前先执行 `pip install -r requirements-dev.txt`（脚本解析 YAML 需要 PyYAML，Python 3.10 还需 tomli；或至少 `pip install PyYAML`） | `python scripts/verify_market_readiness.py`（可选 `--skip-stdio`）；`python -m pytest tests/test_domestic_docs.py tests/test_skills_packaging.py -q` | 脚本输出 `ALL CHECKS PASSED`；pytest 全通过 | 可立即执行；仅代表本地配置/结构/stdio 冒烟，不等于客户端 UI 实测 |

> 说明：截至 2026-12-16，DeepSeek 官方聊天/开放平台没有公开的第三方插件/MCP/技能市场，也没有官方插件索引；DSH 仅提供实验性的“自定义插件索引”（用户自行添加 JSON 索引 URL）。本仓库不宣称任何官方市场上架，也不宣称存在官方插件索引。

---

## 3. 需账号认证或人工审核的渠道卡片

### 3.1 ModelScope MCP 广场（Batch 1）

- **官方入口 URL**：MCP 广场 <https://modelscope.cn/mcp>；创建文档 <https://www.modelscope.cn/docs/mcp/create>。
- **账号 / 实名 / 企业认证要求**：需要 ModelScope 账号；**是否强制实名认证或组织认证未找到官方依据（【未核实】）**，以创建页与审核反馈为准。
- **所需材料**：public GitHub 仓库（根目录 `README.md` 需包含使用指引与 MCP 配置，当前 README 已包含）、`assets/icon.png`（512×512 PNG）、展示名称、中英文描述、标签、公开可见性、托管类型“仅本地可用”、STDIO 配置 JSON（字段建议与可复制内容见 [DOMESTIC_SUBMISSION_KIT.md](DOMESTIC_SUBMISSION_KIT.md)）。
- **审核流程 / 门槛**：自助创建 MCP 服务。官方创建文档确认：英文名称由所有者与名称组成 MCP 服务 ID（`owner_name/mcp_server_name`）；是否公开默认且仅提供公开选项；托管类型可选“仅本地可用”或“可托管部署”，选“仅本地可用”会跳过自动部署检测，且工具测试页不支持查看可用工具列表（【官方已核实】）。审核周期未确认（【未核实】）。
- **阻塞项**：需本人登录填写并提交；CI 未绿与无 GitHub Release 会影响材料可信度（建议先完成推送/复核 CI 与 Release）；PyPI 未发布不阻塞“仅本地可用”，但 `uvx` 指引需等发布后才可用。
- **必须本人操作的步骤**：登录 ModelScope → 进入 MCP 广场创建入口 → 按建议表填写字段、上传 `assets/icon.png`、粘贴 STDIO 配置 → 确认公开与“仅本地可用” → 提交并跟踪审核 → 审核通过后搜索核对条目展示与链接。
- **核实状态**：字段、公开选项、托管类型行为【官方已核实】；是否强制实名、图标校验细节、审核周期【未核实】。

### 3.2 WorkBuddy 开放平台 Skill（Batch 2）

- **官方入口 URL**：WorkBuddy 官网 <https://www.workbuddy.cn/>；开放平台 <https://open.workbuddy.cn/>。
- **账号 / 实名 / 企业认证要求**：开放平台上架 Skill 需完成**个人实名认证或企业认证**（【官方已核实】；具体认证材料与流程以开放平台页面为准）。本地导入技能无需认证与审核。
- **所需材料**：`dist/skills/memory-engine-workbuddy-skill-2.3.0.zip`（ZIP 内仅 `memory-engine/SKILL.md`；frontmatter 8 个必填字段：`name`、`display_name`、`display_name_en`、`description`、`description_zh`、`description_en`、`version`、`author`）、图标 `assets/icon.png`、中英文描述与展示素材。干净克隆需先执行 `python scripts/package_skills.py` 生成 ZIP。
- **审核流程 / 门槛**：在开放平台提交 Skill 与展示素材 → 平台审核 → 状态变为待发布 → **审核通过后由本人点击发布**。本地导入入口（市场左侧【专家·技能·连接器】→【技能】→ 右上角【添加技能】→【上传技能】）已确认（【官方已核实】）。**ZIP ≤3MB、审核约 7 个工作日、1% 费用均来自第三方信源，官方文档未载明（【第三方】）**。
- **Connector 说明**：WorkBuddy Connector 需要公网 HTTPS 服务，本项目为本地 stdio / 本机 HTTP，无公网 HTTPS 端点，不提交 Connector。
- **阻塞项**：维护者实名/企业认证尚未完成；官方 ZIP 体积上限与审核时长未确认；需本人上传与发布。
- **必须本人操作的步骤**：登录 WorkBuddy 开放平台 → 完成个人实名或企业认证 → 上传 ZIP 与素材 → 提交审核 → 审核通过后点击发布 → 记录实际审核耗时与页面反馈。
- **核实状态**：认证要求、本地导入入口【官方已核实】；ZIP 上限、审核时长、费用【第三方】；开放平台具体审核细则以页面为准。

### 3.3 Qoder CN Skill（Batch 2）

- **官方入口 URL**：Qoder 国内文档 <https://docs.qoder.cn/developers/quickstart>；开放平台发布中心 <https://open.qoder.cn>。
- **账号 / 实名 / 企业认证要求**：需登录 Qoder 开放平台，填写发布者资料并完成实名/企业认证（【官方摘要】）。
- **所需材料**：`dist/skills/memory-engine-qoder-skill-2.3.0.zip`（顶层 `SKILL.md`；`description` 50–300 字，含触发场景/意图/边界，当前已含“不用于代码库事实检索/联网搜索”）、图标与市场展示素材、**自测报告**（触发命中/资源读取/脚本执行/边界异常场景 + 脱敏对话截图；模板见 [DOMESTIC_SUBMISSION_KIT.md](DOMESTIC_SUBMISSION_KIT.md)，**待本人实测补充，不得虚构**）。干净克隆需先执行 `python scripts/package_skills.py`。
- **审核流程 / 门槛**：登录开放平台 → 发布中心填写发布者资料与认证 → “我的扩展”→“开始发布” → 上传 ZIP → 补齐市场展示素材与自测报告 → 提交审核（含 MCP 服务时需补充审核测试资料；本技能包仅含 `SKILL.md`、不含 MCP 连接器，按官方说明如实处理，不虚构凭据）→ 审核通过自动发布（【官方摘要】）。审核周期未确认（【未核实】）。
- **阻塞项**：发布者认证尚未完成；自测报告缺少实测内容与截图；本地技能导入入口未确认；审核周期未确认。
- **必须本人操作的步骤**：登录 Qoder 开放平台 → 完成认证 → 在本机实测并填写自测报告（脱敏）→ 上传 ZIP 与市场素材 → 提交审核 → 跟踪审核结果。
- **核实状态**：发布中心流程、素材与自测报告要求【官方摘要】；审核周期、本地技能导入入口【未核实】。

> 补充：Qoder 开放平台插件（要求依赖随包交付、ZIP ≤20MB、无 Python runtime 变量）与连接器（企业认证 + HTTPS + OAuth）均不纳入首批，详见 3.5。Trae MCP 市场无公开第三方提交入口。

### 3.4 可选：ModelScope Skills 中心（待核实后评估，不视为已就绪）

- **官方入口 URL**：未确认具体创建/提交入口（位于 ModelScope 平台内，需登录后查看）（【未核实】）。
- **账号 / 实名 / 企业认证要求**：以 ModelScope 页面为准，未核实。
- **所需材料**：Skill 规范、ZIP 结构、frontmatter 要求、审核材料均未核实。
- **审核流程 / 门槛**：未核实。
- **阻塞项**：入口与规则未核实，**不应当作已就绪渠道**；待官方页面确认后再评估是否复用三平台技能文件，不宣称已准备或已提交。
- **必须本人操作的步骤**：登录 ModelScope 核实 Skills 中心入口与提交规则 → 将核实结果回填本文档后再决定是否提交。
- **核实状态**：仅作为新发现渠道记录（【未核实】）。

### 3.5 暂缓渠道（简述）

| 渠道 | 暂缓原因 |
|---|---|
| Coze（扣子） | 需要公网 HTTPS 回调/托管服务与平台审核；当前定位为本地 stdio / 本机 HTTP，不部署公网服务。 |
| 阿里云百炼 | 需要阿里云账号，可能涉及函数计算（FC）计费或注册公网 HTTP 服务；首批暂缓。 |
| 腾讯 CloudBase（云开发） | 要求云托管形态、服务不读取用户本地数据，与本项目本地 SQLite/FAISS、数据不出本机的定位冲突；暂缓。 |
| 腾讯云 MCP 广场 | 企业级门槛/审核规则未确认，且与 WorkBuddy / CodeBuddy 路径重叠；暂缓。 |
| Dify | 插件体系需按 Dify 规范重写且偏 HTTP/公网服务，工作量大；暂缓。 |
| Qoder 开放平台插件 / 连接器 | 插件要求依赖随包交付且无 Python runtime 变量，本项目 Python 重依赖无法随包交付；连接器需企业认证 + HTTPS + OAuth；均不纳入首批。 |

---

## 4. 优先执行顺序与每项验证方式

1. **本地自动化验证（随时可做，无账号依赖）**
   - 命令：`python scripts/package_skills.py`；`python scripts/verify_market_readiness.py`（或加 `--skip-stdio`；首次运行前先安装 dev 依赖：`pip install -r requirements-dev.txt`，脚本解析 YAML 需要 PyYAML，Python 3.10 还需 tomli）；`python -m pytest tests/test_domestic_docs.py tests/test_skills_packaging.py -q`。
   - 验证方式：打包脚本成功并输出 3 个 ZIP 到 `dist/skills/`（含 `workbuddy/SKILL.md` 的 `memory-engine/SKILL.md`、Trae/Qoder 顶层 `SKILL.md`）；就绪脚本输出 `ALL CHECKS PASSED`；pytest 全部通过。该步骤只覆盖本地配置解析、技能包结构与 stdio 冒烟，不代表客户端 UI 已实测。
2. **推送并复核 CI（mypy 修复已完成待推送/复跑）**
   - 命令：`git push` 后在 GitHub Actions 查看运行结果。
   - 验证方式：CI 工作流通过；若失败，利用 pytest `-rf` 失败摘要定位；**在 CI 通过前不得宣称 CI 已通过**。
3. **GitHub Release 与 `v2.3.0` tag**
   - 命令：`git tag v2.3.0` → `git push origin v2.3.0`，在 GitHub Releases 页面创建 `v2.3.0` Release（附 CHANGELOG 摘要、安装说明与隐私/安全链接）。
   - 验证方式：Releases 页面与 tag 公开可见；README/CHANGELOG 中的版本与链接正确。
4. **PyPI 发布 `memory-engine-mcp`（2.3.0）**
   - 命令（维护者本人账号 + 2FA/API Token）：`python -m build` → `twine check dist/*` → `twine upload dist/*`（可选先 TestPyPI）。
   - 验证方式：PyPI 项目页返回 200（不再 404）；`pip index versions memory-engine-mcp` 显示 2.3.0；全新虚拟环境 `pip install memory-engine-mcp` 后 `memory-engine --help` 正常、`pip show memory-engine-mcp` 显示 2.3.0；`uvx --from memory-engine-mcp memory-engine --transport stdio` 可用；清华等国内镜像稍后重试。
5. **本地客户端实测（Trae CN / Qoder CN / WorkBuddy / CodeBuddy / Kimi Code / Qwen Code / 豆包工作 / DSH）**
   - 操作：在本人电脑完成 `pip install .`、写入/确认项目级配置（`.trae/mcp.json`、`.mcp.json`、`.workbuddy/mcp.json`、`.kimi-code/mcp.json`、`.qwen/settings.json` 等）、重启客户端（WorkBuddy 点击 **Trust**）、导入技能 ZIP 或使用项目技能。
   - 验证方式：MCP 工具列表出现 `memory-engine`，调用 `memory_stats` / `memory_health` 返回计数 JSON；DSH 调用 `mcp__memory__memory_stats` / `mcp__memory__memory_health`（DSH 为 developer preview，尚未在真实 DSH 环境端到端实测）；保存客户端版本、配置路径、脱敏截图与日志。
6. **ModelScope MCP 广场提交（维护者本人）**
   - 验证方式：提交后跟踪审核状态；审核通过后在 <https://modelscope.cn/mcp> 搜索 `Memory Engine`、`memory-engine` 或 `qq1009128320-dotcom/memory-engine` 可找到条目，核对展示名、中英文描述、标签、图标、仓库链接、公开可见性与“仅本地可用”托管类型。
7. **WorkBuddy Skill 提交（维护者本人）**
   - 验证方式：认证完成后上传 ZIP、提交审核；审核通过且本人点击发布后，在平台确认条目可见；本地可用 `dist/skills/memory-engine-workbuddy-skill-2.3.0.zip` 在【上传技能】导入成功。
8. **Qoder CN Skill 提交（维护者本人）**
   - 验证方式：发布中心显示审核通过/已发布；自测报告包含真实实测与脱敏截图；本地技能导入入口以实际版本补充验证。

---

## 5. 需用户本人操作清单

> 以下事项均未完成，保持未勾选；登录、认证、上传、提交与发布必须由维护者本人完成。

- [ ] 需本人操作：推送当前分支并复核 CI（mypy 修复已完成待推送/复跑，仍需推送后复核 CI）
- [ ] 需本人操作：创建并推送 `v2.3.0` tag，创建 GitHub Release
- [ ] 需本人操作：登录 PyPI，配置 2FA/API Token，构建并上传 `memory-engine-mcp` 2.3.0，验证 `pip install memory-engine-mcp` 与 `uvx`（当前 404 未发布）
- [ ] 需本人操作：在本机客户端（Trae CN、Qoder CN、WorkBuddy、CodeBuddy、Kimi Code、Qwen Code、豆包工作）导入配置/技能、点击 Trust 或重启并实测 `memory_stats` / `memory_health`，保存脱敏截图与日志
- [ ] 需本人操作：登录 ModelScope，创建 MCP 服务（托管类型“仅本地可用”）、上传 `assets/icon.png`、提交并跟踪审核
- [ ] 需本人操作：登录 WorkBuddy 开放平台完成实名/企业认证，上传 `dist/skills/memory-engine-workbuddy-skill-2.3.0.zip` 提交审核，通过后点击发布
- [ ] 需本人操作：登录 Qoder 开放平台（open.qoder.cn）完成实名/企业认证，实测并填写自测报告（不得虚构），上传 `dist/skills/memory-engine-qoder-skill-2.3.0.zip` 提交审核
- [ ] 需本人操作：核实 ModelScope Skills 中心入口与规则后再评估是否提交（当前未核实、不视为已就绪）
- [ ] 需本人操作：DeepSeek Harness（DSH）在真实 DSH 环境按 cordis patch 样例完成端到端实测（developer preview，尚未在真实 DSH 环境端到端实测；DeepSeek 没有官方插件索引，仅实验性“自定义插件索引”）

---

## 6. 官方来源与核实状态（核查日期：2026-12-16）

| 来源 | URL | 核实状态 | 说明 |
|---|---|---|---|
| ModelScope MCP 广场 | <https://modelscope.cn/mcp> | 【官方入口】 | 公开可发现入口 |
| ModelScope 创建 MCP 服务文档 | <https://www.modelscope.cn/docs/mcp/create> | 【官方已核实】 | 字段（GitHub 地址需根目录 Readme.md、英文名由所有者与名称组成、公开、托管类型）、仅本地可用跳过自动部署检测、工具测试页不支持查看可用工具列表 |
| ModelScope 实名 / 审核周期 | 创建页/审核反馈 | 【未核实】 | 是否强制实名未找到官方依据；审核周期未确认 |
| WorkBuddy 官网 / 开放平台 | <https://www.workbuddy.cn/> 、<https://open.workbuddy.cn/> | 【官方入口】 | 开放平台上架需个人实名/企业认证（【官方已核实】）；ZIP ≤3MB、约 7 个工作日、1% 费用为【第三方】未官方确认 |
| Qoder 国内文档 / 发布中心 | <https://docs.qoder.cn/developers/quickstart> 、<https://open.qoder.cn> | 【官方摘要】 | 发布中心流程、发布者资料与认证、市场展示素材、自测报告、审核测试资料；审核周期【未核实】 |
| Trae CN | <https://www.trae.cn/> 、<https://docs.trae.ai/> | 【官方摘要】 | 项目级 `.trae/mcp.json`、项目/全局技能目录与本地导入方式；**全局 MCP 路径未确认（【未核实】）** |
| CodeBuddy | <https://www.codebuddy.cn/> | 【官方入口】 | 本地 MCP 配置入口；用户级路径存在版本差异，以客户端实际版本为准（【未核实】） |
| Kimi Code | <https://www.kimi.com/code/> 、<https://www.kimi.com/code/docs/> | 【官方入口 / 官方摘要】 | 用户级 `~/.kimi-code/mcp.json` 与项目级 `.kimi-code/mcp.json` |
| Qwen Code | <https://www.alibabacloud.com/help/zh/model-studio/qwen-code> 、<https://github.com/QwenLM/qwen-code> | 【官方已核实】 | `settings.json` 的 `mcpServers` 字段 |
| 豆包工作 | <https://www.doubao.com/work/docs/zh-cn/articles/705018132598-plugins> | 【官方摘要】 | UI：插件 → 添加自定义插件 → 支持 HTTP 或 STDIO |
| DeepSeek Harness（DSH） | <https://github.com/deepseek-ai/deepseek-harness> | 【官方已核实】 | 开源 Agent 运行时（developer preview）、`@deepseek-ai/dsh-mcp-client`、cordis patch `- insert:` 结构；没有官方插件索引，仅实验性“自定义插件索引”；尚未在真实 DSH 环境端到端实测 |
| 官方 MCP 注册表（预览版） | <https://registry.modelcontextprotocol.io/> | 【官方入口 / 预览版，细节未核实】 | 需先发布 npm/PyPI 包与 GitHub 登录 |
| PyPI 项目页 | <https://pypi.org/project/memory-engine-mcp/> | 2026-12-16 访问 404（未发布） | 发布前以本地 `pip install .` 为主路径 |
| GitHub Releases | <https://github.com/qq1009128320-dotcom/memory-engine/releases> | 仓库 public，尚未创建 Release | `v2.3.0` tag 与 Release 待本人操作 |

**口径边界说明**：

- **官方已核实**：ModelScope 创建字段与“仅本地可用”行为；WorkBuddy 开放平台认证要求与本地导入入口；DSH 开源仓库、developer preview、`@deepseek-ai/dsh-mcp-client`；Qwen Code 配置字段。
- **官方摘要**：Qoder 发布中心流程与材料要求；豆包工作 UI 插件入口；Trae 项目级 MCP 与技能目录/导入。
- **第三方（官方未确认）**：WorkBuddy ZIP ≤3MB、审核约 7 个工作日、1% 费用。
- **未核实 / 未确认**：ModelScope MCP 是否强制实名；Trae 全局 MCP 路径；Qoder 本地技能导入入口与审核周期；CodeBuddy 用户级路径版本差异；DSH 字段/路径/CLI 细节（developer preview 可能随版本变化）；ModelScope Skills 中心入口与规则；官方 MCP 注册表提交细节。
- 本仓库不宣称任何平台认证、提交、审核或发布已完成；不宣称 CI 已通过；不宣称存在官方插件索引。DSH 相关口径保持为：没有官方插件索引、仅实验性“自定义插件索引”。
