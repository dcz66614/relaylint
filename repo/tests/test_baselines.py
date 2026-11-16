"""R2-02: fair baseline adapters share one task and one result contract."""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO))

from evals.baselines import native_full_context, plain_handoff, relaylint_arm  # noqa: E402
from evals.baselines import NotRunHostUnavailable  # noqa: E402

ROLE = "worker"
BUDGET = 4096


def _pilot_task():
    tdir = REPO / "evals" / "tasks" / "pilot" / "pilot-locate-fix-001"
    task = json.loads((tdir / "task.json").read_text(encoding="utf-8"))
    return task, tdir / "workdir"


class TestBaselines(unittest.TestCase):
    def test_all_arms_share_contract_and_start(self):
        task, workdir = _pilot_task()
        results = {
            "native_full_context_offline": native_full_context.assemble_full_context(task, ROLE, BUDGET),
            "plain": plain_handoff.run(task, ROLE, BUDGET),
            "relaylint": relaylint_arm.run(task, ROLE, BUDGET, workdir),
        }
        for name, r in results.items():
            for key in ("arm", "task_id", "status", "context", "context_bytes",
                        "envelope_bytes", "label", "error"):
                self.assertIn(key, r, name)
            self.assertEqual(r["task_id"], task["task_id"])
            self.assertEqual(r["status"], "ok", name)
            self.assertEqual(r["context_bytes"], len(r["context"].encode("utf-8")))
            self.assertIn(task["goal"], r["context"], name)

    def test_plain_handoff_is_not_deliberately_weak(self):
        task, _ = _pilot_task()
        ctx = plain_handoff.run(task, ROLE, BUDGET)["context"]
        for section in ("Goal:", "Constraints:", "## Facts", "## Next step"):
            self.assertIn(section, ctx)
        self.assertIn("Excluded path", ctx)  # failed_attempt item is present

    def test_native_full_context_real_host_is_not_run_not_simulated(self):
        task, _ = _pilot_task()
        with self.assertRaises(NotRunHostUnavailable):
            native_full_context.run_on_host(task, ROLE, BUDGET)
        r = native_full_context.run(task, ROLE, BUDGET)
        self.assertEqual(r["status"], "not_run")
        self.assertEqual(r["context"], "")
        self.assertEqual(r["label"], "not_run_host_unavailable")
        offline = native_full_context.assemble_full_context(task, ROLE, BUDGET)
        self.assertEqual(offline["label"], "offline_deterministic_full_context")
        self.assertNotEqual(offline["label"], "native")
        self.assertEqual(offline["arm"], "native_full_context")
        self.assertEqual(r["arm"], "native_full_context")

    def test_relaylint_arm_uses_real_compile(self):
        task, workdir = _pilot_task()
        r = relaylint_arm.run(task, ROLE, BUDGET, workdir)
        self.assertEqual(r["budget_scope"], "context_utf8_bytes_only")
        self.assertEqual(len(r["pack_sha256"]), 64)

    def test_competitors_recorded_not_run_never_zero(self):
        data = json.loads((REPO / "evals" / "baselines" / "competitors" / "competitors.json").read_text(encoding="utf-8"))
        self.assertEqual(data["status"], "NOT_RUN")
        self.assertGreaterEqual(len(data["competitors"]), 2)
        for c in data["competitors"]:
            self.assertEqual(c["install_status"], "NOT_RUN")
            self.assertIn("license", c)
            self.assertIn("pinned_version", c)


if __name__ == "__main__":
    unittest.main()
