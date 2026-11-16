"""Transactional local snapshot log; no claim of global exactly-once execution."""
from contextlib import closing
from pathlib import Path
import sqlite3
from .core import ConflictError, ValidationError, canonical, check_task, digest, parse_json


class Store:
    def __init__(self, path: Path):
        self.path = str(path)
        with closing(self._connect()) as db:
            db.execute("PRAGMA journal_mode=WAL")
            db.executescript("""
                CREATE TABLE IF NOT EXISTS tasks(
                    task_id TEXT PRIMARY KEY, revision INTEGER NOT NULL,
                    snapshot_json TEXT NOT NULL, snapshot_sha256 TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS events(
                    event_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    task_id TEXT NOT NULL, revision INTEGER NOT NULL,
                    idempotency_key TEXT NOT NULL, request_sha256 TEXT NOT NULL,
                    payload_json TEXT NOT NULL, result_json TEXT,
                    UNIQUE(task_id, revision), UNIQUE(task_id, idempotency_key));
            """)

    def _connect(self):
        return sqlite3.connect(self.path, timeout=5, isolation_level=None)

    def append(self, task: dict, expected_revision: int, idempotency_key: str) -> dict:
        check_task(task)
        if type(expected_revision) is not int or expected_revision < 0:
            raise ValidationError("expected revision must be a nonnegative integer")
        if not isinstance(idempotency_key, str) or not 1 <= len(idempotency_key) <= 128:
            raise ValidationError("invalid idempotency key")
        if task["revision"] != expected_revision + 1:
            raise ConflictError("snapshot revision must follow expected revision")
        request_hash = digest({"expected_revision": expected_revision, "task": task})
        task_json, task_hash = canonical(task), digest(task)
        with closing(self._connect()) as db:
            db.execute("BEGIN IMMEDIATE")
            try:
                row = db.execute(
                    "SELECT request_sha256,result_json FROM events WHERE task_id=? AND idempotency_key=?",
                    (task["task_id"], idempotency_key)).fetchone()
                if row:
                    if row[0] != request_hash:
                        raise ConflictError("idempotency key reused with different payload")
                    result = parse_json(row[1])
                    db.execute("COMMIT")
                    return result
                row = db.execute("SELECT revision FROM tasks WHERE task_id=?", (task["task_id"],)).fetchone()
                current = row[0] if row else 0
                if current != expected_revision:
                    raise ConflictError("compare-and-swap revision conflict")
                cursor = db.execute(
                    "INSERT INTO events(task_id,revision,idempotency_key,request_sha256,payload_json) VALUES(?,?,?,?,?)",
                    (task["task_id"], task["revision"], idempotency_key, request_hash, task_json))
                result = {"event_id": cursor.lastrowid, "task_id": task["task_id"],
                          "revision": task["revision"], "snapshot_sha256": task_hash}
                db.execute(
                    "INSERT INTO tasks VALUES(?,?,?,?) ON CONFLICT(task_id) DO UPDATE SET "
                    "revision=excluded.revision,snapshot_json=excluded.snapshot_json,snapshot_sha256=excluded.snapshot_sha256",
                    (task["task_id"], task["revision"], task_json, task_hash))
                db.execute("UPDATE events SET result_json=? WHERE event_id=?",
                           (canonical(result), cursor.lastrowid))
                db.execute("COMMIT")
                return result
            except BaseException:
                if db.in_transaction:
                    db.execute("ROLLBACK")
                raise

    def load(self, task_id: str) -> dict:
        with closing(self._connect()) as db:
            row = db.execute("SELECT revision,snapshot_json,snapshot_sha256 FROM tasks WHERE task_id=?",
                             (task_id,)).fetchone()
        if not row:
            raise ValidationError("task not found")
        task = parse_json(row[1])
        check_task(task)
        if task["revision"] != row[0] or digest(task) != row[2]:
            raise ValidationError("stored snapshot integrity mismatch")
        return task

