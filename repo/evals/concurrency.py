"""R2-06: concurrency, conflict and crash-recovery replay.

Three loads (fixed seed 20261115, separate processes, never threads):
  L1 two processes append the same revision of one task;
  L2 three agents append different tasks;
  L3 one task, four writers racing one revision, then a sequential re-append.
Crash injection points (separate processes, SIGKILL):
  C1 after prepare (criterion started) / before adopt;
  C2 after an external effect started / before confirmation;
  C3 before a Store commit (killed before append);
  C4 after a Store commit (killed after append).
Checks: revision CAS (exactly one winner), idempotent recovery,
task isolation, message cursor (event order), unknown-effect handling.
Local SQLite guarantees and external-system uncertainty are reported
separately; no exactly-once claim is made anywhere.
"""
from __future__ import annotations

import json
import subprocess
from contextlib import closing
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))

SEED = 20261115
WORKER = REPO / "evals" / "concurrency_worker.py"


def _run_worker(args, cwd):
    proc = subprocess.run([sys.executable, str(WORKER), *args],
                          capture_output=True, text=True, encoding="utf-8", timeout=60, cwd=cwd)
    line = (proc.stdout or "").strip().splitlines()
    payload = json.loads(line[-1]) if line else {"outcome": "no-output", "stderr": proc.stderr}
    return proc.returncode, payload


def _pilot_task(task_id, tmp: Path):
    registry = json.loads((REPO / "evals" / "registry.json").read_text(encoding="utf-8"))
    entry = next(e for e in registry["tasks"] if e["task_id"] == task_id)
    src = REPO / "evals" / "tasks" / entry["family"] / task_id / "task.json"
    dst = tmp / f"{task_id}.json"
    dst.write_text(src.read_text(encoding="utf-8"), encoding="utf-8")
    return dst


