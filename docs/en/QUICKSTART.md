# Quick Start Guide

> Get Memory Engine v2.3.0 running as an MCP server for your AI agent.

Memory Engine exposes **24 MCP tools** over two transports:

- **Streamable HTTP (default):** `http://127.0.0.1:8765/mcp`
- **stdio:** explicit `--transport stdio` (or `MCP_TRANSPORT=stdio`)

## Prerequisites

- **Python 3.10+**
- About 1–2 GB of free RAM for the embedding model at runtime (recommended)
- `uv` (optional; the `uvx` one-line stdio launch is available after PyPI publication)

The MCP server only reads/writes local SQLite and FAISS files. It does not call an external LLM or API. On first embedding use it downloads `sentence-transformers/all-MiniLM-L6-v2` (~90 MB) from Hugging Face unless the model is already cached or automatic downloads are disabled.

## Install

> **PyPI status:** `memory-engine-mcp` is **not yet published on PyPI** (the project page currently returns 404 as of 2026-12-15). Before publication, use local installation `pip install .` from a source checkout (Option C) or the installed `memory-engine` command; the PyPI and `uvx` commands below are available only after publication.

### Option A: pip (end users; available after publication, currently 404)

Once published to PyPI as `memory-engine-mcp` (**currently 404 — not yet published**; before publication use local install `pip install .` or the installed `memory-engine` command):

```bash
pip install memory-engine-mcp
```

On Windows PowerShell:

```powershell
python -m pip install memory-engine-mcp
```

This installs the `memory-engine` console script. Note: the PyPI distribution is `memory-engine-mcp`; the PyPI name `memory-engine` is an unrelated third-party package — do not run `pip install memory-engine`.

### Option B: uvx (no permanent install; available after publication)

> Available only after `memory-engine-mcp` is published to PyPI (**currently 404**). Before publication, use the installed `memory-engine` command from a local `pip install .` install instead.

```bash
uvx --from memory-engine-mcp memory-engine --transport stdio
```

Use this command directly as the MCP client `command`/`args` after publication (see below).

### Option C: from source (recommended before PyPI publication)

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
# Development extras (pytest, ruff, mypy, pip-audit):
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
# Development extras:
# pip install -e ".[dev]"
```

> PowerShell does not support `&&` as a statement separator — use `;` or separate lines.
> For a screenshot-by-screenshot Windows walkthrough (source install + Hermes Agent), see [Windows deploy guide](../windows-deploy-guide.md).

## Start the Server

### HTTP (default, backward compatible)

```bash
# Installed package
memory-engine

# Or from a source checkout
python memory_server.py

# Custom host/port
memory-engine --transport http --host 127.0.0.1 --port 8765
```

Defaults: host `127.0.0.1`, port `8765` (`MCP_SERVER_HOST` / `MCP_SERVER_PORT` also work). Endpoint: `http://127.0.0.1:8765/mcp`.

Optional HTTP Bearer authentication:

```bash
export MCP_AUTH_TOKEN="$(python -c 'import secrets; print(secrets.token_urlsafe(32))')"
memory-engine
```

```powershell
$env:MCP_AUTH_TOKEN = -join ((1..32) | ForEach-Object { '{0:x2}' -f (Get-Random -Maximum 256) })
memory-engine
```

Use a random token of at least 32 characters. When `MCP_AUTH_TOKEN` is set, every HTTP request must include `Authorization: Bearer <token>`. Binding to a non-loopback host without a token logs a warning at startup.

### stdio (for local MCP clients)

```bash
memory-engine --transport stdio
# or
MCP_TRANSPORT=stdio memory-engine
```

In stdio mode the server:

- does not enable the PID single-instance lock,
- disables the FastMCP banner,
- writes only MCP protocol messages to stdout,
- writes logs to stderr,
- does not use `MCP_AUTH_TOKEN`.

If you launch it manually in a terminal, it will appear to wait silently — that is expected; an MCP client must speak the protocol over stdin/stdout.

## Connect Your MCP Client

The examples use the standard `mcpServers` JSON configuration (Claude Desktop, Claude Code, Cursor, Hermes, Codex CLI, and others). Copyable samples are in [examples/clients/](../../examples/clients/); these clients have not been individually tested — compatibility depends on each client's actual version.

### stdio via installed console script (default)

Install first: before PyPI publication (**currently 404**) use local install `pip install .` from a source checkout. This is the default generic `mcpServers` configuration:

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

### stdio via uvx (available after PyPI publication)

> Only usable after `memory-engine-mcp` is published to PyPI (**currently 404**). Before publication, use the installed `memory-engine` command above.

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

### HTTP (start the server first)

```json
{
  "mcpServers": {
    "memory-engine": {
      "url": "http://127.0.0.1:8765/mcp"
    }
  }
}
```

With `MCP_AUTH_TOKEN` enabled on the server:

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

### DeepSeek Harness (DSH) — cordis patch (developer preview)

DSH connects MCP servers through `@deepseek-ai/dsh-mcp-client` using a cordis patch YAML with top-level `- insert:` entries. Use [deepseek-harness.yaml](../../examples/clients/deepseek-harness.yaml) (stdio) or [deepseek-harness-http.yaml](../../examples/clients/deepseek-harness-http.yaml) (streamable-http; start `memory-engine --transport http --host 127.0.0.1 --port 8765` first). Merge the entries into `$DSH_HOME/profiles/<name>/cordis.patch.yml` or `$DSH_HOME/cordis.patch.yml` without overwriting existing entries, or try the file temporarily with `dsh web --patch "<file>"`; start DSH with `npx @deepseek-ai/dsh web` and call `mcp__memory__memory_stats` or `mcp__memory__memory_health` to verify. DSH is a developer preview and field names/paths may change; the samples follow DSH's published cordis patch structure but have not yet been end-to-end tested in a real DSH environment. Full steps (Chinese): [Domestic Clients Guide](../zh/DOMESTIC_CLIENTS.md).

