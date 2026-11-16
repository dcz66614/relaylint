"""Minimal JSONL import/export (R1-08).

Line format (one JSON object per line):
    {"type": "goal", "text": "..."}
    {"type": "constraint", "text": "..."}            (origin: user_constraint)
    {"type": "item", "id": ..., "kind": ..., "roles": [...],
     "mandatory": false, "depends_on": [...], "text": "...",
     "evidence": {"path": ..., "sha256": ...},        (optional)
     "origin": "original_observation", "source_ref": "vendor-x:42"}
    {"type": "note", "text": "...", "origin": "model_inference"}

Unknown ``type`` values and unknown fields inside a record are NOT
silently dropped: they go to the loss report, and the full raw record is
kept in ``raw_records``. ``export_json`` writes the generic JSON form with
sources: {"task": ..., "provenance": [...], "unknown_preserved": [...]}.
Injection text inside records stays data, exactly as in markdown.py.
"""
from __future__ import annotations

import hashlib
import json

from ..core import check_task, parse_json

KINDS = ("decision", "fact", "progress", "failed_attempt", "open_question", "tool_output")
ORIGINS = ("original_observation", "user_constraint", "third_party_data", "model_inference")
ITEM_FIELDS = {"id", "kind", "roles", "mandatory", "depends_on", "text",
               "evidence", "origin", "source_ref"}


def import_jsonl(text: str, source_origin: str = "original_observation") -> dict:
    """Import explicitly provided JSONL into a Task v1."""
    if source_origin not in ORIGINS:
        raise ValueError(f"unknown source origin {source_origin!r}")
    result = {"task": None, "provenance": [], "loss_report": [],
              "unmapped": [], "raw_records": [], "status": "partial_import"}
    goal = None
    task_id = None
    revision = 1
    constraints: list[str] = []
    items: list[dict] = []
    for lineno, raw in enumerate(text.splitlines(), 1):
        if not raw.strip():
            continue
        try:
            record = parse_json(raw)
        except Exception as exc:  # noqa: BLE001 - one bad line, keep the rest
            result["loss_report"].append(
                {"kind": "invalid_json", "location": f"jsonl:line {lineno}",
                 "value": raw[:200], "action": "dropped_with_report"})
            continue
        if not isinstance(record, dict) or "type" not in record:
            result["loss_report"].append(
                {"kind": "unmapped_line", "location": f"jsonl:line {lineno}",
                 "value": raw[:200], "action": "dropped_with_report"})
            continue
        result["raw_records"].append(record)
        kind = record["type"]
        ref = f"jsonl:line {lineno}"
        if kind == "task":
            task_id = record.get("task_id")
            if isinstance(record.get("revision"), int):
                revision = record["revision"]
        elif kind == "goal":
            goal = record.get("text", "")
        elif kind == "constraint":
            constraints.append(record.get("text", ""))
            result["provenance"].append(
                {"constraint_index": len(constraints) - 1,
                 "origin": "user_constraint", "source_ref": ref})
        elif kind == "item":
            unknown = sorted(set(record) - ITEM_FIELDS - {"type"})
            for field in unknown:
                result["loss_report"].append(
                    {"kind": "unmapped_field", "location": ref,
                     "value": {"item_id": record.get("id"), "field": field,
                               "field_value": record[field]},
                     "action": "preserved_in_raw"})
            item = {"id": record.get("id"), "text": record.get("text", ""),
                    "kind": record.get("kind"), "roles": record.get("roles", []),
                    "mandatory": bool(record.get("mandatory", False)),
                    "depends_on": record.get("depends_on", [])}
            if "evidence" in record:
                item["evidence"] = record["evidence"]
            items.append(item)
            result["provenance"].append(
                {"item_id": record.get("id"),
                 "origin": record.get("origin", source_origin), "source_ref": ref})
        elif kind == "note":
            result["provenance"].append(
                {"note": record.get("text", "")[:200],
                 "origin": record.get("origin", "model_inference"),
                 "source_ref": ref})
        else:
            result["loss_report"].append(
                {"kind": "unmapped_line", "location": ref,
                 "value": {"type": kind}, "action": "dropped_with_report"})
    if goal is None:
        result["loss_report"].append(
            {"kind": "missing_goal", "location": "jsonl",
             "value": None, "action": "partial_import"})
        return result
    task = {"schema_version": 1, "task_id": task_id or _task_id(goal), "revision": revision,
            "goal": goal, "constraints": constraints, "items": items}
    try:
        check_task(task)
    except Exception as exc:  # noqa: BLE001 - import failure is a loss entry
        result["loss_report"].append(
            {"kind": "invalid_task", "location": "jsonl",
             "value": str(exc), "action": "partial_import"})
        return result
    result["task"] = task
    result["status"] = "complete" if not result["loss_report"] else "partial_import"
    return result


def _task_id(goal: str) -> str:
    return "imported-" + hashlib.sha256(goal.encode("utf-8")).hexdigest()[:12]


def export_jsonl(task: dict, provenance: list[dict] | None = None) -> str:
    """Export a Task v1 (plus optional provenance) as JSONL."""
    check_task(task)
    origins = {}
    for entry in provenance or []:
        if "item_id" in entry:
            origins[entry["item_id"]] = entry["origin"]
    lines = [json.dumps({"type": "task", "task_id": task["task_id"],
                         "revision": task["revision"]}, ensure_ascii=False),
             json.dumps({"type": "goal", "text": task["goal"]}, ensure_ascii=False)]
    for constraint in task["constraints"]:
        lines.append(json.dumps({"type": "constraint", "text": constraint},
                                ensure_ascii=False))
    for item in task["items"]:
        record = {"type": "item", "id": item["id"], "kind": item["kind"],
                  "roles": item["roles"], "mandatory": item["mandatory"],
                  "depends_on": item["depends_on"], "text": item["text"],
                  "origin": origins.get(item["id"], "original_observation")}
        if "evidence" in item:
            record["evidence"] = item["evidence"]
        lines.append(json.dumps(record, ensure_ascii=False))
    return "\n".join(lines) + "\n"


def export_json(task: dict, provenance: list[dict] | None = None,
                unknown_preserved: list | None = None) -> dict:
    """Generic JSON export with sources; unknown fields are kept, not dropped."""
    check_task(task)
    return {"format": "relaylint-export-v1", "task": task,
            "provenance": provenance or [],
            "unknown_preserved": unknown_preserved or []}
