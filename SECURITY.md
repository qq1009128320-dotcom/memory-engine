# Security Policy

## Supported Versions

| Version | Supported          |
| ------- | ------------------ |
| 2.3.x   | :white_check_mark: |
| < 2.3   | :x: (upgrade to 2.3.x) |

> Distribution note: the PyPI distribution is `memory-engine-mcp`, and the installed
> console command is `memory-engine`. The name `memory-engine` on PyPI is an unrelated
> third-party package — do not install it expecting this project.

## Reporting a Vulnerability

**Do not open a public issue.** Please email the maintainer privately at
[1009128320@qq.com](mailto:1009128320@qq.com) with:

- Affected version (for example 2.3.0)
- Affected component (HTTP endpoint, stdio mode, a specific tool, script, etc.)
- Steps to reproduce and potential impact
- Any suggested fix, if you have one

We will acknowledge your report as soon as practical and work with you on a
fix. We practice coordinated disclosure — you will be credited after the fix
is released, unless you prefer to remain anonymous. This is a community
open-source project; no formal response-time SLA is offered.

## Security Design

- **No network exposure by default**: HTTP mode binds to `127.0.0.1:8765`
  (`http://127.0.0.1:8765/mcp`). Host/port can be changed with `--host` /
  `--port` or `MCP_SERVER_HOST` / `MCP_SERVER_PORT`.
- **Optional Bearer authentication (HTTP only)**: set `MCP_AUTH_TOKEN` to
  require `Authorization: Bearer <token>` on all HTTP requests. When empty
  (default), authentication is disabled for backward compatibility. Startup
  logs a warning if the server listens on a non-loopback host without a token,
  and also warns if the token is shorter than 32 characters. Use a random token
  of at least 32 characters. The token is not used in stdio mode.
- **stdio transport is local process communication**: `memory-engine --transport stdio`
  (or `MCP_TRANSPORT=stdio`) communicates over stdin/stdout of a locally spawned
  process. It opens no network listener, disables the FastMCP banner, emits only
  MCP protocol messages on stdout, writes logs to stderr, and does not use
  `MCP_AUTH_TOKEN`.
- **Local-first data handling**: the MCP server only reads/writes local
  SQLite/FAISS files and does not call external LLM APIs. The first-time
  embedding model download contacts Hugging Face unless disabled with
  `EMBEDDING_LOCAL_ONLY=1` (see [PRIVACY.md](PRIVACY.md)).
- **Input validation**: MCP tool parameters are validated via `validators.py`.
- **SQL injection protection**: All queries use parameterized statements.
- **Log sanitization**: API keys and secrets are automatically redacted via
  `log_utils.py`.
- **Single instance lock**: PID file prevents concurrent server access in HTTP
  mode (`DISABLE_PID_LOCK=1` or stdio mode disables it).
- **Rate limiting**: `BoundedSemaphore` (default `MAX_CONCURRENT_REQUESTS=50`)
  for request concurrency control.
- **Tool annotations**: MCP tools publish `title`, `readOnlyHint`,
  `destructiveHint`, `idempotentHint`, and `openWorldHint=false` hints to help
  clients present and gate tool calls. Annotations are advisory hints, not a
  security boundary; review tool permissions in your MCP client.

## Dependency Security

Dependency version ranges are declared in `pyproject.toml` (and
`requirements.txt`); the authoritative latest ranges are always in
`pyproject.toml`. As of v2.3.0 the declared ranges are:

- `fastmcp>=4.0,<5`
- `uvicorn>=0.35,<1`
- `faiss-cpu>=1.8,<2`
- `sentence-transformers>=3.0,<7`
- `numpy>=1.26,<3`
- `cachetools>=5.3,<9`
- `huggingface-hub>=0.25,<3`
- `httpx>=0.28.1,<1`
- `python-dotenv>=1,<2`
- `psutil>=5.9,<8`

Automated dependency hygiene is best-effort:

- Repo configuration includes Dependabot (`.github/dependabot.yml`) for weekly
  update checks on Python and GitHub Actions dependencies.
- CI (`.github/workflows/ci.yml`) includes a `security` job that runs
  `pip-audit` against `requirements.txt`; any reported known vulnerability
  makes `pip-audit` exit non-zero and fails the job.

These automated checks are not a guarantee and do not constitute an SLA. Users
running Memory Engine in sensitive environments should also run their own
dependency scanning and apply updates promptly.
