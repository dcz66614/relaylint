"""Independent versioned execution-state sidecar (R1-06).

Task v1 is UNCHANGED: status/acceptance fields live only in this sidecar,
bound to a task by (task_id, revision, task_digest). The sidecar is its own
SQLite database with an append-only event log; current state is always
rebuildable by replaying events.

States per criterion: pending -> running -> completed, with reopened as the
only way back from completed or running. completed -> pending is FORBIDDEN
(no implicit fallback), as is pending -> completed (no completion without
a started run) and running -> pending.

completed requires a VerificationRecord: exit_code 0 AND a non-empty
assertion_result AND the criteria_revision the record was verified
against. Exit code 0 alone, or a model summary claiming "all done", is
never enough (AC-23). Model-generated text is stored as a NOTE event only;
it cannot change state or owner constraints.

External effects: planned -> started -> confirmed | unknown. confirmed
needs a retrievable provider receipt. unknown is NOT failure and is never
auto-retried: only an explicitly reentrant action with provider
idempotency support may be re-planned, and the ledger never executes the
effect itself (AC-24).
"""
from __future__ import annotations

import datetime
import json
import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Any

from .core import BudgetError, RelayLintError, ValidationError, canonical, digest

SCHEMA_VERSION = 1
STATES = ("pending", "running", "completed", "reopened")
_ALLOWED = {
    ("pending", "running"),
    ("reopened", "running"),
    ("running", "completed"),
    ("running", "reopened"),
    ("completed", "reopened"),
}
EFFECT_STATES = ("planned", "started", "confirmed", "unknown", "reconciled")
_EFFECT_ALLOWED = {
    ("planned", "started"),
    ("started", "confirmed"),
    ("started", "unknown"),
    ("unknown", "reconciled"),
    ("unknown", "planned"),  # only via retry_effect: reentrant + idempotency key
    ("reconciled", "planned"),  # explicit re-plan after reconciliation only
}


class StateError(RelayLintError):
    pass


def _utcnow() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat().replace("+00:00", "Z")


def check_verification_record(record: dict, criteria_revision: int) -> None:
    """A completion record must be verifiable; exit 0 alone is not enough."""
    if not isinstance(record, dict):
        raise StateError("verification record must be an object")
    for field in ("record_id", "command_args", "working_directory",
                  "assertion_result", "observed_at"):
        if not record.get(field):
            raise StateError(f"verification record missing {field}")
    if not isinstance(record["command_args"], list) or not record["command_args"]:
        raise StateError("verification record command_args must be a nonempty array")
    if record.get("exit_code") != 0:
        raise StateError("completion requires exit_code 0")
    if not str(record["assertion_result"]).strip():
        raise StateError("completion requires a non-empty assertion_result")
    if record.get("criteria_revision") != criteria_revision:
        raise StateError(
            f"verification record is for criteria_revision "
            f"{record.get('criteria_revision')}, current is {criteria_revision}")
    if record.get("scope_status") not in (None, "offline", "live", "live_local_sdk"):
        raise StateError("verification record has an unknown scope_status")


