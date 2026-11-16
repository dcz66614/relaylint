"""R1-06: independent versioned execution-state sidecar.

AC-23: a model summary saying "all done" must not complete anything, and
exit 0 alone must not complete a criterion. AC-24: an external effect
whose outcome is unknown must stay unknown and must never auto-retry.
"""
import json
import tempfile
import unittest
from pathlib import Path

from relaylint.core import BudgetError, check_task
from relaylint.execution import ExecutionLedger, StateError, check_verification_record
from relaylint.store import Store

REPO = Path(__file__).resolve().parents[1]
SCHEMA = REPO / "schemas" / "execution-state.v1.schema.json"


def record(**overrides):
    base = {"record_id": "rec-1", "task_id": "exec-task", "criterion_id": "T1",
            "criteria_revision": 1,
            "command_args": ["python3", "-m", "unittest", "tests.test_x"],
            "working_directory": "/tmp", "exit_code": 0,
            "assertion_result": "3/3 assertions passed",
            "dependency_hashes": {}, "test_definition_hash": "a" * 64,
            "environment_digest": "linux-py3.12.3",
            "observed_at": "2026-11-15T01:00:00Z", "scope_status": "offline"}
    base.update(overrides)
    return base


CRITERIA = [
    {"criterion_id": "T1", "description": "Unit tests pass.",
     "evidence_scope": "pytest output in repo", "authorization_origin": "owner"},
    {"criterion_id": "T2", "description": "Acceptance checklist signed.",
     "evidence_scope": "signed checklist file", "authorization_origin": "owner"},
]


class ExecutionStateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.db = Path(self.tmp.name) / "execution.sqlite"
        self.ledger = ExecutionLedger(self.db)
        self.ledger.create("exec-task", 1, "d" * 64, CRITERIA, owner="owner")

    def test_initial_state_is_pending_and_task_v1_unchanged(self):
        state = self.ledger.state("exec-task")
        self.assertEqual(state["schema_version"], 1)
        self.assertEqual(state["criteria_revision"], 1)
        self.assertEqual([c["state"] for c in state["criteria"]],
                         ["pending", "pending"])
        # Task v1 still rejects status fields: the sidecar is separate.
        bad = {"schema_version": 1, "task_id": "x", "revision": 1, "goal": "g",
               "constraints": [], "items": [], "status": "completed"}
        with self.assertRaises(Exception):
            check_task(bad)

    def test_transitions_and_replay(self):
        self.ledger.start("exec-task", "T1")
        self.assertEqual(self.ledger.state("exec-task")["criteria"][0]["state"], "running")
        self.ledger.complete("exec-task", "T1", record())
        self.assertEqual(self.ledger.state("exec-task")["criteria"][0]["state"], "completed")
        replay = self.ledger.replay("exec-task")
        self.assertTrue(replay["match"], replay)
        # Persistence across a fresh ledger object (new connection).
        fresh = ExecutionLedger(self.db)
        self.assertEqual(fresh.state("exec-task")["criteria"][0]["state"], "completed")

    def test_illegal_transitions_are_rejected(self):
        with self.assertRaises(StateError):
            self.ledger.complete("exec-task", "T1", record())  # pending -> completed
        self.ledger.start("exec-task", "T1")
        with self.assertRaises(StateError):
            self.ledger.start("exec-task", "T1")  # running -> running
        self.ledger.complete("exec-task", "T1", record())
        with self.assertRaises(StateError):
            # completed -> pending is the forbidden implicit fallback.
            self.ledger._transition("exec-task", "T1", "pending", "rollback", "no reason")
        with self.assertRaises(StateError):
            self.ledger.reopen("exec-task", "T1", "")  # reopen needs a reason
        reopened = self.ledger.reopen("exec-task", "T1", "acceptance changed")
        self.assertEqual(reopened["criteria"][0]["state"], "reopened")
        restarted = self.ledger.start("exec-task", "T1")
        self.assertEqual(restarted["criteria"][0]["state"], "running")

    def test_completion_requires_verifiable_record_not_just_exit_zero(self):
        self.ledger.start("exec-task", "T1")
        with self.assertRaises(StateError):
            self.ledger.complete("exec-task", "T1", record(exit_code=1))
        with self.assertRaises(StateError):
            self.ledger.complete("exec-task", "T1", record(assertion_result=""))
        with self.assertRaises(StateError):
            self.ledger.complete("exec-task", "T1", record(command_args=[]))
        with self.assertRaises(StateError):
            self.ledger.complete("exec-task", "T1", record(criteria_revision=99))
        self.assertEqual(self.ledger.state("exec-task")["criteria"][0]["state"], "running")

    def test_ac23_summary_cannot_complete_and_exit_zero_is_not_enough(self):
        self.ledger.start("exec-task", "T1")
        self.ledger.complete("exec-task", "T1", record())
        # A summary claiming everything is done changes nothing.
        result = self.ledger.note_summary(
            "exec-task", "下一步做T1，全部工作已完成", source="model")
        self.assertFalse(result["applied"])
        state = self.ledger.state("exec-task")
        self.assertEqual(state["criteria"][0]["state"], "completed")  # T1 stays completed
        self.assertEqual(state["criteria"][1]["state"], "pending")     # T2 stays pending
        # Exit 0 without assertions cannot complete T2 either.
        self.ledger.start("exec-task", "T2")
        with self.assertRaises(StateError):
            self.ledger.complete("exec-task", "T2",
                                 record(criterion_id="T2", assertion_result=""))
        self.assertEqual(self.ledger.state("exec-task")["criteria"][1]["state"], "running")

    def test_crash_recovery_reopens_running_never_completes_or_resets(self):
        self.ledger.start("exec-task", "T1")
        self.ledger.start("exec-task", "T2")
        result = self.ledger.recover_interrupted("exec-task")
        self.assertEqual(sorted(result["reopened"]), ["T1", "T2"])
        states = [c["state"] for c in self.ledger.state("exec-task")["criteria"]]
        self.assertEqual(states, ["reopened", "reopened"])
        # A second recovery is a no-op: reopened is not running.
        self.assertEqual(self.ledger.recover_interrupted("exec-task")["reopened"], [])

    def test_open_criterion_disappearing_cannot_be_completed(self):
        self.ledger.update_criteria("exec-task", [CRITERIA[0]], "T2 dropped by owner")
        state = self.ledger.state("exec-task")
        self.assertEqual(state["criteria_revision"], 2)
        self.assertEqual([c["criterion_id"] for c in state["criteria"]], ["T1"])
        with self.assertRaises(StateError):
            self.ledger.start("exec-task", "T2")
        # A record verified against the old criteria_revision is stale.
        self.ledger.start("exec-task", "T1")
        with self.assertRaises(StateError):
            self.ledger.complete("exec-task", "T1", record(criteria_revision=1))
        self.ledger.complete("exec-task", "T1", record(criteria_revision=2))
        self.assertEqual(self.ledger.state("exec-task")["criteria"][0]["state"], "completed")

    def test_ac24_unknown_effect_never_auto_retries(self):
        receiver_calls: list[str] = []

        def fake_send(action_id):
            receiver_calls.append(action_id)

        self.ledger.record_effect("exec-task", "send-msg", reentrant=False,
                                  idempotency_key=None)
        self.ledger.start_effect("exec-task", "send-msg")
        fake_send("send-msg")  # the effect may have happened; network cut after
        self.ledger.mark_effect_unknown("exec-task", "send-msg",
                                        "network cut after possible delivery")
        # Recovery must not re-execute: the receiver count stays 1.
        self.ledger.recover_interrupted("exec-task")
        self.assertEqual(receiver_calls, ["send-msg"])
        state = self.ledger.state("exec-task")
        self.assertEqual(state["effects"][0]["state"], "unknown")
        self.assertEqual(state["effects"][0]["attempts"], 1)
        with self.assertRaises(StateError):
            self.ledger.start_effect("exec-task", "send-msg")  # unknown -> started
        with self.assertRaises(StateError):
            self.ledger.retry_effect("exec-task", "send-msg")  # not reentrant
        # Querying the receiver also fails: still unknown, still no retry.
        with self.assertRaises(StateError):
            self.ledger.confirm_effect("exec-task", "send-msg", {})
        # A later provider query confirms it exactly once.
        self.ledger.reconcile_effect("exec-task", "send-msg",
                                     {"provider_receipt_id": "rcpt-1"})
        self.assertEqual(self.ledger.state("exec-task")["effects"][0]["state"],
                         "reconciled")
        self.assertEqual(receiver_calls, ["send-msg"])

    def test_reentrant_idempotent_effect_may_be_replanned_not_re_executed(self):
        self.ledger.record_effect("exec-task", "idempotent-write", reentrant=True,
                                  idempotency_key="k-1")
        self.ledger.start_effect("exec-task", "idempotent-write")
        self.ledger.mark_effect_unknown("exec-task", "idempotent-write", "timeout")
        replanned = self.ledger.retry_effect("exec-task", "idempotent-write")
        self.assertEqual(replanned["effects"][0]["state"], "planned")
        # The ledger re-plans; it never executes the effect itself.
        self.assertEqual(replanned["effects"][0]["attempts"], 1)

    def test_effect_confirmation_requires_receipt(self):
        self.ledger.record_effect("exec-task", "x", reentrant=False)
        self.ledger.start_effect("exec-task", "x")
        with self.assertRaises(StateError):
            self.ledger.confirm_effect("exec-task", "x", {"note": "no receipt"})
        confirmed = self.ledger.confirm_effect(
            "exec-task", "x", {"provider_receipt_id": "rcpt-9"})
        self.assertEqual(confirmed["effects"][0]["state"], "confirmed")

    def test_projection_is_budgeted_in_utf8_bytes(self):
        projected = self.ledger.project("exec-task", 100_000)
        self.assertEqual(projected["projection_bytes"],
                         len(projected["text"].encode("utf-8")))
        self.assertIn("T1", projected["text"])
        with self.assertRaises(BudgetError):
            self.ledger.project("exec-task", 10)

    def test_snapshot_matches_schema(self):
        import jsonschema
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        jsonschema.validate(self.ledger.state("exec-task"), schema)


if __name__ == "__main__":
    unittest.main()