### Hermes Agent (YAML)

```yaml
mcp_servers:
  memory-engine:
    command: memory-engine
    args: ["--transport", "stdio"]
```

Or point Hermes at a running HTTP server:

```yaml
mcp_servers:
  memory-engine:
    url: "http://127.0.0.1:8765/mcp"
```

The previous server key `enterprise-memory` still works if you already use it.

## First Run: Embedding Model Download

The first time an embedding is needed (for example on the first `memory_tree_ingest` or `memory_tree_vector_search`), if the local cache is missing `sentence-transformers/all-MiniLM-L6-v2`, the server downloads it from Hugging Face (~90 MB). This happens once per machine/cache; subsequent runs are offline-capable.

To disable automatic downloads (offline / air-gapped environments):

```bash
# Pre-download once while online (huggingface-hub 1.x CLI; on 0.x use `huggingface-cli download ...`)
hf download sentence-transformers/all-MiniLM-L6-v2
# Equivalently:
python -c "from huggingface_hub import snapshot_download; snapshot_download('sentence-transformers/all-MiniLM-L6-v2')"

# Then disable runtime downloads
export EMBEDDING_LOCAL_ONLY=1
```

On Windows PowerShell:

```powershell
$env:EMBEDDING_LOCAL_ONLY = "1"
```

If the model is unavailable and downloads are disabled, tools return an error message with guidance.

## Verify It's Running

1. Confirm the server is running:
   - HTTP: start `memory-engine` in a terminal; it should log that it is listening on `127.0.0.1:8765`.
   - stdio: the client launches `memory-engine --transport stdio` as a subprocess (no standalone terminal output).
2. In your MCP client, ask the agent to call the `memory_stats` tool (or `memory_health`). A fresh install returns zero counts, for example:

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

3. Optional smoke call through the agent: ask it to call `memory_tree_ingest` with a small test document, then `memory_search` with a related query, and finally `memory_tree_delete` to remove the test record.

> Legacy local verification scripts (`test_capabilities.py`, `test_21_tools.py`) are included for manual debugging only. They require the embedding model to be available (cached or downloadable) and some integration scripts expect a running HTTP server, so they are not needed for normal client usage. For the automated pytest suite (run in full by CI with an offline embedding stub and no API key), see `CONTRIBUTING.md`; on Windows, 4 POSIX-permission tests are skipped automatically.

## Docker Deploy

```bash
cp .env.example .env   # optional: adjust settings
docker compose up -d
```

- The embedding model (`all-MiniLM-L6-v2`) is downloaded during image build and loaded from `/app/models/all-MiniLM-L6-v2`; no model download happens at runtime in the container.
- Port 8765 is published on host loopback only (`127.0.0.1:8765:8765`); inside the container the server listens on `0.0.0.0` via `MCP_SERVER_HOST`.
- MCP endpoint: `http://127.0.0.1:8765/mcp` (if `MCP_AUTH_TOKEN` is set, include `Authorization: Bearer <token>`).

## One-Click Deploy (Linux)

```bash
chmod +x deploy.sh
sudo ./deploy.sh
```

Installs dependencies, initializes the database, and sets up the systemd service.

## Troubleshooting

| Symptom | Likely cause / fix |
|---|---|
| Model download fails / offline machine | Pre-download the model (above) and set `EMBEDDING_LOCAL_ONLY=1` |
| `port 8765 already in use` | Use `--port 8766` (or `MCP_SERVER_PORT`) and update the client `url`; keep the `/mcp` path |
| HTTP requests return 401 | Server has `MCP_AUTH_TOKEN` set; add `Authorization: Bearer <token>` in the client |
| stdio appears silent / no output | Expected: stdout is protocol-only; logs go to stderr. Set `LOG_LEVEL=DEBUG` (and optionally `LOG_FILE`) |
| Can't find `memory.db` | Installed packages use the per-user data directory (Windows `%LOCALAPPDATA%\memory-engine`, macOS `~/Library/Application Support/memory-engine`, Linux `$XDG_DATA_HOME/memory-engine` or `~/.local/share/memory-engine`). Set `MEMORY_HOME` to choose a location. Source checkouts/Docker keep the project directory layout |
| Windows PowerShell `&&` not recognized | Use `;` or separate lines |

## What's Next?

- Optional scripts (`run_extraction.py` / `summary_tree.py`) use a unified LLM configuration (DeepSeek by default; switch with `LLM_PROVIDER`/`LLM_BASE_URL`/`LLM_ENDPOINT` or JSON configs in [examples/llm/](../../examples/llm/)); the MCP server itself needs no LLM API key. See [README Environment Variables](../../README.md#environment-variables)
- Read the [Architecture Guide](ARCHITECTURE.md) to understand the 4-layer design
- Browse the [API Reference](API_REFERENCE.md) for all 24 MCP tools, annotations, and error semantics
- Domestic (China) MCP clients: see the [Chinese domestic clients guide](../zh/DOMESTIC_CLIENTS.md)
- Review the [Privacy Policy](../../PRIVACY.md) and [Security Policy](../../SECURITY.md)
- See how we compare with [other memory systems](COMPARISON.md)
- Deploy with the [Windows guide](../windows-deploy-guide.md)
