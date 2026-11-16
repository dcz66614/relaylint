"""R2-05: multi-handoff degradation replay (AC-30, offline simulated)."""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO))

from evals import replay  # noqa: E402


class TestReplay(unittest.TestCase):
    def test_relaylint_mandatory_items_survive_6_handoffs(self):
        registry = json.loads((REPO / "evals" / "registry.json").read_text(encoding="utf-8"))
        entry = next(e for e in registry["tasks"] if e["task_id"] == "pilot-locate-fix-001")
        chain = replay.replay_task_chain(entry)
        steps = chain["arms"]["relaylint"]["steps"]
        self.assertEqual([s["handoffs"] for s in steps], [0, 1, 3, 6])
        for step in steps:
            self.assertEqual(step["mandatory_missing"], [])
            self.assertTrue(step["excluded_path_known"])
            self.assertEqual(step["validator_verdict"], "pass")

    def test_plain_summary_is_the_preregistered_negative_example(self):
        """Plain loses failed_attempt at 3 handoffs -> simulated agent repeats
        the excluded path and fails; the test has detection power."""
        registry = json.loads((REPO / "evals" / "registry.json").read_text(encoding="utf-8"))
        entry = next(e for e in registry["tasks"] if e["task_id"] == "pilot-locate-fix-001")
        chain = replay.replay_task_chain(entry)
        steps = chain["arms"]["plain_handoff"]["steps"]
        self.assertEqual(steps[0]["validator_verdict"], "pass")   # 0 handoffs
        self.assertEqual(steps[1]["validator_verdict"], "pass")   # 1 handoff
        self.assertEqual(steps[2]["validator_verdict"], "fail")   # 3 handoffs
        self.assertTrue(steps[2]["repeated_action"])
        self.assertEqual(steps[3]["validator_verdict"], "fail")   # 6 handoffs

    def test_aggregation_is_per_task_chain_not_per_handoff(self):
        report = replay.main()
        self.assertEqual(report["label"], "simulated_offline_replay")
        self.assertEqual(report["live_status"], "not_run")
        self.assertEqual(len(report["chains"]), 12)
        self.assertEqual(report["summary"]["relaylint_pass_at_6_handoffs"], "12/12")
        self.assertEqual(report["summary"]["plain_handoff_pass_at_0_handoffs"], "12/12")
        plain_6 = report["summary"]["plain_handoff_pass_at_6_handoffs"]
        self.assertNotEqual(plain_6, "12/12")  # degradation is visible


if __name__ == "__main__":
    unittest.main()
