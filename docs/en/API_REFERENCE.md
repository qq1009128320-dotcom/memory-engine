# API Reference

> All **24** MCP tools exposed by Memory Engine v2.3.0. Connect via MCP using **stdio** or **Streamable HTTP** (default).

## Transports

| Transport | How to start | Default endpoint | Notes |
|---|---|---|---|
| **Streamable HTTP** (default) | `memory-engine` or `python memory_server.py` | `http://127.0.0.1:8765/mcp` | Host/port from `--host`/`--port` or `MCP_SERVER_HOST`/`MCP_SERVER_PORT`. Optional Bearer auth via `MCP_AUTH_TOKEN` (`Authorization: Bearer <token>`). |
| **stdio** | `memory-engine --transport stdio` or `MCP_TRANSPORT=stdio` | — (stdin/stdout) | No network listener, no PID lock, FastMCP banner disabled, stdout is protocol-only, logs go to stderr, `MCP_AUTH_TOKEN` is not used. |

## Quick Reference

| Tool | Layer | Description |
|------|-------|-------------|
| `memory_tree_ingest` | L1 | Ingest data into memory tree (auto-embeds) |
| `memory_tree_vector_search` | L1 | Semantic vector search (recommended) |
| `memory_tree_search` | L1 | Keyword search |
| `memory_tree_fetch` | L1 | Get full content by ID |
| `memory_tree_score` | L1 | Adjust relevance score |
| `memory_tree_delete` | L1 | Delete a record |
| `memory_tree_reindex` | L1 | Rebuild FAISS index |
| `memory_reindex_status` | L1 | Check async reindex task status |
| `memory_tree_summary` | L1 | Hierarchical summary (L0/L1/L2) |
| `memory_search` | All | Cross-layer search (best for agents) |
| `memory_stats` | All | Memory system statistics |
| `memory_health` | All | Health check + operational metrics |
| `preference_add` | L2 | Add a preference/rule |
| `preference_search` | L2 | Search preference rules |
| `preference_list` | L2 | List all preferences |
| `preference_disable` | L2 | Disable a preference |
| `error_check` | L3 | Check for past errors before task |
| `error_log` | L3 | Log an error + user correction |
| `error_list` | L3 | List error records |
| `error_delete` | L3 | Delete an error record |
| `entity_add` | L4 | Add an entity to knowledge graph |
| `entity_search` | L4 | Search entities |
| `entity_link` | L4 | Link two entities with a relation |
| `graph_query` | L4 | Query full entity graph |

---

## Layer 1: Memory Tree

### `memory_tree_ingest`

Ingest data into the memory tree. Automatically generates embeddings via FAISS.

**Parameters:**
| Param | Type | Required | Description |
|-------|------|----------|-------------|
| `source` | string | ✅ | Source identifier (e.g., "feishu/doc_123") |
| `title` | string | ✅ | Title of the content |
| `content` | string | ✅ | The content to store |
| `source_type` | string | ❌ | Category tag (default: "manual") |
| `parent_id` | string | ❌ | Parent node ID for hierarchy |
| `metadata` | object | ❌ | Arbitrary JSON metadata |
| `generate_summary` | boolean | ❌ | Auto-generate summary (default: false) |

**Example:**
```json
{
    "source": "hr_policy_001",
    "title": "Employee Leave Policy 2026",
    "content": "All employees are entitled to 15 days of annual leave...",
    "source_type": "policy",
    "metadata": {"department": "HR", "version": "2.1"}
}
```

### `memory_tree_vector_search`

Semantic vector search using FAISS. Preferred over keyword search.

**Parameters:**
| Param | Type | Required | Description |
|-------|------|----------|-------------|
| `query` | string | ✅ | Natural language query |
| `max_results` | integer | ❌ | Max results (default: 10) |
| `source_type` | string | ❌ | Filter by source type |

**Returns:** Ranked results sorted by cosine similarity.

### `memory_tree_search`

Keyword search (LIKE-based fallback). Use when vector search returns poor results.

**Parameters:** Same as `memory_tree_vector_search`.

### `memory_tree_fetch`

Get the full content of a memory tree entry by ID.

**Parameters:**
| Param | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | string | ✅ | Memory tree entry ID |

### `memory_tree_score`

Adjust the relevance score of an entry. Positive to promote, negative to demote.

