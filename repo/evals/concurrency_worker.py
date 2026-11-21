"""Concurrency worker: one process, one Store/ledger action.

Modes:
  append        -- Store.append(task, expected_revision, idempotency_key);
                   exit 0 on success, 2 on ConflictError, 3 on other errors.
  crash_prepare -- create ledger task, start a criterion, then kill itself abruptly
                   (interrupted between prepare and adopt).
  crash_effect  -- record + start an external effect, then kill itself abruptly
                   (interrupted after external started, before confirmation).
  kill_before_append -- kill itself abruptly before any write (pre-commit crash).
  kill_after_append  -- append, then kill itself abruptly (post-commit crash).
Stdout is one JSON line describing the outcome.
"""
from __future__ import annotations

import json
import os
import signal
import sys

def _kill_self():
    """Abrupt self-termination, the SIGKILL equivalent.

    signal.SIGKILL does not exist on Windows; os._exit(137) is the
    portable abrupt termination there (no cleanup, exit code 137, which
    the parent counts as killed because rc != 0). On POSIX, real SIGKILL.
    """
    if os.name == "posix":
        os.kill(os.getpid(), signal.SIGKILL)
    else:
        sys.stdout.flush()
        sys.stderr.flush()
        os._exit(137)

from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from relaylint.core import ConflictError, digest  # noqa: E402
from relaylint.execution import ExecutionLedger  # noqa: E402
from relaylint.store import Store  # noqa: E402


def _out(obj):
    print(json.dumps(obj, ensure_ascii=False))
    sys.stdout.flush()


def main():
    # _out() prints ensure_ascii=False JSON (task-derived error text can
    # be non-ASCII): reconfigure stdio to UTF-8 first, as in
    # relaylint.__main__, so a cp1252 Windows pipe cannot raise
    # UnicodeEncodeError here (CI run #8, Windows, same class).
    for _stream in (sys.stdout, sys.stderr):
        try:
            _stream.reconfigure(encoding="utf-8")
        except Exception:
            pass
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
        _kill_self()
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
        _kill_self()
        return 0
    if mode == "kill_before_append":
        _kill_self()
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
        _kill_self()
        return 0
    raise ValueError(f"unknown mode {mode}")


if __name__ == "__main__":
    raise SystemExit(main())
