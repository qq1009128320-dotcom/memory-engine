# Memory Engine v2.3.0 国内平台上架准备核查清单（Launch Checklist）

> 适用版本：v2.3.0（`pyproject.toml` 版本为 `2.3.0`；**尚未创建 `v2.3.0` tag、GitHub Release 或发布 PyPI 包**）
>
> 核查日期：2026-12-18
>
> 配套文档：[DOMESTIC_MARKETPLACE.md](DOMESTIC_MARKETPLACE.md)（上架计划与渠道卡片）、[DOMESTIC_SUBMISSION_KIT.md](DOMESTIC_SUBMISSION_KIT.md)（提交文案、字段表与自测报告模板）、[DOMESTIC_CLIENTS.md](DOMESTIC_CLIENTS.md)（客户端接入步骤）。
>
> **口径说明**：本文基于 2026-12-18 对本地仓库的只读核对与公开网页查阅整理；**未登录任何平台、未配置任何 Token/凭据、未上传/提交审核/发布、未执行 git commit/push/tag/Release**。所有平台规则、字段、审核门槛与时长最终**以平台实际页面为准**；公开页面快照可能变化。未核实项均明确标注，第三方说法标注为“第三方说法（未核实）”；不虚构平台要求、测试结果、截图、审核状态或联系人。仓库未提供具名负责人，全文统一记为“维护者本人”；助手仅完成本地材料准备与只读校验，不能代替登录、认证、上传、提交、发布或真实客户端 UI 实测。

---

## 1. 当前状态总览

**结论（截至 2026-12-18，无相反证据）：当前不具备直接发布或对外提交条件；所有平台均处于未认证、未提交、未审核、未发布状态。**

| 维度 | 现状（2026-12-18 只读核对） |
|---|---|
| 分支与提交 | 分支 `main`，HEAD=`8e239e1`（与本地 `origin/main` 引用一致）；仓库 `https://github.com/qq1009128320-dotcom/memory-engine` 已确认 public；本地工作区不干净（当前工作区为 15 个已修改 + 6 个未跟踪：其中 5 个为原有未跟踪项，1 个为本次新增清单 `docs/zh/DOMESTIC_LAUNCH_CHECKLIST.md`，详见第 2 节），本地改动尚未 commit/push |
| CI 状态 | GitHub Actions 最新 run `49734469010`（commit `8e239e1`）为 **failure**：`test (3.10)`、`test (3.11)`、`test (3.13)` 在 pytest 步骤失败，`test (3.12)` 在 mypy 步骤失败；`security`、`build-wheel` 为 success；前一次 `5f7806f` 也失败；CI 历史从未成功。匿名 API 读取日志返回 403，失败用例名称未确认 |
| Tag / Release | 本地与远端仅有 `v2.2.0-competition`，无 `v2.3.0` tag；GitHub Releases API 为空；[`.github/workflows/release.yml`](../../.github/workflows/release.yml) 仅由 `release: published` 触发，历史从未运行 |
| PyPI | `memory-engine-mcp` 访问 404（未发布）；PyPI 上的 `memory-engine` 已被第三方占用（v0.0.1，Owner Robot2050）；仓库无 PyPI workflow / Trusted Publishing 配置。**所有指引不得使用 `pip install memory-engine`**，发行名只能使用 `memory-engine-mcp` |
| 版本与元数据 | [`pyproject.toml`](../../pyproject.toml)：name `memory-engine-mcp`、version `2.3.0`、requires-python `>=3.10`、classifiers 3.10–3.13、MIT、entry `memory-engine = memory_server:main`、24 个 MCP 工具；`config.py` 版本回退 2.3.0；依赖声明一致 |
| CHANGELOG | 本地工作区为 `## [Unreleased] - 计划版本 v2.3.0（插件市场上架准备版，尚未打 tag/发布）`；本地 `origin/main` 引用（`8e239e1`）为 `## [Unreleased]`；本地修正尚未推送。早期口头核查摘要曾称远端 `8e239e1` 的 CHANGELOG 为 `## [v2.3.0] - 2026-12-15`；本次以本地 `origin/main` 引用 `git show` 核对为 `## [Unreleased]`，两者不一致；因匿名抓取 GitHub 页面超时且未登录，远端页面实际内容仍未核实，推送前请本人在 GitHub 页面复核确认。打 tag 并发布后，应将计划版本改为正式日期条目（如 `## [v2.3.0] - YYYY-MM-DD`） |
| 交付物 | `dist/skills/` 仅有 3 个本地生成的技能 ZIP（被 `.gitignore` 忽略）；无 wheel/sdist；本机系统 Python 3.15.3 不在 CI 矩阵（3.10–3.13）且缺 build/twine/wheel/pytest-cov/faiss-cpu；无真实自测报告、性能报告与截图 |
| 平台状态 | ModelScope MCP 广场、ModelScope Skills 中心、WorkBuddy 开放平台、Qoder CN 均未认证/未提交/未审核/未发布；8 个本地零审核客户端的配置已备，但均未在客户端 UI 实测 |

**助手已完成与未完成边界**：

- **助手已完成（仅本地只读/准备）**：编制本文并对两份现有国内文档做最小交叉链接与版本口径修正；核对三平台技能源文件、本地技能 ZIP、示例配置、项目级配置与文档；在本地执行打包、就绪校验脚本、文档/打包相关回归测试与静态检查（真实结果见第 7 节）；整理可复制字段、阻塞项与操作步骤。
- **助手未完成且不能代替（全部需本人操作）**：评审/commit/push；登录 GitHub 查看 CI 日志并修复 CI；在受支持 Python 环境构建 wheel/sdist；真机客户端 UI 实测与脱敏截图；填写真实自测报告；打 tag/创建 Release；登录/实名/认证/配置 Token 或凭据/上传/提交审核/发布；回填平台实际字段与审核结果。

---

## 2. 前置阻塞项与处理顺序

### 2.1 前置阻塞项清单（均已证实或明确标注未确认）

| 编号 | 阻塞项 | 证据与状态 | 影响 | 处理方式 | 执行人 |
|---|---|---|---|---|---|
| B1 | 工作区不干净 | **已证实**：15 个已修改 + 5 个未跟踪（明细见 2.2） | 远端缺少本地修复与交付文档；提交内容未经评审 | 评审全部改动 → commit → push | 维护者本人 |
| B2 | CI 失败 | **已证实**：最新 run `49734469010` failure；`test (3.10)/(3.11)/(3.13)` pytest 失败、`test (3.12)` mypy 失败；`security`/`build-wheel` 成功；历史从未成功；匿名读日志 403，失败用例名**未确认** | 无绿色 CI 记录，材料可信度与发布前置不足 | 本人登录 GitHub Actions 查看失败日志 → 修复 → 推送复跑至 CI 绿 | 维护者本人（查看日志/推送）；助手仅可本地复现辅助 |
| B3 | 无 `v2.3.0` tag 与 GitHub Release | **已证实**：仅 `v2.2.0-competition`；Releases 为空 | 无正式发布锚点；`uvx`/安装指引仍以本地 `pip install .` 为主 | 确认发布内容后由本人创建 tag 与 Release | 维护者本人 |
| B4 | Release workflow 从未运行，Docker job 有未确认风险 | **已证实**：`release.yml` 仅 `release: published` 触发、历史未运行；`build-and-push` job 依赖未确认的 `DOCKERHUB_USERNAME`/`DOCKERHUB_TOKEN` secrets，tags 为 `memory-engine:latest`、`memory-engine:${{ github.event.release.tag_name }}`（无命名空间，疑似风险，**未确认**） | 发布 Release 会自动触发该 workflow，可能失败或推送命名不规范镜像 | 发布 Release 前由本人确认 secrets、Docker Hub 命名空间与 workflow 行为，必要时先调整 workflow | 维护者本人 |
| B5 | PyPI 发行名与发布状态 | **已证实**：`memory-engine-mcp` 404 未发布；`memory-engine` 已被第三方占用（v0.0.1，Owner Robot2050）；无 PyPI workflow / Trusted Publishing 配置 | 公开文档中的 `pip install memory-engine-mcp` 与 `uvx --from memory-engine-mcp` 当前不可用；不得使用旧名安装 | 本人登录 PyPI 配置 Trusted Publishing 或 API Token 后上传 `memory-engine-mcp`；发布前统一以 `pip install .` 为路径 | 维护者本人 |
| B6 | 无 wheel/sdist，本地构建工具与 Python 环境不足 | **已证实**：`dist/` 下无 wheel/sdist；系统 Python 3.15.3 缺 build/twine/wheel/pytest-cov/faiss-cpu；`.venv` 基本为空；另有 uv 管理的 Python 3.12.16 可用但环境未装依赖 | 无法在本地完成分发包构建与 `twine check` 预检 | 在受支持 Python（3.10–3.13）环境安装 build/twine 后构建并 `twine check`；上传需本人操作 | 维护者本人 |
| B7 | 无真实自测报告、性能报告与截图 | **已证实**：`reviews/`、`references/` 为空；[DOMESTIC_SUBMISSION_KIT.md](DOMESTIC_SUBMISSION_KIT.md) 4.4 仅有 Qoder 自测报告模板与截图占位（如 `screenshots/qoder-trigger-01.png` 等），未实测；README 明确无正式 benchmark；`.testenv/e2e_server.log` 为 2026-12-09 旧日志且含 ValidationError（relation 'uses'），**不可作为 v2.3.0 干净自测证据** | Qoder 审核必交自测报告缺失；任何平台展示若引用实测/截图均为不实 | 本人在本机客户端真实实测并补充脱敏截图；本地自动化检查不能冒充 UI 实测；不得虚构 | 维护者本人 |
| B8 | 提交包、校验脚本与三个项目级配置未纳入版本控制 | **已证实**：未跟踪 `.kimi-code/mcp.json`、`.qwen/settings.json`、`.workbuddy/mcp.json`、`docs/zh/DOMESTIC_SUBMISSION_KIT.md`、`scripts/verify_market_readiness.py`（本次新增本文后为 6 个未跟踪文件） | 远端仓库缺少这些材料；ModelScope 要求的仓库指引/配置需先推送 | 评审后随本地修改一并 commit/push | 维护者本人 |
| B9 | CHANGELOG 口径与远端一致性 | **本地已证实**：工作区为 `[Unreleased] - 计划版本 v2.3.0…`，本地 `origin/main` 引用为 `[Unreleased]`；本地修正未推送。早期口头核查摘要曾称远端 `8e239e1` 的 CHANGELOG 为 `## [v2.3.0] - 2026-12-15`；本次以本地 `origin/main` 引用 `git show` 核对为 `## [Unreleased]`，两者不一致；因匿名抓取 GitHub 页面超时且未登录，远端页面实际内容**仍未核实**，推送前请本人在 GitHub 页面复核确认 | 版本状态说明可能与远端不一致 | 推送前在 GitHub 页面复核；推送本地修正；打 tag 后改为正式日期条目 | 维护者本人 |
| B10 | 本机 Python 3.15.3 不在 CI 矩阵 | **已证实**：CI 矩阵为 3.10–3.13，仅 3.12 跑 mypy；本机为 3.15.3 | 本机本地通过与 CI 结果不可等同 | 以推送后 GitHub Actions 3.10–3.13 结果为准；必要时用 3.10–3.13 环境复现 | 维护者本人 |
| B11 | 平台规则未确认项 | **未核实/需本人确认**：ModelScope MCP 实名/组织资质、人工审核与时长、图标规格、许可证字段；ModelScope Skills 中心实名/审核；WorkBuddy ZIP 上限/审核时长/费用及隐私/截图/许可证材料（第三方称 ≤3MB、约 7 个工作日、1% 费用，未核实）；Qoder 审核时长（QoderWork 时长不可等同）与本地技能导入入口；Trae 全局 MCP 路径、CodeBuddy 用户级路径版本差异；DSH developer preview 字段/路径/CLI | 提交表单字段与审核预期存在不确定性 | 由本人登录对应平台页面逐项确认并回填本文 | 维护者本人 |

