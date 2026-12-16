# Architecture

> Memory Engine v2.3.0 is a **4-layer persistent memory system** for AI agents, exposed via the Model Context Protocol (MCP) over **stdio** and **Streamable HTTP** (default).

## Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                        AI Agent (MCP Client)                         │
│  Hermes Agent · Claude Desktop/Code · Cursor · Codex CLI · Custom   │
└───────────────────────────────┬─────────────────────────────────────┘
                                │ MCP Protocol (stdio + Streamable HTTP)
                                ▼
┌─────────────────────────────────────────────────────────────────────┐
│                🔌 MCP Server — 24 Tools (`memory-engine` CLI)        │
│      memory_server.py — FastMCP-based, multi-threaded, annotations  │
├───────────┬───────────┬───────────────┬─────────────────────────────┤
│   L1      │   L2      │      L3       │             L4              │
│ Memory    │ Prefer-   │    Error      │       Knowledge             │
│ Tree      │ ences     │    Memory     │          Graph              │
│           │           │               │                             │
│ FAISS     │ SQLite    │ SQLite        │ SQLite                      │
│ IndexFlatL2│ Key-Val  │ Error Log     │ Entity-Relationship         │
│ 384-dim   │ Rules     │ + Auto-Upgrade│ + 3-Tier Permissions        │
└───────────┴───────────┴───────────────┴─────────────────────────────┘
                                │
                                ▼
                 ┌──────────────────────────────┐
                 │      🗄️ SQLite DB (WAL)       │
                 │   memory_tree_chunks + ...    │
                 │        (6 tables)             │
                 └──────────────────────────────┘
```

> Client names in the diagram are examples of MCP hosts, not a tested compatibility matrix. Copyable configuration samples are in [examples/clients/](../../examples/clients/); these clients have not been individually tested — compatibility depends on each client's actual version.

## Transports

| Transport | Default? | Entry point | Behavior |
|---|---|---|---|
| **Streamable HTTP** | ✅ Yes | `memory-engine` / `python memory_server.py` | Listens on `http://127.0.0.1:8765/mcp` (`--host`/`--port` or `MCP_SERVER_HOST`/`MCP_SERVER_PORT`). Optional Bearer auth via `MCP_AUTH_TOKEN`; startup warns on non-loopback bind without a token. |
| **stdio** | Explicit | `memory-engine --transport stdio` or `MCP_TRANSPORT=stdio` | Process-local stdin/stdout protocol. No PID single-instance lock, FastMCP banner disabled, stdout protocol-only, logs to stderr, `MCP_AUTH_TOKEN` not used. |

The default remains Streamable HTTP for backward compatibility with existing deployments (v2.2 and earlier). The `memory-engine` console script is provided by the package entry point; both transports expose the same 24 tools.

For **DeepSeek Harness (DSH, developer preview)**, connect through the `@deepseek-ai/dsh-mcp-client` plugin using the cordis patch samples [deepseek-harness.yaml](../../examples/clients/deepseek-harness.yaml) (stdio) or [deepseek-harness-http.yaml](../../examples/clients/deepseek-harness-http.yaml) (streamable-http); tools are exposed as `mcp__<serverName>__<tool>` (for `serverName: memory`: `mcp__memory__memory_stats`, `mcp__memory__memory_health`). See the [Domestic Clients Guide](../zh/DOMESTIC_CLIENTS.md) for end-to-end steps; the samples are aligned with DSH's published cordis patch structure but have not yet been end-to-end tested in a real DSH environment.

## Tool Surface and Annotations

Memory Engine exposes **24 MCP tools** (all registered with `@mcp.tool`):

- **Layer 1 — Memory Tree (9):** `memory_tree_ingest`, `memory_tree_vector_search`, `memory_tree_search`, `memory_tree_fetch`, `memory_tree_delete`, `memory_tree_score`, `memory_tree_reindex`, `memory_reindex_status`, `memory_tree_summary`
- **Layer 2 — Preferences (4):** `preference_add`, `preference_search`, `preference_list`, `preference_disable`
- **Layer 3 — Error Memory (4):** `error_check`, `error_log`, `error_list`, `error_delete`
- **Layer 4 — Knowledge Graph (4):** `entity_add`, `entity_search`, `entity_link`, `graph_query`
- **Cross-layer (3):** `memory_search`, `memory_stats`, `memory_health`

Every tool carries MCP annotations: `title`, `readOnlyHint`, `destructiveHint`, `idempotentHint`, and `openWorldHint=False`. These help clients present tools and gate destructive operations, but they are advisory only.

## Layer Details

### Layer 1: Memory Tree

The primary external data storage layer, designed for ingesting documents, policies, and structured data.

