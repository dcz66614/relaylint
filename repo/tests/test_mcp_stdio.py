"""R1-01: official MCP Python SDK stdio loop, end to end.

Every test here drives a REAL server subprocess through a REAL
``mcp`` ClientSession. Nothing in this file hand-rolls JSON-RPC. When the
SDK python is unavailable the whole module SKIPS (it never reports a pass).
Run with the SDK venv, e.g.::

    RELAYLINT_MCP_PYTHON=$HOME/workspace/relaylint/mcp-venv/bin/python \\
      PYTHONPATH=src $HOME/workspace/relaylint/mcp-venv/bin/python \\
      -m unittest tests.test_mcp_stdio -v
"""
from __future__ import annotations

import asyncio
import base64
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from relaylint.core import compile_context, parse_json, validate_candidate  # noqa: E402

from tests.mcp_harness import (  # noqa: E402
    mcp_python, open_session, result_is_error, result_json, sdk_available,
    server_command, server_params)

AVAILABLE, SKIP_REASON = sdk_available()

UTF8_TEXT = "head-中文字符😀emoji-tail\n"
UTF8_BYTES = UTF8_TEXT.encode("utf-8")
# Byte offset of the 2nd byte of the first CJK char ("中" starts right after "head-").
MID_UTF8_OFFSET = len(b"head-") + 1
BINARY_BYTES = bytes(range(256)) * 4  # 1024 bytes, includes non-decodable bytes
BIG_TEXT = "x" * 200_000


def make_root(base: Path) -> Path:
    (base / "utf8.txt").write_bytes(UTF8_BYTES)
    (base / "binary.bin").write_bytes(BINARY_BYTES)
    task = {
        "schema_version": 1, "task_id": "mcp-task", "revision": 1,
        "goal": "Verify the real MCP stdio loop.",
        "constraints": ["Only use the allowed root."],
        "items": [
            {"id": "pub", "text": "public item", "kind": "fact", "roles": ["*"],
             "mandatory": True, "depends_on": [],
             "evidence": {"path": "utf8.txt",
                          "sha256": hashlib.sha256(UTF8_BYTES).hexdigest()}},
            {"id": "bin", "text": "binary item", "kind": "fact", "roles": ["*"],
             "mandatory": False, "depends_on": [],
             "evidence": {"path": "binary.bin",
                          "sha256": hashlib.sha256(BINARY_BYTES).hexdigest()}},
            {"id": "priv", "text": "WORKER ONLY MARKER", "kind": "decision",
             "roles": ["worker"], "mandatory": True, "depends_on": [],
             "evidence": {"path": "binary.bin",
                          "sha256": hashlib.sha256(BINARY_BYTES).hexdigest()}},
            {"id": "big", "text": BIG_TEXT, "kind": "tool_output", "roles": ["*"],
             "mandatory": False, "depends_on": []},
        ],
    }
    (base / "task.json").write_text(json.dumps(task, ensure_ascii=False, indent=2),
                                    encoding="utf-8")
    return base


