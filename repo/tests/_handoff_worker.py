"""Subprocess worker for cross-process explicit-handoff tests (R1-03).

Usage:
  python3 _handoff_worker.py prepare <db> <task_id> <root> <role> <budget> <out_json>
  python3 _handoff_worker.py adopt <db> <root> <prepared_json> <role> <budget> <task_id>
Prints JSON to stdout; on HandoffError prints {"error": ..., "code": ...}
and exits 2. The previous context is passed as a literal marker via
--previous to prove it is returned unchanged on failure.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from relaylint.adapters.explicit import (  # noqa: E402
    HandoffError, RequestBoundary, adopt, prepare)


def main() -> int:
    mode = sys.argv[1]
    try:
        if mode == "prepare":
            _, _, db, task_id, root, role, budget, out = sys.argv
            prepared = prepare(store_path=Path(db), task_id=task_id,
                               root=Path(root), role=role, budget_bytes=int(budget))
            Path(out).write_text(json.dumps(prepared, ensure_ascii=False, indent=2),
                                 encoding="utf-8")
            print(json.dumps({"status": "prepared", "revision": prepared["revision"],
                              "snapshot_sha256": prepared["snapshot_sha256"]}))
            return 0
        if mode == "adopt":
            _, _, db, root, prepared_path, role, budget, task_id = sys.argv
            prepared = json.loads(Path(prepared_path).read_text(encoding="utf-8"))
            boundary = RequestBoundary(expected_role=role,
                                       expected_budget_bytes=int(budget),
                                       host="worker-process", task_id=task_id)
            result = adopt(prepared, boundary, store_path=Path(db),
                           root=Path(root), previous_context="OLD-CONTEXT-MARKER")
            print(json.dumps({"status": result["status"], "revision": result["revision"],
                              "snapshot_sha256": result["snapshot_sha256"]}))
            return 0
        raise SystemExit(f"unknown mode {mode}")
    except HandoffError as exc:
        print(json.dumps({"error": type(exc).__name__, "code": exc.code,
                          "message": str(exc),
                          "previous_context": exc.previous_context}))
        return 2
    except Exception as exc:  # noqa: BLE001 - report error type; exit 2 like the CLI
        print(json.dumps({"error": type(exc).__name__, "message": str(exc)}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
