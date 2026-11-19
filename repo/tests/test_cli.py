"""R0-10: CLI end-to-end.

Reads the real --help text, runs check -> compile -> validate as separate
processes, and checks machine-readable diagnostics: success prints only the
specified JSON on stdout, failures exit non-zero with a JSON error on stderr,
and errors never leak content from outside the allowed root.
"""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SRC = REPO / "src"
ENV = {**os.environ, "PYTHONPATH": str(SRC)}


def cli(*args, cwd=None, timeout=30):
    return subprocess.run([sys.executable, "-m", "relaylint", *args],
                          capture_output=True, text=True, encoding="utf-8", cwd=cwd or REPO,
                          env=ENV, timeout=timeout)


def parse_stdout(proc):
    return json.loads(proc.stdout)


class CliTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.evidence = b"pytest result: 2 passed; revision cli-v1\n"
        (self.root / "evidence.txt").write_bytes(self.evidence)
        self.task = {
            "schema_version": 1, "task_id": "cli-task", "revision": 1,
            "goal": "Verify the CLI loop.",
            "constraints": ["Only use the allowed root."],
            "items": [
                {"id": "ev", "text": "evidence item", "kind": "fact",
                 "roles": ["*"], "mandatory": True, "depends_on": [],
                 "evidence": {"path": "evidence.txt",
                              "sha256": hashlib.sha256(self.evidence).hexdigest()}},
                {"id": "note", "text": "a short note", "kind": "progress",
                 "roles": ["*"], "mandatory": False, "depends_on": []},
            ],
        }
        (self.root / "task.json").write_text(
            json.dumps(self.task, ensure_ascii=False, indent=2), encoding="utf-8")

    def test_help_lists_all_commands_and_flags(self):
        proc = cli("--help")
        self.assertEqual(proc.returncode, 0)
        for cmd in ("demo", "serve", "check", "compile", "validate", "commit"):
            self.assertIn(cmd, proc.stdout)
        expected_flags = {
            "check": ["--task"],
            "compile": ["--task", "--role", "--budget-bytes", "--out"],
            "validate": ["--task", "--candidate"],
            "commit": ["--task", "--db", "--expected-revision", "--idempotency-key"],
            "demo": ["--output"],
        }
        for cmd, flags in expected_flags.items():
            with self.subTest(command=cmd):
                proc = cli(cmd, "--help")
                self.assertEqual(proc.returncode, 0)
                for flag in flags:
                    self.assertIn(flag, proc.stdout)
        self.assertIn("UTF-8 context bytes only", cli("compile", "--help").stdout)

    def test_check_compile_validate_loop_across_processes(self):
        checked = cli("check", "--root", str(self.root), "--task", "task.json")
        self.assertEqual(checked.returncode, 0, checked.stderr)
        self.assertEqual(checked.stderr, "")
        result = parse_stdout(checked)
        self.assertTrue(result["valid_structure"])
        self.assertEqual(result["task_id"], "cli-task")
        self.assertEqual(result["item_count"], 2)

        pack_path = self.root / "pack.json"
        compiled = cli("compile", "--root", str(self.root), "--task", "task.json",
                       "--role", "worker", "--budget-bytes", "16384",
                       "--out", str(pack_path))
        self.assertEqual(compiled.returncode, 0, compiled.stderr)
        pack = json.loads(compiled.stdout)
        self.assertEqual(pack["budget_scope"], "context_utf8_bytes_only")
        self.assertTrue(pack_path.exists())

        # Independent validate process, reading the pack file from disk.
        validated = cli("validate", "--root", str(self.root), "--task", "task.json",
                        "--candidate", "pack.json")
        self.assertEqual(validated.returncode, 0, validated.stderr)
        self.assertTrue(parse_stdout(validated)["valid"])

    def test_demo_command(self):
        out = self.root / "demo-output"
        proc = cli("demo", "--output", str(out))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        result = parse_stdout(proc)
        self.assertTrue(all(result["checks"].values()), result["checks"])
        self.assertEqual(result["context_bytes"], 838)
        self.assertEqual((out / "demo-result.json").exists(), True)

    def test_malformed_task_fails_with_machine_readable_error(self):
        (self.root / "task.json").write_text('{"schema_version":1,', encoding="utf-8")
        proc = cli("check", "--root", str(self.root), "--task", "task.json")
        self.assertEqual(proc.returncode, 2)
        self.assertEqual(proc.stdout, "")
        err = json.loads(proc.stderr)
        self.assertIn(err["error"], ("ValidationError", "RelayLintError"))
        self.assertIn("message", err)

    def test_stale_evidence_fails_validate(self):
        pack_path = self.root / "pack.json"
        compiled = cli("compile", "--root", str(self.root), "--task", "task.json",
                       "--role", "worker", "--budget-bytes", "16384",
                       "--out", str(pack_path))
        self.assertEqual(compiled.returncode, 0)
        (self.root / "evidence.txt").write_bytes(b"changed evidence")
        proc = cli("validate", "--root", str(self.root), "--task", "task.json",
                   "--candidate", "pack.json")
        self.assertEqual(proc.returncode, 2)
        err = json.loads(proc.stderr)
        self.assertEqual(err["error"], "EvidenceError")

    def test_budget_too_small_fails(self):
        proc = cli("compile", "--root", str(self.root), "--task", "task.json",
                   "--role", "worker", "--budget-bytes", "10")
        self.assertEqual(proc.returncode, 2)
        err = json.loads(proc.stderr)
        self.assertEqual(err["error"], "BudgetError")
        self.assertIn("budget", err["message"].lower())

    def test_missing_args_and_unknown_command_fail(self):
        for args in (["compile", "--root", str(self.root)],
                     ["check"],
                     ["frobnicate"]):
            proc = cli(*args)
            self.assertEqual(proc.returncode, 2, args)
            self.assertEqual(proc.stdout, "")

    def test_stdout_is_only_specified_data(self):
        proc = cli("check", "--root", str(self.root), "--task", "task.json")
        self.assertEqual(proc.returncode, 0)
        self.assertEqual(proc.stderr, "")
        parsed = parse_stdout(proc)
        self.assertEqual(set(parsed), {"valid_structure", "task_id", "revision",
                                       "item_count", "evidence_check"})

    def test_errors_do_not_leak_outside_root_content(self):
        outside = Path(self.tmp.name) / "outside"
        outside.mkdir()
        (outside / "secret.txt").write_bytes(b"SECRET_MARKER_OUTSIDE_ROOT")
        bad = dict(self.task)
        bad["items"] = [dict(self.task["items"][0],
                             evidence={"path": "../outside/secret.txt",
                                       "sha256": "0" * 64})]
        (self.root / "task.json").write_text(json.dumps(bad), encoding="utf-8")
        proc = cli("compile", "--root", str(self.root), "--task", "task.json",
                   "--role", "worker", "--budget-bytes", "16384")
        self.assertEqual(proc.returncode, 2)
        self.assertNotIn("SECRET_MARKER_OUTSIDE_ROOT", proc.stdout + proc.stderr)

    def test_commit_via_cli_and_idempotent_replay(self):
        db = self.root / "state.sqlite"
        args = ["commit", "--root", str(self.root), "--task", "task.json",
                "--db", str(db), "--expected-revision", "0",
                "--idempotency-key", "cli-first"]
        first = cli(*args)
        self.assertEqual(first.returncode, 0, first.stderr)
        first_result = parse_stdout(first)
        self.assertEqual(first_result["revision"], 1)
        replay = cli(*args)
        self.assertEqual(replay.returncode, 0, replay.stderr)
        self.assertEqual(parse_stdout(replay), first_result)

    def test_serve_without_mcp_sdk_fails_cleanly(self):
        # With no MCP SDK, serve must fail with a machine-readable error,
        # not a traceback on stdout. With the SDK installed (R1-01 venv),
        # serve starts and exits 0 on stdin EOF with empty stdout.
        import importlib.util
        if importlib.util.find_spec("mcp") is None:
            proc = cli("serve", "--root", str(self.root))
            self.assertEqual(proc.returncode, 2)
            self.assertEqual(proc.stdout, "")
            err = json.loads(proc.stderr)
            self.assertEqual(err["error"], "ImportError")
        else:
            # SDK present: serve starts; with stdin closed (DEVNULL) the
            # stdio server must exit 0 with empty stdout.
            proc = subprocess.run(
                [sys.executable, "-m", "relaylint", "serve", "--root", str(self.root)],
                capture_output=True, text=True, encoding="utf-8", cwd=REPO, env=ENV,
                stdin=subprocess.DEVNULL, timeout=30)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual(proc.stdout, "")


if __name__ == "__main__":
    unittest.main()
