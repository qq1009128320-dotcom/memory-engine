# Privacy Policy

**Effective date:** 2026-12-15
**Applies to:** Memory Engine (PyPI distribution `memory-engine-mcp`, console command `memory-engine`) version 2.3.0
**License:** MIT (open source)
**Contact:** [1009128320@qq.com](mailto:1009128320@qq.com)

---

## 1. Overview

Memory Engine is a self-hosted, local-first persistent memory server for AI agents, exposed through the Model Context Protocol (MCP) over stdio or Streamable HTTP.

This policy explains what data Memory Engine handles, where that data is stored, when network connections may occur, and how you stay in control. In short:

- Memory Engine has **no user accounts**, **no telemetry**, and **no analytics**.
- The MCP server **stores all memory data locally** in files you control (SQLite, FAISS, metrics, and optional logs).
- The MCP server **does not call external LLM or API services**. The only network access performed by the server itself is the **first-time download of the embedding model** from Hugging Face (unless disabled).
- Optional companion scripts included in the repository (for example fact extraction, summary generation, or Feishu sync) can contact third-party services **only when you manually run them** and configure them to do so.

---

## 2. Data Storage (Local Only)

Memory Engine stores data on the machine where you run it. Default locations depend on how it was installed:

| Installation type | Default data location |
|---|---|
| Installed package (wheel, no `schema.sql` in the config directory) | Windows: `%LOCALAPPDATA%\memory-engine`<br>macOS: `~/Library/Application Support/memory-engine`<br>Linux: `$XDG_DATA_HOME/memory-engine` or `~/.local/share/memory-engine` |
| Source checkout / Docker image (legacy layout, config directory contains `schema.sql`) | Project directory (kept for backward compatibility) |

You can override the data location with the `MEMORY_HOME` environment variable and override individual file paths with `MEMORY_DB_PATH`, `ENTERPRISE_MEMORY_DB`, `FAISS_INDEX_PATH`, `MEMORY_PID_FILE`, or `PID_FILE`.

Data files created and maintained locally:

| File | Purpose |
|---|---|
| `memory.db` (plus SQLite `-wal` / `-shm` files) | Memory Tree chunks, preferences, error records, knowledge graph entities and relationships |
| `faiss.index` | Local FAISS vector index (`IndexFlatL2`, 384-dimensional embeddings) |
| `.memory_server.pid` | Single-instance lock file (HTTP mode only; not used in stdio mode) |
| `.metrics.json` | Local operational metrics snapshot |
| Log file (only if `LOG_FILE` is configured) | Server logs; sensitive values such as API keys are redacted by `log_utils.py` |

Configuration files such as `.env` are loaded from the current working directory, the project directory, or the data directory, with process environment variables taking precedence. Optional scripts also read an LLM JSON config file (`LLM_CONFIG_FILE`, or `<DATA_DIR>/llm-config.json` when present; see [examples/llm/](examples/llm/)), which may contain a provider `api_key`. These configuration files are user-managed; keep them private (for example, restrict permissions to your user account) and do not commit them. On POSIX systems, `config.check_config()` logs a startup warning when a loaded `.env` file or an LLM JSON config file containing `api_key` is accessible to group/other users (mode & `0o077`; `chmod 600` recommended).

**What is never done by Memory Engine:** it does not create accounts, collect personal information, upload your memory content, or send usage analytics/telemetry to the maintainers or any third party.

---

## 3. Network Access

### 3.1 MCP Server

- **HTTP transport (default):** binds to `127.0.0.1:8765` by default (Streamable HTTP endpoint `http://127.0.0.1:8765/mcp`). You may change the host/port with `--host` / `--port` or `MCP_SERVER_HOST` / `MCP_SERVER_PORT`. Optional Bearer authentication is available via `MCP_AUTH_TOKEN` (`Authorization: Bearer <token>`). If the server is bound to a non-loopback address without a token, it logs a warning at startup.
- **stdio transport (`--transport stdio` or `MCP_TRANSPORT=stdio`):** communicates with the MCP client over the local process's stdin/stdout. It does not open a network listener, does not use `MCP_AUTH_TOKEN`, disables the FastMCP banner, writes only MCP protocol messages to stdout, and sends logs to stderr.
- **Outbound requests:** the MCP server does not call external LLM APIs or other remote services. The single exception is the first-time embedding model download described below. FastMCP's startup banner is disabled in stdio mode so stdout stays protocol-only.

