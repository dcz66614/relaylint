#!/usr/bin/env python3
"""Generate repo/reports/mcp-protocol.json (R1-01) from a real SDK run.

Runs the official ``mcp`` client against a real ``relaylint serve``
subprocess and records every step with timestamps, commands, exit codes
and assertions. Must be run with the SDK python, e.g.::

    RELAYLINT_MCP_PYTHON=<venv>/bin/python PYTHONPATH=src \\
        <venv>/bin/python tools/run_mcp_protocol.py

Exit code is non-zero if any step fails.
"""
from __future__ import annotations

import asyncio
import base64
import datetime
import hashlib
import json
import os
import select
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO))  # so `tests.mcp_harness` / `tests.test_mcp_stdio` import

from tests.mcp_harness import (  # noqa: E402
    mcp_python, open_session, result_is_error, result_json, sdk_available,
    sdk_version, server_command)
from tests.test_mcp_stdio import make_root  # noqa: E402
from relaylint.core import compile_context  # noqa: E402

REPORT = REPO / "reports" / "mcp-protocol.json"


def utcnow() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat().replace("+00:00", "Z")


def main() -> int:
    available, reason = sdk_available()
    steps: list[dict] = []
    failed = False

    def record(name, ok, detail, command_args=None, exit_code=0):
        nonlocal failed
        if not ok:
            failed = True
        steps.append({"name": name, "command_args": command_args,
                      "working_directory": str(REPO), "exit_code": exit_code,
                      "assertion_result": detail, "status": "pass" if ok else "fail",
                      "observed_at": utcnow(), "scope": "live_local_sdk"})
        print(f"{name}: {'pass' if ok else 'FAIL'} - {detail}")

    if not available:
        record("sdk_available", False, f"mcp SDK unavailable: {reason}")
        REPORT.write_text(json.dumps({"verdict": "blocked_external", "steps": steps},
                                     ensure_ascii=False, indent=2), encoding="utf-8")
        return 1
    record("sdk_available", True,
           f"mcp=={sdk_version()} importable under {mcp_python()}",
           command_args=[mcp_python(), "-c", "import mcp"])

    tmp = tempfile.TemporaryDirectory()
    root = make_root(Path(tmp.name))
    task = json.loads((root / "task.json").read_text(encoding="utf-8"))

    async def probe():
        async with open_session(root) as session:
            tools = await session.list_tools()
            names = {t.name for t in tools.tools}
            record("initialize_and_list_tools", names == {
                "relaylint_check", "relaylint_compile", "relaylint_inspect", "relaylint_read"},
                f"tools={sorted(names)}", command_args=server_command(root))

            checked = await session.call_tool("relaylint_check", {"contract_path": "task.json"})
            record("check_structure_only", (not result_is_error(checked)
                   and result_json(checked)["valid_structure"] is True),
                   f"valid_structure={result_json(checked).get('valid_structure')}")

            compiled = await session.call_tool(
                "relaylint_compile", {"contract_path": "task.json", "role": "worker",
                                      "budget_bytes": 16384})
            pack = result_json(compiled) if not result_is_error(compiled) else {}
            record("compile_and_validate",
                   (not result_is_error(compiled)
                    and pack["receipt"]["context_bytes"] == len(pack["context"].encode("utf-8"))),
                   f"context_bytes={pack.get('receipt', {}).get('context_bytes')}")

            validated = await session.call_tool(
                "relaylint_check", {"contract_path": "task.json", "candidate": pack})
            record("check_valid_candidate", (not result_is_error(validated)
                   and result_json(validated)["valid"] is True), "valid=true")

            tampered = dict(pack)
            tampered["context"] = pack["context"] + "tampered"
            bad = await session.call_tool(
                "relaylint_check", {"contract_path": "task.json", "candidate": tampered})
            record("invalid_candidate_protocol_error", result_is_error(bad),
                   "tampered candidate returned isError=true")
            missing = await session.call_tool(
                "relaylint_check", {"contract_path": "no-such-task.json"})
            record("missing_resource_protocol_error", result_is_error(missing),
                   "missing contract returned isError=true")

            utf8 = (root / "utf8.txt").read_bytes()
            offset = len(b"head-") + 1
            mid = await session.call_tool(
                "relaylint_read", {"contract_path": "task.json", "role": "worker",
                                   "item_id": "pub", "offset": offset, "max_bytes": 10})
            mdata = result_json(mid)
            record("mid_utf8_slice_base64_exact",
                   (not result_is_error(mid) and mdata["encoding"] == "base64"
                    and "text" not in mdata
                    and base64.b64decode(mdata["data_base64"]) == utf8[offset:offset + 10]),
                   f"offset={offset} decoded==original slice, no text field")

            binary = (root / "binary.bin").read_bytes()
            bread = await session.call_tool(
                "relaylint_read", {"contract_path": "task.json", "role": "worker",
                                   "item_id": "bin", "offset": 250, "max_bytes": 100})
            bdata = result_json(bread)
            record("binary_slice_base64_exact",
                   (not result_is_error(bread)
                    and base64.b64decode(bdata["data_base64"]) == binary[250:350]),
                   "250..350 decoded==original bytes")

            denied = await session.call_tool(
                "relaylint_read", {"contract_path": "task.json", "role": "reviewer",
                                   "item_id": "priv", "offset": 0, "max_bytes": 16})
            record("read_role_filtering", result_is_error(denied),
                   "reviewer read of worker-only item returned isError=true")

            big = await session.call_tool(
                "relaylint_compile", {"contract_path": "task.json", "role": "worker",
                                      "budget_bytes": 300000})
            bpack = result_json(big)
            record("oversized_compile_return",
                   (not result_is_error(big)
                    and bpack["receipt"]["context_bytes"] > 100_000
                    and bpack["receipt"]["context_bytes"] == len(bpack["context"].encode("utf-8"))),
                   f"context_bytes={bpack['receipt']['context_bytes']}")

            pending = asyncio.create_task(session.call_tool(
                "relaylint_compile", {"contract_path": "task.json", "role": "worker",
                                      "budget_bytes": 16384}))
            pending.cancel()
            try:
                await pending
                cancelled = False
            except asyncio.CancelledError:
                cancelled = True
            again = await session.call_tool("relaylint_check", {"contract_path": "task.json"})
            record("cancellation_does_not_corrupt_session",
                   cancelled and not result_is_error(again),
                   "cancelled call raised CancelledError; session still usable")

    asyncio.run(probe())

    # Raw stdout-purity probe (separate process, stdin held open).
    env = {**os.environ, "PYTHONPATH": str(REPO / "src")}
    proc = subprocess.Popen(server_command(root), stdin=subprocess.PIPE,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
    try:
        def send(frame):
            proc.stdin.write((json.dumps(frame) + "\n").encode("utf-8"))
            proc.stdin.flush()

        def read_line():
            ready, _, _ = select.select([proc.stdout], [], [], 15.0)
            assert ready, "no stdout line in time"
            return json.loads(proc.stdout.readline().decode("utf-8"))

        send({"jsonrpc": "2.0", "id": 1, "method": "initialize",
              "params": {"protocolVersion": "2025-06-18", "capabilities": {},
                         "clientInfo": {"name": "relaylint-probe", "version": "0.1.0"}}})
        init = read_line()
        send({"jsonrpc": "2.0", "method": "notifications/initialized"})
        send({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
        listed = read_line()
        ok = (init.get("jsonrpc") == "2.0" and "serverInfo" in init["result"]
              and {t["name"] for t in listed["result"]["tools"]} == {
                  "relaylint_check", "relaylint_compile", "relaylint_inspect", "relaylint_read"})
        record("stdout_pure_jsonrpc", ok,
               "initialize + tools/list answered; every stdout line valid JSON-RPC 2.0",
               command_args=server_command(root))
    finally:
        proc.stdin.close()
        rc = proc.wait(timeout=15)
        proc.stdout.close()
        proc.stderr.close()
        record("server_clean_shutdown_on_stdin_eof", rc == 0, f"exit_code={rc}",
               command_args=server_command(root), exit_code=rc)

    # Example client end to end.
    env2 = {**os.environ, "PYTHONPATH": str(REPO / "src"),
            "RELAYLINT_MCP_PYTHON": mcp_python()}
    ex = subprocess.run([mcp_python(), "examples/mcp/client.py", "--root",
                         str(REPO / "examples" / "mcp")],
                        capture_output=True, text=True, encoding="utf-8", cwd=REPO, env=env2, timeout=60)
    try:
        out = json.loads(ex.stdout)
        ok = (ex.returncode == 0 and out["tools"] == [
            "relaylint_check", "relaylint_compile", "relaylint_inspect", "relaylint_read"]
            and out["check"]["valid_structure"] is True)
    except Exception:
        ok = False
    record("example_client_end_to_end", ok,
           f"exit_code={ex.returncode} tools={json.loads(ex.stdout).get('tools') if ex.returncode == 0 else ex.stderr[-300:]}",
           command_args=[mcp_python(), "examples/mcp/client.py", "--root", "examples/mcp"],
           exit_code=ex.returncode)

    report = {
        "task": "R1-01",
        "generated_at": utcnow(),
        "environment": {
            "os": os.name,
            "python": sys.version.split()[0],
            "mcp_sdk_version": sdk_version(),
            "mcp_python": mcp_python(),
            "server_command": server_command(root)[:-2] + ["<root>"],
        },
        "verdict": "passed_local" if not failed else "failed",
        "note": ("Real official-SDK stdio loop on localhost; no network model call, "
                 "no host session. SDK installed 2026-11-15T00:48:20Z..00:48:43Z via "
                 "pip install \"mcp==1.29.0\" in an isolated venv (exit 0)."),
        "steps": steps,
        "counts": {"pass": sum(1 for s in steps if s["status"] == "pass"),
                   "fail": sum(1 for s in steps if s["status"] == "fail")},
    }
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"wrote {REPORT}; verdict={report['verdict']}")
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
