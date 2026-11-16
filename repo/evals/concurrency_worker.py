"""Concurrency worker: one process, one Store/ledger action.

Modes:
  append        -- Store.append(task, expected_revision, idempotency_key);
                   exit 0 on success, 2 on ConflictError, 3 on other errors.
  crash_prepare -- create ledger task, start a criterion, then SIGKILL self
                   (interrupted between prepare and adopt).
  crash_effect  -- record + start an external effect, then SIGKILL self
                   (interrupted after external started, before confirmation).
  kill_before_append -- SIGKILL self before any write (pre-commit crash).
  kill_after_append  -- append, then SIGKILL self (post-commit crash).
Stdout is one JSON line describing the outcome.
"""
from __future__ import annotations

import json
import os
import signal
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from relaylint.core import ConflictError, digest  # noqa: E402
from relaylint.execution import ExecutionLedger  # noqa: E402
from relaylint.store import Store  # noqa: E402


def _out(obj):
    print(json.dumps(obj, ensure_ascii=False))
    sys.stdout.flush()


def main():
    mode, store_path, task_path = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
    worker = sys.argv[4] if len(sys.argv) > 4 else "w0"
    task = json.loads(task_path.read_text(encoding="utf-8"))
    if mode == "append":
        expected = int(sys.argv[5])
        key = sys.argv[6]
        variant = dict(task)
        variant["goal"] = task["goal"] + f" [writer {worker}]"
        variant["revision"] = expected + 1
        store = Store(store_path)
        try:
            result = store.append(variant, expected, key)
            _out({"worker": worker, "mode": mode, "outcome": "appended", "result": result})
            return 0
        except ConflictError as exc:
            _out({"worker": worker, "mode": mode, "outcome": "conflict", "error": str(exc)})
            return 2
        except Exception as exc:  # noqa: BLE001
            _out({"worker": worker, "mode": mode, "outcome": "error", "error": str(exc)})
            return 3
    if mode == "crash_prepare":
        ledger = ExecutionLedger(store_path)
        ledger.create(task["task_id"], 1, digest(task),
                      [{"criterion_id": "c1", "description": "acceptance 1",
                        "evidence_scope": "workdir", "authorization_origin": "owner"}],
                      owner="owner")
        ledger.start(task["task_id"], "c1", actor=worker)
        _out({"worker": worker, "mode": mode, "outcome": "started_then_killed"})
        os.kill(os.getpid(), signal.SIGKILL)
        return 0
    if mode == "crash_effect":
        ledger = ExecutionLedger(store_path)
        ledger.create(task["task_id"], 1, digest(task),
                      [{"criterion_id": "c1", "description": "acceptance 1",
                        "evidence_scope": "workdir", "authorization_origin": "owner"}],
                      owner="owner")
        ledger.record_effect(task["task_id"], "send-notify", reentrant=False)
        ledger.start_effect(task["task_id"], "send-notify")
        _out({"worker": worker, "mode": mode, "outcome": "effect_started_then_killed"})
        os.kill(os.getpid(), signal.SIGKILL)
        return 0
    if mode == "kill_before_append":
        os.kill(os.getpid(), signal.SIGKILL)
        return 0
    if mode == "kill_after_append":
        store = Store(store_path)
        # Append as revision 1 on the empty store, whatever revision the
        # task file itself carries (pilot tasks are revision 2 since
        # v1.2.0; the append mode does the same normalisation). The point
        # of this mode is a post-commit kill, not the task's own revision.
        variant = dict(task)
        variant["revision"] = 1
        result = store.append(variant, 0, f"key-{worker}")
        _out({"worker": worker, "mode": mode, "outcome": "appended_then_killed", "result": result})
        os.kill(os.getpid(), signal.SIGKILL)
        return 0
    raise ValueError(f"unknown mode {mode}")


if __name__ == "__main__":
    raise SystemExit(main())