### 2.2 本地工作区明细（2026-12-18 只读核对）

- 已修改（15）：`.env.example`、`.github/workflows/ci.yml`、`CHANGELOG.md`、`Makefile`、`README.md`、`SKILL.md`、`config.py`、`docs/zh/DOMESTIC_CLIENTS.md`、`docs/zh/DOMESTIC_MARKETPLACE.md`、`memory_server.py`、`observability.py`、`tests/test_domestic_docs.py`、`tests/test_integration.py`、`tests/test_market_ready.py`、`tests/test_memory_server.py`。
- 未跟踪（5，另有本次新增清单 1 个）：`.kimi-code/mcp.json`、`.qwen/settings.json`、`.workbuddy/mcp.json`、`docs/zh/DOMESTIC_SUBMISSION_KIT.md`、`scripts/verify_market_readiness.py`。

### 2.3 建议处理顺序

1. **本人评审并提交推送（需本人操作）**：逐项评审 15 个修改文件、5 个未跟踪文件与本次文档改动；必须同批纳入版本控制的文档包括 `docs/zh/DOMESTIC_LAUNCH_CHECKLIST.md`、`docs/zh/DOMESTIC_SUBMISSION_KIT.md`、`docs/zh/DOMESTIC_MARKETPLACE.md`、`docs/zh/DOMESTIC_CLIENTS.md`（四份文档互相引用，需避免上线后相对链接 404）；提交前由本人执行 `git status` 检查暂存区，确认上述文件均已在暂存区中，再确认不含密钥/凭据后 commit 并 push（助手不执行 commit/push）。
2. **复核并修复 CI（查看日志/推送需本人操作）**：本人登录 GitHub Actions 查看 run `49734469010` 的失败日志（匿名访问为 403），修复 `test (3.10)/(3.11)/(3.13)` 与 `test (3.12)` mypy 失败项，推送复跑至 CI 绿；本地 3.15.3 通过不算 CI 通过。
3. **确认 Release workflow 风险（需本人操作）**：检查 `release.yml` 的 `build-and-push` job 所需 secrets 与镜像 tags 命名；确认或调整后再创建 Release。
4. **在受支持 Python 环境构建并预检（构建/检查需本人操作）**：使用 Python 3.10–3.13 环境安装 `build`/`twine`，执行 `python -m build`、`python -m twine check dist/*`，并在干净虚拟环境验证安装与 `memory-engine --help`；不上传。
5. **真实客户端 UI 实测与脱敏证据（需本人操作）**：在 Trae CN、Qoder CN、WorkBuddy（含本地技能 ZIP 导入）、CodeBuddy、Kimi Code、Qwen Code、豆包工作、DSH 实测并保存版本、配置路径、脱敏截图与日志；按真实结果填写 Qoder 自测报告（不得虚构）。
6. **打 tag 与创建 GitHub Release（需本人操作）**：先将 `CHANGELOG.md` 计划版本改为正式日期条目，确认 CI 绿后创建 `v2.3.0` tag 与 Release；观察 `release.yml` 是否按预期运行，核对 Release 附件（wheel/sdist）。
7. **按需发布 PyPI（需本人操作）**：配置 Trusted Publishing 或 API Token 后上传 `memory-engine-mcp` 2.3.0，验证项目页 200、`pip index versions memory-engine-mcp`、全新 venv 安装与 `uvx --from memory-engine-mcp memory-engine --transport stdio`；此步不阻塞 ModelScope“仅本地可用”，但影响公开安装指引。
8. **本地零审核客户端接入收尾（需本人操作）**：完成 4.3 各客户端 UI 验证与记录。
9. **首批 P0：ModelScope MCP 广场（需本人操作）**：登录、确认表单字段与认证要求、提交、跟踪审核、核对公开条目（操作清单见 4.2）。
10. **第二批 P1：WorkBuddy 开放平台 Skill、Qoder CN Skill（需本人操作）**：完成实名/企业认证、上传与提交审核、审核通过后发布（WorkBuddy 需本人点击发布；Qoder 通过后自动发布），详见 4.4。
11. **新增候选渠道评估（需本人决定）**：ModelScope Skills 中心、千问AI平台技能市场、腾讯 SkillHub 等均不纳入本批执行，需本人核实并决定是否后续投入（见 4.7）。

---

## 3. 已准备材料与缺口清单

| 类别 | 路径 | 用途 | 版本/状态说明 | Git 跟踪状态 | 缺口/注意事项 |
|---|---|---|---|---|---|
| 上架计划与渠道卡片 | [DOMESTIC_MARKETPLACE.md](DOMESTIC_MARKETPLACE.md) | 首批/第二批/暂缓渠道与待办 | 2026-12-16 核对版；本次补充 2026-12-18 交叉链接说明；所有待办保持未勾选 | 已跟踪（本地已修改） | 本地修改未推送 |
| 提交材料包 | [DOMESTIC_SUBMISSION_KIT.md](DOMESTIC_SUBMISSION_KIT.md) | 公共文案、字段建议、STDIO 配置、Qoder 自测模板 | 本次修正版本一致性口径并补充 2026-12-18 状态；4.4 仅为模板 | **未跟踪** | 需本人评审提交；截图与实测结果缺失，不得虚构 |
| 本核查清单 | `docs/zh/DOMESTIC_LAUNCH_CHECKLIST.md` | 2026-12-18 阻塞项、渠道状态、待办与本地校验记录 | 本次新增 | **未跟踪（新增）** | 需本人评审提交 |
| 国内客户端指南 | [DOMESTIC_CLIENTS.md](DOMESTIC_CLIENTS.md) | 客户端配置与排障步骤 | 本地已修改版本 | 已跟踪（本地已修改） | 未推送 |
| 三平台技能源文件 | [`platforms/skills/memory-engine/`](../../platforms/skills/memory-engine) 下 `workbuddy/SKILL.md`、`trae/SKILL.md`、`qoder/SKILL.md` | 平台技能源 | 正文一致、仅 frontmatter 不同；**仅 WorkBuddy 有 `version: 2.3.0`**，Trae/Qoder 无 `version` 字段；Qoder description 140 字，含“不用于代码库事实检索/联网搜索” | 已跟踪 | 不满足 ModelScope Skills 中心的 `version` 与根目录单 `SKILL.md` 要求 |
| Trae 项目技能 | [`.trae/skills/memory-engine/SKILL.md`](../../.trae/skills/memory-engine/SKILL.md) | Trae 项目级技能 | 与 platforms trae 版逐字节一致 | 已跟踪 | — |
| 技能 ZIP（本地生成） | `dist/skills/memory-engine-workbuddy-skill-2.3.0.zip`（5866 字节，条目 `memory-engine/SKILL.md`）；`memory-engine-trae-skill-2.3.0.zip`（5768 字节，条目 `SKILL.md`）；`memory-engine-qoder-skill-2.3.0.zip`（5780 字节，条目 `SKILL.md`） | WorkBuddy / Trae / Qoder 上传候选包 | 2026-12-18 本地核对：内容与源文件一致（换行归一化后），均为约 5.8KB | **被 `.gitignore` 忽略，未跟踪** | 干净克隆需执行 `python scripts/package_skills.py` 重新生成；**无 wheel/sdist** |
| 打包脚本 | [`scripts/package_skills.py`](../../scripts/package_skills.py) | 生成确定性三平台技能 ZIP | 仅标准库；校验 frontmatter 与体积（WorkBuddy 按 3MB、Qoder 按 20MB、Trae 按 10MB 保守限制） | 已跟踪 | 其中 WorkBuddy 3MB 为工程保守限制，官方规则未确认 |
| 本地就绪校验脚本 | [`scripts/verify_market_readiness.py`](../../scripts/verify_market_readiness.py) | 客户端配置解析、技能 ZIP 临时构建校验、stdio MCP 冒烟 | 输出 `ALL CHECKS PASSED` 仅代表本地结构/stdio 冒烟 | **未跟踪** | 需本人提交；不能替代客户端 UI 实测或 CI |
| 客户端样例配置 | [`examples/clients/`](../../examples/clients)（9 个文件：7 个 JSON + 2 个 DSH YAML） | 各客户端 MCP 配置样例 | 可解析；DSH YAML 为 `- insert:` 结构 | 已跟踪 | 统一 stdio 配置为 `memory-engine --transport stdio` |
| 项目级配置（已跟踪） | [`.trae/mcp.json`](../../.trae/mcp.json)、[`.mcp.json`](../../.mcp.json) | Trae CN / Qoder CN / CodeBuddy 项目级配置 | 通用 stdio 配置 | 已跟踪 | — |
| 项目级配置（新增） | [`.workbuddy/mcp.json`](../../.workbuddy/mcp.json)、[`.kimi-code/mcp.json`](../../.kimi-code/mcp.json)、[`.qwen/settings.json`](../../.qwen/settings.json) | WorkBuddy / Kimi Code / Qwen Code 项目级配置 | 与 `examples/clients/` 对应样例的 `mcpServers.memory-engine` 一致 | **未跟踪** | 需本人提交 |
| LLM 示例 | [`examples/llm/`](../../examples/llm)（4 个文件） | 可选脚本统一 LLM 配置样例 | 与文档/测试一致 | 已跟踪 | 与 MCP 上架无直接关系 |
| 图标 | [`assets/icon.png`](../../assets/icon.png) | 平台服务/技能图标候选 | 512×512 PNG，49055 字节 | 已跟踪 | ModelScope/WorkBuddy 图标规格公开文档未载；Qoder 要求 PNG/JPG/GIF/WebP/SVG ≤1MB（PNG 已满足） |
| 许可/隐私/安全 | [`LICENSE`](../../LICENSE)、[`PRIVACY.md`](../../PRIVACY.md)、[`SECURITY.md`](../../SECURITY.md) | 上架合规材料 | MIT；本地存储、无遥测；可选脚本外发说明 | 已跟踪 | WorkBuddy 隐私/许可证/截图材料要求官方文档未载 |
| 根技能兼容入口 | [`SKILL.md`](../../SKILL.md) | `name: enterprise-memory` 兼容入口 | 与平台技能不同 | 已跟踪 | **不是平台上传源文件，不要上传** |
| 自测/性能报告与截图 | `reviews/`、`references/` | 真实测试证据 | 均为空；README 明确无正式 benchmark | — | **完全缺失**；Qoder 自测报告仅模板 |
| 旧端到端日志 | `.testenv/e2e_server.log` | 历史运行日志 | 2026-12-09 旧日志，含 ValidationError（relation 'uses'） | 未跟踪（本地环境文件） | **不可作为 v2.3.0 干净自测证据** |
| 相关回归测试 | [tests/test_domestic_docs.py](../../tests/test_domestic_docs.py)、[tests/test_skills_packaging.py](../../tests/test_skills_packaging.py)、[tests/test_packaging_metadata.py](../../tests/test_packaging_metadata.py)、[tests/test_cli.py](../../tests/test_cli.py) | 文档/打包/元数据/CLI 约束检查 | 本次本地全部通过（见第 7 节） | 已跟踪（`test_domestic_docs.py` 本地有修改） | 本地通过 ≠ CI 绿 ≠ 客户端 UI 实测 |

