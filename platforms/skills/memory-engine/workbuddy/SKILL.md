---
name: memory-engine
display_name: Memory Engine 记忆引擎
display_name_en: Memory Engine
description: 本地优先的四层 Agent 持久记忆 MCP 技能（记忆树、偏好、纠错、知识图谱），帮助 Agent 在任务中检索与保存用户偏好、纠错经验和实体关系。
description_zh: 本地优先的四层 Agent 持久记忆 MCP 技能（记忆树、偏好、纠错、知识图谱），帮助 Agent 在任务中检索与保存用户偏好、纠错经验和实体关系。
description_en: Local-first four-layer persistent memory MCP skill (memory tree, preferences, error memory, knowledge graph) for AI agents.
version: 2.3.0
author: Memory Engine Team
---

# Memory Engine 记忆引擎（MCP 技能）

Memory Engine 是一个本地优先的四层 Agent 记忆 MCP 服务（24 个工具），帮助你在跨会话任务中检索和保存用户的偏好规则、纠错经验、结构化文档记忆与实体关系。本技能提供工具选择、调用时机、参数速查与边界说明；实际读写由本地 `memory-engine` MCP 服务完成。

## 前置依赖：先配置并重载本地 MCP

使用本技能前，必须已在宿主客户端配置好本地 `memory-engine` MCP 服务；否则本技能中的工具不可用。

1. **安装（二选一）**：
   - 本地/源码安装（当前推荐，PyPI 尚未发布 `memory-engine-mcp`）：在仓库根目录执行 `pip install .`，安装后命令为 `memory-engine`。
   - 发布到 PyPI 后可用 uvx：`uvx --from memory-engine-mcp memory-engine --transport stdio`（需本机已安装 uv/uvx；首次会下载依赖，可能较慢）。
2. **配置 MCP（stdio）**，在客户端配置文件中加入：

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

   客户端配置入口（以客户端实际版本为准，详见仓库 `docs/zh/DOMESTIC_CLIENTS.md`）：
   - WorkBuddy：用户级 `~/.workbuddy/mcp.json` 或项目级 `<项目>/.workbuddy/mcp.json`（可含 `"type": "stdio"`），保存后在连接器面板点击 **Trust**。
   - Trae：项目级 `.trae/mcp.json`，并开启“项目级 MCP”。
   - Qoder：用户级 `~/.qoder-cn/mcp.json`、项目级 `.mcp.json`，或 `qoder mcp add memory-engine -t stdio -s user -- memory-engine --transport stdio`。
3. **重载/重启客户端**，在工具列表中确认出现 memory 相关工具（如 `memory_search`、`memory_stats`）。宿主可能给工具名加前缀（如 `mcp__memory-engine__memory_search`），以实际工具列表为准。
4. **若工具列表中没有 memory 相关工具**：先提示用户按上述步骤配置 MCP 并重载客户端；不要假装调用工具，也不要编造结果。若 `command` 找不到，请用户把 `memory-engine` 改为可执行文件绝对路径（避免包含空格的路径）。

## 何时调用

- **任务开始**：任务涉及客户名、项目名、部门名、金额、日期、费用、制度/政策、分析/对比/报告时，先调用 `memory_search`（或按需分别调用 `preference_search`、`error_check`、`entity_search`、`memory_tree_vector_search`）获取上下文。
- **用户说“记住 / 记一下 / 保存这个规则 / 以后都这样”**：调用 `preference_add` 保存偏好规则；涉及客户、部门、人员、项目等实体时配合 `entity_add`，有明确关系时调用 `entity_link`。
- **用户纠正 Agent**：调用 `preference_add` 写入新规则，同时调用 `error_log` 记录错误与纠正（累计 ≥3 次会自动升级并沉淀为偏好）；若确认某条 Memory Tree 记录不准确，可用 `memory_tree_score` 传负值降分。
- **重复任务 / 高风险任务（财务数据、计算、报告）前**：先调用 `error_check` 查看历史错误与预防规则。
- **实体关系与状态检查**：用 `entity_search` 找实体，用 `graph_query` 查看实体全部关系；用 `preference_list` 查看已有规则；用 `memory_tree_summary` 了解知识库概览。
- **写入与维护**：需要长期保留的文档/资料用 `memory_tree_ingest` 录入；纠错后可用 `memory_tree_score` 调整评分；系统诊断用 `memory_stats`、`memory_health`；重建索引用 `memory_tree_reindex` / `memory_reindex_status`。

## 24 个工具分类与用途

### Memory Tree（记忆树，9 个）

