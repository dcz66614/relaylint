"""Subprocess worker for cross-process Store tests (R0-04).

Usage: python3 _store_worker.py <mode> <db> [args...]
Modes:
  append <task_json> <expected_revision> <key> [go_file]
  load <task_id>
  count
  integrity
  append_then_sleep <task_json> <expected_revision> <key> <seconds>
Prints JSON to stdout; on RelayLintError prints {"error": <Type>} and exits 2.
"""
import json
import os
import sqlite3
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from relaylint.core import parse_json  # noqa: E402
from relaylint.store import Store  # noqa: E402


def main():
    mode, db = sys.argv[1], sys.argv[2]
    try:
        if mode == "append":
            task = parse_json(Path(sys.argv[3]).read_text(encoding="utf-8"))
            expected, key = int(sys.argv[4]), sys.argv[5]
            if len(sys.argv) > 6:  # barrier: wait for go file before appending
                go = sys.argv[6]
                for _ in range(100):
                    if os.path.exists(go):
                        break
                    time.sleep(0.05)
            print(json.dumps(Store(Path(db)).append(task, expected, key)))
        elif mode == "append_then_sleep":
            task = parse_json(Path(sys.argv[3]).read_text(encoding="utf-8"))
            result = Store(Path(db)).append(task, int(sys.argv[4]), sys.argv[5])
            print(json.dumps(result), flush=True)
            time.sleep(float(sys.argv[6]))
        elif mode == "load":
            task = Store(Path(db)).load(sys.argv[3])
            print(json.dumps({"task_id": task["task_id"], "revision": task["revision"]}))
        elif mode == "count":
            with sqlite3.connect(db) as conn:
                n = conn.execute("SELECT COUNT(*) FROM events").fetchone()[0]
                rev = conn.execute("SELECT revision FROM tasks").fetchone()
            print(json.dumps({"events": n, "revision": rev[0] if rev else None}))
        elif mode == "integrity":
            with sqlite3.connect(db) as conn:
                rows = conn.execute("PRAGMA integrity_check").fetchall()
            print(json.dumps({"integrity_check": [r[0] for r in rows]}))
        else:
            raise SystemExit(f"unknown mode {mode}")
    except Exception as exc:  # report error type; exit 2 like the CLI
        print(json.dumps({"error": type(exc).__name__, "message": str(exc)}))
        raise SystemExit(2)


if __name__ == "__main__":
    main()