---

## 4. 渠道总表与分渠道详情

### 4.1 渠道总表

| 批次/定位 | 渠道 | 入口/文档 | 账号与认证 | 审核 | 核实级别 | 当前状态 | 主要阻塞 | 负责人 |
|---|---|---|---|---|---|---|---|---|
| P0（首批） | ModelScope MCP 广场 | <https://modelscope.cn/mcp>；文档 <https://www.modelscope.cn/docs/mcp/create> | 需 ModelScope 账号；实名/组织资质未公开 | 自助创建；人工审核/时长未公开 | A（公开页已核实） | 未认证/未提交/未审核 | 需本人登录确认字段与认证；材料/CI/Release 前置 | 维护者本人 |
| 新增候选（不纳入本批执行） | ModelScope Skills 中心 | <https://modelscope.cn/skills> | Bearer API Token（需本人配置）；实名/审核未公开 | OpenAPI 提交；审核未公开 | A（OpenAPI） | 未准备合规 ZIP；未提交 | 现有 ZIP 不满足根目录单 `SKILL.md` + `version`；需本人确认；优先级较高，待维护者本人决定是否提前 | 维护者本人 |
| P0（首批） | 本地零审核客户端接入（Trae CN、Qoder CN 本地、WorkBuddy 本地、CodeBuddy、Kimi Code、Qwen Code、豆包工作、DSH） | 见 4.3 | 本地配置，无需平台审核 | 无平台审核 | A/B | 配置已备；**UI 未实测** | 需本人本机客户端 UI 实测与脱敏截图 | 维护者本人 |
| P1（第二批） | WorkBuddy 开放平台 Skill | <https://www.workbuddy.cn/>；<https://open.workbuddy.cn/> | 强制个人实名或企业/组织机构认证 | 提交 → 平台审核 → 通过后本人发布 | A（公开页已核实） | 未认证/未提交/未审核/未发布 | 本人认证未完成；ZIP 上限/审核时长未确认；UI 导入未实测 | 维护者本人 |
| P1（第二批） | Qoder CN Skill | <https://qoder.cn/marketplace>；文档 <https://docs.qoder.cn/developers/quickstart> | 个人需实名；企业优先阿里云企业实名 | 审核通过自动发布 | A（公开页已核实） | 未认证/未提交/未审核/未发布 | 本人认证；真实自测报告与脱敏截图缺失；审核时长未公开 | 维护者本人 |
| 暂缓 | Coze、阿里云百炼、腾讯 CloudBase、腾讯云 MCP 广场、Dify、Qoder 开放平台插件/连接器 | 见 4.5 | — | — | — | 不纳入首批/本批执行 | 原因见 4.5 | — |
| 不涉及公开市场上架 | Trae CN MCP 市场、CodeBuddy、Kimi Code、DeepSeek Harness、豆包工作本地 | 见 4.6 | — | — | A/B | 仅本地接入或配置样例 | 无公开第三方提交入口或无官方市场 | 维护者本人 |
| 新增候选 | 千问AI平台技能市场、腾讯 SkillHub、豆包开放平台技能、TRAE 轻量版、华为小艺 MCP 插件、Kimi 主站插件市场、火山引擎 Agent Tools Store、百度千帆/讯飞星辰/荣耀技能市场 | 见 4.7 | 多为实名/企业资质 | 多为安全检测/人工审核 | A/B/C | 未评估/未提交 | 未核实项多；需本人决定，不纳入本批执行 | 维护者本人 |

### 4.2 首批 P0：ModelScope MCP 广场（详细卡片）

- **平台入口**：MCP 广场 <https://modelscope.cn/mcp>；创建文档 <https://www.modelscope.cn/docs/mcp/create>；创建页 <https://modelscope.cn/mcp/servers/create>（公开链接存在，**未登录未验证表单**）。
- **账号与认证要求**：需要 ModelScope 账号。是否要求实名认证/组织资质、人工审核规则、审核时长、图标规格、许可证字段等公开文档均未载明，**需本人登录创建页确认（未核实）**。
- **所需文件与路径**：
  - public GitHub 仓库根 README 需含使用指引与有效 STDIO 配置：仓库已 public，[README.md](../../README.md) 本地已修改但**尚未推送**；`DOMESTIC_SUBMISSION_KIT.md` 等文件也尚未提交。
  - 图标：[`assets/icon.png`](../../assets/icon.png)（512×512 PNG，49055 字节）。
  - 服务配置：stdio JSON（见下方字段表）。
  - 描述与标签文案：沿用 [DOMESTIC_SUBMISSION_KIT.md](DOMESTIC_SUBMISSION_KIT.md) 1.1。
- **提交字段与文案建议（以创建页实际字段为准）**：

| 字段 | 建议填写内容 | 说明 / 核实状态 |
|---|---|---|
| 展示名 | `Memory Engine` | 建议值 |
| 英文名（`mcp_server_name`） | `memory-engine`（若页面为单字段“英文名称”，则填 `qq1009128320-dotcom/memory-engine`；若拆分为所有者 + 名称，则名称填 `memory-engine`，最终 MCP 服务 ID 为 `qq1009128320-dotcom/memory-engine`） | **公开页已核实**：英文名称由所有者（`owner_name`）与名称（`mcp_server_name`）组成；字段是否拆分及校验以创建页为准 |
| 所有者 | 维护者本人 ModelScope 账号/组织 | 以页面实际选项为准 |
| 是否公开 | **公开** | **公开页已核实**：仅提供公开选项 |
| 托管类型 | **仅本地可用**（不要选“可托管部署”） | **公开页已核实**：选“仅本地可用”会跳过自动部署检测；平台工具测试页不支持查看本地工具列表。自定义 STDIO 托管部署须发布到 PyPI/npm 且 `command` 必须为 `npx`/`uvx`；HTTP/SSE 须公网 URL，本项目均不适用 |
| 服务介绍/描述/分类/标签 | 中文/英文描述沿用提交包 1.1；标签建议：记忆、知识管理、开发工具、MCP；分类以页面可选项为准 | **公开页已核实**：服务介绍自动解析且必填；描述、分类、标签的逐项限制未公开，需本人确认 |
| 服务图标 | [`assets/icon.png`](../../assets/icon.png) | **公开页已核实**：创建表单有服务图标字段；尺寸/格式/大小上限公开文档未载，需本人登录确认 |
| GitHub 地址 | `https://github.com/qq1009128320-dotcom/memory-engine` | **公开页已核实**：需 public 仓库，根目录 README 含使用指引与有效 STDIO 配置（本地修改需先推送） |
| 服务配置（必填） | `{"mcpServers":{"memory-engine":{"type":"stdio","command":"memory-engine","args":["--transport","stdio"]}}}` | **公开页已核实**为必填；当前使用前需本机 `pip install .`（PyPI 发布后才可用 `uvx --from memory-engine-mcp`） |
| env（可选） | 如无额外需要留空；可选变量按页面说明填写，**不填写任何密钥/Token** | 建议不写入凭据 |
| 开源协议 | MIT | 许可证字段与校验规则公开文档未载，需本人确认 |
| 实名/组织资质、人工审核、审核时长 | 需本人登录确认 | **未核实** |

- **审核流程与门槛**：公开页显示为自助创建 MCP 服务；**公开页已核实**：快速创建要求 public GitHub 仓库根 README 含使用指引与有效 STDIO 配置；自动解析服务介绍（必填）、描述、分类、服务配置（必填）、env；是否公开仅公开选项；托管类型“仅本地可用”或“可托管部署”。人工审核要求与审核时长**未核实**，以平台实际页面为准。
- **验证方式**：
  1. 提交后跟踪审核状态并记录提交时间与反馈（**需本人操作**）。
  2. 审核通过后在 <https://modelscope.cn/mcp> 搜索 `Memory Engine`、`memory-engine` 及对应 `owner/mcp_server_name`，核对展示名、中英文描述、标签、图标、仓库链接、公开可见性与“仅本地可用”类型。
  3. 在本地按 STDIO 配置启动并调用 `memory_stats` / `memory_health`，确认工具列表与文档一致；保存脱敏截图与记录。
