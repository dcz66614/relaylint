"""R2-01: frozen task set, strata and preregistration."""
from __future__ import annotations

import hashlib
import json
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
EVALS = REPO / "evals"
import sys
sys.path.insert(0, str(REPO / "src"))
from relaylint.core import check_task  # noqa: E402


def _sha(path: Path) -> str:
    # CRLF-tolerant: a Windows checkout converts LF to CRLF, while the
    # registry records LF hashes; normalize line endings before hashing
    # (CI run #6, Windows: all 3 replay failures were hash mismatches).
    # A real content change still changes the normalized hash.
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


class TestEvalRegistry(unittest.TestCase):
    def setUp(self):
        self.registry = json.loads((EVALS / "registry.json").read_text(encoding="utf-8"))
        self.prereg = json.loads((EVALS / "preregistration.json").read_text(encoding="utf-8"))

    def test_counts_and_families(self):
        self.assertEqual(self.registry["counts"], {"development": 24, "pilot": 12, "heldout": 60, "research": 12, "total": 108})
        self.assertEqual(len(self.registry["tasks"]), 108)
        heldout = [t for t in self.registry["tasks"] if t["family"] == "heldout"]
        from collections import Counter
        self.assertEqual(Counter(t["stratum"] for t in heldout), {s: 12 for s in
                         ["locate-fix", "refactor", "add-feature", "review-only", "parallel-collab"]})

    def test_hashes_match_files_and_tasks_valid(self):
        for entry in self.registry["tasks"]:
            tdir = EVALS / "tasks" / entry["family"] / entry["task_id"]
            self.assertEqual(_sha(tdir / "task.json"), entry["task_sha256"], entry["task_id"])
            self.assertEqual(_sha(tdir / "hidden_test.py"), entry["hidden_test_sha256"], entry["task_id"])
            task = json.loads((tdir / "task.json").read_text(encoding="utf-8"))
            check_task(task)  # raises on invalid Task v1
            self.assertEqual(task["task_id"], entry["task_id"])
            acc = json.loads((tdir / "acceptance.json").read_text(encoding="utf-8"))
            self.assertEqual(acc["source"], "synthetic")
            self.assertEqual(acc["license"], "MIT")
            self.assertTrue((tdir / "workdir").is_dir())

    def test_family_isolation_no_near_duplicate_goals(self):
        goals = {}
        for entry in self.registry["tasks"]:
            task = json.loads((EVALS / "tasks" / entry["family"] / entry["task_id"] / "task.json").read_text(encoding="utf-8"))
            digest = hashlib.sha256(task["goal"].encode()).hexdigest()
            self.assertNotIn(digest, goals, f"duplicate goal: {entry['task_id']} vs {goals.get(digest)}")
            goals[digest] = entry["task_id"]
        # distinct synthetic repos per task (no shared repo across families)
        repos = [t["repo"] for t in self.registry["tasks"]]
        self.assertEqual(len(set(repos)), 108)

    def test_preregistration_frozen_fields(self):
        self.assertEqual(self.prereg["non_inferiority"]["delta"], 0.05)
        self.assertEqual(self.prereg["non_inferiority"]["bootstrap"]["replicates"], 10000)
        self.assertEqual(self.prereg["handoff_schedules"], [0, 1, 3, 6])
        self.assertEqual(self.prereg["primary_baseline"], "plain_handoff")
        self.assertEqual(self.prereg["secondary_baseline"]["arm"], "native_full_context")
        self.assertTrue(self.prereg["registered_before_heldout_observation"])
        # Live selection frozen by authorized amendment, not by the original
        # zero-budget state: v1.1.0 (Sam 2026-11-15, $5 / 500k tokens) froze
        # the model; v1.1.1 amended only the codex binary; v1.2.0 (Sam
        # 2026-11-15 ~20:22, $10 / 1,000,000 tokens) revised the pilot tasks
        # so acceptance is derivable from task context and re-ran the pilot.
        # v1.2.1 (FIX-R1, after final review R1) clarifies the
        # non-inferiority decision rule (conservative interval governs,
        # bootstrap descriptive, width threshold 0.20) and renames the
        # primary baseline arm native -> native_full_context. Delta,
        # bootstrap replicates, schedules, tasks and budgets are unchanged.
        # v1.2.2 (FIX-R2, after final review R2 P1-02/P2-05): each
        # Clopper-Pearson side interval is 97.5% two-sided (alpha=0.0125,
        # Bonferroni joint >=95%); the primary baseline is plain_handoff
        # (real host native compaction never ran), native_full_context is
        # a secondary comparison. Delta, tasks, validators, models,
        # budgets and raw live rows are unchanged; no data re-collected.
        self.assertEqual(self.prereg["preregistration_version"], "1.2.2")
        self.assertEqual(self.prereg["non_inferiority"]["governing_interval"], "conservative")
        self.assertEqual(self.prereg["non_inferiority"]["max_conservative_width"], 0.20)
        self.assertEqual(self.prereg["budgets"]["live_budget_usd"], 10)
        self.assertEqual(self.prereg["budgets"]["live_token_cap"], 1000000)
        self.assertEqual(self.prereg["registry_version"], "1.2.0")
        self.assertEqual(self.prereg["frozen_live_selection"]["model"], "gpt-6-luna")
        self.assertEqual(self.prereg["frozen_live_selection"]["host"], "codex")


if __name__ == "__main__":
    unittest.main()
