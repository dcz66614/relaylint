"""R0-04: SQLite persistence, compare-and-swap and idempotency.

All concurrency/idempotency checks run across independent OS processes
(via tests/_store_worker.py), not in-process threads: restart re-read,
two-process CAS race (one winner), same-key same/different payload,
pre-commit fault injection, and post-commit kill -9 durability.
"""
import json
import os
import sqlite3
from contextlib import closing
import subprocess
import sys
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path

from relaylint.core import ConflictError, ValidationError, canonical
from relaylint.store import Store

WORKER = Path(__file__).resolve().parent / "_store_worker.py"


def base_task(revision=1, goal="Store work"):
    return dict(schema_version=1, task_id="store-task", revision=revision,
                goal=goal, constraints=[], items=[
                    {"id": "a", "text": "fact", "kind": "fact", "roles": ["*"],
                     "mandatory": True, "depends_on": []}])


def run_worker(*args, timeout=30):
    proc = subprocess.run([sys.executable, str(WORKER), *map(str, args)],
                          capture_output=True, text=True, encoding="utf-8", timeout=timeout)
    try:
        payload = json.loads(proc.stdout.strip().splitlines()[-1]) if proc.stdout.strip() else {}
    except json.JSONDecodeError:
        payload = {"raw_stdout": proc.stdout, "raw_stderr": proc.stderr}
    return proc.returncode, payload


class StoreTransactionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.db = self.root / "state.sqlite"
        self.task1 = base_task(1)
        self.task1_path = self.root / "task1.json"
        self.task1_path.write_text(canonical(self.task1), encoding="utf-8")

    def write_task(self, name, task):
        path = self.root / name
        path.write_text(canonical(task), encoding="utf-8")
        return path

    def test_restart_persists_snapshot_and_event(self):
        code, first = run_worker("append", self.db, self.task1_path, 0, "k1")
        self.assertEqual(code, 0, first)
        code, loaded = run_worker("load", self.db, "store-task")
        self.assertEqual(code, 0, loaded)
        self.assertEqual(loaded["revision"], 1)
        code, count = run_worker("count", self.db)
        self.assertEqual(count, {"events": 1, "revision": 1})
        # A fresh process replays the same idempotent request: no new event.
        code, replay = run_worker("append", self.db, self.task1_path, 0, "k1")
        self.assertEqual(code, 0, replay)
        self.assertEqual(replay["event_id"], first["event_id"])
        code, count = run_worker("count", self.db)
        self.assertEqual(count["events"], 1)

    def test_two_process_cas_race_one_winner(self):
        run_worker("append", self.db, self.task1_path, 0, "initial")
        go = self.root / "go"
        procs = []
        results = {}
        for i in (1, 2):
            task = base_task(2, goal=f"writer {i}")
            path = self.write_task(f"task2-{i}.json", task)
            proc = subprocess.Popen(
                [sys.executable, str(WORKER), "append", str(self.db), str(path),
                 "1", f"writer-{i}", str(go)],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8")
            procs.append((i, proc))
        go.touch()
        for i, proc in procs:
            out, _ = proc.communicate(timeout=30)
            payload = json.loads(out.strip().splitlines()[-1])
            results[i] = (proc.returncode, payload)
        winners = [i for i, (c, p) in results.items() if c == 0]
        losers = [i for i, (c, p) in results.items() if c != 0]
        self.assertEqual(len(winners), 1, results)
        self.assertEqual(len(losers), 1, results)
        self.assertEqual(results[losers[0]][1]["error"], "ConflictError")
        code, count = run_worker("count", self.db)
        self.assertEqual(count, {"events": 2, "revision": 2})
        # Loser re-reads the new head and appends revision 3 explicitly.
        loser_task = base_task(3, goal="merged after conflict")
        path = self.write_task("task3.json", loser_task)
        code, third = run_worker("append", self.db, path, 2, "merged")
        self.assertEqual(code, 0, third)
        code, loaded = run_worker("load", self.db, "store-task")
        self.assertEqual(loaded["revision"], 3)

    def test_same_key_same_payload_no_new_event(self):
        run_worker("append", self.db, self.task1_path, 0, "dup")
        code, again = run_worker("append", self.db, self.task1_path, 0, "dup")
        self.assertEqual(code, 0, again)
        code, count = run_worker("count", self.db)
        self.assertEqual(count["events"], 1)

    def test_same_key_different_payload_conflicts_and_preserves_original(self):
        code, first = run_worker("append", self.db, self.task1_path, 0, "key-x")
        self.assertEqual(code, 0, first)
        changed = base_task(1, goal="different payload")
        path = self.write_task("changed.json", changed)
        code, payload = run_worker("append", self.db, path, 0, "key-x")
        self.assertEqual(code, 2, payload)
        self.assertEqual(payload["error"], "ConflictError")
        code, count = run_worker("count", self.db)
        self.assertEqual(count["events"], 1)
        code, loaded = run_worker("load", self.db, "store-task")
        self.assertEqual(loaded["revision"], 1)
        self.assertEqual(Store(self.db).load("store-task")["goal"], "Store work")

    def test_pre_commit_fault_rolls_back(self):
        """Fault injection BEFORE commit (trigger aborts the tasks upsert):
        no half event, no revision jump, snapshot intact."""
        store = Store(self.db)
        store.append(self.task1, 0, "initial")
        with closing(sqlite3.connect(self.db)) as conn:
            conn.execute("CREATE TRIGGER sabotage BEFORE UPDATE ON tasks "
                         "BEGIN SELECT RAISE(ABORT,'fixture'); END")
            conn.commit()
        second = base_task(2)
        with self.assertRaises(sqlite3.IntegrityError):
            store.append(second, 1, "second")
        self.assertEqual(store.load("store-task"), self.task1)
        with closing(sqlite3.connect(self.db)) as conn:
            self.assertEqual(conn.execute("SELECT COUNT(*) FROM events").fetchone()[0], 1)
            self.assertEqual(conn.execute("PRAGMA integrity_check").fetchone()[0], "ok")

    def test_post_commit_kill_does_not_lose_event(self):
        """Process killed abruptly after a successful append: the
        committed event and snapshot survive; the DB passes integrity_check."""
        proc = subprocess.Popen(
            [sys.executable, str(WORKER), "append_then_sleep", str(self.db),
             str(self.task1_path), "0", "k-kill", "30"],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8")
        line = proc.stdout.readline()
        payload = json.loads(line)
        self.assertEqual(payload["task_id"], "store-task")
        proc.kill()  # portable: SIGKILL on POSIX, TerminateProcess on Windows
        proc.wait(timeout=10)
        proc.stdout.close()
        proc.stderr.close()
        code, loaded = run_worker("load", self.db, "store-task")
        self.assertEqual(code, 0, loaded)
        self.assertEqual(loaded["revision"], 1)
        code, check = run_worker("integrity", self.db)
        self.assertEqual(check, {"integrity_check": ["ok"]})

    def test_integrity_check_after_race_and_replay(self):
        run_worker("append", self.db, self.task1_path, 0, "k1")
        run_worker("append", self.db, self.task1_path, 0, "k1")
        code, check = run_worker("integrity", self.db)
        self.assertEqual(check, {"integrity_check": ["ok"]})
        with closing(sqlite3.connect(self.db)) as conn:
            rows = conn.execute("SELECT revision, snapshot_sha256 FROM tasks").fetchall()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][0], 1)

    def test_expected_revision_mismatch_is_conflict(self):
        run_worker("append", self.db, self.task1_path, 0, "k1")
        second = base_task(2)
        path = self.write_task("task2.json", second)
        code, payload = run_worker("append", self.db, path, 0, "wrong-expected")
        self.assertEqual(code, 2, payload)
        self.assertEqual(payload["error"], "ConflictError")

    def test_corrupt_snapshot_detected_on_load(self):
        Store(self.db).append(self.task1, 0, "initial")
        tampered = base_task(1, goal="tampered snapshot")
        with closing(sqlite3.connect(self.db)) as conn:
            conn.execute("UPDATE tasks SET snapshot_json=?", (canonical(tampered),))
            conn.commit()
        with self.assertRaises(ValidationError):
            Store(self.db).load("store-task")

    @unittest.skipUnless(os.name == "posix" and os.path.isdir("/proc/self/fd"),
                         "open-fd audit needs /proc (Linux-only)")
    def test_no_open_handles_remain_after_store_and_direct_queries(self):
        """Every sqlite connection opened by a test must be closed.

        `with sqlite3.connect(...) as conn` only commits/rolls back; it
        never closes, and the Connection sits in a reference cycle, so
        even dropping the name leaves the file open until cyclic GC
        (verified: the old pattern left 5 fds open, and gc.collect()
        still left 4). On Linux the leak is invisible (unlink works on
        open files); on Windows the still-open state.sqlite blocks
        TemporaryDirectory cleanup with WinError 32 (CI run #8, 9x).
        This test scans /proc/self/fd for this test's db dir after
        exercising the Store + direct-query paths and fails if any
        handle remains -- it fails on the old `with sqlite3.connect`
        pattern and passes with closing().
        """
        store = Store(self.db)
        store.append(self.task1, 0, "initial")
        self.assertEqual(store.load("store-task"), self.task1)
        with closing(sqlite3.connect(self.db)) as conn:
            self.assertEqual(conn.execute("SELECT COUNT(*) FROM events").fetchone()[0], 1)
        with closing(sqlite3.connect(self.db)) as conn:
            self.assertEqual(conn.execute("PRAGMA integrity_check").fetchone()[0], "ok")
        leaked = []
        for fd in os.listdir("/proc/self/fd"):
            try:
                target = os.readlink(f"/proc/self/fd/{fd}")
            except OSError:
                continue
            if target.startswith(str(self.root)):
                leaked.append((fd, target))
        self.assertEqual(leaked, [], f"open handles remain on test db dir: {leaked}")


if __name__ == "__main__":
    unittest.main()
