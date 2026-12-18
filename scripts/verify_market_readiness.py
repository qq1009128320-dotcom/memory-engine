#!/usr/bin/env python3
"""Local market-readiness verification for Memory Engine.

Runs repeatable, offline checks that serve as local upload/review evidence:
1. Client configs: examples/clients/*.json, root MCP configs, DSH YAML samples.
2. Skill packages: temp-dir build, archive names/entries, frontmatter, Trae parity.
3. Optional stdio MCP smoke test: exit code, pure JSON-RPC stdout, 24 tools.

No repository files are written; temporary directories are auto-cleaned.

Usage:
    python scripts/verify_market_readiness.py
    python scripts/verify_market_readiness.py --skip-stdio
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import queue
import re
import subprocess
import sys
import tempfile
import threading
import time
import types
import zipfile
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import TextIO

try:
    import yaml
except ImportError:
    print(
        "ERROR: PyYAML is required to validate examples/clients/*.yaml. "
        "Install it with: pip install PyYAML (or pip install -r requirements-dev.txt)",
        file=sys.stderr,
    )
    raise SystemExit(2) from None

ROOT = Path(__file__).resolve().parents[1]

SECTION_CLIENTS = "clients"
SECTION_SKILLS = "skills"
SECTION_STDIO = "stdio"

MIN_CLIENT_JSON_EXAMPLES = 7
SKILL_PLATFORMS = ("workbuddy", "trae", "qoder")

MCP_PROTOCOL_VERSION = "2025-06-18"
EXPECTED_TOOL_COUNT = 24
REQUIRED_TOOL_NAMES = (
    "memory_stats",
    "memory_health",
    "memory_search",
    "memory_tree_ingest",
)
STDIO_TIMEOUT_SECONDS = 120

STATUS_PASS = "PASS"
STATUS_FAIL = "FAIL"
STATUS_SKIP = "SKIP"


class CheckFailure(Exception):
    """Raised when a single readiness check fails."""


def _rel(path: Path) -> str:
    """Return a stable POSIX-style path relative to the repository root if possible."""
    try:
        return path.relative_to(ROOT).as_posix()
    except ValueError:
        return path.as_posix()


class Reporter:
    """Collects and prints sectioned PASS/FAIL/SKIP results."""

    def __init__(self) -> None:
        self.passed = 0
        self.failed = 0
        self.skipped = 0
        self._failures: list[str] = []

    def section(self, title: str) -> None:
        print()
        print(f"== {title} ==")

    def record(self, section: str, name: str, status: str, detail: str = "") -> None:
        if status == STATUS_PASS:
            self.passed += 1
        elif status == STATUS_FAIL:
            self.failed += 1
            single_line = " ".join(detail.split())
            suffix = f" - {single_line}" if single_line else ""
            self._failures.append(f"[{section}] {name}{suffix}")
        else:
            self.skipped += 1
        suffix = f" - {detail}" if detail else ""
        print(f"  {status:<4} {name}{suffix}")

    def print_summary(self) -> bool:
        print()
        print("== Summary ==")
        print(f"PASS: {self.passed}  FAIL: {self.failed}  SKIP: {self.skipped}")
        if self.failed:
            print("Failed checks:")
            for failure in self._failures:
                print(f"  - {failure}")
            print(f"MARKET READINESS VERIFICATION FAILED ({self.failed} failed)")
            return False
        print("ALL CHECKS PASSED")
        return True


def _run_check(
    reporter: Reporter, section: str, name: str, func: Callable[[], str | None]
) -> None:
    """Run one check function, recording PASS with its detail or FAIL with the error."""
    try:
        detail = func()
    except Exception as exc:
        reporter.record(section, name, STATUS_FAIL, str(exc) or type(exc).__name__)
    else:
        reporter.record(section, name, STATUS_PASS, detail or "")


def _configure_console() -> None:
    """Keep console output resilient to non-ASCII diagnostics on Windows consoles."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(errors="replace")
        except (AttributeError, OSError, ValueError):
            pass


# ---------------------------------------------------------------------------
# 1. Client configuration checks
# ---------------------------------------------------------------------------