class ExecutionLedger:
    def __init__(self, path: Path):
        self.path = str(path)
        with closing(self._connect()) as db:
            db.execute("PRAGMA journal_mode=WAL")
            db.executescript("""
                CREATE TABLE IF NOT EXISTS meta(key TEXT PRIMARY KEY, value TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS criteria(
                    task_id TEXT NOT NULL, criterion_id TEXT NOT NULL,
                    description TEXT NOT NULL, evidence_scope TEXT NOT NULL,
                    authorization_origin TEXT NOT NULL, state TEXT NOT NULL,
                    criteria_revision INTEGER NOT NULL,
                    PRIMARY KEY(task_id, criterion_id));
                CREATE TABLE IF NOT EXISTS task_meta(
                    task_id TEXT PRIMARY KEY, revision INTEGER NOT NULL,
                    task_digest TEXT NOT NULL, criteria_revision INTEGER NOT NULL,
                    owner TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS events(
                    event_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    task_id TEXT NOT NULL, criterion_id TEXT,
                    kind TEXT NOT NULL, from_state TEXT, to_state TEXT,
                    reason TEXT NOT NULL, record_json TEXT, created_at TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS effects(
                    task_id TEXT NOT NULL, action_id TEXT NOT NULL,
                    state TEXT NOT NULL, reentrant INTEGER NOT NULL,
                    idempotency_key TEXT, receipt_json TEXT, attempts INTEGER NOT NULL DEFAULT 0,
                    PRIMARY KEY(task_id, action_id));
            """)
            db.execute("INSERT OR IGNORE INTO meta VALUES('schema_version', ?)",
                       (str(SCHEMA_VERSION),))

    def _connect(self):
        return sqlite3.connect(self.path, timeout=5, isolation_level=None)

    # -- criteria lifecycle -------------------------------------------------
    def create(self, task_id: str, revision: int, task_digest: str,
               criteria: list[dict], owner: str) -> dict:
        if not criteria:
            raise StateError("at least one acceptance criterion is required")
        seen = set()
        for c in criteria:
            for field in ("criterion_id", "description", "evidence_scope",
                          "authorization_origin"):
                if not c.get(field):
                    raise StateError(f"criterion missing {field}")
            if c["criterion_id"] in seen:
                raise StateError("duplicate criterion_id")
            seen.add(c["criterion_id"])
        with closing(self._connect()) as db:
            db.execute("BEGIN IMMEDIATE")
            try:
                db.execute("INSERT INTO task_meta VALUES(?,?,?,?,?)",
                           (task_id, revision, task_digest, 1, owner))
                for c in criteria:
                    db.execute(
                        "INSERT INTO criteria VALUES(?,?,?,?,?,?,?)",
                        (task_id, c["criterion_id"], c["description"],
                         c["evidence_scope"], c["authorization_origin"],
                         "pending", 1))
                    self._event(db, task_id, c["criterion_id"], "create",
                                None, "pending", "criterion created",
                                {"criteria_revision": 1})
                db.execute("COMMIT")
            except BaseException:
                if db.in_transaction:
                    db.execute("ROLLBACK")
                raise
        return self.state(task_id)

    def _event(self, db, task_id, criterion_id, kind, from_state, to_state,
               reason, record=None):
        db.execute(
            "INSERT INTO events(task_id,criterion_id,kind,from_state,to_state,"
            "reason,record_json,created_at) VALUES(?,?,?,?,?,?,?,?)",
            (task_id, criterion_id, kind, from_state, to_state, reason,
             canonical(record) if record is not None else None, _utcnow()))

    def _criterion(self, db, task_id, criterion_id) -> tuple[str, int]:
        row = db.execute(
            "SELECT state, criteria_revision FROM criteria WHERE task_id=? AND criterion_id=?",
            (task_id, criterion_id)).fetchone()
        if not row:
            raise StateError(f"unknown criterion {criterion_id} for task {task_id}")
        return row[0], row[1]

    def _transition(self, task_id, criterion_id, to_state, kind, reason, record=None):
        with closing(self._connect()) as db:
            db.execute("BEGIN IMMEDIATE")
            try:
                from_state, _rev = self._criterion(db, task_id, criterion_id)
                if (from_state, to_state) not in _ALLOWED:
                    raise StateError(
                        f"illegal transition {from_state} -> {to_state} "
                        f"for criterion {criterion_id} (implicit fallback is forbidden)")
                db.execute("UPDATE criteria SET state=? WHERE task_id=? AND criterion_id=?",
                           (to_state, task_id, criterion_id))
                self._event(db, task_id, criterion_id, kind, from_state, to_state,
                            reason, record)
                db.execute("COMMIT")
            except BaseException:
                if db.in_transaction:
                    db.execute("ROLLBACK")
                raise
        return self.state(task_id)

    def start(self, task_id: str, criterion_id: str, actor: str = "executor") -> dict:
        return self._transition(task_id, criterion_id, "running", "start",
                                f"started by {actor}")

    def complete(self, task_id: str, criterion_id: str, record: dict) -> dict:
        with closing(self._connect()) as db:
            _rev = db.execute(
                "SELECT criteria_revision FROM task_meta WHERE task_id=?",
                (task_id,)).fetchone()
        if not _rev:
            raise StateError(f"unknown task {task_id}")
        check_verification_record(record, _rev[0])
        return self._transition(task_id, criterion_id, "completed", "complete",
                                "completed with verification record", record)

    def reopen(self, task_id: str, criterion_id: str, reason: str) -> dict:
        if not reason or not str(reason).strip():
            raise StateError("reopen requires an explicit reason")
        return self._transition(task_id, criterion_id, "reopened", "reopen", reason)

    def update_criteria(self, task_id: str, criteria: list[dict], reason: str) -> dict:
        """Replace the criterion set; bumps criteria_revision.

        Open criteria that disappear are recorded as removed and can never
        be completed afterwards. Completed criteria stay in history.
        """
        if not reason or not str(reason).strip():
            raise StateError("criteria update requires an explicit reason")
        with closing(self._connect()) as db:
            db.execute("BEGIN IMMEDIATE")
            try:
                row = db.execute("SELECT criteria_revision FROM task_meta WHERE task_id=?",
                                 (task_id,)).fetchone()
                if not row:
                    raise StateError(f"unknown task {task_id}")
                new_rev = row[0] + 1
                current = {r[0]: r[1] for r in db.execute(
                    "SELECT criterion_id, state FROM criteria WHERE task_id=?", (task_id,))}
                new_ids = {c["criterion_id"] for c in criteria}
                for cid, state in current.items():
                    if cid not in new_ids and state in ("pending", "running", "reopened"):
                        self._event(db, task_id, cid, "criterion_removed", state, None,
                                    f"open criterion removed: {reason}",
                                    {"criteria_revision": new_rev})
                        db.execute("DELETE FROM criteria WHERE task_id=? AND criterion_id=?",
                                   (task_id, cid))
                for c in criteria:
                    for field in ("criterion_id", "description", "evidence_scope",
                                  "authorization_origin"):
                        if not c.get(field):
                            raise StateError(f"criterion missing {field}")
                    if c["criterion_id"] in current:
                        db.execute(
                            "UPDATE criteria SET description=?, evidence_scope=?, "
                            "authorization_origin=?, criteria_revision=? "
                            "WHERE task_id=? AND criterion_id=?",
                            (c["description"], c["evidence_scope"],
                             c["authorization_origin"], new_rev, task_id, c["criterion_id"]))
                    else:
                        db.execute(
                            "INSERT INTO criteria VALUES(?,?,?,?,?,?,?)",
                            (task_id, c["criterion_id"], c["description"],
                             c["evidence_scope"], c["authorization_origin"],
                             "pending", new_rev))
                        self._event(db, task_id, c["criterion_id"], "create", None,
                                    "pending", f"criterion added: {reason}",
                                    {"criteria_revision": new_rev})
                db.execute("UPDATE task_meta SET criteria_revision=? WHERE task_id=?",
                           (new_rev, task_id))
                db.execute("COMMIT")
            except BaseException:
                if db.in_transaction:
                    db.execute("ROLLBACK")
                raise
        return self.state(task_id)

    def recover_interrupted(self, task_id: str) -> dict:
        """Crash recovery: running criteria become reopened, never pending
        or completed, and no effect is re-executed."""
        with closing(self._connect()) as db:
            running = [r[0] for r in db.execute(
                "SELECT criterion_id FROM criteria WHERE task_id=? AND state='running'",
                (task_id,))]
        reopened = []
        for cid in running:
            self._transition(task_id, cid, "reopened", "interrupt",
                             "interrupted: process ended without a completion record")
            reopened.append(cid)
        return {"task_id": task_id, "reopened": reopened}

    def note_summary(self, task_id: str, summary_text: str, source: str = "model") -> dict:
        """Store model-generated text as data. It never changes state."""
        with closing(self._connect()) as db:
            db.execute("BEGIN IMMEDIATE")
            try:
                self._event(db, task_id, None, "note", None, None,
                            "model summary stored as data only; no state change",
                            {"source": source, "text": summary_text,
                             "applied": False})
                db.execute("COMMIT")
            except BaseException:
                if db.in_transaction:
                    db.execute("ROLLBACK")
                raise
        return {"applied": False,
                "reason": ("model-generated text is data; it cannot change state "
                           "or owner constraints")}

    # -- external effects ---------------------------------------------------
    def record_effect(self, task_id: str, action_id: str, *, reentrant: bool,
                      idempotency_key: str | None = None) -> dict:
        with closing(self._connect()) as db:
            db.execute("INSERT INTO effects VALUES(?,?,?,?,?,?,?)",
                       (task_id, action_id, "planned", 1 if reentrant else 0,
                        idempotency_key, None, 0))
            self._event(db, task_id, None, "effect_planned", None, "planned",
                        f"effect {action_id} planned",
                        {"action_id": action_id, "reentrant": reentrant})
        return self.state(task_id)

    def _effect_transition(self, task_id, action_id, to_state, kind, reason, record=None):
        with closing(self._connect()) as db:
            db.execute("BEGIN IMMEDIATE")
            try:
                row = db.execute("SELECT state FROM effects WHERE task_id=? AND action_id=?",
                                 (task_id, action_id)).fetchone()
                if not row:
                    raise StateError(f"unknown effect {action_id} for task {task_id}")
                if (row[0], to_state) not in _EFFECT_ALLOWED:
                    raise StateError(f"illegal effect transition {row[0]} -> {to_state}")
                db.execute("UPDATE effects SET state=? WHERE task_id=? AND action_id=?",
                           (to_state, task_id, action_id))
                self._event(db, task_id, None, kind, row[0], to_state, reason, record)
                db.execute("COMMIT")
            except BaseException:
                if db.in_transaction:
                    db.execute("ROLLBACK")
                raise
        return self.state(task_id)

    def start_effect(self, task_id: str, action_id: str) -> dict:
        with closing(self._connect()) as db:
            row = db.execute("SELECT state FROM effects WHERE task_id=? AND action_id=?",
                             (task_id, action_id)).fetchone()
        if not row:
            raise StateError(f"unknown effect {action_id} for task {task_id}")
        if row[0] != "planned":
            raise StateError(f"only a planned effect may start (state is {row[0]})")
        result = self._effect_transition(task_id, action_id, "started",
                                         "effect_started", "effect started")
        with closing(self._connect()) as db:
            db.execute("UPDATE effects SET attempts=attempts+1 WHERE task_id=? AND action_id=?",
                       (task_id, action_id))
        return result

    def confirm_effect(self, task_id: str, action_id: str, receipt: dict) -> dict:
        if not isinstance(receipt, dict) or not receipt.get("provider_receipt_id"):
            raise StateError("confirmation requires a retrievable provider receipt")
        with closing(self._connect()) as db:
            db.execute("UPDATE effects SET receipt_json=? WHERE task_id=? AND action_id=?",
                       (canonical(receipt), task_id, action_id))
        return self._effect_transition(task_id, action_id, "confirmed",
                                       "effect_confirmed", "provider receipt recorded", receipt)

    def mark_effect_unknown(self, task_id: str, action_id: str, reason: str) -> dict:
        if not reason or not str(reason).strip():
            raise StateError("unknown effect requires a reason")
        return self._effect_transition(task_id, action_id, "unknown",
                                       "effect_unknown", reason)

    def reconcile_effect(self, task_id: str, action_id: str, receipt: dict) -> dict:
        if not isinstance(receipt, dict) or not receipt.get("provider_receipt_id"):
            raise StateError("reconciliation requires a retrievable provider receipt")
        with closing(self._connect()) as db:
            db.execute("UPDATE effects SET receipt_json=? WHERE task_id=? AND action_id=?",
                       (canonical(receipt), task_id, action_id))
        return self._effect_transition(task_id, action_id, "reconciled",
                                       "effect_reconciled",
                                       "effect outcome confirmed by provider query", receipt)

    def retry_effect(self, task_id: str, action_id: str) -> dict:
        """Re-plan an effect ONLY if explicitly reentrant with provider
        idempotency support. The ledger never executes the effect itself."""
        with closing(self._connect()) as db:
            row = db.execute(
                "SELECT state, reentrant, idempotency_key FROM effects "
                "WHERE task_id=? AND action_id=?", (task_id, action_id)).fetchone()
        if not row:
            raise StateError(f"unknown effect {action_id} for task {task_id}")
        state, reentrant, key = row
        if state != "unknown":
            raise StateError(f"only an unknown effect may be retried (state is {state})")
        if not reentrant or not key:
            raise StateError(
                "effect is not reentrant with provider idempotency support; "
                "it must stay unknown, never auto-retry")
        return self._effect_transition(task_id, action_id, "planned",
                                       "effect_replanned",
                                       "explicit re-plan of a reentrant idempotent effect")

    # -- reads / projection ---------------------------------------------------
    def state(self, task_id: str) -> dict:
        with closing(self._connect()) as db:
            meta = db.execute("SELECT revision, task_digest, criteria_revision, owner "
                              "FROM task_meta WHERE task_id=?", (task_id,)).fetchone()
            if not meta:
                raise StateError(f"unknown task {task_id}")
            criteria = [{"criterion_id": r[0], "description": r[1],
                         "evidence_scope": r[2], "authorization_origin": r[3],
                         "state": r[4], "criteria_revision": r[5]}
                        for r in db.execute(
                            "SELECT criterion_id, description, evidence_scope, "
                            "authorization_origin, state, criteria_revision "
                            "FROM criteria WHERE task_id=? ORDER BY criterion_id", (task_id,))]
            effects = [{"action_id": r[0], "state": r[1], "reentrant": bool(r[2]),
                        "idempotency_key": r[3], "attempts": r[4]}
                       for r in db.execute(
                           "SELECT action_id, state, reentrant, idempotency_key, attempts "
                           "FROM effects WHERE task_id=? ORDER BY action_id", (task_id,))]
        return {"schema_version": SCHEMA_VERSION, "task_id": task_id,
                "revision": meta[0], "task_digest": meta[1],
                "criteria_revision": meta[2], "owner": meta[3],
                "criteria": criteria, "effects": effects}

    def replay(self, task_id: str) -> dict:
        """Rebuild the criterion states purely from the event log."""
        with closing(self._connect()) as db:
            events = db.execute(
                "SELECT criterion_id, kind, from_state, to_state FROM events "
                "WHERE task_id=? ORDER BY event_id", (task_id,)).fetchall()
        states: dict[str, str] = {}
        for cid, kind, _from, to in events:
            if cid is None:
                continue
            if kind == "create":
                states[cid] = "pending"
            elif kind == "criterion_removed":
                states.pop(cid, None)
            elif to is not None:
                states[cid] = to
        current = {c["criterion_id"]: c["state"] for c in self.state(task_id)["criteria"]}
        return {"replayed": states, "current": current, "match": states == current}

    def project(self, task_id: str, budget_bytes: int) -> dict:
        """Render the sidecar projection for context assembly, billed in
        UTF-8 bytes. Over budget is an explicit failure, never truncation."""
        snapshot = self.state(task_id)
        lines = [f"RELAYLINT EXECUTION STATE v1 task={task_id} "
                 f"revision={snapshot['revision']} "
                 f"criteria_revision={snapshot['criteria_revision']} "
                 f"task_digest={snapshot['task_digest'][:16]}"]
        for c in snapshot["criteria"]:
            lines.append(f"- [{c['state']}] {c['criterion_id']}: {c['description']} "
                         f"(evidence: {c['evidence_scope']}; origin: {c['authorization_origin']})")
        for e in snapshot["effects"]:
            lines.append(f"- effect {e['action_id']}: {e['state']} (attempts={e['attempts']})")
        text = "\n".join(lines) + "\n"
        size = len(text.encode("utf-8"))
        if size > budget_bytes:
            raise BudgetError(
                f"execution-state projection {size} bytes exceeds budget {budget_bytes}")
        return {"text": text, "projection_bytes": size, "budget_bytes": budget_bytes,
                "task_id": task_id, "criteria_revision": snapshot["criteria_revision"]}