- **Storage:** SQLite table `memory_tree_chunks` with a FAISS vector index (384-dim, `sentence-transformers/all-MiniLM-L6-v2`)
- **Vector index:** FAISS `IndexFlatL2` — exact L2 search (not IVFFlat; the flat index is simple, deterministic, and well suited to local single-node scale)
- **Search:** Hybrid — semantic vector search (FAISS `IndexFlatL2`) + keyword fallback (SQLite LIKE)
- **Hierarchical Summaries:** L0 (global stats) → L1 (grouped topics) → L2 (raw blocks), stored in `memory_tree_chunks`
- **Deduplication:** SHA256 content hash prevents duplicate ingestion
- **Scoring:** Relevance scoring system; frequently retrieved items rank higher
- **Async reindex:** `memory_tree_reindex(async_mode=True)` runs in a background thread; poll `memory_reindex_status(task_id)` for `progress`/`total`/`status`

### Layer 2: Preferences

Learns user rules and habits from corrections. The "gets smarter over time" layer.

- **Storage:** SQLite table `preference_memory`
- **Categories:** `field_alias`, `date_rule`, `naming`, `policy`, `format`
- **Scopes:** Personal, department, or enterprise-wide
- **Confidence scoring:** Rules start at 0.8 confidence; user confirmation increases it
- **Auto-extraction:** optional `extract_facts.py` / `run_extraction.py` scripts detect corrections in conversations and create preferences

### Layer 3: Error Memory (原创)

Prevents agents from repeating mistakes. The most unique layer.

- **Storage:** SQLite table `error_memory`
- **Categories:** `field_selection`, `logic_error`, `scope_error`, `omission`
- **Auto-upgrade:** Same error ≥3 times → automatically promoted to a permanent preference rule
- **Prevention:** `error_check()` is called before every task to surface past failures

### Layer 4: Knowledge Graph

Manages entities and relationships for enterprise context.

- **Storage:** SQLite tables `entities` + `relationships`
- **Entity types:** `person`, `department`, `client`, `policy`, `document`, `field`, `project`
- **Relations:** `belongs_to`, `manages`, `alias_of`, `depends_on`, `owns`, `approves`, `works_in`
- **Permissions:** 3-tier (personal, department, enterprise)
- **Auto-extraction:** optional `run_extraction.py` script parses conversations for entity relationships

## Data Files and Privacy Boundary

- **Local files:** `memory.db` (SQLite, WAL mode, plus `-wal`/`-shm`), `faiss.index`, `.memory_server.pid`, `.metrics.json`, and optional logs (`LOG_FILE`).
- **Data directory:** Installed packages use the per-user data directory (`MEMORY_HOME` overrides): Windows `%LOCALAPPDATA%\memory-engine`, macOS `~/Library/Application Support/memory-engine`, Linux `$XDG_DATA_HOME/memory-engine` or `~/.local/share/memory-engine`. Source checkouts / Docker images (legacy layout containing `schema.sql`) keep the project directory.
- **No external LLM calls:** the MCP server only reads/writes local SQLite/FAISS and does not call external LLM APIs. The only server-initiated network access is the first-time embedding model download from Hugging Face (~90 MB) unless disabled with `EMBEDDING_LOCAL_ONLY=1`.
- **Optional scripts:** `run_extraction.py` / `summary_tree.py` call the configured LLM provider endpoint (DeepSeek by default; configure via `LLM_PROVIDER`, `LLM_BASE_URL`, `LLM_ENDPOINT`, `LLM_API_KEY`, `LLM_MODEL`, or an LLM JSON config in `examples/llm/`) and `auto_fetch.py` (`sync_feishu`) invokes the local `lark-cli`, but only when the user runs them manually. See [PRIVACY.md](../../PRIVACY.md).

## Key Design Decisions

| Decision | Rationale |
|----------|-----------|
| **SQLite + FAISS** (not ChromaDB) | Zero external dependencies, simpler deployment, faster cold start |
| **FAISS IndexFlatL2** (not IVFFlat/HNSW) | Exact search, predictable results and minimal tuning for local single-node datasets |
| **MCP Protocol** (stdio + Streamable HTTP) | Universal agent compatibility — desktop clients can use stdio; service deployments can use HTTP |
| **HTTP default, stdio opt-in** | Preserves backward compatibility for existing v2.2 deployments; stdio is explicit for local clients |
| **Multi-threaded** (not async) | FAISS operations are CPU-bound; threading is more predictable |
| **Error auto-upgrade** | Key differentiator — learns from mistakes and promotes repeated errors to rules |
| **24 tools, not 5** | Each layer needs full CRUD; too-few tools means the agent can't operate autonomously |
| **Tool annotations** | Lets MCP clients warn/confirm before destructive operations |
| **Local-first data handling** | No accounts, telemetry, or cloud dependency; privacy-friendly self-hosting |