### 3.2 First-Time Embedding Model Download

When an embedding is first needed, if the local cache does not contain `sentence-transformers/all-MiniLM-L6-v2`, the server automatically downloads the model from Hugging Face (approximately 90 MB). This is a one-time online operation per machine/cache.

To disable automatic downloads (for air-gapped or privacy-sensitive deployments), set `EMBEDDING_LOCAL_ONLY=1` and pre-download the model, for example:

```bash
# huggingface-hub 1.x (current)
hf download sentence-transformers/all-MiniLM-L6-v2
# huggingface-hub 0.x
# huggingface-cli download sentence-transformers/all-MiniLM-L6-v2
```

or the equivalent Python call:

```python
from huggingface_hub import snapshot_download
snapshot_download("sentence-transformers/all-MiniLM-L6-v2")
```

If the download fails, the server returns an error message with guidance. No user memory content is sent as part of the model download request.

### 3.3 Optional Repository Scripts (User-Run Only)

The repository includes optional scripts that are **not** invoked by the MCP server. If you run them manually and configure credentials, they may transmit data to external services:

| Script / command | External destination | What may be sent |
|---|---|---|
| `run_extraction.py`, `summary_tree.py` | The LLM provider endpoint you configure (**DeepSeek by default**; set `LLM_PROVIDER`, `LLM_BASE_URL`, `LLM_ENDPOINT`, or an LLM JSON config via `LLM_CONFIG_FILE`; legacy `DEEPSEEK_BASE_URL` applies only when the provider is DeepSeek or unset) | Conversation text or memory content you pass to the script, sent to the configured LLM endpoint |
| `auto_fetch.py` with Feishu sync (`sync_feishu`) | Feishu/Lark, via the local `lark-cli` tool installed on your machine | Requests made through `lark-cli` using your local credentials to read synced documents |
| `auto_fetch.py` local file sync | None (local files only) | Local files under configured `AUTO_FETCH_LOCAL_DIRS` are ingested into local storage |

These scripts run only when you execute them. Their network traffic is governed by the terms and privacy policies of the third-party services you configure (for example your selected LLM provider — DeepSeek by default — or Feishu/Lark). If you do not run these scripts or do not configure their credentials, no such transmissions occur.

---

## 4. Your Controls

### 4.1 Deleting Data

- **Per-item deletion through tools:** use `memory_tree_delete`, `preference_disable`, `error_delete`, or the corresponding update/delete operations exposed by the MCP server.
- **Full deletion:** stop the server, then delete the data directory (the location shown in Section 2, or the path specified by `MEMORY_HOME` / per-file environment variables). This removes `memory.db` (including `-wal`/`-shm`), `faiss.index`, `.memory_server.pid`, `.metrics.json`, and any logs you configured.
- **Embedding model cache:** stored in the Hugging Face / sentence-transformers cache directory on your machine; delete it with your standard cache-management tools if desired.

### 4.2 Backups

Back up `memory.db` and `faiss.index` together while the server is stopped, or use the included `scripts/daily_backup.py` helper (it performs an integrity check, compresses the backup, and keeps a rolling retention window — 30 days by default, configurable via `BACKUP_RETENTION_DAYS` or `--retention-days N`; output goes to `BACKUP_DIR` or `<DATA_DIR>/backups`). It only deletes stale files matching its own backup naming patterns, and `--dry-run` previews backup/cleanup actions without writing or deleting anything. Backups remain local unless you move them elsewhere yourself.

### 4.3 Logs and Redaction

Logging is local. API keys and secrets are automatically filtered/redacted by `log_utils.py`. Logs can still contain metadata such as tool names, timings, and error messages; treat log files as sensitive and protect them accordingly. Set `LOG_FILE` to control whether logs are written to a file (empty means stderr only).

