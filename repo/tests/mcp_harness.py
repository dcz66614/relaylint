"""Shared helpers for real official-MCP-SDK stdio tests (R1-01).

The SDK lives in an isolated venv because the system python has no ``mcp``
package. The venv python is selected with RELAYLINT_MCP_PYTHON (default:
sys.executable). Tests SKIP (never pass) when no usable SDK python is found;
they never fall back to a hand-written JSON-RPC imitation of MCP.
"""
from __future__ import annotations

import asyncio
import importlib.metadata
import json
import os
import subprocess
import sys
from contextlib import asynccontextmanager
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SRC = REPO / "src"


def mcp_python() -> str:
    return os.environ.get("RELAYLINT_MCP_PYTHON", sys.executable)


_SDK_CACHE: dict = {}


def sdk_available() -> tuple[bool, str]:
    """Return (available, reason) for the selected MCP python."""
    python = mcp_python()
    if "result" in _SDK_CACHE:
        return _SDK_CACHE["result"]
    try:
        proc = subprocess.run(
            [python, "-c", "import mcp; print(mcp.__file__)"],
            capture_output=True, text=True, encoding="utf-8", timeout=30)
    except Exception as exc:  # noqa: BLE001 - discovery failure is a skip reason
        result = (False, f"cannot run SDK python {python}: {exc}")
        _SDK_CACHE["result"] = result
        return result
    if proc.returncode != 0:
        result = (False, f"mcp SDK not importable under {python}: "
                         f"{proc.stderr.strip()[-300:]}")
    else:
        try:
            version = importlib.metadata.version("mcp")
        except Exception:
            version = "unknown"
        result = (True, f"mcp SDK importable under {python} ({proc.stdout.strip()})")
        _SDK_CACHE["version"] = version
    _SDK_CACHE["result"] = result
    return result


def sdk_version() -> str:
    sdk_available()
    return _SDK_CACHE.get("version", "unknown")


def server_command(root: Path) -> list[str]:
    return [mcp_python(), "-m", "relaylint", "serve", "--root", str(root)]


def server_params(root: Path):
    from mcp import StdioServerParameters
    env = {**os.environ, "PYTHONPATH": str(SRC)}
    return StdioServerParameters(command=mcp_python(),
                                 args=["-m", "relaylint", "serve", "--root", str(root)],
                                 env=env)


@asynccontextmanager
async def open_session(root: Path):
    """Yield an initialised real ClientSession against a real server process."""
    from mcp import ClientSession
    from mcp.client.stdio import stdio_client
    async with stdio_client(server_params(root)) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            yield session


def result_json(result):
    """Structured content if present, else the single JSON text payload."""
    structured = getattr(result, "structuredContent", None)
    if structured is not None:
        return structured
    parts = getattr(result, "content", []) or []
    if len(parts) == 1 and getattr(parts[0], "type", None) == "text":
        return json.loads(parts[0].text)
    raise AssertionError(f"unexpected tool result shape: {result!r}")


def result_is_error(result) -> bool:
    return bool(getattr(result, "isError", False))


async def wait_for_exit(proc, timeout: float = 10.0) -> int | None:
    try:
        return await asyncio.wait_for(proc.wait(), timeout)
    except asyncio.TimeoutError:
        proc.kill()
        return await proc.wait()
