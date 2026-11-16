"""Explicit handoff demo (R1-03): prepare -> validate -> adopt, plus the race.

Run from repo/:
    PYTHONPATH=src python3 examples/handoff/run_handoff.py
Prints one JSON object per step. No host, no model, no network.
"""
from __future__ import annotations

import hashlib
import json
import tempfile
from pathlib import Path

from relaylint.adapters.explicit import (
    HandoffError, RequestBoundary, adopt, prepare)
from relaylint.core import canonical
from relaylint.store import Store


def build(root: Path, revision: int, goal: str):
    evidence = f"handoff evidence v{revision}\n".encode("utf-8")
    (root / "evidence.txt").write_bytes(evidence)
    task = {"schema_version": 1, "task_id": "demo-handoff", "revision": revision,
            "goal": goal, "constraints": ["Only use the allowed root."],
            "items": [{"id": "step", "text": "Do the demo step.", "kind": "progress",
                       "roles": ["*"], "mandatory": True, "depends_on": [],
                       "evidence": {"path": "evidence.txt",
                                    "sha256": hashlib.sha256(evidence).hexdigest()}}]}
    (root / "task.json").write_text(json.dumps(task, ensure_ascii=False, indent=2),
                                    encoding="utf-8")
    return task


def main():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        task = build(root, 1, "Demo the explicit handoff.")
        db = root / "state.sqlite"
        Store(db).append(task, 0, "demo-initial")
        boundary = RequestBoundary(expected_role="worker", expected_budget_bytes=16384,
                                   host="demo-host", task_id="demo-handoff")
        prepared = prepare(store_path=db, task_id="demo-handoff",
                           root=root, role="worker", budget_bytes=16384)
        print(json.dumps({"step": "prepare", "revision": prepared["revision"],
                          "snapshot_sha256": prepared["snapshot_sha256"][:16]}))
        adopted = adopt(prepared, boundary, store_path=db, root=root,
                        previous_context="OLD-CONTEXT")
        print(json.dumps({"step": "adopt", "status": adopted["status"],
                          "revision": adopted["revision"]}))
        # Race: head moves after prepare, adopt must refuse and keep old context.
        rev2 = build(root, 2, "Demo the explicit handoff, revised.")
        Store(db).append(rev2, 1, "demo-second")
        stale = prepare(store_path=db, task_id="demo-handoff",
                        root=root, role="worker", budget_bytes=16384)
        # Simulate a stale prepared pack by adopting the rev1 pack again.
        try:
            adopt(prepared, boundary, store_path=db, root=root,
                  previous_context="OLD-CONTEXT")
        except HandoffError as exc:
            print(json.dumps({"step": "adopt_stale_pack", "status": "rejected",
                              "code": exc.code,
                              "previous_context": exc.previous_context}))
        fresh = adopt(stale, boundary, store_path=db, root=root)
        print(json.dumps({"step": "adopt_fresh_pack", "status": fresh["status"],
                          "revision": fresh["revision"]}))


if __name__ == "__main__":
    main()
