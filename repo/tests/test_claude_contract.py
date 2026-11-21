"""R1-04: Claude Code adapter contract tests (no live host).

Live status stays not_run_host_unavailable: there is no Claude Code binary
on this machine. These tests verify the contract only -- config shape,
explicit mode, hook no-ops, and delegation to the explicit adapter -- and
never present a synthetic payload pass as a real-host pass.
"""
import hashlib
import json
import sqlite3
from contextlib import closing
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

from relaylint.adapters import claude_code
from relaylint.adapters.explicit import HandoffError, RequestBoundary
from relaylint.store import Store

REPO = Path(__file__).resolve().parents[1]


def make_workspace(base: Path):
    evidence = b"claude contract evidence\n"
    (base / "evidence.txt").write_bytes(evidence)
    task = {"schema_version": 1, "task_id": "claude-task", "revision": 1,
            "goal": "Contract-test the Claude Code adapter.",
            "constraints": ["Only use the allowed root."],
            "items": [{"id": "step", "text": "Do the step.", "kind": "progress",
                       "roles": ["*"], "mandatory": True, "depends_on": [],
                       "evidence": {"path": "evidence.txt",
                                    "sha256": hashlib.sha256(evidence).hexdigest()}}]}
    (base / "task.json").write_text(json.dumps(task, ensure_ascii=False, indent=2),
                                    encoding="utf-8")
    return task


class ClaudeContractTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.task = make_workspace(self.root)
        self.db = self.root / "state.sqlite"
        Store(self.db).append(self.task, 0, "initial")
        self.boundary = RequestBoundary(expected_role="worker", expected_budget_bytes=16384,
                                        host="claude-code", task_id="claude-task")

    def test_profile_mode_is_explicit(self):
        self.assertEqual(claude_code.profile()["mode"], "explicit")

    def test_config_snippet_is_array_args_and_absolute_paths(self):
        snippet = claude_code.config_snippet(sys.executable, self.root)
        self.assertEqual(snippet["transport"], "stdio")
        self.assertEqual(snippet["mode"], "explicit")
        self.assertTrue(Path(snippet["command"]).is_absolute())
        self.assertIsInstance(snippet["args"], list)
        self.assertEqual(snippet["args"][:3], ["-m", "relaylint", "serve"])
        self.assertEqual(snippet["args"][4], str(self.root.resolve()))
        self.assertIn("additionalContext is append-only", snippet["note"])
        # The CLI equivalent is an argv list, never a shell-joined string.
        self.assertIsInstance(snippet["cli_equivalent"], list)
        self.assertNotIn("&&", " ".join(snippet["cli_equivalent"]))

    def test_hook_status_is_unverified_and_events_are_no_ops(self):
        status = claude_code.hook_status()
        for hook in ("SessionStart", "PreCompact", "PostCompact"):
            self.assertEqual(status["hooks"][hook]["state"], "unverified")
        with closing(sqlite3.connect(self.db)) as conn:
            before = conn.execute("SELECT COUNT(*) FROM events").fetchone()[0]
        for event in ({"hook": "SessionStart", "source": "startup"},
                      {"hook": "PreCompact", "duplicate": True},
                      {"hook": "PostCompact", "timed_out": True},
                      {"hook": "SessionStart"}):
            result = claude_code.handle_hook_event(event, store_path=self.db)
            self.assertEqual(result["action"], "none")
            self.assertTrue(result["task_preserved"])
            self.assertFalse(result["store_write"])
        with closing(sqlite3.connect(self.db)) as conn:
            after = conn.execute("SELECT COUNT(*) FROM events").fetchone()[0]
        self.assertEqual(before, after, "hook events must not write Store events")
        self.assertEqual(Store(self.db).load("claude-task"), self.task)

    def test_handoff_delegates_to_explicit_adapter(self):
        result = claude_code.handoff(store_path=self.db, task_id="claude-task",
                                     root=self.root, boundary=self.boundary)
        self.assertEqual(result["status"], "adopted")
        self.assertEqual(result["revision"], 1)

    def test_handoff_always_uses_fresh_head(self):
        rev2 = dict(self.task, revision=2, goal="Contract-test, revised.")
        (self.root / "task2.json").write_text(json.dumps(rev2, ensure_ascii=False),
                                              encoding="utf-8")
        from relaylint.core import parse_json
        Store(self.db).append(parse_json((self.root / "task2.json").read_text()), 1, "second")
        # handoff() prepares from the fresh head, so it adopts revision 2 --
        # it never silently re-adopts a stale prepared pack.
        result = claude_code.handoff(store_path=self.db, task_id="claude-task",
                                     root=self.root, boundary=self.boundary)
        self.assertEqual(result["status"], "adopted")
        self.assertEqual(result["revision"], 2)
        # A different legitimate role boundary is honoured end to end.
        # (role_mismatch across prepare/adopt is covered at the explicit
        # adapter level in R1-03; handoff() uses one boundary for both.)
        reviewer = RequestBoundary(expected_role="reviewer", expected_budget_bytes=16384,
                                   host="claude-code", task_id="claude-task")
        result = claude_code.handoff(store_path=self.db, task_id="claude-task",
                                     root=self.root, boundary=reviewer)
        self.assertEqual(result["status"], "adopted")
        self.assertEqual(result["role"], "reviewer")
        self.assertEqual(result["revision"], 2)

    def test_no_claude_binary_on_this_machine(self):
        # Recorded honestly: contract-only because the host is absent.
        self.assertIsNone(shutil.which("claude"),
                          "a claude binary appeared; live status would need re-checking")

    def test_runbook_lists_reproduction_steps(self):
        book = claude_code.runbook()
        self.assertIn("NOT RUN in R1", book)
        for step in ("claude mcp add", "relaylint_check", "new session",
                     "evidence byte", "mandatory-over-budget"):
            self.assertIn(step, book)


if __name__ == "__main__":
    unittest.main()
