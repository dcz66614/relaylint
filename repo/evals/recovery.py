"""Standalone recovery script (R2-06).

Usage: python evals/recovery.py <store.db> [<ledger.db>]
Prints JSON: SQLite integrity, per-task head revisions, ledger states
and effect states. Idempotent and read-only apart from opening the DBs
(WAL mode); it never replays an unknown external effect.
"""
from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))


def inspect_store(path: Path) -> dict:
    db = sqlite3.connect(str(path))
    try:
        integrity = db.execute("PRAGMA integrity_check").fetchone()[0]
        tasks = [{"task_id": r[0], "revision": r[1], "snapshot_sha256": r[2]}
                 for r in db.execute("SELECT task_id, revision, snapshot_sha256 FROM tasks ORDER BY task_id")]
        events = db.execute("SELECT COUNT(*) FROM events").fetchone()[0]
        return {"path": str(path), "integrity_check": integrity,
                "tasks": tasks, "event_count": events}
    finally:
        db.close()


def inspect_ledger(path: Path) -> dict:
    from relaylint.execution import ExecutionLedger
    ledger = ExecutionLedger(path)
    db = sqlite3.connect(str(path))
    try:
        task_ids = [r[0] for r in db.execute("SELECT task_id FROM task_meta ORDER BY task_id")]
        states = {tid: ledger.state(tid) for tid in task_ids}
        effects = [{"task_id": r[0], "action_id": r[1], "state": r[2], "attempts": r[3]}
                   for r in db.execute("SELECT task_id, action_id, state, attempts FROM effects ORDER BY task_id, action_id")]
        return {"path": str(path), "states": states, "effects": effects}
    finally:
        db.close()


def main():
    # The result JSON prints ensure_ascii=False and includes str(path),
    # which can be non-ASCII: reconfigure stdio to UTF-8 first, as in
    # relaylint.__main__, so a cp1252 Windows pipe cannot raise
    # UnicodeEncodeError here (CI run #8, Windows, same class).
    for _stream in (sys.stdout, sys.stderr):
        try:
            _stream.reconfigure(encoding="utf-8")
        except Exception:
            pass
    store = inspect_store(Path(sys.argv[1]))
    result = {"store": store, "exactly_once_claim": False,
              "note": "Local SQLite transactions guarantee at-most-one committed revision per CAS winner; external effects are at-least-once-unknown unless a receipt exists. No exactly-once claim is made."}
    if len(sys.argv) > 2:
        result["ledger"] = inspect_ledger(Path(sys.argv[2]))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
