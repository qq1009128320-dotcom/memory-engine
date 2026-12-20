# 更新日志

本文档记录了企业记忆引擎项目的所有重要版本变更。

格式基于 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.0.0/)，版本号遵循 [语义化版本](https://semver.org/lang/zh-CN/)。

---

## [v2.3.0] - 2026-12-18（插件市场上架准备版）

> 状态说明：v2.3.0 已打 tag 并发布 GitHub Release（附 sdist/wheel 构建产物）；PyPI 发行名 `memory-engine-mcp` 尚未发布（访问为 404），发布前请使用仓库根 `pip install .` 安装；Docker Hub 推送默认跳过（需仓库变量 `DOCKERHUB_ENABLED=true` 并配置 `DOCKERHUB_USERNAME`/`DOCKERHUB_TOKEN`）。文中的日期（2026-12-15 / 2026-12-16）为本地整理与补充日期。

### ✅ 新增（2026-12-16 补充）
- **统一多模型 LLM 配置（可选脚本）**：`llm_client.py` 支持 OpenAI 兼容的统一配置，优先级为 **环境变量/`.env` > LLM JSON 配置文件 > provider 预设 > 内置默认值**。`LLM_PROVIDER` 支持预设 `deepseek`（默认）、`openai`、`dashscope`（别名 `qwen`）、`moonshot`（别名 `kimi`）、`zhipu`（别名 `glm`）、`siliconflow`、`openai-compatible`（别名 `custom`/`compatible`，未知 provider 也按此类处理）；新增/统一 `LLM_BASE_URL`、`LLM_ENDPOINT`、`LLM_API_KEY`、`LLM_MODEL`、`LLM_TIMEOUT`、`LLM_MAX_TOKENS`、`LLM_MAX_RETRIES`、`LLM_RETRY_DELAY`、`LLM_CONFIG_FILE`（未指定时自动加载 `<DATA_DIR>/llm-config.json`，JSON 键兼容小写与 `LLM_*` 大写）；兼容旧 `DEEPSEEK_API_KEY` / `DEEPSEEK_BASE_URL`（旧 Base URL 仅在 `provider=deepseek` 或未显式指定 provider 时生效）。`run_extraction.py`、`summary_tree.py` 已接入；MCP server 本身仍不调用 LLM、无需 LLM API Key。
- **LLM 配置示例**：新增 `examples/llm/`（`README.md`、`llm-config.deepseek.json`、`llm-config.dashscope.json`、`llm-config.openai-compatible.json`）。
- **DSH 适配文档与样例**：补充 DeepSeek Harness 端到端接入说明（`npx @deepseek-ai/dsh web`、`$DSH_HOME/profiles/<name>/cordis.patch.yml` / `$DSH_HOME/cordis.patch.yml`、`dsh web --patch`、`mcp__memory__memory_stats` / `mcp__memory__memory_health`）；明确 DSH 为 developer preview、尚未在真实 DSH 环境端到端实测；口径保持“DeepSeek 官方无公开第三方插件市场/官方索引，DSH 仅提供实验性自定义插件索引（用户自建 JSON 索引 URL）”，不宣称官方市场上架。
- **市场文档与提交材料包**：`docs/zh/DOMESTIC_MARKETPLACE.md` 更新为 2026-12-16 官方规则核对版（现状与材料盘点、零审核入口、渠道卡片、优先执行顺序与本人操作清单）；新增 `docs/zh/DOMESTIC_SUBMISSION_KIT.md`（公共材料、ModelScope 字段建议表与 STDIO 配置、WorkBuddy/Qoder 提交流程与自测报告模板、本地客户端配置与验证、官方来源与核实状态）；`docs/zh/DOMESTIC_CLIENTS.md` 补充官方文档链接、项目级配置对应关系与“本地验证范围与命令”；README 增加提交材料包链接。
- **项目级客户端配置**：新增 `.workbuddy/mcp.json`、`.kimi-code/mcp.json`、`.qwen/settings.json`（与 `examples/clients/` 对应样例一致），与已有 `.trae/mcp.json`、`.mcp.json` 共同覆盖零审核项目级接入。
- **本地市场就绪验证脚本**：新增 `scripts/verify_market_readiness.py`（客户端配置解析、技能 ZIP 临时构建校验、stdio MCP 冒烟与 24 工具列表检查，支持 `--skip-stdio`）；`Makefile` 增加 `skills` 与 `verify-market` 目标；`tests/test_domestic_docs.py` 增加项目级客户端配置与样例一致性测试。

### ✅ 修复（2026-12-16 补充）
- **mypy 类型修复**：修复 `config.py`、`observability.py`、`memory_server.py` 等模块的类型检查问题（已推送并在 GitHub Actions CI 复跑通过）。
- **DSH cordis patch 样例结构**：`examples/clients/deepseek-harness.yaml` 与 `deepseek-harness-http.yaml` 改为官方 cordis patch 的顶层 `- insert:` 包装结构（裸 `- id:` 仅覆盖已有条目）；修正注释中 `memory-engine-mcp` 已上架 PyPI 的误导（当前尚未发布、访问为 404，发布前使用仓库根 `pip install .`）；补充 stdio bridge 环境变量过滤、首次 embedding 约 90MB 与超时提示、两样例共用 `id`/`serverName` 需二选一或改名、HTTP 启动命令与 Bearer header 示例。
- **配置与文档清理**：移除已不再使用的 `FEISHU_APP_ID` / `FEISHU_APP_SECRET`（仅保留 `FEISHU_ENABLED`）；删除 `migrate_add_faiss_id.py`、`setup.sh`、`sync_all.sh`、`scripts/demo.sh`、`scripts/demo_record.py`、`docs/deploy-key-setup.md`；清理 ChromaDB / `onnxruntime` 残留与死代码；`cron_extract.py` 移除未使用的 `--days` 参数；`scripts/reindex_via_mcp.py` 支持 `--url` / `MCP_URL` 与 `MCP_AUTH_TOKEN`；`scripts/daily_backup.py` 默认使用配置数据目录（`<DATA_DIR>/backups`，可用 `BACKUP_DIR` 覆盖）。
- **文档与测试同步**：README（中英文）、`PRIVACY.md`、`docs/zh/DOMESTIC_CLIENTS.md`、`docs/zh/DOMESTIC_MARKETPLACE.md`、`docs/en/*`、`docs/windows-deploy-guide.md`、`SKILL.md` 同步统一 LLM 配置、DSH 说明与清理后脚本路径；新增 `tests/test_domestic_docs.py` 回归检查 DSH YAML 结构、`examples/llm/*.json`、文档关键口径与本地链接有效性。
- **CI 失败摘要输出**：CI 的 pytest 命令增加 `-rf` 失败用例摘要输出，便于定位失败项；推送后 CI（ruff / mypy / pytest / wheel 冒烟）已通过。

### ✅ 修复（2026-12-18 插件市场上架）

- **Qoder 技能名称冲突**：Qoder 开放平台返回 `extension_canonical_name_conflict`（技能名称 `memory-engine` 已被占用），将 `platforms/skills/memory-engine/qoder/SKILL.md` frontmatter 的 `name` 改为 `memory-engine-mcp`（同步更新 `tests/test_skills_packaging.py`），重新打包并成功提审（状态审核中）；WorkBuddy / Trae 技能名称保持不变。
- **Qoder 审核退回修复（站外平台引导）**：Qoder 审核退回指出 SKILL.md 含 WorkBuddy / Trae 等站外平台 MCP 配置入口；三平台 SKILL.md 改为各平台仅保留本平台 MCP 配置入口（Qoder 版仅留 Qoder 入口，WorkBuddy / Trae 分别只留本平台入口），`.trae/skills/memory-engine/SKILL.md` 同步更新；`tests/test_skills_packaging.py` 将“三平台正文完全一致”改为“除客户端配置入口行外一致”，并新增各平台不得包含站外平台配置指引的断言。
- **Release 工作流 Docker 推送门控**：`release.yml` 的 `build-and-push` 增加 `if: ${{ vars.DOCKERHUB_ENABLED == 'true' }}`，镜像 tag 改为 `${{ secrets.DOCKERHUB_USERNAME }}/memory-engine:<tag>`；未配置 Docker Hub 凭据时自动跳过，不影响 GitHub Release 的 sdist/wheel 产物。

### 📝 文档与元数据口径更新
- **项目简介与版本状态**：README（中英文）、`docs/index.md`、`docs/en/BLOG_POST.md` 与 `pyproject.toml` 的 `description` 改为事实化描述（本地优先的四层 MCP 持久记忆、SQLite + FAISS、24 工具、Python 3.10+）；明确仓库当前版本为 v2.3.0（2026-12-15），尚未发布 GitHub Release 与 PyPI，发布前使用本地 `pip install .`；README 的版本徽章改为指向 `CHANGELOG.md`。
- **移除未证实表述**：删除未核实的 DeepSeek 模型示例名与无基准依据的性能数字/竞品速度对比，改为定性描述并注明未发布正式基准；客户端兼容性表述改为遵循标准 MCP 协议、提供 `examples/clients/` 配置样例、未逐一实测（以各客户端实际版本为准）。
- **文档口径修正**：测试数量改为不随新增测试过期的表述，并说明 CI 运行完整 pytest 套件（离线 stub/环境变量，不筛子集）；Hermes 示例 MCP server key 统一为 `memory-engine`（旧名 `enterprise-memory` 仍可用）；`CONTRIBUTING.md` 的 lint/mypy/覆盖率/PR 审查说明对齐 CI 与实际维护方式；`docs/index.md` 修复 GitHub Pages 失效相对链接；Windows 部署指南验证脚本增加断言与失败非零退出；`docs/zh/DOMESTIC_MARKETPLACE.md` 注明 CI badge 现状；`.github/ISSUE_TEMPLATE/bug_report.md` 版本示例更新为 v2.3.0。
- **清理历史审查文档**：删除 `references/production-review-20260529.md`、`reviews/CODE_REVIEW_REPORT.md`、`reviews/production-review-20260530.md` 及对应的测试豁免引用（历史结论已被后续版本取代，活跃文档无断链）。

### ✅ 新增（上架准备基础项）
- **stdio 传输与 `memory-engine` CLI**：新增 `main()` 与 console script `memory-engine`，支持 `--transport {stdio,http}`（默认 `http`，可由环境变量 `MCP_TRANSPORT` 设置，缺省 `"http"`）、`--host`、`--port`。HTTP 仍为默认：`memory-engine` 或 `python memory_server.py` 启动 Streamable HTTP，默认 `http://127.0.0.1:8765/mcp`（`MCP_SERVER_HOST`/`MCP_SERVER_PORT` 可改）。stdio 模式显式 `memory-engine --transport stdio` 或 `MCP_TRANSPORT=stdio`：不启用 PID 单实例锁、禁用 FastMCP banner、stdout 仅协议输出、日志走 stderr。
- **可选 HTTP Bearer 鉴权**：设置 `MCP_AUTH_TOKEN` 后 HTTP 请求需携带 `Authorization: Bearer <token>`（建议至少 32 字符随机令牌；非回环绑定且无 token 时启动告警；stdio 模式不使用该令牌）。
- **24 工具与 annotations**：全部 24 个 `@mcp.tool` 补充 tool annotations（`title`、`readOnlyHint`、`destructiveHint`、`idempotentHint`、`openWorldHint=False`）；补全 `memory_reindex_status`、`memory_tree_delete`、`error_delete` 等工具文档。
- **首次模型自动下载与离线开关**：首次需要 embedding 且本地无 `sentence-transformers/all-MiniLM-L6-v2` 缓存时自动从 Hugging Face 下载（约 90MB，仅首次联网）；设置 `EMBEDDING_LOCAL_ONLY=1` 可禁用自动下载（需预先下载模型，如 `hf download sentence-transformers/all-MiniLM-L6-v2`；huggingface-hub 0.x 用 `huggingface-cli download ...`）；下载失败返回含指引的错误。
- **用户数据目录 `MEMORY_HOME`**：安装包（无 `schema.sql` 的 wheel）默认数据目录为 Windows `%LOCALAPPDATA%\memory-engine`、macOS `~/Library/Application Support/memory-engine`、Linux `$XDG_DATA_HOME/memory-engine` 或 `~/.local/share/memory-engine`；源码检出/Docker 旧布局（配置目录含 `schema.sql`）仍默认项目目录以保持兼容。数据文件包括 `memory.db`（含 WAL/SHM）、`faiss.index`、`.memory_server.pid`、`.metrics.json`，可用 `MEMORY_DB_PATH`/`ENTERPRISE_MEMORY_DB`/`FAISS_INDEX_PATH`/`MEMORY_PID_FILE`/`PID_FILE` 覆盖；`.env` 从 cwd/项目目录/数据目录加载（环境变量优先）。
- **schema_data 内嵌打包**：将数据库 schema 内嵌进包数据，修复 wheel 安装态缺少 `schema.sql` 的问题。
- **隐私政策**：新增 `PRIVACY.md`，说明本地存储、网络访问、可选脚本外部出口与用户控制。
- **PyPI 发行名变更**：发行包名改为 `memory-engine-mcp`（原发行名 `memory-engine` 已被 PyPI 第三方占用，请勿再安装旧名）；安装后的 console script 仍为 `memory-engine`，模块名与仓库地址不变，版本保持 2.3.0。所有安装/uvx 文档命令统一使用 `memory-engine-mcp`。
- **国内客户端与上架文档**：README 新增“国内平台接入 / Domestic Clients”章节；新增 `docs/zh/DOMESTIC_CLIENTS.md`（Trae CN、Qoder CN、WorkBuddy、CodeBuddy、Kimi Code、Qwen Code、豆包工作、DeepSeek Harness 等接入步骤与排障）、`docs/zh/DOMESTIC_MARKETPLACE.md`（ModelScope MCP 广场上架材料与后续渠道清单）；新增 `examples/clients/` 可复制配置样例、仓库根 `.trae/mcp.json` 与 `.mcp.json`、品牌图标 `assets/icon.svg` 与 `assets/icon.png`。
- **平台技能包（WorkBuddy / Trae / Qoder）**：新增 `platforms/skills/memory-engine/{workbuddy,trae,qoder}/SKILL.md`（共用正文、各自独立 frontmatter：WorkBuddy 8 个必填字段、Trae `name`/`description`/`user-invocable`/`disable-model-invocation`、Qoder `name`/`description`）与 Trae 项目技能 `.trae/skills/memory-engine/SKILL.md`；技能正文覆盖前置依赖、调用时机、24 个工具准确参数/枚举、常用示例与边界。
- **技能打包脚本与测试**：新增 `scripts/package_skills.py`（仅标准库；校验 frontmatter 与体积上限，确定性 ZIP 输出到 `dist/skills/`：`memory-engine-workbuddy-skill-2.3.0.zip` 内含 `memory-engine/SKILL.md`，Trae/Qoder 为顶层 `SKILL.md`）；新增 `tests/test_skills_packaging.py` 覆盖 zip 名称/内部路径/大小限制/frontmatter 必填字段/三平台正文与 `.trae` 同步/24 工具名一致性。
- **国内文档精确化**：移除未证实的 WorkBuddy 旧路径变体；`DOMESTIC_CLIENTS.md` 新增“平台技能包”章节（三端导入方法与 zip 结构）、补充 PID 精确规则（`MEMORY_PID_FILE` > `PID_FILE` > `<DATA_DIR>/.memory_server.pid`，相对路径保持当前工作目录语义）、明确 PyPI `memory-engine-mcp` 尚未发布（404）前以本地 `pip install .` 为主路径；`DOMESTIC_MARKETPLACE.md` 对齐 ModelScope 已核实字段（GitHub 仓库已确认 public、仅本地可用且跳过自动部署检测、图标必填但尺寸/格式未确认、PyPI 发布对仅本地可用可选但 uvx 依赖发布）、Qoder 插件不纳入首批原因与 Qoder/WorkBuddy 技能第二批计划、Trae 技能规范与无公开提交入口；`examples/clients/workbuddy-mcp.json` 增加 `"type": "stdio"`。

### ✅ 修复（上架准备基础项）
- 修复 wheel 缺少 `schema.sql` 导致安装后无法初始化数据库的问题。
- 修复 Windows 下 UTF-8 编码相关问题。
- 依赖范围、CI 与打包配置修复（v2.3.0 统一版本，最新依赖范围见 `pyproject.toml`）。
- 文档纠偏：工具数 22→24、修正 stdio/HTTP 启动与客户端配置示例、移除或标注未实现的 Heavy 层（Milvus/PostgreSQL/Redis）宣传、修正“数据不出网”等绝对化表述、测试数量改为不随新增测试过期的表述。

### ✅ 变更与说明（上架准备基础项）
- 默认传输仍为 HTTP（Streamable HTTP，`http://127.0.0.1:8765/mcp`），保持与旧版兼容；stdio 为显式启用。
- 安装态默认数据目录迁移至系统用户数据目录（可用 `MEMORY_HOME` 覆盖）；源码检出与 Docker 布局保持项目目录不变。
- 底层数据表为 `memory_tree_chunks`；FAISS 使用 `IndexFlatL2`。
- `deploy.sh` 的 `VERSION` 与 `scripts/demo_showcase.py` 展示版本统一为 `2.3.0`。
- **配置与 Makefile 补充**：`.env.example` 等配置同步统一多模型 LLM 变量与说明；`Makefile` 增加 `skills`、`verify-market` 目标。

---

## [v2.2.0] - 2026-05-30（生产就绪版）

### ✅ 本次修复

#### P0 - 严重问题
- **数据库 schema 缺失**: 添加 `is_indexed` 列到 `memory_tree_chunks` 表，修复 `memory_tree_vector_search` 查询失败
- **迁移系统**: 添加 `_migrate_005_add_is_indexed_column` 迁移脚本

#### P1 - 高危问题
- **统一 `_get_conn()` 配置**: `auto_fetch.py` 和 `summary_tree.py` 添加完整 8 项 PRAGMA 配置（foreign_keys, synchronous, cache_size, temp_store, mmap_size, page_size）
- **日志脱敏**: `auto_fetch.py` 和 `summary_tree.py` 改为使用 `memory_engine.*` 命名空间 logger，自动启用 `SensitiveDataFilter` 脱敏过滤器

#### P2 - 中等问题
- **删除重复代码**: `test_21_tools.py` 中重复的 `_raises` 函数（2 处 → 1 处）

### 验证结果
- **测试**: 85/85 通过 ✅
- **性能**: 向量搜索 6.7ms, 关键词搜索 0.3ms ✅
- **数据库**: 完整性 ok, FAISS 同步 54/54 ✅
- **综合评级**: A (生产就绪)

---

## [v2.1.2] - 2026-05-30（全面修复版）

### 🔴 严重修复 (P0)
- **FAISS-DB 一致性**: `memory_tree_ingest` 现在使用 `is_indexed=0` 初始标记，DB 写入成功后更新为 `is_indexed=1`；FAISS 写入成功但 DB 失败时自动回滚 FAISS
- **连接池死锁**: `_ConnectionPool` 重构 - 健康检查移到锁外、连接关闭后正确递减 `_created`、添加 `_closed` 标志支持优雅关闭
- **API 密钥泄露**: `.env` 文件中的真实密钥已移除，权限设为 600

### 🟠 高危修复 (P1)
- **混淆代码清理**: `scripts/reindex_via_mcp.py` 中的 `chr(39)+chr(39).join([...])` 混淆代码已替换为清晰的 `msg['result']`
- **飞书同步命令**: `auto_fetch.py` 使用 `lark-cli drive files list` 和 `docs +fetch` 替代已废弃的 `doc list` / `doc get`

### 🟡 中危修复 (P2)
- **异步进度追踪**: `memory_tree_reindex(async_mode=True)` 现在正确更新 `progress` 和 `total` 字段
- **LLM 重试机制**: `llm_client.call_llm()` 添加自动重试（指数退避，默认 3 次），5xx 和 429 错误自动重试
- **Prompt 去重**: `run_extraction.py` 移除重复的 `EXTRACTION_PROMPT`，改为 `from extract_facts import EXTRACTION_PROMPT`
- **分组逻辑改进**: `summary_tree.py` `_group_chunks()` 支持自定义关键词列表，过滤空组
- **连接池定义**: 添加缺失的 `_reindex_lock` 和 `_reindex_tasks` 全局变量定义

### 🟢 低危修复 (P3)
- **entry point**: `pyproject.toml` 移除无效的 `memory-engine = "memory_server:main"` entry point
- **Docker 健康检查**: 简化健康检查，不再依赖 LLM API（只检查 SQLite 和 FAISS 文件）
- **优雅关闭**: `memory_server.py` 添加 SIGTERM/SIGINT 信号处理器和优雅关闭回调
- **指标重置**: `observability.py` `Metrics.reset()` 方法用于定期清零统计
- **服务文件注释**: `memory-engine.service` 添加环境变量覆盖说明

---

## [v2.1.1] - 历史版本（生产级全面加固）

### 安全
- **路径遍历防护**：auto_fetch.py sync_local_files 使用 relative_to 验证文件在目录内
- **JSON 参数严格校验**：entity_add 的 aliases/properties 参数现在验证类型和格式
- **控制字符过滤增强**：validators.py 扩展范围包含 DEL、C1 控制字符和 Unicode 零宽字符
- **日志脱敏优化**：log_utils.py 只匹配长字符串（真实密钥），避免误匹配短文本
- **FAISS 删除锁保护**：memory_tree_delete 的 FAISS 删除操作在 _faiss_write_lock 保护下
- **缓存键截断**：memory_tree_vector_search 缓存命中时确保返回数量不超过 max_results
- **error_log 升级规范化**：correction 文本规范化，避免微小差异导致重复规则

### 新增
- **SQLite 连接池**：_ConnectionPool 类限制最大连接数（10），自动回收闲置连接
- **共享工具模块**：utils.py 提取重复函数（now, sha256, parse_extraction_result, empty_result）
- **进度反馈**：memory_tree_reindex 每 100 条打印一次进度
- **部署回滚机制**：deploy.sh 失败时自动恢复备份

### 修复
- **P0-1**: migrate_add_faiss_id.py 添加 vector 列迁移
- **P0-2**: memory_tree_ingest 改为"先 FAISS 后数据库"，消除竞态条件
- **P0-3**: 实现 SQLite 连接池，解决连接泄漏问题
- **P1-4**: 缓存键包含 max_results，防止返回错误数量结果
- **P1-6**: error_log 升级偏好规则添加去重，避免重复创建
- **P2-2**: memory_tree_search LIMIT 默认值保护（1-100 范围）
- **P2-4**: observability.py 指标持久化使用文件锁
- **P2-7**: docker-compose.yml 健康检查优化（60s 间隔，60s 启动宽限期）
- **P2-8**: conftest.py 添加测试数据清理 fixture
- **P2-10**: _log_request 装饰器添加异常分类（ValidationError/TimeoutError/Exception）

### 优化
- **版本统一**：所有文件版本号统一为 v2.1.1
- **requirements.txt 精确版本约束**：使用 >=x.y.z,<x.y+1.0 格式
- **systemd 环境变量**：添加 PYTHONUNBUFFERED=1, PYTHONDONTWRITEBYTECODE=1
- **错误信息格式化**：config.py validate_config 输出更易读
- **代码审查清单**：CONTRIBUTING.md 添加详细审查检查项

---

## [v2.1.0] - 历史版本

### 新增
- **FAISS 写入失败自动回滚**：memory_tree_ingest 在 FAISS 索引失败时自动删除数据库行，保持数据一致性
- **嵌入调用超时保护**：_embed_text 和 _embed_texts 添加 timeout 参数，防止嵌入模型挂起
- **schema.sql 时间字段索引**：为所有表的 created_at/updated_at 字段添加索引，提升时间范围查询性能
- **部署脚本版本常量**：deploy.sh 使用 VERSION 常量统一管理版本号

### 修复
- **测试隔离**：conftest.py _setup_env fixture 从 session-scope 改为 function-scope，防止测试间状态泄露
- **test_config 脆弱断言**：LLM_TIMEOUT 从精确等于 30 改为范围检查（10-120 秒）
- **部署脚本错误处理**：set -euo pipefail + 改进 FAISS 重建错误处理逻辑

### 优化
- **pyproject.toml 完整化**：添加 [project]、[build-system]、[tool.ruff]、[tool.mypy] 完整配置
- **Dockerfile 简化**：移除 uv 依赖声明，使用标准 pip install
- **README 去重**：移除重复的"项目结构"段落，版本统一为 v2.1.0

---

## [v2.0.5] - 历史版本

### 新增
- 统一配置管理：通过 `config.py` 集中管理所有配置项，支持环境变量覆盖
- Docker 支持：提供 Dockerfile 和 docker-compose.yml，支持容器化部署
- 输入验证：对所有外部输入进行严格的参数校验和类型检查

### 修复
- 移除裸 `except:` 语句，改为捕获具体异常类型，提升错误处理精度
- 清理死代码（dead code），移除未使用的函数和导入

### 优化
- 代码结构重构，提升模块间解耦程度
- 日志输出更加规范化，便于问题排查

---

## [v1.1.0]

### 新增
- ChromaDB 向量搜索：集成 ChromaDB 作为向量存储后端，支持高效的语义相似度检索
- ONNX 嵌入模型：引入 ONNX Runtime 驱动的嵌入模型，实现跨平台高性能文本向量化
- 事实抽取管道：构建端到端的事实抽取流水线，自动从对话和文档中提取结构化知识

### 优化
- 记忆检索延迟降低约 40%
- 向量索引内存占用优化

---

## [v1.0.0]

### 新增
- MCP Server：基于 Model Context Protocol 构建的服务端，提供 20 个记忆管理工具
- 四层记忆架构：
  - **短期记忆**：会话上下文窗口
  - **工作记忆**：当前任务的临时状态
  - **长期记忆**：持久化存储的结构化知识
  - **情景记忆**：带时间戳的事件记录
- 飞书（Feishu）集成：支持将记忆同步至飞书文档和消息
- 层级摘要树：自动生成多层级记忆摘要，支持逐级下钻查看细节

---

## 版本说明

- **主版本号**：不兼容的 API 变更
- **次版本号**：向后兼容的功能新增
- **修订号**：向后兼容的问题修复