**Parameters:**
| Param | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | string | ✅ | Entry ID |
| `delta` | number | ✅ | Score change (e.g., +1.0, -0.5) |

### `memory_tree_delete`

Delete an entry from the memory tree and its FAISS index.

**Parameters:**
| Param | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | string | ✅ | Entry ID to delete |

### `memory_tree_reindex`

Rebuild the FAISS index from scratch. Use after switching embedding models or if the index is corrupted.

**Parameters:**
| Param | Type | Required | Description |
|-------|------|----------|-------------|
| `async_mode` | boolean | ❌ | Run in background and return a `task_id` (default: false) |

**Returns:** `task_id` if `async_mode=True` (`{"status": "started", "task_id": ...}`), else completion status (`{"status": ...}`; failures use `{"status": "error", "message": ...}`).

### `memory_reindex_status`

Check the progress of a background reindex task started with `memory_tree_reindex(async_mode=True)`.

**Parameters:**
| Param | Type | Required | Description |
|-------|------|----------|-------------|
| `task_id` | string | ✅ | Task ID returned by `memory_tree_reindex` |

**Returns:** an object with `status` (`"running"`, `"completed"`, `"failed"`, `"rejected"`, or `"not_found"`), `progress` (int), `total` (int), `result` (object or null), and `error` (string or null). `rejected` means another reindex task was already running.

### `memory_tree_summary`

Get a hierarchical summary of the memory tree.

**Parameters:**
| Param | Type | Required | Description |
|-------|------|----------|-------------|
| `level` | string | ❌ | `l0` (global), `l1` (grouped), `l2` (expanded), `all` (default) |
| `group_key` | string | ❌ | Group to expand for l2 (e.g. `l1:财务`); empty = all groups |

---

## Cross-Layer

### `memory_search`

Search ALL 4 layers at once. The best entry point for agents.

**Parameters:**
| Param | Type | Required | Description |
|-------|------|----------|-------------|
| `query` | string | ✅ | Natural language query |
| `layers` | string | ❌ | `all` (default), `memory_tree`, `preferences`, `errors`, or `graph` |
| `max_results` | integer | ❌ | Max results per layer (default: 20) |
| `timeout` | number | ❌ | Overall timeout in seconds (default: 30.0) |

**Returns:** A dict keyed by layer (`memory_tree`, `preferences`, `errors`, `graph`), each mapping to a list of results. A layer that times out or fails returns an empty list.

### `memory_stats`

Get statistics about the memory system.

**Returns:**
```json
{
    "memory_tree_chunks": 87,
    "preferences": 42,
    "preferences_disabled": 3,
    "errors": 13,
    "errors_resolved": 5,
    "entities": 25,
    "relationships": 40,
    "top_categories": [{"category": "field_alias", "count": 12}],
    "top_error_types": [{"error_category": "field_selection", "count": 4}],
    "faiss_indexed": 87,
    "embedding_model": "all-MiniLM-L6-v2",
    "vector_dim": 384,
    "cache": {"search_cache_size": 0, "search_cache_maxsize": 5000, "embed_cache_size": 0, "embed_cache_maxsize": 500}
}
```
`faiss_indexed` is `-1` if FAISS statistics are unavailable.

### `memory_health`

Run health check and return operational metrics.

**Returns:** Connection status, FAISS status, request latency, error rates.

---

## Layer 2: Preferences

### `preference_add`

Add a preference rule. Use when user corrects the agent.

**Parameters:**
| Param | Type | Required | Description |
|-------|------|----------|-------------|
| `category` | string | ✅ | `field_alias`, `date_rule`, `naming`, `policy`, `format` |
| `condition` | string | ✅ | When does this rule apply? |
| `rule` | string | ✅ | The rule content |
| `scope` | string | ❌ | `personal` (default), `department`, `enterprise` |
| `confidence` | number | ❌ | Default: 0.8 |

### `preference_search`

Search preference rules by query.

**Parameters:**
| Param | Type | Required | Description |
|-------|------|----------|-------------|
| `query` | string | ✅ | Search query |
| `category` | string | ❌ | Filter by category |
| `scope` | string | ❌ | Filter by scope |

### `preference_list`

List all preference rules.

### `preference_disable`

Disable (soft-delete) a preference rule.

**Parameters:**
| Param | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | string | ✅ | Preference ID |

---

## Layer 3: Error Memory

### `error_check`