- **当前状态**：**未认证、未提交、未审核**（截至 2026-12-18，无相反证据）。
- **阻塞项**：需本人账号登录与字段确认；CI 失败/无 Release/PyPI 未发布影响材料可信度与安装指引；本地 README/未跟踪材料需先推送。
- **负责人**：维护者本人（助手仅本地准备）。
- **需本人操作步骤（提交清单）**：
  1. **【需本人操作】** 使用本人账号登录 ModelScope；不向助手或仓库提供账号/Token。
  2. **【需本人操作】** 确认账号是否需要实名或组织资质，以及审核须知。
  3. **【需本人操作】** 打开创建页 <https://modelscope.cn/mcp/servers/create>，逐项核对表单字段、校验提示与图标/许可证要求。
  4. **【需本人操作】** 填写展示名 `Memory Engine`、英文名、所有者、公开、仅本地可用、中英文描述、分类/标签、GitHub 地址与服务配置（env 留空或不含密钥）。
  5. **【需本人操作】** 上传 `assets/icon.png`，粘贴 STDIO 配置，核对自动解析出的服务介绍是否准确。
  6. **【需本人操作】** 提交审核，记录提交时间、入口与实际页面反馈。
  7. **【需本人操作】** 跟踪审核状态；如平台要求补充材料，按实际页面要求提交，不虚构凭据或测试结果。
  8. **【需本人操作】** 审核通过后搜索核对公开条目并保存脱敏截图；将实际表单差异、认证要求与审核耗时回填本文档与 [DOMESTIC_MARKETPLACE.md](DOMESTIC_MARKETPLACE.md)。
- **信息核实级别/来源日期**：A（官方公开页已读，2026-12-18）；未登录，表单与审核规则未验证，最终**以平台实际页面为准**。

**ModelScope Skills 中心（新增候选，不纳入本批执行）**：

- **入口与文档**：<https://modelscope.cn/skills>、<https://www.modelscope.cn/docs/skills/intro>、<https://www.modelscope.cn/docs/openapi>、公开 OpenAPI <https://modelscope.cn/.well-known/openapi.json>（公开页已核实，A）。
- **鉴权**：Bearer API Token，令牌页 <https://modelscope.cn/my/myaccesstoken>；**凭据配置与上传均由本人操作**。
- **流程**：`POST /files/upload` 上传 zip 获取 `file_id` → `POST /skills` 提交 `skill_file`。
- **字段**：必填 `skill_name`（`^[a-z0-9-]+$`，≤64，不可改）、`owner`（不可改）、`license`（默认 Apache-2.0）、`category`（9 项枚举）、`skill_file`；可选 `display_name` ≤128、`source_url`、`private` 默认 false、`description` ≤2000、`tags`、`logo_url`。ZIP ≤5MB，**根目录必须且仅包含 1 个 `SKILL.md`**，frontmatter 必须含 `name`、`version`、`description`。
- **是否实名/审核**：公开文档未说明，**需本人登录确认（未核实）**。
- **现有三平台 ZIP 不满足要求**：WorkBuddy ZIP 为嵌套目录 `memory-engine/SKILL.md`；Trae/Qoder ZIP 的 `SKILL.md` 无 `version` frontmatter 字段。因此现有 ZIP **不得声称已准备可提交**，仅列为新增候选/待本人确认；如后续决定提交，需另行构建合规单文件 ZIP（本次未做）。
- **当前状态**：**新增候选，未纳入本批执行**；现有三平台 ZIP **不合规**（WorkBuddy 嵌套路径；Trae/Qoder 无 `version` 字段），需本人确认/后续另建合规 ZIP；尚未提交。
- **负责人**：维护者本人（仓库未提供其他具名负责人；助手仅准备文档）。
- **需本人操作**：账号登录、API Token 配置、上传 ZIP、调用 `POST /skills` 提交及任何后续审核跟踪均为 **【需本人操作】**；助手不配置凭据、不上传、不提交。

### 4.3 首批 P0：本地零审核客户端接入验证（每个客户端逐项列全字段）

公共本地 MCP 配置（stdio）：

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

> 说明：本地接入不需要向平台提交插件/连接器审核；以下 8 个客户端**全部尚未在客户端 UI 实测**。[`scripts/verify_market_readiness.py`](../../scripts/verify_market_readiness.py) 输出 `ALL CHECKS PASSED` 仅代表本地配置解析、技能包结构与 stdio 冒烟，**不等于客户端 UI 实测**。前置安装：当前执行 `pip install .`（PyPI 发布后才可用 `pip install memory-engine-mcp` / `uvx`）；任何登录、信任或凭据操作均标为需本人操作。

#### 4.3.1 Trae CN

- **平台入口/文档**：<https://www.trae.cn/>、<https://docs.trae.ai/>（公开页摘要，2026-12-18）。
- **账号与认证要求**：本地项目级 MCP 与本地技能导入无需平台审核；客户端安装、开启项目级 MCP、信任目录由本人操作。
- **所需文件/配置路径**：项目 [`.trae/mcp.json`](../../.trae/mcp.json)（项目级需在设置中开启“项目级 MCP”并信任目录）；项目技能 [`.trae/skills/memory-engine/SKILL.md`](../../.trae/skills/memory-engine/SKILL.md)；技能 ZIP `dist/skills/memory-engine-trae-skill-2.3.0.zip`；样例 [`examples/clients/trae.mcp.json`](../../examples/clients/trae.mcp.json)。全局 MCP 路径**未确认**。
- **字段/命令**：`mcpServers.memory-engine` 为 `type: stdio`、`command: memory-engine`、`args: ["--transport", "stdio"]`；技能本地导入：设置 > 技能与命令（单个 `SKILL.md` 或 zip）。
- **验证步骤**：`pip install .` → 配置并按需开启项目级 MCP/信任目录 → 重启客户端 → 工具列表出现 `memory-engine` → 调用 `memory_stats` / `memory_health` → 本地导入技能并确认识别。
- **当前状态**：配置与技能源已备；**未在 Trae CN 客户端 UI 实测**。
- **阻塞项**：本人本机客户端 UI 实测与脱敏截图；全局 MCP 路径未确认；公开 MCP 市场未发现第三方提交入口（A/B）；本地技能导入不是公开市场上架流程。
- **负责人/需本人操作**：维护者本人；**【需本人操作】** 开启项目级 MCP、信任目录、重启并实测、保存记录。
- **核实级别/来源日期**：A/B（公开页已读/部分），2026-12-18；以客户端实际版本为准。

#### 4.3.2 Qoder CN（本地接入）

- **平台入口/文档**：<https://qoder.cn/>、<https://docs.qoder.cn/developers/quickstart>（公开页已核实，A）。
- **账号与认证要求**：本地 MCP 配置无需审核；本地技能导入入口未确认、UI 实测待本人。
- **所需文件/配置路径**：用户级 `~/.qoder-cn/mcp.json`；项目级 [`.mcp.json`](../../.mcp.json)；样例 [`examples/clients/qoder-mcp.json`](../../examples/clients/qoder-mcp.json)；CLI `qoder mcp add`；技能 ZIP `dist/skills/memory-engine-qoder-skill-2.3.0.zip`（本地导入入口未确认）。
- **字段/命令**：`mcpServers.memory-engine` 为 `command: memory-engine`、`args: ["--transport", "stdio"]`；或 CLI `qoder mcp add` 写入同等配置。
- **验证步骤**：`pip install .` → 写入用户级或项目级配置 → 重启 Qoder CN → 调用 `memory_stats` / `memory_health`；本地技能导入入口以实际版本确认后验证。
- **当前状态**：配置已备；**未在 Qoder CN 客户端 UI 实测**。
- **阻塞项**：本人本机 UI 实测与脱敏截图；本地技能导入入口未确认。
- **负责人/需本人操作**：维护者本人；**【需本人操作】** 写入配置/CLI 添加、重启客户端、实测并保存记录。
- **核实级别/来源日期**：A（公开页已核实），2026-12-18；本地技能导入入口未核实。

#### 4.3.3 WorkBuddy（本地接入）

- **平台入口/文档**：<https://www.workbuddy.cn/>、<https://open.workbuddy.cn/> 及官方文档 <https://open.workbuddy.cn/docs/skill> 等（公开页已核实，A）。
- **账号与认证要求**：本地导入技能无需认证与审核（市场 → 专家·技能·连接器 → 技能 → 添加技能 → 上传技能）；**开放平台上架 Skill 需认证，见 4.4.1**。
- **所需文件/配置路径**：用户级 `~/.workbuddy/mcp.json`；项目级 [`.workbuddy/mcp.json`](../../.workbuddy/mcp.json)（未跟踪）；样例 [`examples/clients/workbuddy-mcp.json`](../../examples/clients/workbuddy-mcp.json)；本地技能 ZIP `dist/skills/memory-engine-workbuddy-skill-2.3.0.zip`。
- **字段/命令**：`mcpServers.memory-engine` 为 `type: stdio`、`command: memory-engine`、`args: ["--transport", "stdio"]`；连接器面板需点击 **Trust** 后调用工具。
- **验证步骤**：`pip install .` → 写入配置并重启 → 连接器面板点击 Trust → 调用 `memory_stats` / `memory_health` → 通过【上传技能】导入本地 ZIP 并确认技能可用。
- **当前状态**：配置与 ZIP 已备；**未在 WorkBuddy 客户端 UI 实测（含本地技能导入）**。
- **阻塞项**：本人本机 UI 实测、Trust 操作与脱敏截图；本地导入 UI 实测未做。
- **负责人/需本人操作**：维护者本人；**【需本人操作】** 配置/重启、点击 Trust、上传技能 ZIP、实测并保存记录。
- **核实级别/来源日期**：A（官方文档公开页已核实），2026-12-18。

#### 4.3.4 CodeBuddy

