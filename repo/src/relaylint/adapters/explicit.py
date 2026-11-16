"""Reliable explicit handoff adapter (R1-03).

Flow: prepare -> validate -> adopt.

* ``prepare`` compiles a pack from the CURRENT snapshot: either
  ``Store.load(task_id)`` (the trusted head) or a task dict supplied by a
  trusted owner. It never treats a candidate-supplied task file as head.
* ``validate`` / ``adopt`` re-load the head from the Store immediately
  before deciding, compare the trusted request boundary
  (``expected_role`` / ``expected_budget_bytes``, saved by the trusted host
  at the request boundary) field by field, and re-validate evidence.
  A pack that passes R0 ``validate_candidate`` for a DIFFERENT role or
  budget is still rejected here.
* ``adopt`` never overwrites the caller's previous context on failure:
  on any rejection it raises ``HandoffError`` carrying the unchanged
  previous context, so the caller keeps its old context/task.
* When the adapter cannot atomically adopt (no Store to recheck the head,
  or a stale head), it returns/raises ``prepared_only`` semantics: the
  caller must re-verify in its own boundary. It never promises a
  cross-host transaction.
* The MCP path (``prepare_for_mcp``) only returns a pack for the host to
  use; it never claims the host context changed.
"""
from __future__ import annotations

import datetime
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from ..core import (BudgetError, EvidenceError, RelayLintError, ValidationError,
                    compile_context, digest, validate_candidate)
from ..store import Store


class HandoffError(RelayLintError):
    """Explicit-handoff rejection. ``code`` is machine-readable."""

    def __init__(self, code: str, message: str, previous_context: Any = None):
        super().__init__(message)
        self.code = code
        self.previous_context = previous_context


@dataclass(frozen=True)
class RequestBoundary:
    """Trusted parameters saved by the host at the request boundary.

    These come from the host, never from the candidate pack: R0
    ``validate_candidate`` cannot tell whether a pack matches the request
    that produced it.
    """
    expected_role: str
    expected_budget_bytes: int
    host: str
    task_id: str
    requested_at: str = ""


def _utcnow() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat().replace("+00:00", "Z")


def prepare(*, store_path: Path | None = None, task: dict | None = None,
            task_id: str | None = None, root: Path | None = None,
            role: str, budget_bytes: int) -> dict:
    """Compile a pack from the current trusted snapshot.

    Exactly one of ``store_path`` (+ ``task_id``) or ``task`` must be given.
    ``root`` is the evidence workspace root.
    """
    if root is None:
        raise HandoffError("no_root", "evidence root is required")
    if (store_path is None) == (task is None):
        raise HandoffError("ambiguous_head",
                           "prepare needs exactly one head source: Store or owner task")
    if store_path is not None:
        if not task_id:
            raise HandoffError("no_head", "task_id is required to load the head from the Store")
        head = Store(Path(store_path)).load(task_id)
        origin = "store_head"
    else:
        head = task
        origin = "owner_supplied"
    pack = compile_context(head, root, role, budget_bytes)
    return {"task_id": head["task_id"], "revision": head["revision"],
            "snapshot_sha256": digest(head), "role": role,
            "budget_bytes": budget_bytes, "pack": pack,
            "origin": origin, "prepared_at": _utcnow()}


def _check_boundary(prepared: dict, boundary: RequestBoundary) -> None:
    if prepared.get("task_id") != boundary.task_id:
        raise HandoffError("task_mismatch",
                           f"prepared task {prepared.get('task_id')!r} != requested {boundary.task_id!r}")
    if prepared.get("role") != boundary.expected_role:
        raise HandoffError(
            "role_mismatch",
            f"candidate role {prepared.get('role')!r} != expected role "
            f"{boundary.expected_role!r} for this request (R0 consistency alone is not authorisation)")
    if prepared.get("budget_bytes") != boundary.expected_budget_bytes:
        raise HandoffError(
            "budget_mismatch",
            f"candidate budget {prepared.get('budget_bytes')!r} != expected budget "
            f"{boundary.expected_budget_bytes!r} for this request")


def validate(prepared: dict, boundary: RequestBoundary, *,
             store_path: Path | None = None, root: Path | None = None) -> dict:
    """Re-check a prepared pack against the FRESH head and the boundary.

    Raises HandoffError (stale_revision / role_mismatch / budget_mismatch /
    evidence_stale / no_head). Returns a validation record on success.
    """
    _check_boundary(prepared, boundary)
    if store_path is None or root is None:
        raise HandoffError("no_head",
                           "validate needs a Store and evidence root to recheck the head")
    head = Store(Path(store_path)).load(boundary.task_id)
    if head["revision"] != prepared.get("revision") or digest(head) != prepared.get("snapshot_sha256"):
        raise HandoffError(
            "stale_revision",
            f"head is revision {head['revision']} but the prepared pack is "
            f"revision {prepared.get('revision')}; recompile before adopting")
    try:
        result = validate_candidate(head, root, prepared["pack"])
    except EvidenceError as exc:
        raise HandoffError("evidence_stale", f"evidence changed since prepare: {exc}") from exc
    except (ValidationError, BudgetError) as exc:
        raise HandoffError("candidate_invalid", str(exc)) from exc
    return {"valid": True, "task_id": head["task_id"], "revision": head["revision"],
            "snapshot_sha256": digest(head), "role": boundary.expected_role,
            "budget_bytes": boundary.expected_budget_bytes,
            "validation": result, "checked_at": _utcnow()}


def adopt(prepared: dict, boundary: RequestBoundary, *,
          store_path: Path | None = None, root: Path | None = None,
          previous_context: Any = None) -> dict:
    """Adopt a prepared pack after a fresh head + boundary recheck.

    On success returns {"status": "adopted", "pack": ..., ...}. On ANY
    failure raises HandoffError with ``previous_context`` attached
    unchanged -- the caller must keep its old context/task.
    """
    try:
        checked = validate(prepared, boundary, store_path=store_path, root=root)
    except HandoffError as exc:
        exc.previous_context = previous_context
        raise
    return {"status": "adopted", "pack": prepared["pack"],
            "task_id": checked["task_id"], "revision": checked["revision"],
            "snapshot_sha256": checked["snapshot_sha256"],
            "role": boundary.expected_role,
            "budget_bytes": boundary.expected_budget_bytes,
            "checked_at": checked["checked_at"]}


def prepare_for_mcp(*, store_path: Path | None = None, task: dict | None = None,
                    task_id: str | None = None, root: Path | None = None,
                    role: str, budget_bytes: int) -> dict:
    """Prepare a pack for an MCP client to hand to its host.

    The MCP client cannot adopt: the host must adopt in its own boundary.
    The returned record says so explicitly instead of claiming adoption.
    """
    prepared = prepare(store_path=store_path, task=task, task_id=task_id,
                       root=root, role=role, budget_bytes=budget_bytes)
    return {"pack": prepared["pack"], "prepared": prepared,
            "adopted": False,
            "host_action": "adopt_in_host_boundary",
            "note": ("MCP client returns this pack for the host to adopt; "
                     "no host context has been changed by RelayLint.")}
