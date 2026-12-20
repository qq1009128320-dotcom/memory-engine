# Memory Engine

[![CI](https://github.com/qq1009128320-dotcom/memory-engine/actions/workflows/ci.yml/badge.svg)](https://github.com/qq1009128320-dotcom/memory-engine/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Version](https://img.shields.io/badge/version-2.3.0-blue)](CHANGELOG.md)
[![Code style: ruff](https://img.shields.io/badge/code%20style-ruff-000000.svg)](https://github.com/astral-sh/ruff)

> **Local-first four-layer persistent memory for AI agents over MCP (stdio + Streamable HTTP):** Memory Tree, Preferences, Error Correction, and Knowledge Graph. Local SQLite + FAISS storage, 24 MCP tools, Python 3.10+.
>
> **Version status:** **v2.3.0** is published as a GitHub Release (with sdist/wheel assets) — not yet on PyPI; install from source with `pip install .` (PyPI distribution name `memory-engine-mcp`, command `memory-engine`). The MCP server stores data locally and does not call external LLMs; optional extraction/summary scripts call the LLM provider you configure.

<p align="center">
  <img src="assets/demo.gif" alt="Memory Engine Demo" width="650">
</p>

> Correct it once. It remembers forever.

---

## Why Memory Engine?

Every AI conversation starts from scratch — until now. Memory Engine gives your agent persistent memory across sessions, organized in four specialized layers:

| Traditional AI | With Memory Engine |
|---|---|
| Resets every conversation | Remembers across sessions |
| Makes the same mistakes repeatedly | Learns from corrections automatically |
| You re-explain context every time | Auto-retrieves relevant memories |
| Zero domain knowledge accumulation | Continuously learns your rules and preferences |

## Architecture: 4-Layer Memory

```mermaid
graph TD
    subgraph Agent["AI Agent"]
        A1[Hermes / Claude / Cursor / Custom] --> MCP["MCP Server<br/>stdio + Streamable HTTP<br/>24 Tools"]
    end

    subgraph Layers["Memory Engine"]
        L1["Layer 1: Memory Tree<br/>FAISS vector search (IndexFlatL2)<br/>Hierarchical summaries"]
        L2["Layer 2: Preferences<br/>Field mappings, date rules<br/>Learned from corrections"]
        L3["Layer 3: Error Memory<br/>Remember past mistakes<br/>Auto-upgrade after 3x"]
        L4["Layer 4: Knowledge Graph<br/>Entity relationships<br/>3-tier permissions"]
    end

    MCP --> L1 & L2 & L3 & L4
    L1 & L2 & L3 & L4 --> DB[("SQLite (WAL)<br/>memory_tree_chunks + other tables")]
    L1 --> FAISS[("FAISS IndexFlatL2<br/>384-dim vectors")]
```

| Layer | Name | Function | Inspired By |
|-------|------|----------|-------------|
| L1 | Memory Tree | External data ingestion + vector search + hierarchical summaries | OpenHuman |
| L2 | Preferences | Learns rules and habits from user corrections | Mem0 |
| L3 | Error Memory | Remembers mistakes; auto-upgrades to rules after 3 occurrences | **原创 (Original)** |
| L4 | Knowledge Graph | Entity/relationship management with 3-tier permissions | Zep |

## Features

- **4 specialized memory layers** — Tree, Preferences, Error Memory, Knowledge Graph
- **24 MCP tools** — full surface exposed via MCP (with tool annotations: `title`, `readOnlyHint`, `destructiveHint`, `idempotentHint`, `openWorldHint=false`)
- **Two transports** — Streamable HTTP (default, `http://127.0.0.1:8765/mcp`) and stdio (`--transport stdio` / `MCP_TRANSPORT=stdio`) via the `memory-engine` CLI
- **Hybrid search** — FAISS `IndexFlatL2` vector search (384-dim) + keyword fallback
- **Auto-learning** — Errors logged; ≥3 occurrences auto-upgrade to hard rules
- **Auto-fact extraction** — Extracts entities, preferences, and corrections from conversations (optional companion scripts)
- **Hierarchical summaries** — L0 (global) → L1 (grouped topics) → L2 (raw blocks)
- **Health check & self-audit** — 30-point audit script in the repository (local script, not packaged)
- **Local-first storage** — SQLite + FAISS, no external databases; optional `MEMORY_HOME` data directory and offline embedding mode (`EMBEDDING_LOCAL_ONLY=1`)
- **Docker + systemd** — Deployment templates with OOM protection
- **Complete test suite** — full pytest suite under `tests/` (run in full by CI; see `CONTRIBUTING.md` for local test commands)

## Installation

Requires **Python 3.10+**.

> **PyPI status:** `memory-engine-mcp` is **not yet published on PyPI** (the project page currently returns 404 as of 2026-12-15). Before publication, use local installation `pip install .` from a source checkout (Option C) or the installed `memory-engine` command; the PyPI and `uvx` options below are available only after publication.

### Option A: Install from PyPI (available after publication; currently 404)

Once published to PyPI as `memory-engine-mcp` (**currently 404 — not yet published**; before publication use local install `pip install .` or the installed `memory-engine` command):

```bash
pip install memory-engine-mcp
```

> **Distribution name vs command name:** the PyPI distribution is `memory-engine-mcp`, and the installed command is `memory-engine`. The name `memory-engine` on PyPI is already occupied by an unrelated third-party package — **do not run `pip install memory-engine`**.

On Windows PowerShell, use the same command (or `python -m pip install memory-engine-mcp`). This installs the `memory-engine` console script.

### Option B: Run from PyPI without installing (uvx; available after publication)

> Available only after `memory-engine-mcp` is published to PyPI (**currently 404**). Before publication, use the installed `memory-engine` command from a local `pip install .` install instead.

```bash
uvx --from memory-engine-mcp memory-engine --transport stdio
```

`uvx` downloads and runs the package in an isolated environment after publication; this is a simple stdio entry for MCP clients once the package is published.

### Option C: Install from source (recommended before PyPI publication)

From the repository root, `pip install .` installs the package and the `memory-engine` console script (alternatively `pip install -r requirements.txt` and run `python memory_server.py`).

POSIX shell:

```bash
git clone https://github.com/qq1009128320-dotcom/memory-engine.git
cd memory-engine
python3 -m venv venv
source venv/bin/activate
pip install .
# Alternatively, install dependencies only and run `python memory_server.py`:
# pip install -r requirements.txt
# For development (tests, ruff, mypy, pip-audit):
# pip install -e ".[dev]"
```

Windows PowerShell:

```powershell
git clone https://github.com/qq1009128320-dotcom/memory-engine.git
cd memory-engine
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install .
# Alternatively, install dependencies only and run `python memory_server.py`:
# pip install -r requirements.txt
# For development (tests, ruff, mypy, pip-audit):
# pip install -e ".[dev]"
```

See [docs/windows-deploy-guide.md](docs/windows-deploy-guide.md) for a step-by-step Windows walkthrough (written for source installs with Hermes Agent).

### First run and the embedding model

The MCP server only reads/writes local SQLite and FAISS files and does not call an external LLM. The first time an embedding is needed, if the local cache does not contain `sentence-transformers/all-MiniLM-L6-v2`, it automatically downloads the model from Hugging Face (about 90 MB, first time online only). If the download fails, the server returns an error with guidance.

To disable automatic downloads (offline / air-gapped use), pre-download the model and set `EMBEDDING_LOCAL_ONLY=1`:

```bash
# huggingface-hub 1.x (current):
hf download sentence-transformers/all-MiniLM-L6-v2
# huggingface-hub 0.x:
# huggingface-cli download sentence-transformers/all-MiniLM-L6-v2
```

or equivalently:

```python
from huggingface_hub import snapshot_download
snapshot_download("sentence-transformers/all-MiniLM-L6-v2")
```

## Quick Start

### Option 1: Streamable HTTP (default)

HTTP remains the default transport for backward compatibility:

```bash
# Start the server (default: http://127.0.0.1:8765/mcp)
memory-engine
# or, from a source checkout:
python memory_server.py
# custom host/port:
memory-engine --transport http --host 127.0.0.1 --port 8765
```

Then point your MCP client at the endpoint:

```json
{
  "mcpServers": {
    "memory-engine": {
      "url": "http://127.0.0.1:8765/mcp"
    }
  }
}
```

If HTTP authentication is enabled by setting `MCP_AUTH_TOKEN` on the server, add the matching header (use a random token of at least 32 characters):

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

> Binding to a non-loopback host without `MCP_AUTH_TOKEN` logs a warning at startup. Keep the default `127.0.0.1` binding unless remote access is required.

### Option 2: stdio (local MCP client integration)

Explicitly start in stdio mode:

```bash
memory-engine --transport stdio
# or set the environment variable:
MCP_TRANSPORT=stdio memory-engine
```

In stdio mode the server does not enable the PID single-instance lock, disables the FastMCP banner, writes only MCP protocol messages to stdout, and sends logs to stderr. `MCP_AUTH_TOKEN` is not used.

Generic `mcpServers` configuration understood by MCP clients. Copyable samples for several clients are in [examples/clients/](examples/clients/); those clients have not been individually tested, so compatibility depends on the actual client version. The default configuration uses the installed `memory-engine` command (before PyPI publication — PyPI is **not yet published and currently returns 404** — install locally with `pip install .`):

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

**After PyPI publication only** — the `uvx` alternative (not usable while `memory-engine-mcp` returns 404; before publication use the installed `memory-engine` command above):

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

Source checkout alternative (use your virtualenv's Python):

```json
{
  "mcpServers": {
    "memory-engine": {
      "command": "/path/to/venv/bin/python",
      "args": ["/path/to/memory-engine/memory_server.py", "--transport", "stdio"]
    }
  }
}
```

### Environment / `.env` files

`.env` files are loaded from the current working directory, the project directory, and the data directory; process environment variables take precedence. `.env` is optional for the MCP server.

## Data & Privacy

- **Local storage only:** Memory Engine stores memories in local files: `memory.db` (SQLite, including `-wal`/`-shm`), `faiss.index`, `.memory_server.pid`, `.metrics.json`, and an optional log file. No accounts, no telemetry, no analytics.
- **No external LLM calls from the MCP server:** the MCP server itself does not contact external LLM or API services. **However**, the first-time embedding model download contacts Hugging Face (~90 MB; disable with `EMBEDDING_LOCAL_ONLY=1` and pre-download the model).
- **Optional scripts in this repository can send data when you manually run them:**
  - `run_extraction.py` and `summary_tree.py` send the content you provide to the LLM provider endpoint you configure (default: DeepSeek; switch with `LLM_PROVIDER` / `LLM_BASE_URL` / `LLM_ENDPOINT` or an LLM JSON config in [examples/llm/](examples/llm/)).
  - `auto_fetch.py` (`sync_feishu`) invokes the local `lark-cli` tool to access Feishu/Lark.
  - These scripts are never invoked automatically by the MCP server, and the MCP server itself needs no LLM API key.
- **Default data location:** installed packages (wheels without `schema.sql`) use the per-user data directory: Windows `%LOCALAPPDATA%\memory-engine`, macOS `~/Library/Application Support/memory-engine`, Linux `$XDG_DATA_HOME/memory-engine` or `~/.local/share/memory-engine`. Source checkouts / Docker images (legacy layout where the config directory contains `schema.sql`) keep using the project directory for compatibility. Override with `MEMORY_HOME` or per-file variables.

Read the full [Privacy Policy](PRIVACY.md) for details on storage, network access, deletion, and backups.

## MCP Tools (24)

All tools are registered as `@mcp.tool` with MCP annotations (`title`, `readOnlyHint`, `destructiveHint`, `idempotentHint`, `openWorldHint=False`).

### Memory Tree (External Data) — 9 tools
- `memory_tree_ingest` — Ingest data (auto-embeds via FAISS)
- `memory_tree_vector_search` — Semantic vector search (recommended)
- `memory_tree_search` — Keyword search (fallback)
- `memory_tree_fetch` — Get full content by ID
- `memory_tree_delete` — Delete a record and its vector entry
- `memory_tree_score` — Adjust memory relevance score
- `memory_tree_reindex` — Rebuild FAISS index (sync or async)
- `memory_reindex_status` — Check background reindex task progress
- `memory_tree_summary` — L0/L1/L2 hierarchical summaries

### Preferences (Learned Rules) — 4 tools
- `preference_add` / `preference_search` / `preference_list` / `preference_disable`

### Error Memory (Don't Repeat Mistakes) — 4 tools
- `error_check` — Check before execution: has this task failed before?
- `error_log` — Log an error + user correction
- `error_list` — List unresolved errors
- `error_delete` — Delete an error record

### Knowledge Graph — 4 tools
- `entity_add` / `entity_search` / `entity_link` / `graph_query`

### Cross-layer — 3 tools
- `memory_search` — Search all 4 layers at once
- `memory_stats` — Memory statistics overview
- `memory_health` — Health check + operational metrics

See [docs/en/API_REFERENCE.md](docs/en/API_REFERENCE.md) for parameters, annotations, and error semantics.

## Auto Fact Extraction (Optional Script)

```bash
python3 run_extraction.py --text "User: Check Tencent's R&D expenses
Agent: Found it. R&D spending: 2.83 billion yuan.
User: Use the amt_jpy field, not base_amt.
Agent: Got it, I've noted that."
```

Automatically extracts: field aliases → preference rules | corrections → error memory | entities → knowledge graph.

> Note: this script calls the LLM provider endpoint you configure (default: DeepSeek; see [Optional scripts only](#optional-scripts-only-not-required-by-the-mcp-server) and [examples/llm/](examples/llm/)) and sends the text you pass to it. The MCP server itself does not call an external LLM and does not require any LLM API key.

## Environment Variables

Process environment variables override `.env` values. Grouped for readability:

### Server & transport

| Variable | Description | Default |
|---|---|---|
| `MCP_TRANSPORT` | Transport protocol: `http` or `stdio` (`--transport` CLI flag overrides) | `http` |
| `MCP_SERVER_HOST` | HTTP listen host (`--host` overrides) | `127.0.0.1` |
| `MCP_SERVER_PORT` | HTTP listen port (`--port` overrides) | `8765` |
| `MCP_AUTH_TOKEN` | Optional HTTP Bearer token (`Authorization: Bearer <token>`). Use a random token ≥32 chars; startup warns if bound to a non-loopback host without a token; not used in stdio mode | empty (disabled) |
| `MCP_SERVER_NAME` | MCP server display name | `Memory Engine` |

### Storage & data location

| Variable | Description | Default |
|---|---|---|
| `MEMORY_HOME` | Data directory override for the installed package; per-OS defaults: Windows `%LOCALAPPDATA%\memory-engine`, macOS `~/Library/Application Support/memory-engine`, Linux `$XDG_DATA_HOME/memory-engine` or `~/.local/share/memory-engine` | Per-OS data dir (source/Docker: project dir) |
| `MEMORY_DB_PATH` | SQLite database path | `<data dir>/memory.db` |
| `ENTERPRISE_MEMORY_DB` | Legacy alias, takes precedence over `MEMORY_DB_PATH` | empty |
| `FAISS_INDEX_PATH` | FAISS index path | `<data dir>/faiss.index` |
| `MEMORY_PID_FILE` / `PID_FILE` | PID lock file path | `<data dir>/.memory_server.pid` |
| `DISABLE_PID_LOCK` | Disable single-instance PID lock (container/orchestration; accepts `1`/`true`/`yes`) | disabled |
| `EMBEDDING_MODEL` | Embedding model name | `all-MiniLM-L6-v2` |
| `EMBEDDING_LOCAL_ONLY` | Set to `1` to disable automatic Hugging Face model download (requires pre-cached model) | empty/`0` |

### Logging & limits

| Variable | Description | Default |
|---|---|---|
| `LOG_LEVEL` | `DEBUG` \| `INFO` \| `WARNING` \| `ERROR` | `INFO` |
| `LOG_FILE` | Log file path (empty = stderr only; stdio mode always logs to stderr) | empty |
| `LOG_MAX_BYTES` / `LOG_BACKUP_COUNT` | Log rotation size / retained files | `10485760` / `5` |
| `MAX_CONCURRENT_REQUESTS` | Request concurrency limit | `50` |
| `MAX_CONTENT_LENGTH` | Max characters per content item | `50000` |
| `MAX_MEMORY_ROWS` | Max rows returned per query | `100` |
| `SKIP_API_KEY_CHECK` | Set to any non-empty value to skip the startup warning about a missing LLM API key (not needed by the MCP server itself) | empty |

### Optional scripts only (not required by the MCP server)

The MCP server itself never needs these variables or any LLM API key. They are used only by `run_extraction.py`, `summary_tree.py`, `auto_fetch.py`, and maintenance scripts.

**LLM configuration (OpenAI-compatible; default provider `deepseek`)** — precedence: **environment/`.env` > LLM JSON config file > provider preset > built-in default**. Examples: [examples/llm/](examples/llm/) (JSON templates for DeepSeek, DashScope, and OpenAI-compatible/Ollama).

| Variable | Description | Default |
|---|---|---|
| `LLM_PROVIDER` | Provider preset: `deepseek`, `openai`, `dashscope` (alias `qwen`), `moonshot` (alias `kimi`), `zhipu` (alias `glm`), `siliconflow`, `openai-compatible` (aliases `custom`/`compatible`; unknown names also fall back here) | `deepseek` |
| `LLM_BASE_URL` | Base URL override for the provider preset (takes precedence over legacy `DEEPSEEK_BASE_URL`) | Preset URL |
| `LLM_ENDPOINT` | Full Chat Completions endpoint override; when set, base URL normalization is skipped | empty |
| `LLM_API_KEY` | Unified API key (takes precedence over provider-specific env vars and JSON `api_key`) | empty |
| `LLM_MODEL` | Model name override | Preset model (`deepseek-chat` for DeepSeek, `gpt-4o-mini` for OpenAI, `qwen-plus` for DashScope, `moonshot-v1-8k` for Moonshot, `glm-4-flash` for Zhipu; required for `siliconflow` and `openai-compatible`) |
| `LLM_TIMEOUT` / `LLM_MAX_TOKENS` | Request timeout (s) / max response tokens; valid ranges 5..300 / 1..131072 | `30` / `2048` |
| `LLM_MAX_RETRIES` / `LLM_RETRY_DELAY` | Retry count after the first request / base delay (s) for retryable HTTP errors with exponential backoff; ranges 0..10 / 0..60 (`LLM_MAX_RETRIES=0` means a single request with no retries) | `3` / `1.0` |
| `LLM_CONFIG_FILE` | Path to an LLM JSON config file (supports `~`); if unset, `<DATA_DIR>/llm-config.json` is loaded automatically when present. JSON keys: `provider`, `base_url`, `endpoint`, `api_key`, `model`, `timeout`, `max_tokens`, `max_retries`, `retry_delay` (uppercase `LLM_*` keys are also accepted; lowercase wins) | auto: `<DATA_DIR>/llm-config.json` |
| `DEEPSEEK_API_KEY` / `DEEPSEEK_BASE_URL` | Legacy DeepSeek variables still honored when `LLM_PROVIDER=deepseek` (or unset); `DEEPSEEK_BASE_URL` never affects other providers | empty / `https://api.deepseek.com` |

**API key lookup order:** `LLM_API_KEY` > provider-specific env var (`DEEPSEEK_API_KEY`, `OPENAI_API_KEY`, `DASHSCOPE_API_KEY`, `MOONSHOT_API_KEY`, `ZHIPUAI_API_KEY`/`ZHIPU_API_KEY`, `SILICONFLOW_API_KEY`; none for `openai-compatible`) > JSON `api_key` > empty.

**Base URL normalization:** `LLM_ENDPOINT` wins when set; otherwise the base URL is stripped of trailing slashes, kept as-is if it ends with `/chat/completions`, gets `/chat/completions` appended if its last path segment is `v<number>` (e.g. `/v1`, `/api/paas/v4`, `/compatible-mode/v1`), and otherwise gets `/v1/chat/completions` appended. Invalid JSON files or non-numeric numeric settings log a warning and fall back safely. Out-of-range or invalid numeric values (including non-finite floats) are rejected by `config.validate_config()` and by `llm_client.call_llm()` before any HTTP request is sent (raises `LLMError`); the MCP server startup only logs warnings for LLM-only config errors (from optional scripts) and still starts, while core config errors still block startup. Unknown `LLM_PROVIDER` values log a warning and fall back to `openai-compatible`.

**DeepSeek model note:** the built-in default `deepseek-chat` is kept for backward compatibility, but availability depends on your account and the current DeepSeek API — override `LLM_MODEL` (or JSON `model` / script call arguments) with a model available to your account, per the official DeepSeek documentation.

**Other optional-script variables:**

| Variable | Description | Default |
|---|---|---|
| `FEISHU_ENABLED` | Feishu integration toggle for `auto_fetch.py` (legacy Feishu app ID/secret env vars were removed; Feishu auth is handled by the local `lark-cli`) | `1` |
| `AUTO_FETCH_LOCAL_DIRS` | Local directories for `auto_fetch.py` (multiple directories separated by the OS path separator: `;` on Windows, `:` on POSIX) | empty |
| `BACKUP_DIR` | Backup output directory for `scripts/daily_backup.py` (`BACKUP_DIR` env overrides `<DATA_DIR>/backups`) | `<DATA_DIR>/backups` |
| `BACKUP_RETENTION_DAYS` | Backup retention window in days (positive integer; invalid values fall back to `30` with a warning; `--retention-days N` overrides it) | `30` |

Maintenance scripts: `scripts/daily_backup.py` resolves `memory.db`/`faiss.index` through `config`, writes to `BACKUP_DIR` or `<DATA_DIR>/backups`, keeps 30 days by default, supports `--dry-run` (print planned backup/cleanup actions without writing or deleting), `--retention-days N` (positive integer), and `--help`; cleanup only deletes stale files matching its own backup naming patterns (`memory_YYYYMMDD_HHMMSS.db.gz`, `memory_YYYYMMDD_HHMMSS.tmp.db`, `faiss_YYYYMMDD_HHMMSS.index`) and never touches unrelated files in a shared directory. `scripts/reindex_via_mcp.py` loads `.env` via `config` (so `MCP_URL`/`MCP_AUTH_TOKEN` from `.env` take effect), accepts `--url` (highest priority) or `MCP_URL` (default `http://127.0.0.1:8765/mcp`) plus optional `MCP_AUTH_TOKEN` (`Authorization: Bearer`); `cron_extract.py` accepts only `--input <file>` (the unused `--days` option was removed).

## Performance Notes

No formal benchmark is published. Query latency depends on hardware, data volume, embedding-model load state, and query type: the first vector search pays the embedding-model load (or download) cost, while subsequent vector and keyword searches run locally against FAISS / SQLite. Measure in your own environment before sizing a deployment.

## Deployment Options

| Option | Specs | Best For |
|--------|-------|----------|
| Lightweight (FAISS + SQLite) — **current version** | 2 vCPU, 2GB RAM | Personal / small team |

> **Roadmap / not in current version:** A "Heavy" tier (Milvus + PostgreSQL + Redis) is a future roadmap item and is **not included in the current codebase or v2.3.0**. Only the lightweight FAISS + SQLite deployment is implemented.

### Docker

```bash
cp .env.example .env   # optional: adjust settings
docker compose up -d
```

The container listens on `0.0.0.0` inside the container (`MCP_SERVER_HOST`), publishes port 8765 on host loopback only (`127.0.0.1:8765:8765`), and pre-downloads the embedding model at image build time (`/app/models/all-MiniLM-L6-v2`). Endpoint: `http://127.0.0.1:8765/mcp` (add `Authorization: Bearer <token>` if `MCP_AUTH_TOKEN` is set).

### One-click Deploy (Linux)

```bash
chmod +x deploy.sh
./deploy.sh
```

Automates: Python check → venv creation → deps install → DB init → FAISS rebuild → verification.

## Production Hardening

- ✅ FAISS concurrent write lock (thread-safe)
- ✅ Request rate limiting (`BoundedSemaphore`, configurable via `MAX_CONCURRENT_REQUESTS`)
- ✅ Log rotation + redaction (API keys auto-filtered)
- ✅ Config validation on startup
- ✅ Input sanitization (NULL bytes, control chars)
- ✅ PID file lock (single instance; HTTP mode; disabled in stdio mode)
- ✅ WAL auto-checkpoint (every 5 min)
- ✅ Daily backup script (integrity_check → gzip → 30-day default retention configurable via `BACKUP_RETENTION_DAYS` / `--retention-days`; `--dry-run` supported; cleanup only removes its own backup file patterns)
- ✅ OOM protection (systemd MemoryMax)
- ✅ Docker multi-stage build (non-root user)
- ✅ Optional HTTP Bearer auth (`MCP_AUTH_TOKEN`) and loopback default binding

## Ecosystem / MCP Clients

Memory Engine implements the standard MCP protocol (stdio / Streamable HTTP), so clients that speak MCP can connect using the copyable configuration samples in [examples/clients/](examples/clients/). The clients mentioned in these docs (Claude Desktop, Claude Code, Cursor, Hermes Agent, Codex CLI, domestic platforms) have not been individually end-to-end tested — compatibility depends on each client's actual version.

### Hermes Agent (stdio)

Add to `config.yaml`:

```yaml
mcp_servers:
  memory-engine:
    command: memory-engine
    args: ["--transport", "stdio"]
```

Or connect to a running HTTP server (port 8765):

```yaml
mcp_servers:
  memory-engine:
    url: "http://127.0.0.1:8765/mcp"
```

The previous server key `enterprise-memory` still works if you already use it.

## Domestic Clients / 国内平台接入

Domestic (mainland China) MCP clients use the same standard `mcpServers` configuration. Full Chinese guide: [docs/zh/DOMESTIC_CLIENTS.md](docs/zh/DOMESTIC_CLIENTS.md) · Marketplace submission checklist: [docs/zh/DOMESTIC_MARKETPLACE.md](docs/zh/DOMESTIC_MARKETPLACE.md) · Submission kit (copyable fields, self-test template, local client configs; no platform submission completed yet): [docs/zh/DOMESTIC_SUBMISSION_KIT.md](docs/zh/DOMESTIC_SUBMISSION_KIT.md) · Ready-to-copy samples: [examples/clients/](examples/clients/) · Platform skill packages (WorkBuddy / Trae / Qoder): [platforms/skills/memory-engine/](platforms/skills/memory-engine/), build uploadable ZIPs with `python scripts/package_skills.py` (output in `dist/skills/`).

Install first (PyPI distribution `memory-engine-mcp` — **not yet published on PyPI; the project page currently returns 404 as of 2026-12-15**, so run `pip install .` from the repository before publication; the installed command is still `memory-engine` — `memory-engine` on PyPI is an unrelated third-party package, do not `pip install memory-engine`):

```bash
# Before PyPI publication (currently 404): install locally from the repository root
pip install .
# After PyPI publication only:
# pip install memory-engine-mcp
# optional after publication: uvx --from memory-engine-mcp memory-engine --transport stdio
```

| Platform | Config location | Trust / toggle | Transport | Availability |
|---|---|---|---|---|
| Trae CN | project `.trae/mcp.json`; or Settings > MCP manual JSON (global path unconfirmed — check your client version) | enable project-level MCP in settings | stdio / HTTP | First batch, no review |
| Qoder CN | user `~/.qoder-cn/mcp.json`, project `.mcp.json`; CLI `qoder mcp add ...` | restart client | stdio / HTTP | First batch, no review |
| WorkBuddy (Tencent) | user `~/.workbuddy/mcp.json`, project `<project>/.workbuddy/mcp.json` | click **Trust** in connectors panel | stdio / HTTP | First batch, no review |
| CodeBuddy (Tencent) | project `.mcp.json`, user `~/.codebuddy/.mcp.json` | restart client | stdio / HTTP | First batch, no review |
| ModelScope MCP Square | public listing page (see [marketplace checklist](docs/zh/DOMESTIC_MARKETPLACE.md)) | per page instructions | local only | First batch public discovery |
| Kimi Code | user `~/.kimi-code/mcp.json`, project `.kimi-code/mcp.json` | restart client | stdio | Bundled |
| Qwen Code | `~/.qwen/settings.json` or project `.qwen/settings.json` (`mcpServers`) | restart client | stdio | Bundled |
| Doubao Work (豆包工作) | UI: Plugins → Add custom plugin → STDIO | UI confirmation | stdio | Bundled |
| DeepSeek Harness (DSH) | cordis patch YAML (`- insert:` entries; `$DSH_HOME/profiles/<name>/cordis.patch.yml` or `$DSH_HOME/cordis.patch.yml`; `@deepseek-ai/dsh-mcp-client`) | merge patch / restart DSH | stdio / streamable-http | Cordis patch config sample |

Note: as of 2026-12-16, DeepSeek's official chat/developer platform has no public third-party plugin/MCP/skill marketplace and no official plugin index (DSH offers only experimental "custom plugin indexes" where users add their own JSON index URL). DSH is DeepSeek's open-source agent runtime (developer preview); it connects MCP servers through the `@deepseek-ai/dsh-mcp-client` plugin with `transport: stdio` or `streamable-http`, exposing tools as `mcp__<serverName>__<tool>` (for `serverName: memory`: `mcp__memory__memory_stats`, `mcp__memory__memory_health`). Alternatively, use DeepSeek models inside MCP-capable hosts such as Trae CN / Qoder CN / WorkBuddy / CodeBuddy together with memory-engine.

Copyable stdio config (all clients above; restart the client after saving, and click **Trust** for WorkBuddy):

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

HTTP mode — start `memory-engine` first (default `http://127.0.0.1:8765/mcp`), then use `{"mcpServers": {"memory-engine": {"url": "http://127.0.0.1:8765/mcp"}}}` (add `"headers": {"Authorization": "Bearer <token>"}` if `MCP_AUTH_TOKEN` is set). Verify by asking the agent to call `memory_stats` or `memory_health`. The first embedding use may download the ~90 MB model from Hugging Face — see [First run and the embedding model](#first-run-and-the-embedding-model).

### DeepSeek Harness (DSH) — cordis patch

DSH is a developer preview; field names and paths may change with DSH versions. The samples are aligned with DSH's published cordis patch example structure but have **not yet been end-to-end tested in a real DSH environment** — always check your installed DSH version's documentation.

1. Install memory-engine first: run `pip install .` from the repository root (or, after PyPI publication, `pip install memory-engine-mcp`; `memory-engine-mcp` currently returns 404 on PyPI). DSH does not run package managers, so make sure the `memory-engine` command is on the PATH of the DSH process (or use an absolute path in `config.command`).
2. Add the cordis patch entry from [examples/clients/deepseek-harness.yaml](examples/clients/deepseek-harness.yaml) (stdio) or [examples/clients/deepseek-harness-http.yaml](examples/clients/deepseek-harness-http.yaml) (streamable-http). Merge its `- insert:` entries into `$DSH_HOME/profiles/<name>/cordis.patch.yml` (single profile) or `$DSH_HOME/cordis.patch.yml` (global) — do not overwrite existing entries. For a temporary try, pass the file with `dsh web --patch "<path-to-file>"` (CLI flags per your DSH version).
3. Start DSH with `npx @deepseek-ai/dsh web` (Web UI default: `http://127.0.0.1:3080`, check your version's docs) and call `mcp__memory__memory_stats` or `mcp__memory__memory_health` in a conversation to verify.
4. Notes: the DSH stdio bridge strips credential-like variables and all `DSH_*` variables before spawning the child process — put settings such as `HF_ENDPOINT` or cache paths in `config.env`. The first embedding downloads a ~90 MB model from Hugging Face; pre-warm it in a terminal or raise `toolCallTimeoutMs` if the default tool timeout is too short. The stdio and HTTP samples share `id: mcp-memory` and `serverName: memory`; enable only one, or rename them if you need both. For streamable-http, start `memory-engine --transport http --host 127.0.0.1 --port 8765` first and add an `Authorization: Bearer <token>` header (via `headers`, e.g. a `!!js` expression reading `process.env.MCP_TOKEN`) when `MCP_AUTH_TOKEN` is set.

## Project Structure

```
├── memory_server.py        # MCP server (24 tools, stdio + Streamable HTTP)
├── schema.sql              # Database schema
├── run_extraction.py       # End-to-end fact extraction (optional; calls the configured LLM provider, default DeepSeek)
├── extract_facts.py        # LLM prompt templates
├── llm_client.py           # OpenAI-compatible LLM client (retries, timeouts, provider presets via config.py)
├── summary_tree.py         # Hierarchical summary generator (optional; calls the configured LLM provider)
├── auto_fetch.py           # Feishu/Lark + local file sync (optional; uses lark-cli)
├── cron_extract.py         # Cron-friendly wrapper for run_extraction.py (--input only; no --days option)
├── observability.py        # Metrics + observability
├── validators.py           # Input validation
├── config.py               # Unified configuration (server, storage, LLM providers, JSON config)
├── log_utils.py            # Logging utilities
├── audit.py                # 30-point comprehensive audit (local script, not packaged)
├── examples/
│   ├── clients/            # Copyable MCP client configs (incl. DeepSeek Harness cordis patch YAML)
│   └── llm/                # LLM JSON config examples (DeepSeek, DashScope, OpenAI-compatible/Ollama)
├── scripts/
│   ├── daily_backup.py     # Backups to BACKUP_DIR (default <DATA_DIR>/backups; 30-day default retention, --dry-run / --retention-days)
│   ├── reindex_via_mcp.py  # HTTP reindex helper (loads .env; --url > MCP_URL, optional MCP_AUTH_TOKEN)
│   └── package_skills.py   # Builds uploadable WorkBuddy/Trae/Qoder skill ZIPs
├── docs/
│   ├── zh/                 # Chinese domestic client/marketplace guides
│   └── en/                 # English guides (quick start, API reference, architecture, ...)
├── platforms/skills/       # Platform skill sources (WorkBuddy / Trae / Qoder)
├── PRIVACY.md              # Privacy policy
├── SECURITY.md             # Security policy
├── deploy.sh               # One-click deployment
├── Dockerfile              # Docker image
├── docker-compose.yml      # Docker Compose
└── memory-engine.service   # systemd unit
```

## Comparison with Alternatives

> Informal comparison based on public information at the time of writing; competitor features, licenses, and pricing may change — verify with each project's official documentation. No formal benchmark is published.

| Feature | Memory Engine | agentmemory | Mem0 | Zep | Letta |
|---------|:------------:|:------------:|:----:|:---:|:-----:|
| Memory layers | **4** | 1 | 2 | 2 | 1 |
| Error logging + rule upgrade | **✅** | ❌ | ❌ | ❌ | ❌ |
| FAISS vector search | **✅** | ❌ (custom) | ✅ | ✅ | ❌ |
| 0 external DBs | **✅** | ✅ | ❌ (cloud) | ❌ (cloud) | ❌ (cloud) |
| MCP protocol | **✅** | ✅ | ❌ | ❌ | ❌ |
| Self-hosted | **✅** | ✅ | ❌ | ✅ (limited) | ❌ |
| Heavy deployment (Milvus/PG/Redis) | Roadmap | ❌ | ❌ | ❌ | ❌ |
| Self-audit script (30 checks) | **✅** | ❌ | ❌ | ❌ | ❌ |
| Feishu/Lark sync | **✅ (optional script)** | ❌ | ❌ | ❌ | ❌ |
| Open Source | **✅ MIT** | ✅ Apache 2.0 | ✅ | ✅ | ✅ |

## FAQ

**The embedding model download failed / I'm offline.** Pre-download `sentence-transformers/all-MiniLM-L6-v2` (see Installation), then set `EMBEDDING_LOCAL_ONLY=1`. The server returns an error with guidance if the model is unavailable.

**Port 8765 is already in use.** Start with another port: `memory-engine --port 8766` (and update the client `url`), or set `MCP_SERVER_PORT`. Remember the endpoint path is `/mcp`.

**The server produces no output in stdio mode.** That is expected: stdout is reserved for MCP protocol messages. Logs go to stderr; set `LOG_LEVEL=DEBUG` (and optionally `LOG_FILE`) for troubleshooting. Do not print to stdout from wrappers around the stdio process.

**Where is my data stored?** Installed packages use the per-user data directory (Windows `%LOCALAPPDATA%\memory-engine`, macOS `~/Library/Application Support/memory-engine`, Linux `$XDG_DATA_HOME/memory-engine` or `~/.local/share/memory-engine`), unless `MEMORY_HOME` or per-file env vars override it. Source checkouts and Docker keep the project directory layout.

**How do I verify it works?** Connect with your MCP client and call `memory_stats` (or `memory_health`). A fresh install returns counts of 0. See [docs/en/QUICKSTART.md](docs/en/QUICKSTART.md).

**Windows setup?** See [docs/windows-deploy-guide.md](docs/windows-deploy-guide.md). PowerShell note: use `;` instead of `&&` between commands.

## Roadmap

- [x] v2.0 — FAISS migration, production hardening
- [x] v2.1 — CI/CD, Docker, comprehensive audit, embedding timeout protection
- [x] v2.2 — Cross-layer search, error auto-upgrade, test suite hardening
- [x] v2.3 — stdio transport + `memory-engine` CLI, 24 tools with annotations, packaging/data directory fixes, privacy policy, domestic marketplace submission checklist/documentation (not listed on any official plugin marketplace; DeepSeek has no official plugin marketplace)
- [ ] v2.4 — Multi-agent memory coordination (planned)
- [ ] v3.0 — Roadmap only: Milvus/PostgreSQL/Redis heavy deployment, horizontal scaling, enterprise SSO (not included in current code)

## Support & Security

- **Bugs / feature requests:** open a [GitHub issue](https://github.com/qq1009128320-dotcom/memory-engine/issues)
- **Security vulnerabilities:** report privately to [1009128320@qq.com](mailto:1009128320@qq.com) — do not open a public issue. See [SECURITY.md](SECURITY.md).
- **Privacy:** see [PRIVACY.md](PRIVACY.md)
- **Documentation:** [Quick Start](docs/en/QUICKSTART.md) · [API Reference](docs/en/API_REFERENCE.md) · [Architecture](docs/en/ARCHITECTURE.md) · [Comparison](docs/en/COMPARISON.md) · [Enterprise](docs/en/ENTERPRISE.md)

## License

MIT

---

## 记忆引擎 — 中文说明

本地优先的四层 Agent 长期记忆系统（MCP，stdio + Streamable HTTP）：Memory Tree、偏好记忆、纠错记忆、知识图谱；本地 SQLite + FAISS 存储，24 个 MCP 工具，Python 3.10+。让 Agent 越用越聪明，越用越懂你。仓库当前版本：**v2.3.0**，已发布 GitHub Release（附 sdist/wheel 构建产物），PyPI 尚未发布，请从源码 `pip install .` 安装。

### 核心理念

```text
传统 AI：每次从头开始，能力不变
记忆引擎：每次被纠正就更聪明一点
```

### 快速开始（中文）

需要 Python 3.10+。

> **PyPI 尚未发布（当前 404）**：发布前请使用本地安装 `pip install .` 或已安装的 `memory-engine` 命令；下文的 PyPI 安装与 uvx 写法发布后可用。

```bash
# 方式一：本地源码安装（当前推荐；仓库根目录执行，安装后命令为 memory-engine）
git clone https://github.com/qq1009128320-dotcom/memory-engine.git
cd memory-engine
python3 -m venv venv && source venv/bin/activate
pip install .

# 方式二：仅安装依赖后源码运行（可选；POSIX）
# pip install -r requirements.txt

# 方式三：PyPI 安装（PyPI 尚未发布，当前 404；发布后可用；发行名为 memory-engine-mcp，命令为 memory-engine）
# pip install memory-engine-mcp

# 方式四：免安装通过 uvx 以 stdio 方式启动（发布后可用）
# uvx --from memory-engine-mcp memory-engine --transport stdio
```

Windows PowerShell：

> **注意**：PyPI 发行名为 `memory-engine-mcp`，安装后命令为 `memory-engine`。原名称 `memory-engine` 在 PyPI 已被第三方占用，请勿执行 `pip install memory-engine`。

```powershell
git clone https://github.com/qq1009128320-dotcom/memory-engine.git
cd memory-engine
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install .
# 或仅安装依赖后源码运行: pip install -r requirements.txt
```

启动服务：

- HTTP 模式（默认）：`memory-engine`（或源码目录 `python memory_server.py`），默认地址 `http://127.0.0.1:8765/mcp`，可用 `--host`/`--port` 或 `MCP_SERVER_HOST`/`MCP_SERVER_PORT` 修改。
- stdio 模式：`memory-engine --transport stdio`，或设置 `MCP_TRANSPORT=stdio`。stdio 模式不启用 PID 单实例锁、禁用 FastMCP banner、stdout 仅输出 MCP 协议，日志输出到 stderr。
- 可选 HTTP 鉴权：设置 `MCP_AUTH_TOKEN`（建议至少 32 字符随机令牌），客户端请求头携带 `Authorization: Bearer <token>`；非回环地址未设置 token 时启动会告警；stdio 模式不使用该令牌。

MCP 客户端配置（stdio，通用 `mcpServers` JSON；默认使用已安装的 `memory-engine` 命令。PyPI 尚未发布（当前 404），发布前请在仓库根目录执行 `pip install .`）：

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

PyPI 发布后可用 uvx 备选写法（当前 404，发布前不可用）：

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

HTTP 模式先启动服务，再配置 `url`：

```json
{
  "mcpServers": {
    "memory-engine": {
      "url": "http://127.0.0.1:8765/mcp"
    }
  }
}
```

### 模型与数据位置

- MCP server 本身仅本地读写 SQLite/FAISS，不调用外部 LLM。首次需要 embedding 且本地无 `sentence-transformers/all-MiniLM-L6-v2` 缓存时，会自动从 Hugging Face 下载（约 90MB，仅首次联网）；设置 `EMBEDDING_LOCAL_ONLY=1` 可禁用自动下载（需预先执行 `hf download sentence-transformers/all-MiniLM-L6-v2`，huggingface-hub 0.x 用 `huggingface-cli download sentence-transformers/all-MiniLM-L6-v2`，或等价 Python 命令）。
- 数据目录可用 `MEMORY_HOME` 指定；安装包默认使用系统用户数据目录（Windows `%LOCALAPPDATA%\memory-engine`，macOS `~/Library/Application Support/memory-engine`，Linux `$XDG_DATA_HOME/memory-engine` 或 `~/.local/share/memory-engine`）；源码检出/Docker 旧布局仍默认项目目录。
- 数据文件：`memory.db`（含 WAL/SHM）、`faiss.index`、`.memory_server.pid`、`.metrics.json`；可用 `MEMORY_DB_PATH`/`ENTERPRISE_MEMORY_DB`/`FAISS_INDEX_PATH`/`MEMORY_PID_FILE`/`PID_FILE` 覆盖。
- 隐私说明：仓库中的可选脚本（`run_extraction.py`/`summary_tree.py` 调用用户配置的 LLM provider 端点，默认 DeepSeek；`auto_fetch.py` 飞书同步调用本机 `lark-cli`）仅在用户手动运行时可能外发数据；MCP server 本身不调用外部 LLM、不需要任何 LLM API Key。详见 [PRIVACY.md](PRIVACY.md)。

### 可选脚本 LLM 配置（中文）

仅 `run_extraction.py` / `summary_tree.py` 使用；MCP server 本身不调用 LLM、无需配置 API Key。完整变量表见上文 [Environment Variables](#environment-variables) 与 [.env.example](.env.example)，JSON 示例见 [examples/llm/](examples/llm/)。

- **优先级**：环境变量/`.env` > LLM JSON 配置文件（`LLM_CONFIG_FILE`，未指定时自动读取 `<DATA_DIR>/llm-config.json`）> provider 预设 > 内置默认值。
- **常用变量**：`LLM_PROVIDER`（默认 `deepseek`；可选 `openai`、`dashscope`/`qwen`、`moonshot`/`kimi`、`zhipu`/`glm`、`siliconflow`、`openai-compatible`/`custom`）、`LLM_BASE_URL`、`LLM_ENDPOINT`、`LLM_API_KEY`、`LLM_MODEL`、`LLM_TIMEOUT`（默认 30，5..300）、`LLM_MAX_TOKENS`（默认 2048，1..131072）、`LLM_MAX_RETRIES`（默认 3，0..10；首次请求后的重试次数，0 表示仅请求一次不重试）、`LLM_RETRY_DELAY`（默认 1.0，0..60）、`LLM_CONFIG_FILE`。
- **API Key 回退顺序**：`LLM_API_KEY` > provider 专用变量（`DEEPSEEK_API_KEY`、`OPENAI_API_KEY`、`DASHSCOPE_API_KEY`、`MOONSHOT_API_KEY`、`ZHIPUAI_API_KEY`/`ZHIPU_API_KEY`、`SILICONFLOW_API_KEY`）> JSON `api_key` > 空。
- **旧变量兼容**：`DEEPSEEK_API_KEY` 在默认 provider 下继续生效；`DEEPSEEK_BASE_URL` 仅在 provider 为 `deepseek`（或未显式指定 provider）时生效，不会影响其他 provider。
- **数值校验与告警语义**：`LLM_TIMEOUT` 5..300、`LLM_MAX_TOKENS` 1..131072、`LLM_MAX_RETRIES` 0..10、`LLM_RETRY_DELAY` 0..60；越界或非法值（含 NaN/Inf、非整数）在 `run_extraction.py`/`summary_tree.py` 调用 LLM 时于发起 HTTP 前抛清晰 `LLMError`（脚本捕获并降级/提示），不会出现原生 ValueError 或负 sleep。MCP server 启动时对仅涉及可选脚本的 LLM 配置越界仅记录 warning 并继续启动，核心配置错误仍阻断启动；未知 `LLM_PROVIDER` 会告警并按 `openai-compatible` 处理。POSIX 下 `.env` 或含 `api_key` 的 LLM JSON 配置文件权限过宽时会告警，建议 `chmod 600`。
- **国内 provider 示例**：`LLM_PROVIDER=dashscope` + `DASHSCOPE_API_KEY`（默认 `qwen-plus`）；`LLM_PROVIDER=moonshot` + `MOONSHOT_API_KEY`（默认 `moonshot-v1-8k`）；`LLM_PROVIDER=zhipu` + `ZHIPUAI_API_KEY`/`ZHIPU_API_KEY`（默认 `glm-4-flash`）；`LLM_PROVIDER=siliconflow` + `SILICONFLOW_API_KEY` + 必须显式设置 `LLM_MODEL`；本地 Ollama 用 `LLM_PROVIDER=openai-compatible`、`LLM_BASE_URL=http://127.0.0.1:11434/v1`、`LLM_MODEL=...`、`LLM_API_KEY` 可填占位值如 `ollama`。
- **DeepSeek 默认模型说明**：默认兼容模型仍为 `deepseek-chat`，但可用性取决于账号与 DeepSeek 官方当前 API；请通过 `LLM_MODEL`（或 JSON `model` / 调用参数）覆盖为账号可用的官方模型名（以 DeepSeek 官方文档为准）。

### 国内平台接入 / Domestic Clients

> 调研时间 2026-12-15。客户端配置路径、UI 名称与审核规则可能随版本变化；标注“未确认/以实际版本为准”的项请先在你的客户端中确认。本仓库提供配置样例与说明，未逐一在所有客户端中实测，具体兼容性以各客户端实际版本为准。详细步骤见 [docs/zh/DOMESTIC_CLIENTS.md](docs/zh/DOMESTIC_CLIENTS.md)，上架/提交清单见 [docs/zh/DOMESTIC_MARKETPLACE.md](docs/zh/DOMESTIC_MARKETPLACE.md)，面向本人操作的可复制字段表、自测报告模板与本地客户端配置说明见 [docs/zh/DOMESTIC_SUBMISSION_KIT.md](docs/zh/DOMESTIC_SUBMISSION_KIT.md)（截至 2026-12-16 尚未完成任何平台认证、提交、审核或发布），可直接复制的配置样例见 [examples/clients/](examples/clients/)。

`memory-engine` 提供 24 个 MCP 工具（stdio / Streamable HTTP），以下为国内常用客户端与平台的接入方式。

#### 1. 安装（先安装，再配置客户端）

> **PyPI 尚未发布（当前 404）**，发布前请使用本地安装 `pip install .` 或已安装的 `memory-engine` 命令。**PyPI 发行名为 `memory-engine-mcp`，安装后命令为 `memory-engine`。** 原名 `memory-engine` 在 PyPI 已被第三方占用，**请勿执行 `pip install memory-engine`**。

```bash
# 源码安装（当前推荐；仓库根目录执行，安装后提供 memory-engine 命令）
pip install .

# PyPI 安装（PyPI 尚未发布，当前 404；发布后可用）；Windows 也可用 python -m pip install memory-engine-mcp
# pip install memory-engine-mcp
# 国内网络可加镜像：pip install memory-engine-mcp -i https://pypi.tuna.tsinghua.edu.cn/simple

# 可选：免安装经 uvx 启动（仅发布后可用；需本机已安装 uv/uvx；首次会下载依赖，可能较慢）
# uvx --from memory-engine-mcp memory-engine --transport stdio
```

首次需要 embedding 时会从 Hugging Face 下载 `sentence-transformers/all-MiniLM-L6-v2`（约 90MB，仅首次联网）；离线模式设置 `EMBEDDING_LOCAL_ONLY=1` 并预先下载模型（见下文[模型与数据位置](#模型与数据位置)或 [docs/zh/DOMESTIC_CLIENTS.md](docs/zh/DOMESTIC_CLIENTS.md)）。修改配置后请**重启客户端**；WorkBuddy 还需在连接器面板点击 **Trust**。

#### 2. 支持平台

| 平台 | 配置位置 | 信任/开关 | 传输 | 状态 |
|---|---|---|---|---|
| Trae CN | 项目级 `.trae/mcp.json`；或 设置 > MCP 手动粘贴 JSON（全局路径未确认，以客户端实际版本为准） | 需在设置中开启项目级 MCP | stdio / HTTP | 首批，零审核 |
| Qoder CN | 用户级 `~/.qoder-cn/mcp.json`；项目级 `.mcp.json`；或 Qoder CLI `qoder mcp add ...` | 保存后重启 | stdio / HTTP | 首批，零审核 |
| WorkBuddy（腾讯） | 用户级 `~/.workbuddy/mcp.json`；项目级 `<项目>/.workbuddy/mcp.json` | 保存后在连接器面板点 **Trust** | stdio / HTTP | 首批，零审核 |
| CodeBuddy（腾讯） | 项目 `.mcp.json`；用户级 `~/.codebuddy/.mcp.json` | 保存后重启 | stdio / HTTP | 首批，零审核 |
| ModelScope MCP 广场 | 广场发现/展示页（提交清单见 [docs/zh/DOMESTIC_MARKETPLACE.md](docs/zh/DOMESTIC_MARKETPLACE.md)） | 按页面提示 | 仅本地可用 | 首批公开收录 |
| Kimi Code | 用户级 `~/.kimi-code/mcp.json`；项目级 `.kimi-code/mcp.json` | 保存后重启 | stdio | 附带 |
| Qwen Code | `~/.qwen/settings.json` 或项目 `.qwen/settings.json` 的 `mcpServers` | 保存后重启 | stdio | 附带 |
| 豆包工作 | UI：插件 → 添加自定义插件 → STDIO | UI 确认 | stdio | 附带 |
| DeepSeek Harness（DSH） | cordis patch YAML（`- insert:` 条目；`$DSH_HOME/profiles/<name>/cordis.patch.yml` 或 `$DSH_HOME/cordis.patch.yml`；`@deepseek-ai/dsh-mcp-client`） | 合并 patch 后重启 DSH | stdio / streamable-http | Cordis patch 配置样例 |

**DeepSeek 官方说明：** DeepSeek Harness（DSH）是 DeepSeek 官方开源 Agent 运行时（developer preview），可通过 `@deepseek-ai/dsh-mcp-client` 以 `stdio` 或 `streamable-http` 连接 MCP 服务，工具名格式为 `mcp__<serverName>__<tool>`（`serverName: memory` 时为 `mcp__memory__memory_stats` / `mcp__memory__memory_health`）。截至 2026-12-16，DeepSeek 官方聊天/开放平台无公开的第三方插件/MCP/技能市场，也无官方插件索引；DSH 仅提供实验性“自定义插件索引”（用户自行添加 JSON 索引 URL），本仓库不承诺“DeepSeek 官方插件市场上架”。也可在 Trae CN / Qoder CN / WorkBuddy / CodeBuddy 等支持 MCP 的宿主中选择 DeepSeek 模型，再搭配 memory-engine MCP 使用。

#### 3. 各平台配置片段（复制即用，先安装并重启客户端）

所有平台共用同一 stdio 结构。若用 uvx 替代写法（仅 PyPI 发布后可用；当前 404，发布前请使用已安装的 `memory-engine` 命令），把 `command` 改为 `uvx`、`args` 改为 `["--from", "memory-engine-mcp", "memory-engine", "--transport", "stdio"]`（需已安装 uv/uvx，首次启动会下载依赖）。

**Trae CN**（写入项目根目录 `.trae/mcp.json`，需在设置中开启项目级 MCP；或在 设置 > MCP 手动粘贴 JSON）：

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

**Qoder CN**（写入用户级 `~/.qoder-cn/mcp.json` 或项目根 `.mcp.json`；也可执行 `qoder mcp add memory-engine -t stdio -s user -- memory-engine --transport stdio`）：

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

**WorkBuddy（腾讯）**（写入用户级 `~/.workbuddy/mcp.json` 或项目 `<项目>/.workbuddy/mcp.json`；保存后在连接器面板点 **Trust**）：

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

**CodeBuddy（腾讯）**（写入项目 `.mcp.json` 或用户 `~/.codebuddy/.mcp.json`）：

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

**Kimi Code**（写入用户 `~/.kimi-code/mcp.json` 或项目 `.kimi-code/mcp.json`）：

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

**Qwen Code**（写入 `~/.qwen/settings.json` 或项目 `.qwen/settings.json` 的 `mcpServers` 字段，保留其它已有字段）：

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

**豆包工作**（UI：插件 → 添加自定义插件 → STDIO；command 填 `memory-engine`，args 填 `--transport`、`stdio`；对应 JSON 结构同上）：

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

**DeepSeek Harness（DSH）**（DSH 为 developer preview，字段与路径可能变化；以下按官方示例结构核对，尚未在真实 DSH 环境完成端到端实测，以实际版本文档为准。完整步骤见 [docs/zh/DOMESTIC_CLIENTS.md](docs/zh/DOMESTIC_CLIENTS.md) 第 3.8 节；样例 [examples/clients/deepseek-harness.yaml](examples/clients/deepseek-harness.yaml) / [deepseek-harness-http.yaml](examples/clients/deepseek-harness-http.yaml)）：

1. 先安装 memory-engine：仓库根目录 `pip install .`（或 PyPI 发布后 `pip install memory-engine-mcp`；当前 404），并确保 `memory-engine` 在 DSH 进程 PATH 中（DSH 不运行包管理器，也可在 `config.command` 填绝对路径）。
2. 将 `- insert:` 条目合并进 `$DSH_HOME/profiles/<name>/cordis.patch.yml`（单 profile）或 `$DSH_HOME/cordis.patch.yml`（全局），不要覆盖已有内容；临时加载可用 `dsh web --patch "<文件路径>"`（以实际 CLI 为准）。
3. 启动 DSH：`npx @deepseek-ai/dsh web`（Web UI 默认 `http://127.0.0.1:3080`，以实际版本为准），在对话中调用 `mcp__memory__memory_stats` / `mcp__memory__memory_health` 验证。

```yaml
- insert:
    - id: mcp-memory
      name: '@deepseek-ai/dsh-mcp-client'
      config:
        serverName: memory
        transport: stdio
        command: memory-engine
        args: ['--transport', 'stdio']
```

- DSH stdio bridge 会清除凭据样变量与所有 `DSH_*` 变量；如需 `HF_ENDPOINT` 或缓存目录，写入 `config.env`。首次 embedding 需下载约 90MB 模型，可先在终端预热或适当提高 `toolCallTimeoutMs`。
- HTTP 版需先启动 `memory-engine --transport http --host 127.0.0.1 --port 8765`，`transport: streamable-http` + `url: http://127.0.0.1:8765/mcp`；设置 `MCP_AUTH_TOKEN` 时在 `headers` 添加 `Authorization: Bearer <token>`（可用 `!!js` 表达式读取环境变量）。
- stdio 与 HTTP 样例共用 `id: mcp-memory` / `serverName: memory`，同时启用需改名二选一。

#### 4. HTTP 模式

先启动服务：`memory-engine`（默认 HTTP，端点 `http://127.0.0.1:8765/mcp`）或 `memory-engine --transport http --host 127.0.0.1 --port 8765`，再配置客户端：

```json
{
  "mcpServers": {
    "memory-engine": {
      "url": "http://127.0.0.1:8765/mcp"
    }
  }
}
```

若服务端设置了 `MCP_AUTH_TOKEN`，增加请求头：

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

仅建议本机使用（默认绑定 `127.0.0.1`，token 建议至少 32 字符随机串）；不要把未鉴权的 HTTP 端点暴露到公网。

#### 5. 验证

重启客户端（WorkBuddy 在连接器面板点 **Trust**）后，在对话中让 Agent 调用 `memory_stats` 或 `memory_health`；新安装返回计数为 0（`memory_tree_chunks`/`preferences`/`errors`/`entities`/`relationships`/`faiss_indexed` 均为 0）即接入成功。首个 embedding 调用可能因下载模型（约 90MB）较慢，建议先在终端联网完成一次调用或预下载模型。

#### 6. 平台技能包 / Skill Packages

三平台技能文件与打包脚本（仅标准库）：

- [platforms/skills/memory-engine/workbuddy/SKILL.md](platforms/skills/memory-engine/workbuddy/SKILL.md)：WorkBuddy 版（frontmatter 8 个必填字段），ZIP 内路径应为 `memory-engine/SKILL.md`。
- [platforms/skills/memory-engine/trae/SKILL.md](platforms/skills/memory-engine/trae/SKILL.md)：Trae 版；仓库同时自带项目技能 [.trae/skills/memory-engine/SKILL.md](.trae/skills/memory-engine/SKILL.md)（与 trae 版同步，打开本仓库即可作为项目技能使用）。
- [platforms/skills/memory-engine/qoder/SKILL.md](platforms/skills/memory-engine/qoder/SKILL.md)：Qoder 版（顶层 `SKILL.md`），供第二批发布中心提交。

生成可上传 ZIP（默认写入已被 `.gitignore` 忽略的 `dist/skills/`）：

```bash
python scripts/package_skills.py
# dist/skills/memory-engine-workbuddy-skill-2.3.0.zip  （内含 memory-engine/SKILL.md）
# dist/skills/memory-engine-trae-skill-2.3.0.zip       （顶层 SKILL.md）
# dist/skills/memory-engine-qoder-skill-2.3.0.zip      （顶层 SKILL.md）
```

- **WorkBuddy**：市场左侧【专家·技能·连接器】→【技能】→右上角【添加技能】→【上传技能】，选择 workbuddy zip 上传。开放平台 Skill 上架属第二批，规则以上传页/平台页面为准。
- **Trae**：在 设置 > 技能与命令 中上传单个 `SKILL.md` 或包含 `SKILL.md` 的 zip；也可直接使用工作区 `.trae/skills/memory-engine/SKILL.md`（项目技能需目录信任）；全局路径 Windows `%userprofile%/.trae-cn/skills/{skill_name}/SKILL.md`、macOS/Linux `~/.trae-cn/skills/{skill_name}/SKILL.md`。
- **Qoder**：本地可参考 [platforms/skills/memory-engine/qoder/SKILL.md](platforms/skills/memory-engine/qoder/SKILL.md)；开放平台发布中心（open.qoder.cn）提交属第二批；不使用 Qoder 插件形态。
- 技能只是本地 MCP 的使用指引：使用前须先完成上文「1. 安装」与「3. 各平台配置片段」，未加载到 memory 工具时请提示先配置并重载。详见 [docs/zh/DOMESTIC_CLIENTS.md](docs/zh/DOMESTIC_CLIENTS.md) 第 4 节。

### 四层架构

| 层 | 名称 | 功能 | 借鉴 |
|----|------|------|------|
| L1 | Memory Tree | 外部数据感知，向量检索 + 层级摘要 | OpenHuman |
| L2 | 偏好记忆 | 从纠正中自动学习规则和习惯 | Mem0 |
| L3 | 纠错记忆 | 记住错误，≥3 次自动升级为永久规则 | **独创** |
| L4 | 知识图谱 | 实体关系 + 三级权限 | Zep |

### 更多文档

- [国内客户端接入指南](docs/zh/DOMESTIC_CLIENTS.md)
- [国内市场上架与提交清单](docs/zh/DOMESTIC_MARKETPLACE.md)
- [国内平台提交材料包](docs/zh/DOMESTIC_SUBMISSION_KIT.md)
- [配置样例 examples/clients](examples/clients/)
- [LLM JSON 配置示例 examples/llm](examples/llm/README.md)
- [Privacy Policy / 隐私政策](PRIVACY.md)
- [Security Policy / 安全策略](SECURITY.md)
- [English Quick Start](docs/en/QUICKSTART.md)
- [API Reference](docs/en/API_REFERENCE.md)
- [Architecture](docs/en/ARCHITECTURE.md)
- [Windows 部署指南](docs/windows-deploy-guide.md)

### GitHub

https://github.com/qq1009128320-dotcom/memory-engine