### 4.4 Network and Access Controls

- Keep the default loopback binding (`127.0.0.1`) unless remote access is required.
- If HTTP access is needed beyond localhost, set `MCP_AUTH_TOKEN` to a long random token (at least 32 characters recommended) and place the service behind your own network controls (firewall, reverse proxy, VPN).
- Use `EMBEDDING_LOCAL_ONLY=1` with a pre-downloaded model for fully offline operation.
- Prefer stdio transport for local desktop clients that do not need a network endpoint.

---

## 5. Security Reports

If you believe you have found a security vulnerability, please report it privately to [1009128320@qq.com](mailto:1009128320@qq.com). Do not open a public issue for security reports. See [SECURITY.md](SECURITY.md) for details.

---

## 6. Children's Privacy

Memory Engine is a developer tool intended for professional and general software use. It is not directed to children, and the project does not knowingly collect personal information from anyone, including children. Because the software has no account system and no telemetry, no personal data is collected by the maintainers.

---

## 7. International Data Transfers

The MCP server stores data locally and does not transfer it to the maintainers. If you enable the first-time model download, your machine contacts Hugging Face infrastructure, which may be located outside your country. If you manually run optional scripts configured to use your chosen LLM provider (DeepSeek by default) or Feishu/Lark, data you provide to those scripts may be processed in other jurisdictions according to that provider's policies. You can avoid these transfers by pre-downloading the embedding model and not running the optional scripts.

---

## 8. Changes to This Policy

This policy may be updated to reflect changes to the software or legal requirements. Updates will be committed to the repository with a new effective date, and material changes will be noted in [CHANGELOG.md](CHANGELOG.md). Continued use of a new version after an updated policy is published constitutes acceptance of the updated policy.

---

## 9. Contact

Questions about this policy or the software's data handling can be sent to:

**Email:** [1009128320@qq.com](mailto:1009128320@qq.com)
**Repository:** <https://github.com/qq1009128320-dotcom/memory-engine>

---

## 中文摘要

- 生效日期：2026-12-15；适用于 Memory Engine 2.3.0（PyPI 发行名 `memory-engine-mcp`，安装后命令 `memory-engine`；MIT 开源）。
- 数据仅存储在本地（SQLite、FAISS、指标与可选日志），无账号、无遥测、无数据上传。
- MCP server 不调用外部 LLM/API；唯一由其发起的联网行为是首次自动从 Hugging Face 下载 embedding 模型（约 90MB），可用 `EMBEDDING_LOCAL_ONLY=1` 禁用并预先下载。
- 仓库中的可选脚本仅在用户手动运行时可能外发数据：`run_extraction.py`/`summary_tree.py` 会将你传入的内容发送到用户配置的 LLM provider 端点（默认 DeepSeek，可通过 `LLM_PROVIDER`/`LLM_BASE_URL`/`LLM_ENDPOINT` 或 LLM JSON 配置切换）；`auto_fetch.py` 的飞书同步通过本机 `lark-cli` 访问飞书。
- 可选脚本的 LLM 配置来自环境变量/`.env` 或 JSON 配置文件（`LLM_CONFIG_FILE`/`<DATA_DIR>/llm-config.json`），其中可能包含 API Key；这些文件由用户本地管理，请勿提交或分享。POSIX 下若 `.env` 或含 `api_key` 的 LLM JSON 配置文件对组/其他用户可读（权限过宽），启动校验会告警，建议 `chmod 600`。
- 备份可使用 `scripts/daily_backup.py`（输出到 `BACKUP_DIR` 或 `<DATA_DIR>/backups`，默认保留 30 天，可用 `BACKUP_RETENTION_DAYS` 或 `--retention-days N` 调整，`--dry-run` 仅预览不写不删；仅清理匹配自身命名模式的旧备份文件）。
- 用户可通过工具删除单条数据，或停止服务后删除数据目录；日志会自动脱敏。安全问题请私信 1009128320@qq.com。