- **平台入口/文档**：<https://www.codebuddy.cn/>（公开页已读，A）。
- **账号与认证要求**：本地 MCP 配置无需审核；未发现官方公开市场上架入口（A；通过 git 型 `marketplace.json` 分发）。
- **所需文件/配置路径**：项目 [`.mcp.json`](../../.mcp.json)；用户级 `~/.codebuddy/.mcp.json`（**版本差异未核实**，以实际版本为准）；样例 [`examples/clients/codebuddy-mcp.json`](../../examples/clients/codebuddy-mcp.json)。
- **字段/命令**：`mcpServers.memory-engine` 为 `command: memory-engine`、`args: ["--transport", "stdio"]`。
- **验证步骤**：`pip install .` → 写入项目级或用户级配置 → 重启 CodeBuddy → 调用 `memory_stats` / `memory_health`。
- **当前状态**：配置已备；**未在 CodeBuddy 客户端 UI 实测**。
- **阻塞项**：本人本机 UI 实测与脱敏截图；用户级路径版本差异未验证。
- **负责人/需本人操作**：维护者本人；**【需本人操作】** 写入配置、重启、实测并保存记录。
- **核实级别/来源日期**：A（公开页已读），2026-12-18；用户级路径未核实。

#### 4.3.5 Kimi Code

- **平台入口/文档**：<https://www.kimi.com/code/>、<https://www.kimi.com/code/docs/>（公开页已读，A）。
- **账号与认证要求**：本地 MCP 配置无需审核；Kimi Code 未发现公开投稿入口（A）。Kimi 主站插件市场为新增候选，见 4.7。
- **所需文件/配置路径**：项目 [`.kimi-code/mcp.json`](../../.kimi-code/mcp.json)（未跟踪）；用户级 `~/.kimi-code/mcp.json`；样例 [`examples/clients/kimi-code-mcp.json`](../../examples/clients/kimi-code-mcp.json)。
- **字段/命令**：`mcpServers.memory-engine` 为 `command: memory-engine`、`args: ["--transport", "stdio"]`。
- **验证步骤**：`pip install .` → 写入配置 → 重启 Kimi Code → 调用 `memory_stats` / `memory_health`。
- **当前状态**：配置已备；**未在 Kimi Code 客户端 UI 实测**。
- **阻塞项**：本人本机 UI 实测与脱敏截图。
- **负责人/需本人操作**：维护者本人；**【需本人操作】** 写入配置、重启、实测并保存记录。
- **核实级别/来源日期**：A（公开页已读），2026-12-18。

#### 4.3.6 Qwen Code

- **平台入口/文档**：<https://www.alibabacloud.com/help/zh/model-studio/qwen-code>、<https://github.com/QwenLM/qwen-code>（公开页已核实，A）。
- **账号与认证要求**：本地 MCP 配置无需审核。
- **所需文件/配置路径**：项目 [`.qwen/settings.json`](../../.qwen/settings.json) 的 `mcpServers`（未跟踪）；用户级 `~/.qwen/settings.json`；样例 [`examples/clients/qwen-settings.json`](../../examples/clients/qwen-settings.json)。
- **字段/命令**：合并 `mcpServers` 字段并**保留已有配置**；`memory-engine` 条目为 `command: memory-engine`、`args: ["--transport", "stdio"]`。
- **验证步骤**：`pip install .` → 合并配置（保留已有字段）→ 重启 Qwen Code → 调用 `memory_stats` / `memory_health`。
- **当前状态**：配置已备；**未在 Qwen Code 客户端 UI 实测**。
- **阻塞项**：本人本机 UI 实测与脱敏截图。
- **负责人/需本人操作**：维护者本人；**【需本人操作】** 合并配置、重启、实测并保存记录。
- **核实级别/来源日期**：A（公开页已核实），2026-12-18。

#### 4.3.7 豆包工作

- **平台入口/文档**：<https://www.doubao.com/work/docs/zh-cn/articles/705018132598-plugins>（公开页已读，A）。
- **账号与认证要求**：文档未提认证要求；本地自定义插件无需审核。
- **所需文件/配置路径**：无项目级文件；在 UI 添加自定义插件（STDIO）；通用 stdio JSON 参见 4.3 开头。
- **字段/命令**：UI：插件 → 添加自定义插件 → STDIO；`command=memory-engine`，`args=--transport`、`stdio`。
- **验证步骤**：`pip install .` → UI 新建自定义 STDIO 插件并启用 → 调用 `memory_stats` / `memory_health`。
- **当前状态**：接入路径已核对；**未在豆包工作客户端 UI 实测**。
- **阻塞项**：本人本机 UI 实测与脱敏截图。
- **负责人/需本人操作**：维护者本人；**【需本人操作】** 在 UI 添加插件、启用、实测并保存记录。
- **核实级别/来源日期**：A（官方文档公开页已读），2026-12-18。

#### 4.3.8 DeepSeek Harness（DSH）

- **平台入口/文档**：<https://github.com/deepseek-ai/deepseek-harness>（公开页已核实，A）；DSH 为 **developer preview**。
- **账号与认证要求**：本地运行；DeepSeek 没有官方插件索引（官方文档明确 DSH ships no index source，自托管 plugin indexes 为实验性 format 1 JSON，仅校验格式不校验内容）；**不得声称已上架**。
- **所需文件/配置路径**：样例 [`examples/clients/deepseek-harness.yaml`](../../examples/clients/deepseek-harness.yaml)、[`examples/clients/deepseek-harness-http.yaml`](../../examples/clients/deepseek-harness-http.yaml)；`cordis.patch.yml` 合并 `- insert:` 条目，或 `dsh web --patch` 临时加载。
- **字段/命令**：`id: mcp-memory`、`name: @deepseek-ai/dsh-mcp-client`、`serverName: memory`；stdio 使用 `command: memory-engine`、`args: ["--transport", "stdio"]`；HTTP 样例使用 `http://127.0.0.1:8765/mcp` 与可选 `MCP_AUTH_TOKEN`（凭据由本人配置，不写入仓库）。
- **验证步骤**：按文档启动 DSH 后调用 `mcp__memory__memory_stats` / `mcp__memory__memory_health`；保存实际版本与脱敏记录。
- **当前状态**：仅提供 cordis patch 配置样例；**尚未在真实 DSH 环境端到端实测**（developer preview，字段/路径/CLI 可能变化）。
- **阻塞项**：本人真实 DSH 环境端到端实测；[DOMESTIC_MARKETPLACE.md](DOMESTIC_MARKETPLACE.md) 中 DSH 检查项保持未勾选。
- **负责人/需本人操作**：维护者本人；**【需本人操作】** 在真实 DSH 环境加载 patch、实测并保存记录。
- **核实级别/来源日期**：A（官方仓库/文档公开页已读），2026-12-18；端到端行为**未实测**。

### 4.4 第二批 P1：需认证与人工审核的平台

#### 4.4.1 WorkBuddy 开放平台 Skill（详细卡片）

- **平台入口**：WorkBuddy 官网 <https://www.workbuddy.cn/>；开放平台 <https://open.workbuddy.cn/>；官方文档 <https://open.workbuddy.cn/docs/onboarding>、<https://open.workbuddy.cn/docs/skill>、<https://open.workbuddy.cn/docs/developer-agreement>、<https://open.workbuddy.cn/docs/what-is-open-platform>（公开页已核实，A）。
- **账号与认证要求**：**强制个人实名认证或企业/组织机构认证**（公开页已核实，A）。企业有 3 种认证方式，海外主体不支持，有数量限制；个人需身份证/实名手机/邮箱/人脸核身，账号最多 1 个个人主体。上架流程：入驻 → 认证 → 创建业务 → 配置 → 提交平台审核 → 通过后发布上线。本地导入技能无需认证审核（市场 → 专家·技能·连接器 → 技能 → 添加技能 → 上传技能）。
- **所需文件与路径**：
  - 技能 ZIP：`dist/skills/memory-engine-workbuddy-skill-2.3.0.zip`（5866 字节），源文件 `platforms/skills/memory-engine/workbuddy/SKILL.md`，内部条目 `memory-engine/SKILL.md`；官方 Skill 结构为 `{skill-name}/SKILL.md` + 可选 `references/`、`scripts/`、`templates/`（当前仅单文件 `SKILL.md`）。
  - frontmatter 8 个必填字段：`name`=`memory-engine`、`display_name`=`Memory Engine 记忆引擎`、`display_name_en`=`Memory Engine`、`description`、`description_zh`、`description_en`、`version`=`2.3.0`、`author`=`Memory Engine Team`（仅 WorkBuddy 技能含 `version` 字段）。
  - 图标：[`assets/icon.png`](../../assets/icon.png)。
  - 展示文案：展示名 `Memory Engine 记忆引擎` / `Memory Engine`；中英文描述沿用 [DOMESTIC_SUBMISSION_KIT.md](DOMESTIC_SUBMISSION_KIT.md) 1.1；标签建议：记忆、知识管理、开发工具、MCP 等。
  - 开发者公约要求：说明功能、运行条件、测试方式与依赖、费用、权限、数据用途；**不得提交无关个人数据或生产密钥**。
- **审核流程**：开放平台提交 Skill 与展示素材 → 平台审核 → 通过后由**本人点击发布**上线（未点击发布前不得宣称已发布）。审核状态、材料要求与时长以平台实际页面为准。
- **未确认项与第三方说法**：ZIP 体积上限、截图/案例/隐私/许可证要求、审核时长官方文档未载，**需本人确认**；第三方说法“ZIP ≤3MB、约 7 个工作日、1% 费用”均属第三方未核实信息（本地打包脚本按 3MB 保守限制仅为工程约束，不代表官方规则）。
- **Connector 说明**：Connector 需要公网 HTTPS 服务；本项目为本地 stdio / 本机 HTTP，无公网 HTTPS，**不提交 Connector，不虚构凭据**。
- **验证方式**：本地先通过 WorkBuddy【上传技能】导入 `dist/skills/memory-engine-workbuddy-skill-2.3.0.zip` 验证技能识别与工具调用；开放平台审核通过并点击发布后，在市场确认条目展示；记录实际审核耗时、页面反馈与任何限制。
- **当前状态**：**未认证、未提交、未审核、未发布**（截至 2026-12-18，无相反证据）。
- **阻塞项**：个人实名/企业认证未完成（需本人）；ZIP 上限、截图/隐私/许可证材料要求与审核时长未确认；本地 UI 导入实测未做；工作区未推送、CI 未绿、无 Release 等前置（见第 2 节）。
- **负责人**：维护者本人。
- **需本人操作步骤**：
  1. **【需本人操作】** 登录 WorkBuddy 开放平台。
  2. **【需本人操作】** 按页面要求完成个人实名认证或企业/组织机构认证（材料与核身仅由本人提交，助手不参与）。
  3. **【需本人操作】** 确认开放平台对 Skill 的 ZIP 上限、截图/案例/隐私/许可证等实际要求。
  4. **【需本人操作】** 上传 `dist/skills/memory-engine-workbuddy-skill-2.3.0.zip` 与 `assets/icon.png`。
  5. **【需本人操作】** 填写展示名、中英文描述、版本、标签与开发者公约要求的功能/依赖/权限/数据用途说明。
  6. **【需本人操作】** 提交平台审核并记录提交时间与反馈。
  7. **【需本人操作】** 审核通过后，由本人点击“发布”上线，并核对市场条目标题、图标、描述与链接。
  8. **【需本人操作】** 记录实际审核耗时、页面反馈与限制，回填本文档与 [DOMESTIC_MARKETPLACE.md](DOMESTIC_MARKETPLACE.md)。