def _validate_mcp_json(path: Path) -> str:
    """Validate an MCP client JSON config contains mcpServers.memory-engine with url or command+args."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise CheckFailure(f"{_rel(path)}: invalid JSON: {exc}") from exc
    if not isinstance(data, dict):
        raise CheckFailure(f"{_rel(path)}: top-level JSON must be an object")
    servers = data.get("mcpServers")
    if not isinstance(servers, dict):
        raise CheckFailure(f"{_rel(path)}: missing 'mcpServers' object")
    entry = servers.get("memory-engine")
    if not isinstance(entry, dict):
        raise CheckFailure(f"{_rel(path)}: missing 'mcpServers.memory-engine' object")

    url = entry.get("url")
    command = entry.get("command")
    args = entry.get("args")
    has_url = isinstance(url, str) and bool(url.strip())
    has_command = (
        isinstance(command, str) and bool(command.strip()) and isinstance(args, list)
    )
    if not (has_url or has_command):
        raise CheckFailure(
            f"{_rel(path)}: 'memory-engine' entry must define url or command+args"
        )
    if has_url:
        return f"url={url.strip()}"
    return f"command={command.strip()} args={len(args)}"


def _validate_dsh_yaml(path: Path) -> str:
    """Validate a DeepSeek Harness cordis patch YAML sample (top-level list with insert)."""
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, yaml.YAMLError) as exc:
        raise CheckFailure(f"{_rel(path)}: invalid YAML: {exc}") from exc
    if not isinstance(data, list):
        raise CheckFailure(
            f"{_rel(path)}: top-level YAML must be a list, got {type(data).__name__}"
        )

    insert_lists: list[list] = []
    for item in data:
        if isinstance(item, dict) and "insert" in item:
            insert = item["insert"]
            if not isinstance(insert, list) or not insert:
                raise CheckFailure(f"{_rel(path)}: 'insert' must be a non-empty list")
            if not all(isinstance(entry, dict) for entry in insert):
                raise CheckFailure(f"{_rel(path)}: 'insert' entries must be mappings")
            insert_lists.append(insert)
    if not insert_lists:
        raise CheckFailure(f"{_rel(path)}: top-level list must contain an 'insert' mapping")
    entry_count = sum(len(insert) for insert in insert_lists)
    return f"{len(insert_lists)} insert block(s), {entry_count} entry(ies)"


def run_client_checks(reporter: Reporter) -> None:
    reporter.section("Client Configurations")
    clients_dir = ROOT / "examples" / "clients"
    json_files = sorted(clients_dir.glob("*.json")) if clients_dir.is_dir() else []

    if len(json_files) >= MIN_CLIENT_JSON_EXAMPLES:
        reporter.record(
            SECTION_CLIENTS,
            "examples/clients/*.json count",
            STATUS_PASS,
            f"{len(json_files)} >= {MIN_CLIENT_JSON_EXAMPLES}",
        )
    else:
        reporter.record(
            SECTION_CLIENTS,
            "examples/clients/*.json count",
            STATUS_FAIL,
            f"found {len(json_files)}, need at least {MIN_CLIENT_JSON_EXAMPLES}",
        )

    for path in json_files:
        _run_check(
            reporter,
            SECTION_CLIENTS,
            _rel(path),
            lambda p=path: _validate_mcp_json(p),
        )

    for path in (ROOT / ".mcp.json", ROOT / ".trae" / "mcp.json"):
        if not path.is_file():
            reporter.record(SECTION_CLIENTS, _rel(path), STATUS_FAIL, "required file is missing")
        else:
            _run_check(
                reporter,
                SECTION_CLIENTS,
                _rel(path),
                lambda p=path: _validate_mcp_json(p),
            )

    optional_configs = (
        ROOT / ".workbuddy" / "mcp.json",
        ROOT / ".kimi-code" / "mcp.json",
        ROOT / ".qwen" / "settings.json",
    )
    for path in optional_configs:
        if not path.is_file():
            reporter.record(SECTION_CLIENTS, _rel(path), STATUS_SKIP, "not present")
        else:
            _run_check(
                reporter,
                SECTION_CLIENTS,
                _rel(path),
                lambda p=path: _validate_mcp_json(p),
            )

    for yaml_path in (
        clients_dir / "deepseek-harness.yaml",
        clients_dir / "deepseek-harness-http.yaml",
    ):
        if not yaml_path.is_file():
            reporter.record(SECTION_CLIENTS, _rel(yaml_path), STATUS_FAIL, "required file is missing")
        else:
            _run_check(
                reporter,
                SECTION_CLIENTS,
                _rel(yaml_path),
                lambda p=yaml_path: _validate_dsh_yaml(p),
            )


# ---------------------------------------------------------------------------
# 2. Skill package build and validation
# ---------------------------------------------------------------------------


def _load_toml_parser() -> types.ModuleType | None:
    """Return tomllib (3.11+) or tomli (3.10), or None when neither is installed."""
    try:
        import tomllib
    except ModuleNotFoundError:
        try:
            import tomli
        except ModuleNotFoundError:
            return None
        return tomli
    return tomllib


def _read_pyproject_version() -> str:
    pyproject = ROOT / "pyproject.toml"
    try:
        text = pyproject.read_text(encoding="utf-8")
    except OSError as exc:
        raise CheckFailure(f"cannot read {_rel(pyproject)}: {exc}") from exc

    parser = _load_toml_parser()
    if parser is not None:
        try:
            data = parser.loads(text)
        except Exception as exc:
            raise CheckFailure(f"cannot parse {_rel(pyproject)}: {exc}") from exc
        project = data.get("project") if isinstance(data, dict) else None
        version = project.get("version") if isinstance(project, dict) else None
        if not isinstance(version, str) or not version.strip():
            raise CheckFailure(f"{_rel(pyproject)}: missing [project].version")
        return version.strip()

    # Last-resort fallback for Python 3.10 without tomli installed.
    match = re.search(r'(?m)^version\s*=\s*"([^"]+)"\s*$', text)
    if not match:
        raise CheckFailure(f"{_rel(pyproject)}: cannot parse version")
    return match.group(1)


def _load_package_skills_module() -> types.ModuleType:
    script_path = ROOT / "scripts" / "package_skills.py"
    if not script_path.is_file():
        raise CheckFailure(f"missing script: {_rel(script_path)}")
    spec = importlib.util.spec_from_file_location("package_skills", script_path)
    if spec is None or spec.loader is None:
        raise CheckFailure(f"cannot create import spec for {_rel(script_path)}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    try:
        spec.loader.exec_module(module)
    except Exception:
        sys.modules.pop(spec.name, None)
        raise
    return module


def _validate_archive_names(built: list[Path], version: str) -> str:
    expected = [f"memory-engine-{p}-skill-{version}.zip" for p in SKILL_PLATFORMS]
    actual = sorted(path.name for path in built)
    if actual != sorted(expected):
        raise CheckFailure(f"expected {sorted(expected)}, got {actual}")
    return ", ".join(expected)


def _validate_skill_zip(
    package_skills: types.ModuleType, platform: str, version: str, zip_dir: Path
) -> str:
    filename = f"memory-engine-{platform}-skill-{version}.zip"
    zip_path = zip_dir / filename
    if not zip_path.is_file():
        raise CheckFailure(f"missing archive {filename}")

    entry_paths = getattr(package_skills, "ZIP_ENTRY_PATHS", None)
    expected_entry = entry_paths.get(platform) if isinstance(entry_paths, dict) else None
    if not isinstance(expected_entry, str) or not expected_entry:
        raise CheckFailure(f"package_skills.ZIP_ENTRY_PATHS has no entry for {platform!r}")

    try:
        with zipfile.ZipFile(zip_path) as zf:
            names = zf.namelist()
            if names != [expected_entry]:
                raise CheckFailure(
                    f"{filename}: zip entries {names!r} != expected {[expected_entry]!r}"
                )
            raw = zf.read(expected_entry)
    except CheckFailure:
        raise
    except (OSError, zipfile.BadZipFile, KeyError) as exc:
        raise CheckFailure(f"{filename}: cannot read archive: {exc}") from exc

    try:
        text = raw.decode("utf-8")
        frontmatter, _body = package_skills.parse_frontmatter(text)
        package_skills.validate_frontmatter(platform, frontmatter)
    except (UnicodeDecodeError, ValueError) as exc:
        raise CheckFailure(f"{filename}: invalid SKILL.md: {exc}") from exc

    name = frontmatter.get("name", "?")
    fm_version = frontmatter.get("version", "n/a")
    return f"entry={expected_entry}, name={name}, version={fm_version}"


def _validate_trae_skill_parity() -> str:
    repo_copy = ROOT / ".trae" / "skills" / "memory-engine" / "SKILL.md"
    platform_src = ROOT / "platforms" / "skills" / "memory-engine" / "trae" / "SKILL.md"
    if not repo_copy.is_file():
        raise CheckFailure(f"missing {_rel(repo_copy)}")
    if not platform_src.is_file():
        raise CheckFailure(f"missing {_rel(platform_src)}")
    if repo_copy.read_text(encoding="utf-8") != platform_src.read_text(encoding="utf-8"):
        raise CheckFailure(f"{_rel(repo_copy)} differs from {_rel(platform_src)}")
    return f"{_rel(repo_copy)} == {_rel(platform_src)}"


def run_skill_checks(reporter: Reporter) -> str | None:
    reporter.section("Skill Packages")
    version: str | None = None
    try:
        version = _read_pyproject_version()
    except Exception as exc:
        reporter.record(
            SECTION_SKILLS, "read pyproject.toml version", STATUS_FAIL, str(exc)
        )
    else:
        reporter.record(SECTION_SKILLS, "read pyproject.toml version", STATUS_PASS, version)

    try:
        package_skills = _load_package_skills_module()
    except Exception as exc:
        reporter.record(
            SECTION_SKILLS, "import scripts/package_skills.py", STATUS_FAIL, str(exc)
        )
        return version
    reporter.record(SECTION_SKILLS, "import scripts/package_skills.py", STATUS_PASS)

    if version is None:
        reporter.record(
            SECTION_SKILLS,
            "skill package checks",
            STATUS_SKIP,
            "pyproject version unavailable",
        )
    else:
        with tempfile.TemporaryDirectory(
            prefix="memory-engine-skill-check-", ignore_cleanup_errors=True
        ) as tmp:
            tmp_dir = Path(tmp)
            try:
                built = list(package_skills.build_skill_zips(tmp_dir))
            except Exception as exc:
                reporter.record(
                    SECTION_SKILLS, "build skill packages in temp dir", STATUS_FAIL, str(exc)
                )
                reporter.record(
                    SECTION_SKILLS, "skill archive checks", STATUS_SKIP, "build failed"
                )
            else:
                reporter.record(
                    SECTION_SKILLS,
                    "build skill packages in temp dir",
                    STATUS_PASS,
                    f"{len(built)} archive(s)",
                )
                _run_check(
                    reporter,
                    SECTION_SKILLS,
                    f"archive names match version {version}",
                    lambda: _validate_archive_names(built, version),
                )
                for platform in SKILL_PLATFORMS:
                    _run_check(
                        reporter,
                        SECTION_SKILLS,
                        f"{platform} skill archive",
                        lambda p=platform: _validate_skill_zip(
                            package_skills, p, version, tmp_dir
                        ),
                    )

    _run_check(
        reporter, SECTION_SKILLS, "trae SKILL.md parity", _validate_trae_skill_parity
    )
    return version


# ---------------------------------------------------------------------------
# 3. Stdio MCP smoke test
# ---------------------------------------------------------------------------


def _build_stdio_env(memory_home: str) -> dict[str, str]:
    env = os.environ.copy()
    env["MEMORY_HOME"] = memory_home
    env["DEEPSEEK_API_KEY"] = "test-key"
    env["SKIP_API_KEY_CHECK"] = "1"
    env.pop("MCP_TRANSPORT", None)
    pythonpath_parts = [str(ROOT)]
    # 仅在当前解释器找不到 faiss 时回退到测试 stub，与 tests/conftest.py 保持一致
    if importlib.util.find_spec("faiss") is None:
        pythonpath_parts.append(str(ROOT / "tests" / "_stubs"))
    existing_pythonpath = env.get("PYTHONPATH")
    if existing_pythonpath:
        pythonpath_parts.append(existing_pythonpath)
    env["PYTHONPATH"] = os.pathsep.join(pythonpath_parts)
    env["PYTHONUTF8"] = "1"
    return env


def _initialize_request() -> dict:
    return {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": MCP_PROTOCOL_VERSION,
            "capabilities": {},
            "clientInfo": {"name": "market-readiness-check", "version": "0.0.1"},
        },
    }


def _initialized_notification() -> dict:
    return {"jsonrpc": "2.0", "method": "notifications/initialized"}


def _tools_list_request() -> dict:
    return {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}}


def _parse_jsonrpc_line(line: str, line_number: int) -> tuple[dict | None, str | None]:
    try:
        parsed = json.loads(line)
    except json.JSONDecodeError as exc:
        return None, f"line {line_number}: {exc} ({line[:80]!r})"
    if isinstance(parsed, dict):
        return parsed, None
    return None, f"line {line_number}: expected JSON object, got {type(parsed).__name__}"


@dataclass
class StdioSessionResult:
    """Outcome of a sequential stdio MCP smoke session."""

    returncode: int | None
    stderr: str
    messages: list[dict]
    parse_errors: list[str]
    init_response: dict | None
    tools_response: dict | None
    timed_out: bool


class _StdioSession:
    """Read stdout/stderr in background threads and track JSON-RPC responses."""

    def __init__(self, proc: subprocess.Popen[str]) -> None:
        if proc.stdout is None or proc.stderr is None:
            raise RuntimeError("stdio pipes were not created")
        self.proc = proc
        self.messages: list[dict] = []
        self.parse_errors: list[str] = []
        self.responses: dict[object, dict] = {}
        self._stderr_chunks: list[str] = []
        self._line_queue: queue.Queue[str | None] = queue.Queue()
        self._line_number = 0
        self._eof = False
        self._stdout_stream: TextIO = proc.stdout
        self._stderr_stream: TextIO = proc.stderr
        self._stdout_thread = threading.Thread(
            target=self._read_stdout, name="stdio-stdout-reader", daemon=True
        )
        self._stderr_thread = threading.Thread(
            target=self._read_stderr, name="stdio-stderr-reader", daemon=True
        )

    def start(self) -> None:
        self._stdout_thread.start()
        self._stderr_thread.start()

    def _read_stdout(self) -> None:
        try:
            for line in iter(self._stdout_stream.readline, ""):
                self._line_queue.put(line)
        except (OSError, ValueError):
            pass
        finally:
            self._line_queue.put(None)

    def _read_stderr(self) -> None:
        try:
            for line in iter(self._stderr_stream.readline, ""):
                self._stderr_chunks.append(line)
        except (OSError, ValueError):
            pass

    def stderr_text(self) -> str:
        return "".join(self._stderr_chunks)

    def _consume_line(self, line: str) -> None:
        if not line.strip():
            return
        self._line_number += 1
        message, error = _parse_jsonrpc_line(line, self._line_number)
        if error is not None:
            self.parse_errors.append(error)
            return
        if message is None:
            return
        self.messages.append(message)
        if "id" in message:
            try:
                self.responses[message["id"]] = message
            except TypeError:
                self.parse_errors.append(
                    f"line {self._line_number}: unhashable JSON-RPC id {message['id']!r}"
                )

    def send(self, message: dict) -> None:
        if self.proc.stdin is None:
            raise CheckFailure("stdio server stdin is unavailable")
        line = json.dumps(message, separators=(",", ":")) + "\n"
        self.proc.stdin.write(line)
        self.proc.stdin.flush()

    def wait_for_response(self, request_id: int, deadline: float) -> str:
        if request_id in self.responses:
            return "response"
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                return "timeout"
            try:
                item = self._line_queue.get(timeout=remaining)
            except queue.Empty:
                return "timeout"
            if item is None:
                self._eof = True
                return "response" if request_id in self.responses else "eof"
            self._consume_line(item)
            if request_id in self.responses:
                return "response"

    def close_stdin(self) -> None:
        stream = self.proc.stdin
        if stream is None or stream.closed:
            return
        try:
            stream.close()
        except OSError:
            pass

    def finish(self, timeout: float = 5.0) -> None:
        deadline = time.monotonic() + timeout
        while not self._eof:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                break
            try:
                item = self._line_queue.get(timeout=remaining)
            except queue.Empty:
                break
            if item is None:
                self._eof = True
                break
            self._consume_line(item)
        self._stdout_thread.join(timeout=timeout)
        self._stderr_thread.join(timeout=timeout)
        self._close_streams()

    def _close_streams(self) -> None:
        for stream in (self.proc.stdin, self.proc.stdout, self.proc.stderr):
            if stream is None or stream.closed:
                continue
            try:
                stream.close()
            except OSError:
                pass


def _terminate_process(proc: subprocess.Popen[str]) -> None:
    stream = proc.stdin
    if stream is not None and not stream.closed:
        try:
            stream.close()
        except OSError:
            pass
    if proc.poll() is not None:
        return
    try:
        proc.terminate()
        proc.wait(timeout=5)
    except (OSError, subprocess.TimeoutExpired):
        try:
            proc.kill()
            proc.wait(timeout=5)
        except (OSError, subprocess.TimeoutExpired):
            pass


def _run_stdio_server() -> StdioSessionResult:
    """Launch memory_server.py over stdio and exchange JSON-RPC requests sequentially."""
    with tempfile.TemporaryDirectory(
        prefix="memory-engine-stdio-smoke-", ignore_cleanup_errors=True
    ) as memory_home:
        env = _build_stdio_env(memory_home)
        command = [sys.executable, str(ROOT / "memory_server.py"), "--transport", "stdio"]
        proc = subprocess.Popen(
            command,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=env,
            cwd=str(ROOT),
        )
        session = _StdioSession(proc)
        session.start()
        timed_out = False
        init_state = "not_sent"
        tools_state = "skipped"
        try:
            deadline = time.monotonic() + STDIO_TIMEOUT_SECONDS
            try:
                session.send(_initialize_request())
                init_state = session.wait_for_response(1, deadline)
                if init_state == "response":
                    session.send(_initialized_notification())
                    session.send(_tools_list_request())
                    tools_state = session.wait_for_response(2, deadline)
            except (BrokenPipeError, OSError) as exc:
                session.parse_errors.append(f"stdio write failed: {exc}")
            timed_out = "timeout" in (init_state, tools_state)

            if not timed_out:
                session.close_stdin()
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    timed_out = True
                else:
                    try:
                        proc.wait(timeout=remaining)
                    except subprocess.TimeoutExpired:
                        timed_out = True
            if timed_out or proc.poll() is None:
                _terminate_process(proc)
            session.finish()
            return StdioSessionResult(
                returncode=proc.returncode,
                stderr=session.stderr_text(),
                messages=list(session.messages),
                parse_errors=list(session.parse_errors),
                init_response=session.responses.get(1),
                tools_response=session.responses.get(2),
                timed_out=timed_out,
            )
        except Exception:
            session.close_stdin()
            if proc.poll() is None:
                _terminate_process(proc)
            session.finish()
            raise


def _print_stderr_tail(stderr: str, max_lines: int = 30, max_chars: int = 4000) -> None:
    lines = [line for line in stderr.splitlines() if line.strip()]
    if not lines:
        print("    stderr: (empty)")
        return
    tail = "\n".join(lines[-max_lines:])
    if len(tail) > max_chars:
        tail = tail[-max_chars:]
    print("    --- stderr tail ---")
    for line in tail.splitlines():
        print(f"    | {line}")


def run_stdio_checks(
    reporter: Reporter, expected_version: str | None, skip: bool
) -> None:
    reporter.section("Stdio MCP Smoke Test")
    if skip:
        reporter.record(SECTION_STDIO, "stdio MCP smoke test", STATUS_SKIP, "--skip-stdio")
        return

    try:
        session_result = _run_stdio_server()
    except Exception as exc:
        reporter.record(SECTION_STDIO, "launch stdio server", STATUS_FAIL, str(exc))
        return

    if session_result.timed_out:
        reporter.record(
            SECTION_STDIO,
            "stdio session completes within timeout",
            STATUS_FAIL,
            f"timed out after {STDIO_TIMEOUT_SECONDS}s",
        )
        _print_stderr_tail(session_result.stderr)
        return

    had_failure = False

    if session_result.returncode == 0:
        reporter.record(SECTION_STDIO, "process exit code", STATUS_PASS, "0")
    else:
        had_failure = True
        reporter.record(
            SECTION_STDIO,
            "process exit code",
            STATUS_FAIL,
            f"expected 0, got {session_result.returncode}",
        )

    messages, parse_errors = session_result.messages, session_result.parse_errors
    if parse_errors:
        had_failure = True
        reporter.record(
            SECTION_STDIO,
            "stdout is pure JSON-RPC",
            STATUS_FAIL,
            "; ".join(parse_errors[:3]),
        )
    else:
        reporter.record(
            SECTION_STDIO,
            "stdout is pure JSON-RPC",
            STATUS_PASS,
            f"{len(messages)} message(s)",
        )

    init_response = session_result.init_response
    if init_response is None:
        had_failure = True
        reporter.record(
            SECTION_STDIO,
            "initialize serverInfo.version",
            STATUS_FAIL,
            "missing JSON-RPC response with id=1",
        )
    elif expected_version is None:
        reporter.record(
            SECTION_STDIO,
            "initialize serverInfo.version",
            STATUS_SKIP,
            "pyproject version unavailable",
        )
    else:
        result = init_response.get("result")
        server_info = result.get("serverInfo") if isinstance(result, dict) else None
        actual_version = server_info.get("version") if isinstance(server_info, dict) else None
        if actual_version == expected_version:
            reporter.record(
                SECTION_STDIO,
                "initialize serverInfo.version",
                STATUS_PASS,
                actual_version,
            )
        else:
            had_failure = True
            detail = f"expected {expected_version!r}, got {actual_version!r}"
            if "error" in init_response:
                detail += f", error={init_response['error']!r}"
            reporter.record(
                SECTION_STDIO, "initialize serverInfo.version", STATUS_FAIL, detail
            )

    tools_response = session_result.tools_response
    if tools_response is None:
        had_failure = True
        reporter.record(
            SECTION_STDIO,
            "tools/list contents",
            STATUS_FAIL,
            "missing JSON-RPC response with id=2",
        )
    else:
        result = tools_response.get("result")
        tools = result.get("tools") if isinstance(result, dict) else None
        if not isinstance(tools, list):
            had_failure = True
            detail = "response has no result.tools list"
            if "error" in tools_response:
                detail += f", error={tools_response['error']!r}"
            reporter.record(SECTION_STDIO, "tools/list contents", STATUS_FAIL, detail)
        else:
            problems: list[str] = []
            if len(tools) != EXPECTED_TOOL_COUNT:
                problems.append(f"expected {EXPECTED_TOOL_COUNT} tools, got {len(tools)}")
            names: list[str] = []
            for tool in tools:
                if isinstance(tool, dict) and isinstance(tool.get("name"), str):
                    names.append(tool["name"])
            if len(names) != len(tools):
                problems.append("some tools are missing a string 'name'")
            duplicates = sorted({name for name in names if names.count(name) > 1})
            if duplicates:
                problems.append(f"duplicate tool names: {duplicates}")
            missing_required = [name for name in REQUIRED_TOOL_NAMES if name not in names]
            if missing_required:
                problems.append(f"missing required tools: {missing_required}")
            if problems:
                had_failure = True
                reporter.record(
                    SECTION_STDIO, "tools/list contents", STATUS_FAIL, "; ".join(problems)
                )
            else:
                reporter.record(
                    SECTION_STDIO,
                    "tools/list contents",
                    STATUS_PASS,
                    f"{len(tools)} unique tools incl. {', '.join(REQUIRED_TOOL_NAMES)}",
                )

    if had_failure:
        _print_stderr_tail(session_result.stderr)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="verify_market_readiness.py",
        description=(
            "Run repeatable local market-readiness verification: client configs, "
            "skill package builds, and the stdio MCP smoke test. "
            "Temporary files are created outside the repository and cleaned up; "
            "no repository files are modified."
        ),
    )
    parser.add_argument(
        "--skip-stdio",
        action="store_true",
        help="Skip the stdio MCP smoke test (config and skill package checks still run).",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    _configure_console()
    args = parse_args(argv)
    reporter = Reporter()
    print("== Memory Engine Market Readiness Verification ==")
    print(f"Repository root: {ROOT}")
    if args.skip_stdio:
        print("Mode: --skip-stdio (stdio smoke test disabled)")

    run_client_checks(reporter)
    expected_version = run_skill_checks(reporter)
    run_stdio_checks(reporter, expected_version, skip=args.skip_stdio)
    return 0 if reporter.print_summary() else 1


if __name__ == "__main__":
    raise SystemExit(main())