| 工具 | 用途与关键参数 |
|---|---|
| `memory_tree_ingest` | 录入内容（SHA256 去重）。参数：`source`（必填，来源标识）、`title`（必填）、`content`（必填）、`source_type="manual"`、`parent_id=""`、`metadata="{}"`、`generate_summary=False` |
| `memory_tree_search` | 关键词全文搜索，返回摘要列表（按评分降序）。参数：`query`、`max_results=10`（有效范围 1–100）、`source_type=""`（精确过滤） |
| `memory_tree_vector_search` | 语义向量搜索（推荐优先使用）。参数：`query`、`max_results=10`、`source_type=""` |
| `memory_tree_fetch` | 按 `id` 获取完整内容（可传 `memory_tree_search` 或向量搜索返回的 `id`） |
| `memory_tree_delete` | 按 `id` 删除记录并清理向量索引；不可恢复，调用前确认用户意图 |
| `memory_tree_score` | 调整记录评分：`id`、`delta`（float，正数提升、负数降低；评分限制在 0–10，负数会累计纠正次数） |
| `memory_tree_summary` | 层级摘要：`level="all"`（可选 `l0`/`l1`/`l2`/`all`）、`group_key=""`（仅 `l2` 生效，限定分组如 `"l1:财务"`） |
| `memory_tree_reindex` | 重建全部向量索引：`async_mode=False`（`True` 时后台执行并返回 `task_id`） |
| `memory_reindex_status` | 按 `task_id` 查询后台重建进度（`running`/`completed`/`failed`/`rejected`/`not_found`） |

### Preference（偏好记忆，4 个）

| 工具 | 用途与关键参数 |
|---|---|
| `preference_add` | 添加偏好规则。参数：`category`（必填，枚举 `field_alias`/`date_rule`/`naming`/`policy`/`format`）、`condition`（必填）、`rule`（必填）、`scope="personal"`（`personal`/`team`/`organization` 或 `team:<部门>`）、`department=""`、`source_type="manual"`（枚举 `manual`/`extracted`/`corrected`/`auto_fetch`/`feishu`/`feishu:doc`/`feishu:base`/`doc`/`table`/`file`）、`confidence=0.8` |
| `preference_search` | 搜索生效中的偏好。参数：`query`、`category=""`、`scope=""`（可填 `personal`/`team`/`organization`/`team:<部门>`，或 `all_shared` 仅看非个人共享）、`max_results=20` |
| `preference_list` | 列出偏好（按范围过滤）。参数：`scope="personal"`（`all`/`shared`/`personal`/`team`/`organization`）、`department=""` |
| `preference_disable` | 按 `id` 禁用不再适用的规则（不会物理删除） |

### Error Memory（纠错记忆，4 个）

| 工具 | 用途与关键参数 |
|---|---|
| `error_check` | 任务前检查历史错误（未解决）。参数：`task_type=""`（精确匹配）、`task_description=""`（模糊匹配错误/纠正描述）、`max_results=5` |
| `error_log` | 记录错误与纠正。参数：`task_type`（必填）、`error_category`（必填，枚举 `field_selection`/`logic_error`/`scope_error`/`omission`）、`mistake_description`（必填）、`correction`（必填）、`severity="minor"`（`minor`/`major`/`critical`）、`prevention_rule=""` |
| `error_list` | 列出错误记录。参数：`task_type=""`、`is_resolved=0`（`0` 未解决 / `1` 已解决） |
| `error_delete` | 按 `id` 删除错误记录 |

### Knowledge Graph（知识图谱，4 个）

| 工具 | 用途与关键参数 |
|---|---|
| `entity_add` | 添加实体（同名同类型会合并别名）。参数：`type`（必填，枚举 `person`/`department`/`client`/`policy`/`document`/`field`/`project`）、`name`（必填）、`aliases="[]"`（JSON 字符串数组，如 `"[\"别名1\"]"`）、`properties="{}"`（JSON 对象字符串）、`scope="personal"`（`personal`/`team`/`organization`）、`department=""` |
| `entity_search` | 按名称/别名搜索实体。参数：`query`、`type=""`、`max_results=10` |
| `entity_link` | 建立关系（实体不存在时自动创建，默认类型 `document`）。参数：`source_name`（必填）、`target_name`（必填）、`relation`（必填，枚举 `belongs_to`/`manages`/`alias_of`/`depends_on`/`owns`/`approves`/`works_in`）、`source_type=""`、`target_type=""`、`scope="personal"`（`personal`/`team`/`organization`）、`properties="{}"` |
| `graph_query` | 查询实体信息及其出向/入向关系：`entity_name` |

### 综合检索与系统（3 个）