- **信息核实级别/来源日期**：A（腾讯官方公开文档已读，2026-12-18）；第三方说法未核实；审核细则与材料清单以平台实际页面为准。

#### 4.4.2 Qoder CN Skill（详细卡片）

- **平台入口/文档**：Qoder 官网 <https://qoder.cn/>；市场 <https://qoder.cn/marketplace>；开放平台 <https://open.qoder.cn/>（动态页未读正文）；官方文档 <https://docs.qoder.cn/developers/quickstart> 及发布/审核子页面（<https://docs.qoder.cn/developers/publishing/overview>、<https://docs.qoder.cn/developers/publishing/publisher-profile>、<https://docs.qoder.cn/developers/publishing/skills>、<https://docs.qoder.cn/developers/publishing/self-test-report>、<https://docs.qoder.cn/developers/publishing/review-test-materials>、<https://docs.qoder.cn/developers/maintenance/review-and-versions>、<https://docs.qoder.cn/developers/maintenance/faq>；公开页已读，A）。
- **账号与认证要求**：发布者资料分个人/组织；**个人需实名**；企业优先阿里云企业实名，无法完成可先提交由 Qoder 人工协助；头像 ≤100KB、简介 ≤128 字、电话+邮箱必填。
- **所需文件与路径**：
  - 技能 ZIP：`dist/skills/memory-engine-qoder-skill-2.3.0.zip`（5780 字节），源文件 `platforms/skills/memory-engine/qoder/SKILL.md`；顶层 `SKILL.md`，frontmatter 必填 `name`、`description`；不含 `.env`/凭据/`.DS_Store`；ZIP ≤20MB（已满足）。
  - `description` 约束：50–300 字，当前 140 字，含“不用于代码库事实检索/联网搜索”。
  - 图标：PNG/JPG/GIF/WebP/SVG，≤1MB（[`assets/icon.png`](../../assets/icon.png) 为 512×512 PNG、约 49KB，满足）。
  - 案例图：选填，≤6 张，16:9，640×360–3840×2160，每张 ≤1MB。
  - 自测报告：**必传 PDF/DOCX/MD，最多 10 份、每份 ≤20MB**；必测：触发命中、资源读取、脚本执行、至少 1 组边界异常 + 对话截图，须安全脱敏。
  - 审核测试资料：凭据只填审核专用区，**不得写入 ZIP/截图**；独立技能无需 MCP 配置。
- **审核流程**：开发验证 → 发布者资料与认证 → 打包上传并提交自测报告/审核测试资料 → 审核通过自动发布；可能状态：审核中 / 需要修改 / 已发布 / 已下架。审核时长 Qoder 主站未公开（QoderWork 的时长不可等同），**需本人确认**。
- **自测报告模板缺口**：[DOMESTIC_SUBMISSION_KIT.md](DOMESTIC_SUBMISSION_KIT.md) 4.4 仅提供模板，其中 `screenshots/qoder-trigger-01.png`、`screenshots/qoder-resource-01.png`、`screenshots/qoder-exec-01.png`、`screenshots/qoder-edge-01.png` 等均为**占位**，尚未实测；**不得虚构截图、结果或审核状态**，须由本人按 4 类场景真实测试、填写并脱敏。
- **本地接入（无需审核，但 UI 实测待本人）**：用户级 `~/.qoder-cn/mcp.json`、项目级 [`.mcp.json`](../../.mcp.json)、样例 [`examples/clients/qoder-mcp.json`](../../examples/clients/qoder-mcp.json)、CLI `qoder mcp add`；本地技能导入入口未确认，以实际版本为准。
- **验证方式**：提交后跟踪审核状态；审核通过/自动发布后在 <https://qoder.cn/marketplace> 核对条目与展示素材；本地按 4.3.2 在客户端实测 `memory_stats` / `memory_health` 并保存脱敏截图。
- **当前状态**：**未认证、未提交、未审核、未发布**（截至 2026-12-18，无相反证据）。
- **阻塞项**：实名/企业认证未完成（需本人）；真实自测报告与脱敏截图缺失（客户端实测与截图需本人操作，本地自动化检查不能冒充 UI 实测）；工作区未推送、CI 未绿、无 Release；审核时长与本地技能导入入口未确认。
- **负责人**：维护者本人。
- **需本人操作步骤**：
  1. **【需本人操作】** 登录 Qoder 开放平台（<https://open.qoder.cn/>）并填写发布者资料（头像 ≤100KB、简介 ≤128 字、电话+邮箱）。
  2. **【需本人操作】** 完成个人实名认证或企业认证（企业优先阿里云企业实名；按页面提示处理）。
  3. **【需本人操作】** 在本机真实客户端完成 4 类自测场景（触发命中、资源读取、脚本执行、边界异常），保存脱敏对话截图与日志。
  4. **【需本人操作】** 按 [DOMESTIC_SUBMISSION_KIT.md](DOMESTIC_SUBMISSION_KIT.md) 4.4 模板填写真实自测报告并导出为 PDF/DOCX/MD。
  5. **【需本人操作】** 进入发布中心“我的扩展”→“开始发布”，上传 `dist/skills/memory-engine-qoder-skill-2.3.0.zip`。
  6. **【需本人操作】** 填写市场展示素材（名称、图标 `assets/icon.png`、描述、案例图等，以页面字段为准）。
  7. **【需本人操作】** 上传自测报告；如表单询问是否含 MCP 服务/连接器，按实际如实说明本技能包仅含 `SKILL.md`、不含 MCP 连接器与平台侧凭据（不虚构凭据或测试账号）。
  8. **【需本人操作】** 提交审核并跟踪状态；如“需要修改”则按反馈由本人修正后重新提交。
  9. **【需本人操作】** 审核通过自动发布后核对市场条目，记录实际审核周期与反馈并回填文档。
- **信息核实级别/来源日期**：A（Qoder 官方公开文档已读，2026-12-18）；审核时长与本地技能导入入口未核实；最终以平台实际页面为准。
- **补充**：Qoder CN 的“技能（Skill）”属于第二批，不与 Qoder 开放平台插件/连接器（暂缓，见 4.5）混淆。

### 4.5 暂缓渠道表（仅说明原因，不纳入首批/本批执行）

| 渠道 | 暂缓原因 | 状态 |
|---|---|---|
| Coze（扣子） | 需公网 HTTPS 回调/托管与平台审核；当前定位本地 stdio / 本机 HTTP，不部署公网服务 | 不纳入首批/本批 |
| 阿里云百炼 | 需阿里云账号，可能涉及函数计算（FC）计费或公网 HTTP；公开页亦未发现第三方 MCP 提交入口 | 不纳入首批/本批 |
| 腾讯 CloudBase（云开发） | 云托管不读取用户本地数据，与本项目本地 SQLite/FAISS 冲突 | 不纳入首批/本批 |
| 腾讯云 MCP 广场 | 企业级门槛/规则未确认，且与 WorkBuddy/CodeBuddy 路径重叠 | 不纳入首批/本批 |
| Dify | 需按 Dify 规范重写且偏 HTTP/公网，工作量大 | 不纳入首批/本批 |
| Qoder 开放平台插件/连接器 | 插件需 Python 重依赖无法随包交付且无 Python runtime 变量；连接器需企业认证 + HTTPS + OAuth | 不纳入首批/本批 |

### 4.6 不涉及公开市场上架的客户端/平台说明

| 客户端/平台 | 说明 | 核实级别 |
|---|---|---|
| Trae CN MCP 市场 | 公开 MCP 市场未发现第三方提交入口；本地技能导入属于本地使用，不是公开市场上架流程 | A/B |
| CodeBuddy | 未发现官方公开市场上架入口；通过 git 型 `marketplace.json` 分发 | A |
| Kimi Code | 未发现公开投稿入口；仅本地接入 | A |
| DeepSeek Harness（DSH） | DeepSeek 无官方市场；官方文档明确 DSH ships no index source，自托管 plugin indexes 为实验性 format 1 JSON，仅校验格式不校验内容；不得声称已上架；真实环境端到端未实测 | A |
| 豆包工作（本地） | 通过 UI 添加本地自定义插件（STDIO），文档未提认证与审核；仅本地使用 | A |

### 4.7 新增候选渠道（未纳入本批执行，需维护者本人决定；未核实项待确认）