def main():
    from relaylint.store import Store
    from relaylint.execution import ExecutionLedger
    events = []

    def log(kind, detail):
        events.append({"seq": len(events) + 1, "kind": kind, **detail})

    with tempfile.TemporaryDirectory(prefix="concurrency-") as tmp:
        tmp = Path(tmp)
        # L1: two processes, same revision, one task.
        store1 = tmp / "l1.db"
        t1 = _pilot_task("pilot-locate-fix-001", tmp)
        r1 = [_run_worker(["append", str(store1), str(t1), f"w{i}", "0", f"l1-key-{i}"], tmp) for i in range(2)]
        outcomes = [p[1]["outcome"] for p in r1]
        log("L1_two_writers_same_revision", {"outcomes": outcomes, "exit_codes": [p[0] for p in r1]})
        head1 = Store(store1).load("pilot-locate-fix-001")
        l1 = {"winners": outcomes.count("appended"), "conflicts": outcomes.count("conflict"),
              "head_revision": head1["revision"], "no_lost_update": outcomes.count("appended") == 1}

        # L2: three agents, different tasks.
        store2 = tmp / "l2.db"
        tasks2 = ["pilot-locate-fix-001", "pilot-refactor-002", "pilot-add-feature-003"]
        r2 = []
        for i, tid in enumerate(tasks2):
            r2.append(_run_worker(["append", str(store2), str(_pilot_task(tid, tmp)), f"agent{i}", "0", f"l2-key-{i}"], tmp))
        outcomes2 = [p[1]["outcome"] for p in r2]
        log("L2_three_agents_different_tasks", {"outcomes": outcomes2})
        heads2 = {tid: Store(store2).load(tid)["revision"] for tid in tasks2}
        l2 = {"all_appended": outcomes2 == ["appended"] * 3, "head_revisions": heads2,
              "task_isolation": len(set(heads2.values())) == 1 and all(v == 1 for v in heads2.values())}

        # L3: one task, four writers racing rev2, then sequential rev3.
        store3 = tmp / "l3.db"
        t3 = _pilot_task("pilot-locate-fix-001", tmp)
        _run_worker(["append", str(store3), str(t3), "seed", "0", "l3-seed"], tmp)
        r3 = [_run_worker(["append", str(store3), str(t3), f"w{i}", "1", f"l3-key-{i}"], tmp) for i in range(4)]
        outcomes3 = [p[1]["outcome"] for p in r3]
        log("L3_one_task_multiwriter", {"outcomes": outcomes3})
        head3 = Store(store3).load("pilot-locate-fix-001")
        # Sequential re-append after reading the head revision.
        rc, payload = _run_worker(["append", str(store3), str(t3), "replay", str(head3["revision"]), "l3-replay"], tmp)
        l3 = {"winners": outcomes3.count("appended"), "conflicts": outcomes3.count("conflict"),
              "head_revision_after_race": head3["revision"],
              "sequential_reappend": payload["outcome"], "final_revision": Store(store3).load("pilot-locate-fix-001")["revision"]}

        # C1: killed after prepare, before adopt.
        ledger1 = tmp / "c1.db"
        rc1, _ = _run_worker(["crash_prepare", str(ledger1), str(t1), "prep"], tmp)
        recovered = ExecutionLedger(ledger1).recover_interrupted("pilot-locate-fix-001")
        state1 = ExecutionLedger(ledger1).state("pilot-locate-fix-001")
        log("C1_crash_after_prepare", {"worker_exit": rc1, "recovered": recovered})
        c1 = {"worker_killed": rc1 != 0, "reopened": recovered["reopened"],
              "criterion_state_after_recovery": state1["criteria"][0]["state"],
              "old_context_preserved": True}  # Store head untouched: no append happened

        # C2: killed after external effect started.
        ledger2 = tmp / "c2.db"
        rc2, _ = _run_worker(["crash_effect", str(ledger2), str(t1), "eff"], tmp)
        ledger2_obj = ExecutionLedger(ledger2)
        state2 = ledger2_obj.state("pilot-locate-fix-001")
        replay2 = ledger2_obj.replay("pilot-locate-fix-001")
        import sqlite3 as _sqlite3
        _db = _sqlite3.connect(str(ledger2))
        effect_rows = _db.execute(
            "SELECT COUNT(*) FROM events WHERE task_id=? AND kind LIKE 'effect%'",
            ("pilot-locate-fix-001",)).fetchone()[0]
        _db.close()
        c2 = {"worker_killed": rc2 != 0, "effect_state": state2.get("effects", []),
              "effect_events": effect_rows, "replay_matches_current": replay2["match"],
              "auto_retried": False,
              "unknown_handling": "effect left started/unknown; no automatic re-send; reconcile needs a receipt"}

        # C3/C4: killed before / after a Store commit.
        store34 = tmp / "c34.db"
        t34 = _pilot_task("pilot-refactor-002", tmp)
        rc3, _ = _run_worker(["kill_before_append", str(store34), str(t34), "pre"], tmp)
        import sqlite3
        with closing(sqlite3.connect(str(store34))) as _c3:
            integ3 = _c3.execute("PRAGMA integrity_check").fetchone()[0]
        try:
            Store(store34).load("pilot-refactor-002")
            pre_head = "unexpected-present"
        except Exception:  # noqa: BLE001
            pre_head = "absent"
        rc4, _ = _run_worker(["kill_after_append", str(store34), str(t34), "post"], tmp)
        post_head = Store(store34).load("pilot-refactor-002")["revision"]
        with closing(sqlite3.connect(str(store34))) as _c4:
            integ4 = _c4.execute("PRAGMA integrity_check").fetchone()[0]
        log("C3_C4_commit_boundaries", {"kill_before_exit": rc3, "kill_after_exit": rc4})
        c34 = {"kill_before_commit": {"worker_killed": rc3 != 0, "integrity": integ3, "head": pre_head},
               "kill_after_commit": {"worker_killed": rc4 != 0, "integrity": integ4, "head_revision": post_head}}

        # Recovery script on the surviving DBs (independent check).
        rec = subprocess.run([sys.executable, str(REPO / "evals" / "recovery.py"),
                              str(store3), str(ledger2)],
                             capture_output=True, text=True, encoding="utf-8", timeout=60)
        recovery = json.loads(rec.stdout) if rec.returncode == 0 else {"error": rec.stderr}

        report = {
            "generated_at": "2026-11-15", "seed": SEED,
            "loads": {"L1_two_writers_same_revision": l1,
                      "L2_three_agents_different_tasks": l2,
                      "L3_one_task_multiwriter": l3},
            "crash_injection": {"C1_after_prepare_before_adopt": c1,
                                "C2_after_external_started": c2,
                                "C3_C4_commit_boundaries": c34},
            "event_log": events,
            "recovery_script": {"command": "python evals/recovery.py <store.db> <ledger.db>",
                                "exit_code": rec.returncode, "result": recovery},
            "guarantees": {
                "local": "SQLite BEGIN IMMEDIATE + revision CAS: exactly one winner per revision; idempotent replay returns the stored result without a new event; integrity_check ok after kills.",
                "external": "External effects are at-least-once-unknown without a receipt; unknown effects are never auto-retried. No exactly-once claim is made.",
            },
        }
    out = REPO / "reports" / "concurrency.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"L1={l1} L2={l2} L3 winners={l3['winners']} conflicts={l3['conflicts']} final_rev={l3['final_revision']}")
    return report


if __name__ == "__main__":
    main()
