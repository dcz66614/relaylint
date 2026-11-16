"""R2-06: concurrency, conflict and crash-recovery replay."""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO))

from evals import concurrency  # noqa: E402


class TestConcurrency(unittest.TestCase):
    def test_loads_and_crash_recovery(self):
        report = concurrency.main()
        l1 = report["loads"]["L1_two_writers_same_revision"]
        self.assertEqual(l1["winners"], 1)
        self.assertEqual(l1["conflicts"], 1)
        self.assertEqual(l1["head_revision"], 1)
        self.assertTrue(l1["no_lost_update"])
        l2 = report["loads"]["L2_three_agents_different_tasks"]
        self.assertTrue(l2["all_appended"])
        self.assertTrue(l2["task_isolation"])
        l3 = report["loads"]["L3_one_task_multiwriter"]
        self.assertEqual(l3["winners"], 1)
        self.assertEqual(l3["conflicts"], 3)
        self.assertEqual(l3["sequential_reappend"], "appended")
        self.assertEqual(l3["final_revision"], 3)
        c1 = report["crash_injection"]["C1_after_prepare_before_adopt"]
        self.assertTrue(c1["worker_killed"])
        self.assertEqual(c1["reopened"], ["c1"])
        self.assertEqual(c1["criterion_state_after_recovery"], "reopened")
        self.assertTrue(c1["old_context_preserved"])
        c2 = report["crash_injection"]["C2_after_external_started"]
        self.assertTrue(c2["worker_killed"])
        self.assertFalse(c2["auto_retried"])
        self.assertGreaterEqual(c2["effect_events"], 2)
        self.assertTrue(c2["replay_matches_current"])
        c34 = report["crash_injection"]["C3_C4_commit_boundaries"]
        self.assertEqual(c34["kill_before_commit"]["head"], "absent")
        self.assertEqual(c34["kill_before_commit"]["integrity"], "ok")
        self.assertEqual(c34["kill_after_commit"]["head_revision"], 1)
        self.assertEqual(c34["kill_after_commit"]["integrity"], "ok")
        self.assertEqual(report["recovery_script"]["exit_code"], 0)
        self.assertFalse(report["recovery_script"]["result"]["exactly_once_claim"])
        text = json.dumps(report)
        self.assertNotIn("exactly-once guaranteed", text)
        self.assertIn("No exactly-once claim", text)


if __name__ == "__main__":
    unittest.main()