| 候选渠道 | 入口/文档 | 核实级别 | 已知公开要求 | 未核实项/备注 |
|---|---|---|---|---|
| ModelScope Skills 中心 | <https://modelscope.cn/skills>；<https://modelscope.cn/.well-known/openapi.json> | A（OpenAPI） | Bearer API Token；ZIP ≤5MB；根目录必须且仅含 1 个 `SKILL.md`，frontmatter 含 `name`/`version`/`description`；必填 `skill_name`（≤64，kebab-case，不可改）、`owner`（不可改）、`license`（默认 Apache-2.0）、`category`（9 项枚举）、`skill_file` | 实名/人工审核与时长未公开；现有三平台 ZIP 不满足 `version`/根目录结构；**不纳入本批执行** |
| 千问AI平台技能市场 | <https://www.qianwenai.com/hub/skills>；发布文档 <https://platform.qianwenai.com/docs/agent-infra/skills/publish> | A（公开页已读） | 需登录、个人名称+协议、必须个人或企业实名；ZIP/文件夹根 `SKILL.md` 含 `name`+`description`；字段：`SkillName` 自动命名空间、名称必填、图标选填、简介必填 ≤200、版本必填默认 0.0.1、开源协议必填且仅支持 MIT/Apache-2.0；安全检测 → 人工审核 → 自动上线 | 审核时长未知；需本人决定；**不纳入本批执行** |
| 腾讯 SkillHub | <https://skillhub.tencent.com/> | A（首页已读） | 个人发布需实名 + 腾讯云人脸核身；三线安全审核全部通过才自动上架 | 字段、体积、审核时长未核实；**不纳入本批执行** |
| 豆包开放平台技能 | <https://open.doubao.com/document/doubao-developer-guide/skill-integration-guide> | A（公开页已读） | 公开上架需企业资质 + 平台运营审核（公开页写“通常 3 个工作日”，非承诺，以提交时页面为准）；ZIP ≤16MB 等；需评测报告飞书链接 + 5–10 条示例提示词 | 具体字段与材料细节以页面为准；**不纳入本批执行** |
| TRAE 轻量版 | `docs.coze.cn` | B（页面需渲染/部分） | 技能商店需先申请上架资质 + 审核；插件市场有上架入口；与 Trae CN 不同 | 主体/材料/流程未核实；**不纳入本批执行** |
| 华为小艺 MCP 插件 | 华为侧公开页 | B | 插件市场/小艺对话需华为侧人工审核 | 主体要求与材料未核实；**不纳入本批执行** |
| 火山引擎 Agent Tools Store | 公开页 | B/C | 未核实 | 未核实；**不纳入本批执行** |
| 百度千帆 / 讯飞星辰 / 荣耀技能市场 | 公开页/搜索摘要 | C | 未核实 | 第三方或搜索摘要，未核实；**不纳入本批执行** |
| Kimi 主站插件市场 | Kimi 公开页面/文档 | A | 需已创建并基础测试的个人插件；在插件详情页用户反馈表单选择“申请发布到官方市场”并填写联系邮箱；审核团队按内容与测试评估 | 无公开材料清单/时长/实名说明，**需本人确认**；属新增候选/后续评估，**不纳入本批执行** |

---

## 5. 待办清单（checkbox）

### 5.1 助手已完成（仅列实际完成的本地准备/校验，2026-12-18）

- [x] 助手已完成：新增 `docs/zh/DOMESTIC_LAUNCH_CHECKLIST.md`，并对 [DOMESTIC_SUBMISSION_KIT.md](DOMESTIC_SUBMISSION_KIT.md)、[DOMESTIC_MARKETPLACE.md](DOMESTIC_MARKETPLACE.md) 做最小交叉链接与版本口径修正（仅文档改动）
- [x] 助手已完成：本地执行 `python scripts/package_skills.py`、`python scripts/verify_market_readiness.py` 并记录真实输出（见第 7 节）
- [x] 助手已完成：本地执行文档/打包相关测试与静态检查（`pytest` 子集、`ruff check .`、`mypy` 指定文件），结果见第 7 节
- [x] 助手已完成：记录独立只读本地验证（与文档编写分开，2026-12-18 本机执行）的全量测试结果（`python -m pytest tests/ -q -rs` 退出码 0，`418 passed, 4 skipped, 3 warnings in 25.43s`；4 个 skip 为 Windows 无 POSIX 权限位的预期跳过，3 条警告为 Python 3.15 frozen importlib DeprecationWarning；本机 Python 3.15.3 结果不等于 CI 通过，也不等于客户端 UI 实测，详见第 7 节）
- [x] 助手已完成：只读核对工作区状态、CI/Release/PyPI 公开信息与本地材料清单，整理阻塞项与操作顺序

### 5.2 需本人操作（均未完成，保持未勾选）

- [ ] 需本人操作：评审全部本地改动（15 个已修改文件、5 个未跟踪文件及本次新增清单），确认不含密钥/凭据；提交前执行 `git status` 检查暂存区，确保同批纳入版本控制的文件包括 `docs/zh/DOMESTIC_LAUNCH_CHECKLIST.md`、`docs/zh/DOMESTIC_SUBMISSION_KIT.md`、`docs/zh/DOMESTIC_MARKETPLACE.md`、`docs/zh/DOMESTIC_CLIENTS.md`（互相引用，避免上线后相对链接 404），再 commit 并 push
- [ ] 需本人操作：登录 GitHub Actions 查看 run `49734469010` 失败日志（匿名访问 403），修复 `test (3.10)/(3.11)/(3.13)` pytest 与 `test (3.12)` mypy 失败项，推送复跑至 CI 绿
- [ ] 需本人操作：复核远端 `CHANGELOG.md` 实际内容，推送本地 `[Unreleased] - 计划版本 v2.3.0` 修正，并在打 tag 后改为正式日期条目
- [ ] 需本人操作：确认 `release.yml` 的 `DOCKERHUB_USERNAME`/`DOCKERHUB_TOKEN` secrets 与镜像 tags 命名空间（当前无命名空间，疑似风险），确认或调整 workflow 行为
- [ ] 需本人操作：在受支持 Python（3.10–3.13）环境安装 build/twine，执行 `python -m build` 与 `python -m twine check dist/*`，在干净虚拟环境验证安装与 `memory-engine --help`
- [ ] 需本人操作：在 Trae CN、Qoder CN、WorkBuddy（含本地技能 ZIP 导入）、CodeBuddy、Kimi Code、Qwen Code、豆包工作、DSH 本机客户端 UI 实测 `memory_stats` / `memory_health`，保存客户端版本、配置路径、脱敏截图与日志
- [ ] 需本人操作：按真实实测结果填写 Qoder 自测报告（触发命中、资源读取、脚本执行、至少 1 组边界异常 + 脱敏截图；模板见提交包 4.4，不得虚构）
- [ ] 需本人操作：创建并推送 `v2.3.0` tag，创建 GitHub Release，核对 Release 附件与 `release.yml` 运行结果
- [ ] 需本人操作：登录 PyPI 配置 Trusted Publishing 或 API Token，上传 `memory-engine-mcp` 2.3.0，验证项目页 200、`pip index versions memory-engine-mcp`、全新 venv 安装与 `uvx --from memory-engine-mcp memory-engine --transport stdio`（不得上传到 `memory-engine`）
- [ ] 需本人操作：登录 ModelScope MCP 广场，确认账号认证/实名与表单字段，填写并提交 MCP 服务（“仅本地可用”），跟踪审核并在通过后核对公开条目、保存脱敏截图
- [ ] 需本人操作：登录 WorkBuddy 开放平台完成个人实名或企业/组织机构认证，确认 ZIP 上限/审核时长等实际规则，上传技能 ZIP 与素材、提交审核，通过后本人点击发布并核对市场条目
- [ ] 需本人操作：登录 Qoder 开放平台填写发布者资料并完成实名/企业认证，填写并上传真实自测报告、上传技能 ZIP 与市场素材、提交审核并跟踪结果
- [ ] 需本人操作：在真实 DSH 环境按 cordis patch 样例完成端到端实测（developer preview，尚未在真实 DSH 环境端到端实测）
- [ ] 需本人操作：评估新增候选渠道（ModelScope Skills 中心合规 ZIP、千问AI平台技能市场、腾讯 SkillHub、豆包开放平台技能、Kimi 主站插件市场等）并决定是否后续投入
- [ ] 需本人操作：将各平台实际认证要求、表单差异、审核耗时与结果回填本文档、[DOMESTIC_MARKETPLACE.md](DOMESTIC_MARKETPLACE.md) 与 [DOMESTIC_SUBMISSION_KIT.md](DOMESTIC_SUBMISSION_KIT.md)

---

## 6. 本地验证步骤与命令

> PowerShell 不支持 `&&` 作为语句分隔符，请使用分号 `;` 或分行执行。Windows 下部分终端/包装器可能在子进程向 stderr 输出内容时误判命令失败；判断结果应以 Python `subprocess.run([...], capture_output=True).returncode` 或 PowerShell 的 `$LASTEXITCODE` 为准，不要只看包装器提示。若控制台出现 GBK 编码错误，可先执行 `$env:PYTHONUTF8='1'`。

```powershell
# 0) 首次运行前安装 dev 依赖（verify_market_readiness.py 解析 YAML 需要 PyYAML；Python 3.10 还需 tomli）
python -m pip install -r requirements-dev.txt

# 1) 生成可上传的技能 ZIP（dist/ 被 .gitignore 忽略，干净克隆后必须先执行）
python scripts/package_skills.py

# 2) 本地市场就绪校验（客户端配置解析、技能 ZIP 临时构建校验、stdio MCP 冒烟与 24 工具检查）
python scripts/verify_market_readiness.py
# 可选跳过 stdio 冒烟：
python scripts/verify_market_readiness.py --skip-stdio

# 3) 文档与技能打包相关回归测试（本次助手实际执行的是该子集；CI 跑的是完整 tests/）
python -m pytest tests/test_domestic_docs.py tests/test_skills_packaging.py tests/test_packaging_metadata.py tests/test_cli.py -q

# 4) 静态检查
python -m ruff check .
# 或：ruff check .
python -m mypy memory_server.py config.py validators.py --ignore-missing-imports

# 5) 未来在受支持 Python（3.10–3.13）环境构建与预检（当前本机 Python 3.15.3 缺 build/twine）
python -m build
python -m twine check dist/*
# 上传必须由本人操作（助手不执行）：
# python -m twine upload dist/*   # 需本人操作
```

**PowerShell 示例（单行捕获退出码）**：

```powershell
python scripts/package_skills.py; echo "exit=$LASTEXITCODE"
```

**用 Python subprocess 捕获真实退出码（规避 Windows 包装器 stderr 误判）**：

```powershell
python -c "import subprocess,sys; r=subprocess.run([sys.executable,'-m','pytest','tests/test_domestic_docs.py','tests/test_skills_packaging.py','tests/test_packaging_metadata.py','tests/test_cli.py','-q'],capture_output=True,text=True,encoding='utf-8',errors='replace'); print('EXIT',r.returncode); print(r.stdout[-4000:]); print(r.stderr[-1000:])"
```

**验证范围边界**：`package_skills.py`、`verify_market_readiness.py`、pytest 与 ruff/mypy 的本地通过**仅代表本地自动化结构/文档/冒烟检查通过**，不等于 CI 绿（本机 Python 3.15.3 不在 CI 矩阵，CI 当前失败且失败用例名未确认），也不等于客户端 UI 实测。`verify_market_readiness.py` 输出 `ALL CHECKS PASSED` 仅代表配置解析、技能 ZIP 结构、stdio 冒烟与 24 工具列表；真实客户端导入/信任/重启与截图必须由本人完成。上传 wheel/sdist、登录、认证、提交、发布、commit/push/tag/Release 均需本人操作。