@unittest.skipUnless(AVAILABLE, f"mcp SDK unavailable: {SKIP_REASON}")
class McpStdioTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = make_root(Path(self.tmp.name))
        self.task = parse_json((self.root / "task.json").read_text(encoding="utf-8"))

    async def test_initialize_and_list_tools(self):
        async with open_session(self.root) as session:
            tools = await session.list_tools()
            names = {t.name for t in tools.tools}
            self.assertEqual(names, {"relaylint_check", "relaylint_compile",
                                     "relaylint_inspect", "relaylint_read"})
            for tool in tools.tools:
                self.assertIn("inputSchema", tool.model_dump())

    async def test_check_compile_inspect_read_round_trip(self):
        async with open_session(self.root) as session:
            checked = await session.call_tool(
                "relaylint_check", {"contract_path": "task.json"})
            self.assertFalse(result_is_error(checked), str(checked))
            struct = result_json(checked)
            self.assertTrue(struct["valid_structure"])
            self.assertEqual(struct["task_id"], "mcp-task")
            self.assertEqual(struct["evidence_check"], "not performed")

            compiled = await session.call_tool(
                "relaylint_compile",
                {"contract_path": "task.json", "role": "worker", "budget_bytes": 16384})
            self.assertFalse(result_is_error(compiled), str(compiled))
            pack = result_json(compiled)
            self.assertEqual(pack["receipt"]["context_bytes"],
                             len(pack["context"].encode("utf-8")))
            self.assertTrue(validate_candidate(self.task, self.root, pack)["valid"])

            validated = await session.call_tool(
                "relaylint_check", {"contract_path": "task.json", "candidate": pack})
            self.assertFalse(result_is_error(validated), str(validated))
            self.assertTrue(result_json(validated)["valid"])

            inspected = await session.call_tool(
                "relaylint_inspect", {"contract_path": "task.json", "role": "reviewer"})
            self.assertFalse(result_is_error(inspected), str(inspected))
            data = result_json(inspected)
            self.assertNotIn("WORKER ONLY MARKER", json.dumps(data))
            self.assertNotIn("priv", [i["id"] for i in data["items"]])

            read = await session.call_tool(
                "relaylint_read", {"contract_path": "task.json", "role": "worker",
                                   "item_id": "pub", "offset": 0, "max_bytes": 5})
            self.assertFalse(result_is_error(read), str(read))
            sliced = result_json(read)
            self.assertEqual(sliced["encoding"], "base64")
            self.assertNotIn("text", sliced)
            self.assertEqual(base64.b64decode(sliced["data_base64"]),
                             UTF8_BYTES[:5])

    async def test_invalid_candidate_and_missing_resource_are_protocol_errors(self):
        async with open_session(self.root) as session:
            pack = compile_context(self.task, self.root, "worker", 16384)
            tampered = dict(pack)
            tampered["context"] = pack["context"] + "tampered"
            bad = await session.call_tool(
                "relaylint_check", {"contract_path": "task.json", "candidate": tampered})
            self.assertTrue(result_is_error(bad), "tampered candidate must be a protocol error")

            wrong_type = await session.call_tool(
                "relaylint_check", {"contract_path": "task.json", "candidate": "not-a-dict"})
            self.assertTrue(result_is_error(wrong_type),
                            "non-dict candidate must fail JSON-schema validation")

            missing = await session.call_tool(
                "relaylint_check", {"contract_path": "no-such-task.json"})
            self.assertTrue(result_is_error(missing))

            escaped = await session.call_tool(
                "relaylint_check", {"contract_path": "../escape.json"})
            self.assertTrue(result_is_error(escaped))

            unknown_tool = await session.call_tool("relaylint_nope", {})
            self.assertTrue(result_is_error(unknown_tool))

    async def test_read_binary_and_mid_utf8_slice_is_base64_exact(self):
        async with open_session(self.root) as session:
            # Slice starting inside the 3-byte CJK char "中".
            mid = await session.call_tool(
                "relaylint_read", {"contract_path": "task.json", "role": "worker",
                                   "item_id": "pub", "offset": MID_UTF8_OFFSET,
                                   "max_bytes": 10})
            self.assertFalse(result_is_error(mid), str(mid))
            data = result_json(mid)
            self.assertEqual(data["encoding"], "base64")
            self.assertNotIn("text", data)
            self.assertEqual(base64.b64decode(data["data_base64"]),
                             UTF8_BYTES[MID_UTF8_OFFSET:MID_UTF8_OFFSET + 10])
            # The slice is not valid UTF-8 on its own; no text field may fake it.
            with self.assertRaises(UnicodeDecodeError):
                base64.b64decode(data["data_base64"]).decode("utf-8")

            binary = await session.call_tool(
                "relaylint_read", {"contract_path": "task.json", "role": "worker",
                                   "item_id": "bin", "offset": 250, "max_bytes": 100})
            self.assertFalse(result_is_error(binary), str(binary))
            bdata = result_json(binary)
            self.assertEqual(bdata["encoding"], "base64")
            self.assertNotIn("text", bdata)
            self.assertEqual(base64.b64decode(bdata["data_base64"]),
                             BINARY_BYTES[250:350])
            self.assertEqual(bdata["total_bytes"], len(BINARY_BYTES))

    async def test_read_role_filtering_and_root_boundary(self):
        async with open_session(self.root) as session:
            denied = await session.call_tool(
                "relaylint_read", {"contract_path": "task.json", "role": "reviewer",
                                   "item_id": "priv", "offset": 0, "max_bytes": 16})
            self.assertTrue(result_is_error(denied), "reviewer must not read worker-only item")
            self.assertNotIn("WORKER ONLY MARKER", json.dumps(denied.model_dump()))

            no_evidence = await session.call_tool(
                "relaylint_read", {"contract_path": "task.json", "role": "worker",
                                   "item_id": "big", "offset": 0, "max_bytes": 16})
            self.assertTrue(result_is_error(no_evidence), "item without evidence cannot be read")

    async def test_oversized_compile_return_and_large_read(self):
        async with open_session(self.root) as session:
            compiled = await session.call_tool(
                "relaylint_compile",
                {"contract_path": "task.json", "role": "worker", "budget_bytes": 300000})
            self.assertFalse(result_is_error(compiled), str(compiled))
            pack = result_json(compiled)
            self.assertGreater(pack["receipt"]["context_bytes"], 100_000)
            self.assertEqual(pack["receipt"]["context_bytes"],
                             len(pack["context"].encode("utf-8")))
            self.assertIn("big", pack["receipt"]["included_ids"])

            large = await session.call_tool(
                "relaylint_read", {"contract_path": "task.json", "role": "worker",
                                   "item_id": "bin", "offset": 0, "max_bytes": 32768})
            self.assertFalse(result_is_error(large), str(large))
            data = result_json(large)
            self.assertEqual(data["read_bytes"], len(BINARY_BYTES))
            self.assertFalse(data["has_more"])

    async def test_cancellation_does_not_corrupt_session(self):
        async with open_session(self.root) as session:
            pending = asyncio.create_task(session.call_tool(
                "relaylint_compile",
                {"contract_path": "task.json", "role": "worker", "budget_bytes": 16384}))
            pending.cancel()
            with self.assertRaises(asyncio.CancelledError):
                await pending
            # The session is still usable after the cancelled call.
            again = await session.call_tool(
                "relaylint_check", {"contract_path": "task.json"})
            self.assertFalse(result_is_error(again), str(again))

    def test_stdout_is_pure_jsonrpc(self):
        """Raw-process probe: every stdout line must parse as JSON-RPC.

        stdin stays open while requests are exchanged (the server exits on
        stdin EOF, so closing it too early would drop later responses).
        """
        import queue
        import threading
        env = {**os.environ, "PYTHONPATH": str(Path(__file__).resolve().parents[1] / "src")}
        proc = subprocess.Popen(server_command(self.root),
                                stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, env=env)
        try:
            def send(frame):
                proc.stdin.write((json.dumps(frame) + "\n").encode("utf-8"))
                proc.stdin.flush()

            def read_line(timeout=15.0):
                # select.select does not work on pipes on Windows (sockets
                # only); use a reader thread with a timeout instead.
                result = queue.Queue()

                def _read():
                    try:
                        result.put(proc.stdout.readline())
                    except Exception as exc:
                        result.put(exc)

                thread = threading.Thread(target=_read, daemon=True)
                thread.start()
                try:
                    line = result.get(timeout=timeout)
                except queue.Empty:
                    self.fail("server produced no stdout line in time")
                if isinstance(line, Exception):
                    raise line
                self.assertTrue(line, "server closed stdout")
                return json.loads(line.decode("utf-8"))

            send({"jsonrpc": "2.0", "id": 1, "method": "initialize",
                  "params": {"protocolVersion": "2025-06-18", "capabilities": {},
                             "clientInfo": {"name": "relaylint-probe", "version": "0.1.0"}}})
            init = read_line()
            self.assertEqual(init.get("jsonrpc"), "2.0")
            self.assertIn("serverInfo", init["result"])
            send({"jsonrpc": "2.0", "method": "notifications/initialized"})
            send({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
            listed = read_line()
            self.assertEqual(listed.get("jsonrpc"), "2.0")
            tool_names = {t["name"] for t in listed["result"]["tools"]}
            self.assertEqual(tool_names, {"relaylint_check", "relaylint_compile",
                                          "relaylint_inspect", "relaylint_read"})
        finally:
            proc.stdin.close()
            rc = proc.wait(timeout=15)
            err = proc.stderr.read().decode("utf-8", "replace")
            proc.stdout.close()
            proc.stderr.close()
            self.assertEqual(rc, 0, err[-2000:])


if __name__ == "__main__":
    unittest.main()