**Call this BEFORE any task.** Checks if similar tasks have failed before.

**Parameters:**
| Param | Type | Required | Description |
|-------|------|----------|-------------|
| `task_type` | string | ❌ | Task category filter |
| `task_description` | string | ❌ | Task description for matching |
| `max_results` | integer | ❌ | Default: 5 |

### `error_log`

Log an error and the user's correction. Auto-upgrades to rule after 3+ occurrences.

**Parameters:**
| Param | Type | Required | Description |
|-------|------|----------|-------------|
| `task_type` | string | ✅ | Task type |
| `error_category` | string | ✅ | `field_selection`, `logic_error`, `scope_error`, `omission` |
| `mistake_description` | string | ✅ | What went wrong |
| `correction` | string | ✅ | How to fix it |
| `severity` | string | ❌ | `minor`, `major`, `critical` |
| `prevention_rule` | string | ❌ | Rule to prevent recurrence |

### `error_list`

List all error records.

**Parameters:**
| Param | Type | Required | Description |
|-------|------|----------|-------------|
| `task_type` | string | ❌ | Filter by task type |
| `is_resolved` | integer | ❌ | 0=open, 1=resolved |

### `error_delete`

Delete an error record.

**Parameters:**
| Param | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | string | ✅ | Error record ID |

---

## Layer 4: Knowledge Graph

### `entity_add`

Add an entity to the knowledge graph.

**Parameters:**
| Param | Type | Required | Description |
|-------|------|----------|-------------|
| `type` | string | ✅ | Entity type |
| `name` | string | ✅ | Entity name |
| `aliases` | string | ❌ | JSON array of aliases |
| `properties` | string | ❌ | JSON object of properties |
| `scope` | string | ❌ | Permission scope |

### `entity_search`

Search entities by name or alias.

**Parameters:**
| Param | Type | Required | Description |
|-------|------|----------|-------------|
| `query` | string | ✅ | Search query |
| `type` | string | ❌ | Filter by type |
| `max_results` | integer | ❌ | Default: 10 |

### `entity_link`

Link two entities with a relationship.

**Parameters:**
| Param | Type | Required | Description |
|-------|------|----------|-------------|
| `source_name` | string | ✅ | Source entity name |
| `target_name` | string | ✅ | Target entity name |
| `relation` | string | ✅ | Relation type |
| `source_type` | string | ❌ | Source entity type |
| `target_type` | string | ❌ | Target entity type |

### `graph_query`

Query the full graph for an entity.

**Parameters:**
| Param | Type | Required | Description |
|-------|------|----------|-------------|
| `entity_name` | string | ✅ | Entity to explore |

---

## Tool Annotations

Every tool is registered with `@mcp.tool` and carries MCP annotations:

- `title` — human-readable tool title
- `readOnlyHint` — `true` for tools that do not modify stored data
- `destructiveHint` — `true` for tools that delete or overwrite data
- `idempotentHint` — `true` when repeating the call has no additional effect
- `openWorldHint` — always `false` (the server operates on local storage, not open-world external systems)

Annotations are advisory hints for MCP clients (for example to request user confirmation for destructive tools); they are not a security boundary. Review tool permissions in your MCP client.

## Error Semantics

- **Validation errors (`ValidationError`)**: missing/empty required parameters, invalid enum values, malformed JSON fields, control characters/NUL bytes, or values exceeding configured limits (for example `MAX_CONTENT_LENGTH`) are rejected by `validators.py`. The tool call fails with a validation error message describing the invalid parameter.
- **Rate limiting / concurrency**: concurrent tool calls are bounded by a semaphore (`MAX_CONCURRENT_REQUESTS`, default 50). Under sustained load, calls wait for a slot and may fail with a timeout/rate-limit error rather than overloading the server.
- **Operational/status errors**: many mutating tools return a structured dict with a `status` field (for example `{"status": "error", "message": "..."}` or `{"status": "not_found"}`). Agents should always check `status` (and `error` for async tasks) instead of assuming success.
- **Model / embedding errors**: if the embedding model is unavailable (download failed, or `EMBEDDING_LOCAL_ONLY=1` with no cached model), the tool returns an error with guidance on pre-downloading the model.
- **HTTP authentication errors**: when `MCP_AUTH_TOKEN` is set, requests without a valid `Authorization: Bearer <token>` header are rejected at the HTTP layer before reaching tools.
