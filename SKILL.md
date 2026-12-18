---
name: enterprise-memory
description: Memory Engine（记忆引擎）v2.3.0 兼容入口 — 本地优先的四层 Agent 持久记忆 MCP 服务（24 个工具，支持 stdio 与 Streamable HTTP）。完整平台技能与最新接入文档见 platforms/skills/memory-engine/ 与 docs/zh/DOMESTIC_CLIENTS.md。
version: 2.3.0
platforms: [windows, linux, wsl]
metadata:
  hermes:
    triggers:
      # 用户明确要求记忆
      - 记住
      - 记住了
      - 记录
      - 记一下
      - 存一下
      - 记下
      - 保存
      - 留着
      # 未来/重复行为
      - 以后
      - 下次
      - 每次
      - 以后都
      - 习惯
      # 总结/记录
      - 总结
      - 汇总
      - 项目进度
      - 方案
      - 结论
      # 纠正/改进
      - 纠正
      - 偏好
      - 不应该
      - 不对
      - 改一下
      - 用这个
      # 业务领域
      - 客户
      - 部门
      - 财务
      - 规则
      - 制度
      - 政策
      - 供应商
      - 项目
      - 预算
      - 成本
      - 费用
      # 知识/配置
      - 配置
      - 参数
      - 地址
      - 账号
      - 密码
      - 联系人
      - 电话
      # 部署咨询
      - 部署方案
      - 推荐方案
      - 客户部署
      - 数据量评估
---

# Memory Engine（记忆引擎）兼容入口

本文件是旧版 `enterprise-memory` 技能入口的兼容版本，内容已同步至当前 **v2.3.0**。最新平台技能正文与工具参数说明以下方权威文档为准。

> **说明（市场审核/检索注意）**：根目录 `SKILL.md` 仅作为兼容旧名 `enterprise-memory` 的入口，`name` 保持 `enterprise-memory` 以避免破坏旧客户端兼容性。正式市场技能包的源文件在 `platforms/skills/memory-engine/workbuddy/SKILL.md`、`platforms/skills/memory-engine/trae/SKILL.md`、`platforms/skills/memory-engine/qoder/SKILL.md`（`name: memory-engine`）。上架、打包与本地导入请使用平台技能源文件，或先执行 `python scripts/package_skills.py` 生成 `dist/skills/*.zip`，避免市场审核与检索时与本兼容入口混淆。

## 当前事实

- **版本与工具**：v2.3.0，24 个 MCP 工具；四层记忆为 Memory Tree、偏好记忆、纠错记忆、知识图谱。
- **本地优先**：SQLite + FAISS 本地存储，MCP server 不调用外部 LLM/API；首次需要 embedding 时按需下载 `sentence-transformers/all-MiniLM-L6-v2`（约 90MB）。
- **可选脚本**：`run_extraction.py` / `summary_tree.py` 支持统一的多 provider LLM 配置（默认 DeepSeek；可通过 `LLM_PROVIDER`/`LLM_BASE_URL`/`LLM_ENDPOINT`/`LLM_MODEL` 或 `examples/llm/*.json` 切换），仅用户手动运行时才调用所配置的 LLM；MCP server 本身不调用 LLM、无需 LLM API Key。
- **传输方式**：默认 Streamable HTTP（`http://127.0.0.1:8765/mcp`）；本地桌面客户端推荐 `memory-engine --transport stdio`。
- **安装方式**：PyPI 发行名为 `memory-engine-mcp`，安装后命令为 `memory-engine`。**截至 2026-12-15，`memory-engine-mcp` 在 PyPI 尚未发布（页面 404）**，发布前请在仓库根目录执行本地安装 `pip install .`；`memory-engine` 在 PyPI 已被第三方占用，请勿执行 `pip install memory-engine`。PyPI 安装（`pip install memory-engine-mcp`）与 `uvx --from memory-engine-mcp` 仅在发布后可用。
- **离线模式**：设置 `EMBEDDING_LOCAL_ONLY=1`，并预先执行 `hf download sentence-transformers/all-MiniLM-L6-v2`（huggingface-hub 0.x 使用 `huggingface-cli download ...`），或等价使用 `huggingface_hub.snapshot_download(...)`。

## 权威文档

- 平台技能包（WorkBuddy / Trae / Qoder）：[platforms/skills/memory-engine/](platforms/skills/memory-engine/)
- 配置样例：客户端 [examples/clients/](examples/clients/)（含 DeepSeek Harness cordis patch 配置样例）· LLM [examples/llm/](examples/llm/)
- 项目级 Trae 技能：[.trae/skills/memory-engine/SKILL.md](.trae/skills/memory-engine/SKILL.md)
- 国内客户端接入与排障：[docs/zh/DOMESTIC_CLIENTS.md](docs/zh/DOMESTIC_CLIENTS.md)
- 工具与 API 参考：[docs/en/API_REFERENCE.md](docs/en/API_REFERENCE.md)
- 快速开始：[README.md](README.md) · [docs/en/QUICKSTART.md](docs/en/QUICKSTART.md)
- 隐私与安全：[PRIVACY.md](PRIVACY.md) · [SECURITY.md](SECURITY.md)
