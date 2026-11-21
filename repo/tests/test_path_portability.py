"""R1-07: Windows / path compatibility.

Linux items run for real on this machine (venv install from a freshly
built wheel, MCP stdio via the real SDK when available, spaced/CJK paths,
SQLite restart, CRLF byte-significance). Windows/macOS items are PURE
PATH-PARSE contracts only: they prove the string rules, never OS
behaviour, and the platform reports stay ``unverified`` (AC-36).
"""
import hashlib
import json
import os
import platform
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from relaylint.core import compile_context, parse_json  # noqa: E402
from relaylint.pathutil import (  # noqa: E402
    casefold_equal, classify_evidence_path, has_windows_drive)
from relaylint.store import Store  # noqa: E402
from tests.mcp_harness import (  # noqa: E402
    open_session, result_is_error, result_json, sdk_available)

REPO = Path(__file__).resolve().parents[1]
AVAILABLE, SKIP_REASON = sdk_available()


def spaced_root(base: Path) -> Path:
    root = base / "含空格 目录 relaylint demo"
    root.mkdir(parents=True, exist_ok=True)
    return root


def make_task(root: Path, evidence: bytes):
    (root / "证据 文件.txt").write_bytes(evidence)
    task = {"schema_version": 1, "task_id": "path-task", "revision": 1,
            "goal": "Verify spaced and CJK paths.",
            "constraints": ["Only use the allowed root."],
            "items": [{"id": "step", "text": "Do the step.", "kind": "progress",
                       "roles": ["*"], "mandatory": True, "depends_on": [],
                       "evidence": {"path": "证据 文件.txt",
                                    "sha256": hashlib.sha256(evidence).hexdigest()}}]}
    (root / "task.json").write_text(json.dumps(task, ensure_ascii=False, indent=2),
                                    encoding="utf-8")
    return task


