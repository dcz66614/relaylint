"""R1-05: Codex adapter contract tests (no live host session).

Live status stays not_run_host_unavailable: the Codex CLI binary exists
(codex-cli 0.164.0-alpha.9) but no live Codex session/handoff has run.
AC-29: an opaque compaction object must never be parsed or exported as
portable plaintext; only the observable Task/evidence pack is exported.
"""
import hashlib
import json
from contextlib import closing
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

from relaylint.adapters import codex
from relaylint.adapters.explicit import HandoffError, RequestBoundary
from relaylint.store import Store

REPO = Path(__file__).resolve().parents[1]


def make_workspace(base: Path):
    evidence = b"codex contract evidence\n"
    (base / "evidence.txt").write_bytes(evidence)
    task = {"schema_version": 1, "task_id": "codex-task", "revision": 1,
            "goal": "Contract-test the Codex adapter.",
            "constraints": ["Only use the allowed root."],
            "items": [{"id": "step", "text": "Do the step.", "kind": "progress",
                       "roles": ["*"], "mandatory": True, "depends_on": [],
                       "evidence": {"path": "evidence.txt",
                                    "sha256": hashlib.sha256(evidence).hexdigest()}}]}
    (base / "task.json").write_text(json.dumps(task, ensure_ascii=False, indent=2),
                                    encoding="utf-8")
    return task


class CodexContractTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.task = make_workspace(self.root)
        self.db = self.root / "state.sqlite"
        Store(self.db).append(self.task, 0, "initial")
        self.boundary = RequestBoundary(expected_role="worker", expected_budget_bytes=16384,
                                        host="codex", task_id="codex-task")

    def test_profile_mode_is_explicit(self):
        self.assertEqual(codex.profile()["mode"], "explicit")

    def test_config_snippet_cli_and_toml_agree(self):
        snippet = codex.config_snippet(sys.executable, self.root)
        self.assertEqual(snippet["transport"], "stdio")
        self.assertEqual(snippet["cli_equivalent"][:4],
                         ["codex", "mcp", "add", "relaylint"])
        parsed = tomllib.loads(snippet["toml"])
        server = parsed["mcp_servers"]["relaylint"]
        self.assertEqual(server["command"], snippet["command"])
        self.assertEqual(server["args"], snippet["args"])
        self.assertEqual(server["env"]["PYTHONIOENCODING"], "utf-8")

    def test_hook_status_model_request_hooks_are_diagnostic_only(self):
        status = codex.hook_status()
        for hook in ("SessionStart", "PreCompact", "PostCompact"):
            self.assertEqual(status["hooks"][hook]["state"], "unverified")
        self.assertEqual(status["model_request_hooks"]["state"], "unsupported")
        self.assertIn("diagnostic only", status["model_request_hooks"]["reason"])

    def test_hook_events_never_write_or_drop(self):
        import sqlite3
        with closing(sqlite3.connect(self.db)) as conn:
            before = conn.execute("SELECT COUNT(*) FROM events").fetchone()[0]
        for event in ({"hook": "SessionStart"}, {"hook": "PreCompact", "timed_out": True},
                      {"hook": "PostCompact", "duplicate": True}):
            result = codex.handle_hook_event(event, store_path=self.db)
            self.assertEqual(result["action"], "none")
            self.assertTrue(result["task_preserved"])
        with closing(sqlite3.connect(self.db)) as conn:
            after = conn.execute("SELECT COUNT(*) FROM events").fetchone()[0]
        self.assertEqual(before, after)
        self.assertEqual(Store(self.db).load("codex-task"), self.task)

    def test_ac29_opaque_state_is_never_exported_or_parsed(self):
        opaque = {"__opaque_compaction__": "SECRET-OPAQUE-STATE-12345",
                  "provider_blob": [1, 2, 3]}
        from relaylint.adapters.explicit import prepare
        prepared = prepare(store_path=self.db, task_id="codex-task",
                           root=self.root, role="worker", budget_bytes=16384)
        exported = codex.export_for_handoff(prepared["pack"], opaque_state=opaque)
        self.assertFalse(exported["opaque_state"]["portable"])
        self.assertTrue(exported["opaque_state"]["kept_in_host"])
        self.assertFalse(exported["opaque_state"]["exported"])
        self.assertNotIn("SECRET-OPAQUE-STATE-12345", json.dumps(exported))
        # The full handoff path also keeps the opaque object out of the export.
        result = codex.handoff(store_path=self.db, task_id="codex-task",
                               root=self.root, boundary=self.boundary,
                               opaque_state=opaque)
        self.assertEqual(result["status"], "adopted")
        self.assertNotIn("SECRET-OPAQUE-STATE-12345", json.dumps(result["export"]))

    def test_handoff_fails_explainably_on_undersized_budget(self):
        # Budget 100 cannot hold the mandatory context: prepare fails fast
        # with BudgetError instead of silently dropping mandatory content.
        # (budget_mismatch itself is covered at the explicit-adapter level.)
        from relaylint.core import BudgetError
        wrong = RequestBoundary(expected_role="worker", expected_budget_bytes=100,
                                host="codex", task_id="codex-task")
        with self.assertRaises(BudgetError):
            codex.handoff(store_path=self.db, task_id="codex-task",
                          root=self.root, boundary=wrong)

    def test_codex_binary_version_matches_profile_observation(self):
        binary = shutil.which("codex")
        if binary is None:
            self.skipTest("codex binary not on PATH on this machine")
        proc = subprocess.run(["codex", "--version"], capture_output=True, text=True, encoding="utf-8",
                              timeout=15)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("codex-cli 0.164.0-alpha.9", proc.stdout)
        profile = json.loads((REPO / "hosts" / "codex.json").read_text(encoding="utf-8"))
        self.assertEqual(profile["version_binding"]["observed_version"],
                         "codex-cli 0.164.0-alpha.9")

    def test_runbook_lists_reproduction_steps(self):
        book = codex.runbook()
        # FIX-R1: steps 1-6 ran live (Codex MCP adoption); steps 7-9 still not run.
        self.assertIn("steps 1-6 RUN in FIX-R1", book)
        self.assertIn("adoption-v1.2.1.json", book)
        self.assertIn("NOT RUN", book)
        for step in ("codex mcp add", "relaylint_check", "opaque compaction",
                     "Mandatory-over-budget", "default provider compaction"):
            self.assertIn(step, book)


if __name__ == "__main__":
    unittest.main()
