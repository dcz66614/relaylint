"""Minimal real-SDK MCP client example (R1-01).

Runs initialize -> tools/list -> check -> compile -> inspect -> read
against a real RelayLint stdio server process. Requires the official
``mcp`` package (``mcp==1.29.0``) in the python that runs this script.

Usage (from repo/):
    RELAYLINT_MCP_PYTHON=<venv>/bin/python PYTHONPATH=src \\
        <venv>/bin/python examples/mcp/client.py --root examples/mcp
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SRC = REPO / "src"


async def main(root: Path) -> dict:
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "relaylint", "serve", "--root", str(root)],
        env={**os.environ, "PYTHONPATH": str(SRC)})
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = [t.name for t in (await session.list_tools()).tools]
            checked = await session.call_tool(
                "relaylint_check", {"contract_path": "task.json"})
            compiled = await session.call_tool(
                "relaylint_compile",
                {"contract_path": "task.json", "role": "worker", "budget_bytes": 16384})
            pack = compiled.structuredContent or json.loads(compiled.content[0].text)
            inspected = await session.call_tool(
                "relaylint_inspect", {"contract_path": "task.json", "role": "worker"})
            sliced = await session.call_tool(
                "relaylint_read", {"contract_path": "task.json", "role": "worker",
                                   "item_id": "pub", "offset": 0, "max_bytes": 8})
            return {
                "tools": sorted(tools),
                "check": checked.structuredContent or json.loads(checked.content[0].text),
                "compile_context_bytes": pack["receipt"]["context_bytes"],
                "inspect_items": [i["id"] for i in (
                    inspected.structuredContent or
                    json.loads(inspected.content[0].text))["items"]],
                "read": sliced.structuredContent or json.loads(sliced.content[0].text),
            }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=str(Path(__file__).resolve().parent))
    args = parser.parse_args()
    print(json.dumps(asyncio.run(main(Path(args.root))), ensure_ascii=False, indent=2))
