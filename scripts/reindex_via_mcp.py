#!/usr/bin/env python3
"""通过 MCP 协议调用 memory_tree_reindex，带重试机制。

用法:
    python3 scripts/reindex_via_mcp.py [--url http://127.0.0.1:8765/mcp]

环境变量:
    MCP_URL: MCP HTTP 端点地址（默认 http://127.0.0.1:8765/mcp）
    MCP_AUTH_TOKEN: 可选 Bearer Token；设置后发送 Authorization: Bearer <token>

启动时会像其他脚本一样导入 config 以加载 .env（仓库根/.env、DATA_DIR/.env 等），
因此 .env 中的 MCP_URL / MCP_AUTH_TOKEN 生效；命令行 --url 优先级最高。

P3-⑬ 修复: 使用 httpx 替代 urllib，更好的错误处理和超时控制。
"""
import argparse
import json
import os
import random
import sys
import time
from pathlib import Path

try:
    import httpx
except ImportError:
    print("ERROR: httpx required. Install: pip install httpx", file=sys.stderr)
    sys.exit(1)

ROOT = Path(__file__).resolve().parent.parent
if (ROOT / "config.py").is_file() and str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# 导入 config 触发 .env 加载，使 MCP_URL / MCP_AUTH_TOKEN 生效
import config  # noqa: F401

MAX_RETRIES = 3
BASE_DELAY = 5
DEFAULT_MCP_URL = "http://127.0.0.1:8765/mcp"
# 兼容旧常量名
MCP_URL = DEFAULT_MCP_URL


def _resolve_url(url: str | None = None) -> str:
    """解析 MCP 端点：显式参数 > MCP_URL 环境变量 > 默认值。"""
    return (url or os.getenv("MCP_URL", "").strip() or DEFAULT_MCP_URL).strip()


def _build_headers() -> dict[str, str]:
    """构造请求头；MCP_AUTH_TOKEN 非空时附加 Bearer 认证（不打印 token）。"""
    headers = {"Content-Type": "application/json"}
    token = os.getenv("MCP_AUTH_TOKEN", "").strip()
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def reindex_with_retry(mcp_url: str | None = None):
    url = _resolve_url(mcp_url)
    payload = json.dumps({
        "jsonrpc": "2.0", "id": "reindex",
        "method": "tools/call",
        "params": {"name": "memory_tree_reindex", "arguments": {}}
    }).encode()
    headers = _build_headers()

    for attempt in range(MAX_RETRIES):
        try:
            # P3-⑬ 修复: 使用 httpx 替代 urllib
            with httpx.Client(timeout=300.0) as client:
                resp = client.post(
                    url,
                    content=payload,
                    headers=headers,
                )
                resp.raise_for_status()
                body = resp.text
                # 解析 SSE 格式响应
                for line in body.split("\n"):
                    if line.startswith("data: "):
                        try:
                            msg = json.loads(line[6:])
                            if "result" in msg:
                                print(f"MCP reindex OK: {json.dumps(msg['result'])}", flush=True)
                                return 0
                        except json.JSONDecodeError:
                            pass
                print("MCP reindex: 无结果", flush=True)
                return 0
        except httpx.TimeoutException:
            if attempt < MAX_RETRIES - 1:
                delay = BASE_DELAY * (2 ** attempt) + random.uniform(0, 1)
                print(f"MCP reindex 超时 (尝试 {attempt+1}/{MAX_RETRIES}): 等待 {delay:.1f}s 后重试...",
                      file=sys.stderr, flush=True)
                time.sleep(delay)
            else:
                print("MCP reindex 最终超时", file=sys.stderr, flush=True)
                return 1
        except httpx.ConnectError as e:
            print(f"MCP reindex 连接失败: {e}", file=sys.stderr, flush=True)
            return 1
        except Exception as e:
            if attempt < MAX_RETRIES - 1:
                delay = BASE_DELAY * (2 ** attempt) + random.uniform(0, 1)
                print(f"MCP reindex 失败 (尝试 {attempt+1}/{MAX_RETRIES}): {e}", file=sys.stderr, flush=True)
                print(f"  {delay:.1f}s 后重试...", file=sys.stderr, flush=True)
                time.sleep(delay)
            else:
                print(f"MCP reindex 最终失败: {e}", file=sys.stderr, flush=True)
                return 1
    return 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Trigger memory_tree_reindex via MCP HTTP endpoint"
    )
    parser.add_argument(
        "--url",
        default=None,
        help=f"MCP endpoint URL (default: $MCP_URL or {DEFAULT_MCP_URL})",
    )
    args = parser.parse_args(argv)
    return reindex_with_retry(args.url)


if __name__ == "__main__":
    sys.exit(main())