---

## 7. 助手本地校验记录（2026-12-18，真实执行）

**环境**：Windows；系统 Python `3.15.3`（`C:\Users\Administrator\AppData\Local\Programs\Python\Python315\python.exe`，不在 CI 矩阵 3.10–3.13 内）；pytest `9.2.0`、ruff `0.17.6`、mypy `2.5.0`；PyYAML 与 `tomllib` 可导入。执行时通过 Python subprocess 捕获返回码并设置 `PYTHONUTF8=1` 以避免控制台 GBK 编码干扰。

| 命令 | 退出码 | 真实输出摘要 |
|---|---|---|
| `python scripts/package_skills.py` | 0 | 生成 3 个 ZIP：`dist/skills/memory-engine-workbuddy-skill-2.3.0.zip`（5866 字节，条目 `memory-engine/SKILL.md`）、`memory-engine-trae-skill-2.3.0.zip`（5768 字节，条目 `SKILL.md`）、`memory-engine-qoder-skill-2.3.0.zip`（5780 字节，条目 `SKILL.md`） |
| `python scripts/verify_market_readiness.py` | 0 | `PASS: 27  FAIL: 0  SKIP: 0`；`ALL CHECKS PASSED`。含：7 个 `examples/clients/*.json` + `.mcp.json` + `.trae/mcp.json` + 3 个项目级配置 + 2 个 DSH YAML 检查；技能 ZIP 临时构建与三平台校验；stdio 冒烟（进程退出码 0、stdout 纯 JSON-RPC 2 条、`serverInfo.version=2.3.0`、24 个唯一工具含 `memory_stats`/`memory_health`/`memory_search`/`memory_tree_ingest`） |
| `python -m pytest tests/test_domestic_docs.py tests/test_skills_packaging.py tests/test_packaging_metadata.py tests/test_cli.py -q` | 0 | `72 passed in 1.81s`；仅有一条 `pytest-asyncio` 的 `PytestDeprecationWarning`（未设置 `asyncio_default_fixture_loop_scope`），非失败 |
| 完成本次文档修改后复跑上述 pytest 命令 | 0 | `72 passed`（复跑用时 2.01s / 2.03s；新增清单与两份更新文档的活跃 Markdown 本地链接、禁用旧资产/变量、否定词约束与现有测试约束均通过） |
| `python -m pytest tests/ -q -rs`（独立只读本地验证，与文档编写分开；2026-12-18 本机执行） | 0 | `418 passed, 4 skipped, 3 warnings in 25.43s`；4 个 skip 为 Windows 无 POSIX 权限位的预期跳过；3 条警告为 Python 3.15 frozen importlib `DeprecationWarning`。**本机 Python 3.15.3 结果不等于 GitHub Actions CI**（CI 矩阵 3.10–3.13、HEAD `8e239e1` 最新 CI 仍失败、修复未推送），不得据此写成 CI 已通过或客户端 UI 已实测 |
| `python -m ruff check .` | 0 | `All checks passed!` |
| `python -m mypy memory_server.py config.py validators.py --ignore-missing-imports` | 0 | `Success: no issues found in 3 source files` |

**说明与边界**：

- 以上除注明“独立只读本地验证（与文档编写分开，2026-12-18 本机执行）”的全量 pytest 外，均为本次助手实际执行的本地命令与结果。全量 `python -m pytest tests/ -q -rs` 由独立只读本地验证（与文档编写分开）于 2026-12-18 在本机执行：退出码 0，`418 passed, 4 skipped, 3 warnings in 25.43s`；4 个 skip 为 Windows 无 POSIX 权限位的预期跳过，3 条警告为 Python 3.15 frozen importlib `DeprecationWarning`。**本机 Python 3.15.3 结果不等于 GitHub Actions CI**：CI 矩阵为 3.10–3.13 并运行带 `--cov` 的全量套件（`python -m pytest tests/ -q --tb=short -rf --cov=. ...`），HEAD `8e239e1` 最新 CI（run `49734469010`）仍失败，本地修复未推送；未登录 GitHub Actions，无法确认 CI 失败用例名称（匿名日志 403）。本机通过不得写成 CI 已通过或客户端 UI 已实测。
- 本次未执行任何登录、认证、上传、提交审核、发布、`git commit`/`push`/tag/Release，也未输出或写入任何密钥/Token。
- 未针对现有测试做任何修改以迁就文档；本地测试全部通过。发现的事实差异（早期口头核查摘要所称远端 CHANGELOG 日期条目与本地只读核对结果不一致、网络抓取 GitHub 页面超时，远端实际内容未核实）已如实记入第 1、2 节，未虚构结论。

---

## 8. 信息来源与核实级别说明

**核实级别定义（核查日期 2026-12-18，均未登录）**：

- **A = 公开页已核实**：官方公开文档/OpenAPI/官网正文直接读取核对。
- **B = 页面部分可见/需渲染**：页面仅部分内容可读或依赖动态渲染。
- **C = 第三方或搜索摘要**：非官方来源，均视为未核实。
- **未核实 / 需本人确认**：公开页面未载明，需登录后以平台实际页面为准。

| 来源 | URL | 核实级别 | 说明 |
|---|---|---|---|
| ModelScope MCP 广场 | <https://modelscope.cn/mcp>；<https://www.modelscope.cn/docs/mcp/create>；<https://modelscope.cn/mcp/servers/create> | A（创建页未登录未验证表单） | 字段、公开仅公开、仅本地可用跳过自动部署检测、工具测试页不支持查看本地工具列表已核实；实名/组织资质、审核时长、图标规格、许可证字段未核实 |
| ModelScope Skills 中心 | <https://modelscope.cn/skills>；<https://www.modelscope.cn/docs/skills/intro>；<https://www.modelscope.cn/docs/openapi>；<https://modelscope.cn/.well-known/openapi.json>；<https://modelscope.cn/my/myaccesstoken> | A（OpenAPI） | 字段、ZIP ≤5MB、根目录单 `SKILL.md` 与 frontmatter 要求已核实；实名/审核规则未公开 |
| WorkBuddy 官网 / 开放平台 | <https://www.workbuddy.cn/>；<https://open.workbuddy.cn/> 及 <https://open.workbuddy.cn/docs/onboarding>、<https://open.workbuddy.cn/docs/skill>、<https://open.workbuddy.cn/docs/developer-agreement>、<https://open.workbuddy.cn/docs/what-is-open-platform> | A（官方公开文档） | 强制实名/企业认证、流程、Skill 结构与 8 必填字段、本地导入入口、开发者公约已核实；ZIP 上限/审核时长/截图/隐私/许可证材料未载；第三方说法（≤3MB、约 7 个工作日、1% 费用）**未核实** |
| Qoder CN | <https://qoder.cn/>；<https://qoder.cn/marketplace>；<https://open.qoder.cn/>；<https://docs.qoder.cn/developers/quickstart> 及发布/审核子页面（完整 URL 见 4.4.2，基址 <https://docs.qoder.cn>） | A（open.qoder.cn 动态页未读正文） | 发布者认证、ZIP/图标/案例图/自测报告/审核测试资料要求与审核状态流已核实；审核时长（QoderWork 不可等同）与本地技能导入入口未核实 |
| 本地零审核客户端 | Trae CN <https://www.trae.cn/>、<https://docs.trae.ai/>；CodeBuddy <https://www.codebuddy.cn/>；Kimi Code <https://www.kimi.com/code/>；Qwen Code <https://www.alibabacloud.com/help/zh/model-studio/qwen-code>、<https://github.com/QwenLM/qwen-code>；豆包工作 <https://www.doubao.com/work/docs/zh-cn/articles/705018132598-plugins>；DSH <https://github.com/deepseek-ai/deepseek-harness> | A/B（公开页） | 配置路径与调用方式来自公开文档；Trae 全局 MCP 路径、CodeBuddy 用户级路径版本差异、Qoder 本地技能导入入口未确认；全部未做客户端 UI 实测 |
| Kimi 主站插件市场 | Kimi 公开页面/文档 | A | 个人插件基础测试后在插件详情页用户反馈表单申请发布，审核团队按内容与测试评估；无公开材料清单/时长/实名说明，需本人确认 |
| 千问AI平台技能市场 | <https://www.qianwenai.com/hub/skills>；<https://platform.qianwenai.com/docs/agent-infra/skills/publish> | A | 登录、实名、字段、协议限制与安全检测→人工审核→自动上线已核实；审核时长未知 |
| 腾讯 SkillHub | <https://skillhub.tencent.com/> | A（首页） | 个人发布需实名 + 腾讯云人脸核身，三线安全审核全部通过才自动上架；字段/体积/时长未核实 |
| 豆包开放平台技能 | <https://open.doubao.com/document/doubao-developer-guide/skill-integration-guide> | A | 企业资质、ZIP ≤16MB、评测报告飞书链接 + 5–10 条示例提示词；运营审核公开页写“通常 3 个工作日”，非承诺，以提交时页面为准 |
| TRAE 轻量版 / 华为小艺 / 火山引擎 / 百度千帆 / 讯飞星辰 / 荣耀技能市场 | 公开页或搜索摘要 | B/C | 未核实或仅部分可见，仅作新增候选记录 |
| GitHub 仓库 / Actions / Releases | <https://github.com/qq1009128320-dotcom/memory-engine>；<https://github.com/qq1009128320-dotcom/memory-engine/actions>；<https://github.com/qq1009128320-dotcom/memory-engine/releases> | 只读/公开 API 核对；页面抓取本次超时 | 仓库 public；最新 CI run `49734469010` failure（3.10/3.11/3.13 pytest、3.12 mypy）；无 `v2.3.0` tag、无 Release；失败用例名未确认 |
| PyPI | <https://pypi.org/project/memory-engine-mcp/>；<https://pypi.org/project/memory-engine/> | 只读公开核对 | `memory-engine-mcp` 404 未发布；`memory-engine` 被第三方占用（v0.0.1，Owner Robot2050） |

**口径边界**：公开页面快照可能变化，所有平台最终**以平台实际页面为准**。本仓库不宣称已完成任何平台认证、提交、审核或发布；不宣称 CI 已通过；不宣称存在官方插件索引；DSH 相关口径保持为 developer preview、没有官方插件索引、仅实验性自定义插件索引、尚未在真实 DSH 环境端到端实测；不虚构自测报告、截图、审核状态、第三方联系方式或平台联系人。
