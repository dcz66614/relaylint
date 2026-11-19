"""R1-03: reliable explicit handoff adapter (prepare -> validate -> adopt).

AC-22: a pack prepared at revision 1 must NOT be adoptable after the head
moves to revision 2 or the evidence changes, and a fully legal pack for
another role/budget must still be rejected by the adapter even though R0
validate_candidate passes it.
"""
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from relaylint.adapters.explicit import (  # noqa: E402
    HandoffError, RequestBoundary, adopt, prepare, prepare_for_mcp, validate)
from relaylint.core import canonical, parse_json, validate_candidate  # noqa: E402
from relaylint.store import Store  # noqa: E402
from tests.mcp_harness import (  # noqa: E402
    open_session, result_is_error, result_json, sdk_available)

AVAILABLE, SKIP_REASON = sdk_available()
REPO = Path(__file__).resolve().parents[1]
WORKER = REPO / "tests" / "_handoff_worker.py"
STORE_WORKER = REPO / "tests" / "_store_worker.py"


def make_workspace(base: Path, revision: int = 1, goal: str = "Do the handoff task."):
    evidence = f"evidence v{revision}\n".encode("utf-8")
    (base / "evidence.txt").write_bytes(evidence)
    task = {
        "schema_version": 1, "task_id": "handoff-task", "revision": revision,
        "goal": goal, "constraints": ["Only use the allowed root."],
        "items": [
            {"id": "step", "text": "Do the step.", "kind": "progress",
             "roles": ["*"], "mandatory": True, "depends_on": [],
             "evidence": {"path": "evidence.txt",
                          "sha256": hashlib.sha256(evidence).hexdigest()}},
            {"id": "note", "text": "A note.", "kind": "fact",
             "roles": ["*"], "mandatory": False, "depends_on": []},
        ],
    }
    (base / f"task-rev{revision}.json").write_text(
        json.dumps(task, ensure_ascii=False, indent=2), encoding="utf-8")
    return task


class ExplicitHandoffTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.task = make_workspace(self.root, 1)
        self.db = self.root / "state.sqlite"
        Store(self.db).append(self.task, 0, "initial")
        self.boundary = RequestBoundary(expected_role="worker", expected_budget_bytes=16384,
                                        host="test-host", task_id="handoff-task")

    def test_happy_path_prepare_validate_adopt(self):
        prepared = prepare(store_path=self.db, task_id="handoff-task",
                           root=self.root, role="worker", budget_bytes=16384)
        self.assertEqual(prepared["origin"], "store_head")
        self.assertEqual(prepared["revision"], 1)
        checked = validate(prepared, self.boundary, store_path=self.db, root=self.root)
        self.assertTrue(checked["valid"])
        adopted = adopt(prepared, self.boundary, store_path=self.db, root=self.root,
                        previous_context="OLD")
        self.assertEqual(adopted["status"], "adopted")
        self.assertEqual(adopted["revision"], 1)
        self.assertTrue(validate_candidate(self.task, self.root, adopted["pack"])["valid"])

    def test_race_revision_change_between_prepare_and_adopt(self):
        prepared = prepare(store_path=self.db, task_id="handoff-task",
                           root=self.root, role="worker", budget_bytes=16384)
        rev2 = make_workspace(self.root, 2, goal="Do the handoff task, revised.")
        Store(self.db).append(rev2, 1, "second")
        old_context = {"context": "previous active context", "revision": 1}
        with self.assertRaises(HandoffError) as ctx:
            adopt(prepared, self.boundary, store_path=self.db, root=self.root,
                  previous_context=old_context)
        self.assertEqual(ctx.exception.code, "stale_revision")
        # The caller's old context is untouched by the failed adopt.
        self.assertIs(ctx.exception.previous_context, old_context)
        self.assertEqual(old_context, {"context": "previous active context", "revision": 1})
        # Re-preparing against the new head succeeds.
        prepared2 = prepare(store_path=self.db, task_id="handoff-task",
                            root=self.root, role="worker", budget_bytes=16384)
        self.assertEqual(prepared2["revision"], 2)
        self.assertEqual(adopt(prepared2, self.boundary, store_path=self.db,
                               root=self.root)["status"], "adopted")

    def test_race_evidence_change_between_prepare_and_adopt(self):
        prepared = prepare(store_path=self.db, task_id="handoff-task",
                           root=self.root, role="worker", budget_bytes=16384)
        (self.root / "evidence.txt").write_bytes(b"tampered evidence\n")
        with self.assertRaises(HandoffError) as ctx:
            adopt(prepared, self.boundary, store_path=self.db, root=self.root,
                  previous_context="OLD")
        self.assertEqual(ctx.exception.code, "evidence_stale")
        self.assertEqual(ctx.exception.previous_context, "OLD")

    def test_legal_pack_for_wrong_role_or_budget_is_rejected(self):
        # A complete, legal pack for reviewer / another budget passes R0...
        reviewer_pack = prepare(store_path=self.db, task_id="handoff-task",
                                root=self.root, role="reviewer", budget_bytes=16384)
        self.assertTrue(validate_candidate(self.task, self.root,
                                           reviewer_pack["pack"])["valid"])
        # ...but the adapter must reject it against THIS request's boundary.
        with self.assertRaises(HandoffError) as ctx:
            adopt(reviewer_pack, self.boundary, store_path=self.db, root=self.root)
        self.assertEqual(ctx.exception.code, "role_mismatch")

        small_pack = prepare(store_path=self.db, task_id="handoff-task",
                             root=self.root, role="worker", budget_bytes=900)
        self.assertTrue(validate_candidate(self.task, self.root,
                                           small_pack["pack"])["valid"])
        with self.assertRaises(HandoffError) as ctx:
            adopt(small_pack, self.boundary, store_path=self.db, root=self.root)
        self.assertEqual(ctx.exception.code, "budget_mismatch")

    def test_owner_supplied_prepare_cannot_adopt_without_store_head(self):
        prepared = prepare(task=self.task, root=self.root, role="worker",
                           budget_bytes=16384)
        self.assertEqual(prepared["origin"], "owner_supplied")
        with self.assertRaises(HandoffError) as ctx:
            adopt(prepared, self.boundary, store_path=None, root=self.root)
        self.assertEqual(ctx.exception.code, "no_head")
        with self.assertRaises(HandoffError) as ctx:
            prepare(store_path=self.db, task=self.task, task_id="handoff-task",
                    root=self.root, role="worker", budget_bytes=16384)
        self.assertEqual(ctx.exception.code, "ambiguous_head")

    def test_prepare_for_mcp_returns_pack_without_claiming_adoption(self):
        result = prepare_for_mcp(store_path=self.db, task_id="handoff-task",
                                 root=self.root, role="worker", budget_bytes=16384)
        self.assertFalse(result["adopted"])
        self.assertEqual(result["host_action"], "adopt_in_host_boundary")
        self.assertIn("pack", result)
        self.assertTrue(validate_candidate(self.task, self.root, result["pack"])["valid"])

    def test_two_independent_processes_happy_path(self):
        prepared_path = self.root / "prepared.json"
        prep = subprocess.run([sys.executable, str(WORKER), "prepare", str(self.db),
                               "handoff-task", str(self.root), "worker", "16384",
                               str(prepared_path)], capture_output=True, text=True, encoding="utf-8", timeout=30)
        self.assertEqual(prep.returncode, 0, prep.stderr)
        self.assertTrue(prepared_path.exists())
        adop = subprocess.run([sys.executable, str(WORKER), "adopt", str(self.db),
                               str(self.root), str(prepared_path), "worker", "16384",
                               "handoff-task"], capture_output=True, text=True, encoding="utf-8", timeout=30)
        self.assertEqual(adop.returncode, 0, adop.stderr)
        self.assertEqual(json.loads(adop.stdout)["status"], "adopted")

    def test_two_independent_processes_race_is_stale(self):
        prepared_path = self.root / "prepared.json"
        prep = subprocess.run([sys.executable, str(WORKER), "prepare", str(self.db),
                               "handoff-task", str(self.root), "worker", "16384",
                               str(prepared_path)], capture_output=True, text=True, encoding="utf-8", timeout=30)
        self.assertEqual(prep.returncode, 0, prep.stderr)
        # A different process appends revision 2 before adoption.
        rev2 = make_workspace(self.root, 2, goal="Do the handoff task, revised.")
        rev2_path = self.root / "task-rev2.json"
        app = subprocess.run([sys.executable, str(STORE_WORKER), "append", str(self.db),
                              str(rev2_path), "1", "second"],
                             capture_output=True, text=True, encoding="utf-8", timeout=30)
        self.assertEqual(app.returncode, 0, app.stderr)
        adop = subprocess.run([sys.executable, str(WORKER), "adopt", str(self.db),
                               str(self.root), str(prepared_path), "worker", "16384",
                               "handoff-task"], capture_output=True, text=True, encoding="utf-8", timeout=30)
        self.assertEqual(adop.returncode, 2, adop.stdout)
        payload = json.loads(adop.stdout)
        self.assertEqual(payload["code"], "stale_revision")
        self.assertEqual(payload["previous_context"], "OLD-CONTEXT-MARKER")


@unittest.skipUnless(AVAILABLE, f"mcp SDK unavailable: {SKIP_REASON}")
class McpExplicitHandoffTests(unittest.IsolatedAsyncioTestCase):
    async def test_mcp_compiled_pack_flows_through_adapter(self):
        import tempfile as _tf
        from tests.test_mcp_stdio import make_root as mcp_root
        with _tf.TemporaryDirectory() as td:
            root = mcp_root(Path(td))
            task = parse_json((root / "task.json").read_text(encoding="utf-8"))
            db = root / "state.sqlite"
            Store(db).append(task, 0, "mcp-initial")
            boundary = RequestBoundary(expected_role="worker", expected_budget_bytes=16384,
                                       host="mcp-host", task_id="mcp-task")
            async with open_session(root) as session:
                compiled = await session.call_tool(
                    "relaylint_compile", {"contract_path": "task.json",
                                          "role": "worker", "budget_bytes": 16384})
                self.assertFalse(result_is_error(compiled), str(compiled))
                pack = result_json(compiled)
            prepared = {"task_id": "mcp-task", "revision": 1,
                        "snapshot_sha256": pack["snapshot_sha256"], "role": "worker",
                        "budget_bytes": 16384, "pack": pack, "origin": "mcp_client",
                        "prepared_at": "mcp-session"}
            adopted = adopt(prepared, boundary, store_path=db, root=root)
            self.assertEqual(adopted["status"], "adopted")
            self.assertEqual(adopted["revision"], 1)


if __name__ == "__main__":
    unittest.main()