class LinuxPathTests(unittest.TestCase):
    def test_spaced_cjk_root_compile_and_validate(self):
        with tempfile.TemporaryDirectory() as td:
            root = spaced_root(Path(td))
            task = make_task(root, "spaced CJK evidence\n".encode("utf-8"))
            pack = compile_context(task, root, "worker", 16384)
            self.assertEqual(pack["receipt"]["context_bytes"],
                             len(pack["context"].encode("utf-8")))
            from relaylint.core import validate_candidate
            self.assertTrue(validate_candidate(task, root, pack)["valid"])

    def test_crlf_evidence_is_byte_significant(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            lf = b"line1\nline2\n"
            task = make_task(root, lf)
            pack = compile_context(task, root, "worker", 16384)
            self.assertTrue(pack["receipt"]["evidence"][0]["status"] == "hash_match")
            # Converting the same text to CRLF changes the bytes, hence the hash.
            (root / "证据 文件.txt").write_bytes(b"line1\r\nline2\r\n")
            from relaylint.core import EvidenceError, validate_candidate
            with self.assertRaises(EvidenceError):
                validate_candidate(task, root, pack)
            # Re-binding the CRLF bytes passes again: line endings are data.
            task2 = make_task(root, b"line1\r\nline2\r\n")
            pack2 = compile_context(task2, root, "worker", 16384)
            self.assertTrue(validate_candidate(task2, root, pack2)["valid"])

    def test_sqlite_restart_in_spaced_cjk_root(self):
        with tempfile.TemporaryDirectory() as td:
            root = spaced_root(Path(td))
            task = make_task(root, b"restart evidence\n")
            db = root / "state.sqlite"
            Store(db).append(task, 0, "initial")
            # New process, new connection: the head must survive.
            code = ("import sys,json; sys.path.insert(0, sys.argv[1]);"
                    "from relaylint.store import Store;"
                    "print(json.dumps(Store(sys.argv[2]).load('path-task')))")
            proc = subprocess.run([sys.executable, "-c", code,
                                   str(REPO / "src"), str(db)],
                                  capture_output=True, text=True, encoding="utf-8", timeout=30)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            loaded = json.loads(proc.stdout)
            self.assertEqual(loaded["revision"], 1)
            rev2 = dict(task, revision=2, goal="Verify spaced and CJK paths, revised.")
            Store(db).append(rev2, 1, "second")
            self.assertEqual(Store(db).load("path-task")["revision"], 2)

    def test_venv_install_and_demo_in_spaced_cjk_path(self):
        wheel = sorted((REPO / "dist").glob("relaylint-*.whl"))
        if not wheel:
            self.skipTest("no wheel in repo/dist (run the platform report generator first)")
        # Scrub PYTHONPATH: a leaked PYTHONPATH=src makes pip believe
        # relaylint is "already installed" (via repo/src/*.egg-info) and skip
        # the venv install, while the demo then cannot import it at all.
        clean_env = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
        # The venv python prints its own __file__ (a CJK path here) to a
        # pipe: without an explicit stdio encoding it uses the Windows
        # locale (cp1252) and the print raises UnicodeEncodeError
        # (CI run #8, Windows). Force UTF-8 stdio for every venv-python
        # probe in this test; the parent already decodes as UTF-8.
        clean_env["PYTHONIOENCODING"] = "utf-8"
        with tempfile.TemporaryDirectory() as td:
            venv = spaced_root(Path(td)) / ".venv"
            proc = subprocess.run([sys.executable, "-m", "venv", str(venv)],
                                  capture_output=True, text=True, encoding="utf-8", timeout=120,
                                  env=clean_env)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            venv_python = venv / ("Scripts" if os.name == "nt" else "bin") / \
                ("python.exe" if os.name == "nt" else "python")
            inst = subprocess.run([str(venv_python), "-m", "pip", "install", "--no-index",
                                   "--no-deps", str(wheel[-1])],
                                  capture_output=True, text=True, encoding="utf-8", timeout=120,
                                  env=clean_env)
            self.assertEqual(inst.returncode, 0, inst.stderr)
            imported = subprocess.run(
                [str(venv_python), "-c",
                 "import relaylint; print(relaylint.__file__)"],
                capture_output=True, text=True, encoding="utf-8", timeout=30, env=clean_env)
            self.assertEqual(imported.returncode, 0, imported.stderr)
            self.assertIn("site-packages", imported.stdout,
                          "must import from the venv site-packages, not repo/src")
            demo_out = spaced_root(Path(td)) / "demo-output"
            demo = subprocess.run([str(venv_python), "-m", "relaylint", "demo",
                                   "--output", str(demo_out)],
                                  capture_output=True, text=True, encoding="utf-8", timeout=60,
                                  env=clean_env)
            self.assertEqual(demo.returncode, 0, demo.stderr)
            result = json.loads((demo_out / "demo-result.json").read_text())
            self.assertTrue(all(result["checks"].values()))
            self.assertEqual(result["context_bytes"], 838)

    @unittest.skipUnless(AVAILABLE, f"mcp SDK unavailable: {SKIP_REASON}")
    def test_mcp_stdio_in_spaced_cjk_root(self):
        async def scenario():
            with tempfile.TemporaryDirectory() as td:
                root = spaced_root(Path(td))
                task = make_task(root, "mcp spaced evidence\n".encode("utf-8"))
                async with open_session(root) as session:
                    compiled = await session.call_tool(
                        "relaylint_compile", {"contract_path": "task.json",
                                              "role": "worker", "budget_bytes": 16384})
                    self.assertFalse(result_is_error(compiled), str(compiled))
                    pack = result_json(compiled)
                    self.assertEqual(pack["task_id"], "path-task")
        import asyncio
        asyncio.run(scenario())


class PurePathContractTests(unittest.TestCase):
    """Contract-only: string rules, no OS behaviour claimed."""

    def test_windows_drive_and_backslash_paths_rejected(self):
        for path in ("C:/drive/file.txt", "C:\\drive\\file.txt", "D:rel.txt",
                     "dir\\file.txt", "\\\\server\\share\\file.txt"):
            result = classify_evidence_path(path)
            self.assertFalse(result["allowed"], path)
        self.assertTrue(has_windows_drive("C:/x"))
        self.assertTrue(has_windows_drive("d:rel"))
        self.assertFalse(has_windows_drive("/unix/path"))
        self.assertFalse(has_windows_drive("relative/path"))

    def test_dot_dotdot_empty_and_absolute_rejected(self):
        for path in ("../escape.txt", "/absolute.txt", "a//b.txt", "a/./b.txt",
                     "a/b.txt/", "", "a/../b.txt"):
            self.assertFalse(classify_evidence_path(path)["allowed"], path)

    def test_canonical_relative_paths_allowed_including_cjk_and_spaces(self):
        for path in ("evidence.txt", "dir/file.txt", "目录/文件 名.txt",
                     "a b/c d.txt", "UPPER/lower.TXT"):
            self.assertTrue(classify_evidence_path(path)["allowed"], path)

    def test_casefold_is_filesystem_property_not_evidence_identity(self):
        # Windows may fold case; RelayLint still compares exact strings.
        self.assertTrue(casefold_equal("Task.JSON", "task.json"))
        self.assertNotEqual("Task.JSON", "task.json")
        self.assertTrue(classify_evidence_path("Task.JSON")["allowed"])
        self.assertTrue(classify_evidence_path("task.json")["allowed"])


if __name__ == "__main__":
    unittest.main()