| 工具 | 用途与关键参数 |
|---|---|
| `memory_search` | 跨四层综合检索（主入口）。参数：`query`、`layers="all"`（`all`/`memory_tree`/`preferences`/`errors`/`graph`）、`max_results=20`（各层最多返回 `max_results // 2`）、`timeout=30.0`（总等待秒数） |
| `memory_stats` | 获取记忆库统计（各层计数、FAISS 已索引数、缓存等），无参数 |
| `memory_health` | 健康检查 + 运行指标，无参数 |

## 常用调用示例

以下均为工具参数对象（JSON），实际调用时由宿主 Agent 传入对应 memory 工具：

1. **任务开始综合检索** — `memory_search`

   ```json
   {"query": "腾讯 客户 结算 月份", "layers": "all", "max_results": 20}
   ```

2. **保存用户偏好规则** — `preference_add`

   ```json
   {"category": "date_rule", "condition": "结算周期", "rule": "结算是 25 号到次月 25 号", "scope": "personal", "source_type": "manual"}
   ```

3. **纠错：同时写偏好 + 记录错误** — `preference_add` + `error_log`

   ```json
   {"category": "field_alias", "condition": "日元金额", "rule": "amt_jpy 是正确金额字段", "scope": "personal"}
   ```

   ```json
   {"task_type": "financial_report", "error_category": "field_selection", "mistake_description": "日元金额误用了 amt_cny 字段", "correction": "日元金额应使用 amt_jpy 字段", "severity": "major", "prevention_rule": "生成日元报表前先核对金额字段名"}
   ```

4. **重复/高风险任务前检查历史错误** — `error_check`

   ```json
   {"task_type": "financial_report", "task_description": "月度结算报告", "max_results": 5}
   ```

5. **录入文档到记忆树** — `memory_tree_ingest`

   ```json
   {"source": "manual", "title": "结算规则说明", "content": "结算周期为每月 25 日至次月 25 日。", "source_type": "manual"}
   ```

6. **语义搜索记忆树并读取详情** — `memory_tree_vector_search` → `memory_tree_fetch`

   ```json
   {"query": "结算周期规则", "max_results": 5}
   ```

   取得结果中的 `id` 后调用 `memory_tree_fetch`：

   ```json
   {"id": "<上一步返回的 id>"}
   ```

7. **添加实体与关系，再查询图谱** — `entity_add` → `entity_link` → `graph_query`

   ```json
   {"type": "department", "name": "财务部", "aliases": "[\"Finance\"]", "properties": "{}", "scope": "organization"}
   ```

   ```json
   {"source_name": "张三", "target_name": "财务部", "relation": "works_in", "source_type": "person", "target_type": "department"}
   ```

   ```json
   {"entity_name": "财务部"}
   ```

8. **查看系统状态** — `memory_stats` 或 `memory_health`（无参数）。

## 边界与注意事项

- **数据仅存本机**：记忆库为本地 SQLite + FAISS 文件（默认在用户数据目录或源码项目目录，可用 `MEMORY_HOME` 指定）；memory-engine 不会把记忆上传到云端，MCP server 本身不调用外部 LLM/API。
- **不要写入敏感凭据**：不要写入密钥、Token、密码、身份证号等敏感信息——记忆可能被后续任务检索并在对话中复述。
- **不替代事实核验**：本技能只提供持久记忆；不能替代文件系统/代码库检索或联网事实核验。涉及代码、文件内容与实时外部事实时请使用对应工具核实，不要把记忆内容当作唯一事实来源。
- **首次模型下载**：向量检索首次需要从 Hugging Face 下载 `sentence-transformers/all-MiniLM-L6-v2`（约 90MB，仅首次联网），首次调用可能较慢或触发客户端超时；可提前在终端预下载，或设置 `EMBEDDING_LOCAL_ONLY=1` 使用本地缓存。国内网络可设置 `HF_ENDPOINT=https://hf-mirror.com` 使用镜像（请自行评估镜像可信度）。
- **依赖体积与模型体积不同**：Python 依赖（`sentence-transformers`、`faiss-cpu` 等）安装体积较大（视平台与版本可能需要数 GB 磁盘空间），与约 90MB 的 embedding 模型不是一回事。
- **删除/禁用需谨慎**：`memory_tree_delete`、`error_delete`、`preference_disable` 会删除数据或使规则失效，调用前确认用户意图。
- **工具名以实际列表为准**：若宿主给工具名加前缀或未加载出 memory 工具，先提示用户检查 MCP 配置并重载，不要假装调用或编造结果。stdio 模式下 stdout 仅用于 MCP 协议，启动命令不要向 stdout 打印任何内容。
