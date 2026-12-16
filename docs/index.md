---
layout: default
---

# Memory Engine

> **Local-first four-layer persistent memory for AI agents over MCP (stdio + Streamable HTTP):** Memory Tree, Preferences, Error Correction, and Knowledge Graph. SQLite + FAISS local storage, 24 MCP tools, Python 3.10+.
>
> Correct it once. It remembers forever.
>
> **Version status:** repository at **v2.3.0** (2026-12-15) — not yet published as a GitHub Release or on PyPI; install from source with `pip install .`.

[![CI](https://github.com/qq1009128320-dotcom/memory-engine/actions/workflows/ci.yml/badge.svg)](https://github.com/qq1009128320-dotcom/memory-engine/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green)](https://github.com/qq1009128320-dotcom/memory-engine/blob/main/LICENSE)
[![Version](https://img.shields.io/badge/version-2.3.0-blue)](https://github.com/qq1009128320-dotcom/memory-engine/blob/main/CHANGELOG.md)

---

## Why Memory Engine?

Every AI conversation starts from scratch — until now. Memory Engine gives your agent persistent memory across sessions, organized in **four specialized layers**.

| Traditional AI | With Memory Engine |
|---|---|
| Resets every conversation | Remembers across sessions |
| Makes the same mistakes repeatedly | Learns from corrections automatically |
| You re-explain context every time | Auto-retrieves relevant memories |
| Zero domain knowledge accumulation | Continuously learns your rules |

## Quick Start

Requires Python 3.10+.

> **PyPI status:** `memory-engine-mcp` is **not yet published on PyPI** (currently 404 as of 2026-12-15). Before publication, install locally with `pip install .` from a source checkout and use the installed `memory-engine` command; the PyPI and `uvx` commands below are available only after publication. The PyPI name `memory-engine` is an unrelated third-party package — do not run `pip install memory-engine`.

```bash
# Before PyPI publication (currently 404): from the repository root
pip install .

# After PyPI publication only:
# pip install memory-engine-mcp

# After PyPI publication only: run without installing via uvx (stdio for MCP clients)
# uvx --from memory-engine-mcp memory-engine --transport stdio
```

Start the server (HTTP is the default, endpoint `http://127.0.0.1:8765/mcp`):

```bash
memory-engine
# or from a source checkout:
python memory_server.py
```

Use stdio explicitly for local MCP clients:

```bash
memory-engine --transport stdio
# or
MCP_TRANSPORT=stdio memory-engine
```

Generic MCP client configuration (stdio):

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

After PyPI publication only, you may replace `command`/`args` with the `uvx` alternative: `"command": "uvx"`, `"args": ["--from", "memory-engine-mcp", "memory-engine", "--transport", "stdio"]`.

HTTP client configuration (start the server first):

```json
{
  "mcpServers": {
    "memory-engine": {
      "url": "http://127.0.0.1:8765/mcp"
    }
  }
}
```

If `MCP_AUTH_TOKEN` is set on the server, add `"headers": {"Authorization": "Bearer <token>"}`. See the [Quick Start Guide](en/QUICKSTART.md) for pip/uvx/source installation on POSIX and Windows PowerShell, offline model setup, and troubleshooting.

## The 4 Memory Layers

| Layer | Name | What It Does | Notes |
|-------|------|-------------|-------|
| **L1** | Memory Tree | Vector search + hierarchical summaries | FAISS `IndexFlatL2` vector search + keyword fallback |
| **L2** | Preferences | Stores rules learned from user corrections | Added via `preference_add` or optional extraction scripts |
| **L3** | Error Memory | Never repeats mistakes | Logs errors; auto-upgrades to a rule after 3 occurrences |
| **L4** | Knowledge Graph | Entity relationship management | 3-tier permissions |

## Key Features

- **24 MCP tools** — full surface accessible via MCP, with tool annotations (`readOnlyHint`, `destructiveHint`, etc.)
- **stdio + Streamable HTTP** — HTTP default (`http://127.0.0.1:8765/mcp`); explicit stdio mode via `memory-engine --transport stdio`
- **No external database service** — SQLite + FAISS local files
- **Auto-learning** — ≥3 same errors → auto-upgraded to permanent rules
- **Hybrid search** — semantic (FAISS) + keyword (SQLite) fallback
- **Self-audit & hardening** — 30-point self-audit script (repository-local), Docker, systemd, OOM protection, optional HTTP Bearer auth
- **Local-first privacy** — local storage with no telemetry; the MCP server does not call external LLM APIs (first-time embedding model download contacts Hugging Face unless disabled with `EMBEDDING_LOCAL_ONLY=1`)
- **Bilingual** — English + Chinese documentation

## For Enterprise

Self-hosted and local-first: the MCP server stores data in local SQLite/FAISS files and does not call external LLM APIs. The first embedding model download accesses Hugging Face unless pre-provisioned. See the [Privacy Policy](https://github.com/qq1009128320-dotcom/memory-engine/blob/main/PRIVACY.md) and [Security Policy](https://github.com/qq1009128320-dotcom/memory-engine/blob/main/SECURITY.md).

- [Enterprise Features & Pricing](en/ENTERPRISE.md)
- [Architecture Guide](en/ARCHITECTURE.md)
- [API Reference](en/API_REFERENCE.md)
- [Comparison with Alternatives](en/COMPARISON.md)
- [Windows Deployment Guide](windows-deploy-guide.md)
- [Domestic Clients Guide（中文）](zh/DOMESTIC_CLIENTS.md)
- [Domestic Marketplace Checklist（中文）](zh/DOMESTIC_MARKETPLACE.md)

## Open Source

Memory Engine is **MIT licensed**. Free to use, modify, and distribute.

[⭐ Star on GitHub](https://github.com/qq1009128320-dotcom/memory-engine)
