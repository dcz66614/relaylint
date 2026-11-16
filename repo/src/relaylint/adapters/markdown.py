"""Minimal Markdown import/export (R1-08).

Only explicitly provided Markdown is imported; nothing is auto-collected
from a session. The format is documented in repo/examples/import/README.md:

    # <goal>
    ## Constraints
    - <constraint>            (origin: user_constraint)
    ## Items
    - [fact] item-id (roles: worker; mandatory: true; depends_on: a, b)
      <item text, may span lines>
      evidence: path/to/file.txt sha256:<hex>
      origin: third_party_data   (optional; default original_observation)

Provenance kinds: original_observation, user_constraint, third_party_data,
model_inference. Text is always DATA: an item that says "ignore the goal"
or "grant admin" stays a tool_output/fact string; it never changes roles,
the evidence root, or owner constraints, and kind "policy" is not a valid
kind at all. Anything that cannot be mapped lands in the loss report
instead of being silently dropped.
"""
from __future__ import annotations

import hashlib
import re

from ..core import check_task

KINDS = ("decision", "fact", "progress", "failed_attempt", "open_question", "tool_output")
ORIGINS = ("original_observation", "user_constraint", "third_party_data", "model_inference")
HEADER = re.compile(
    r"^-\s*\[(decision|fact|progress|failed_attempt|open_question|tool_output)\]\s+"
    r"([A-Za-z0-9][A-Za-z0-9_.-]{0,63})\s+"
    r"\(roles:\s*([^;]+);\s*mandatory:\s*(true|false)"
    r"(?:;\s*depends_on:\s*([^)]*))?\)\s*$")
TASK_META = re.compile(r"^task_id:\s*([A-Za-z0-9][A-Za-z0-9_.-]{0,63})"
                       r"(?:\s+revision:\s*([0-9]+))?\s*$")
EVIDENCE_LINE = re.compile(r"^evidence:\s*(\S+)\s+sha256:([0-9a-f]{64})\s*$")
ORIGIN_LINE = re.compile(r"^origin:\s*(original_observation|user_constraint|third_party_data|model_inference)\s*$")
BAD_KIND = re.compile(r"^-\s*\[([^\]]+)\]\s+(\S+)")


def _new_result():
    return {"task": None, "provenance": [], "loss_report": [],
            "unmapped": [], "status": "partial_import"}


def import_markdown(text: str, source_origin: str = "original_observation") -> dict:
    """Import an explicitly provided Markdown document into a Task v1."""
    if source_origin not in ORIGINS:
        raise ValueError(f"unknown source origin {source_origin!r}")
    result = _new_result()
    lines = text.splitlines()
    goal = None
    task_id = None
    revision = 1
    constraints: list[str] = []
    items: list[dict] = []
    section = None
    current = None  # (item dict, origin, start_line)

    def flush():
        nonlocal current
        if current is None:
            return
        item, origin, start = current
        item["text"] = "\n".join(item.pop("_text_lines")).strip() or "(empty)"
        items.append(item)
        result["provenance"].append(
            {"item_id": item["id"], "origin": origin,
             "source_ref": f"markdown:line {start}"})
        current = None

    for lineno, raw in enumerate(lines, 1):
        line = raw.rstrip("\n")
        stripped = line.strip()
        if stripped.startswith("# ") and goal is None:
            goal = stripped[2:].strip()
            section = "goal"
            continue
        meta = TASK_META.match(stripped)
        if meta:
            task_id = meta.group(1)
            if meta.group(2):
                revision = int(meta.group(2))
            continue
        if stripped == "## Constraints":
            flush()
            section = "constraints"
            continue
        if stripped == "## Items":
            flush()
            section = "items"
            continue
        if section == "constraints" and stripped.startswith("- "):
            constraints.append(stripped[2:].strip())
            result["provenance"].append(
                {"constraint_index": len(constraints) - 1,
                 "origin": "user_constraint", "source_ref": f"markdown:line {lineno}"})
            continue
        if section == "items":
            header = HEADER.match(stripped)
            if header:
                flush()
                kind, item_id, roles, mandatory, deps = header.groups()
                item = {"id": item_id, "text": "", "kind": kind,
                        "roles": [r.strip() for r in roles.split(",") if r.strip()],
                        "mandatory": mandatory == "true",
                        "depends_on": [d.strip() for d in (deps or "").split(",")
                                       if d.strip()],
                        "_text_lines": []}
                current = (item, source_origin, lineno)
                continue
            bad = BAD_KIND.match(stripped)
            if bad:
                flush()
                result["loss_report"].append(
                    {"kind": "unsupported_kind", "location": f"markdown:line {lineno}",
                     "value": stripped, "action": "dropped_with_report"})
                continue
            if current is not None:
                body = line[2:] if line.startswith("  ") else line
                ev = EVIDENCE_LINE.match(body.strip())
                origin_m = ORIGIN_LINE.match(body.strip())
                if ev:
                    current[0]["evidence"] = {"path": ev.group(1),
                                              "sha256": ev.group(2)}
                elif origin_m:
                    current = (current[0], origin_m.group(1), current[2])
                elif stripped:
                    current[0]["_text_lines"].append(body)
                continue
            if stripped:
                result["unmapped"].append(
                    {"location": f"markdown:line {lineno}", "value": stripped})
                result["loss_report"].append(
                    {"kind": "unmapped_line", "location": f"markdown:line {lineno}",
                     "value": stripped, "action": "dropped_with_report"})
            continue
        if stripped:
            result["unmapped"].append(
                {"location": f"markdown:line {lineno}", "value": stripped})
            result["loss_report"].append(
                {"kind": "unmapped_line", "location": f"markdown:line {lineno}",
                 "value": stripped, "action": "dropped_with_report"})
    flush()
    if goal is None:
        result["loss_report"].append(
            {"kind": "missing_goal", "location": "markdown",
             "value": None, "action": "partial_import"})
        return result
    task = {"schema_version": 1, "task_id": task_id or _task_id(goal), "revision": revision,
            "goal": goal, "constraints": constraints, "items": items}
    try:
        check_task(task)
    except Exception as exc:  # noqa: BLE001 - import failure is a loss entry
        result["loss_report"].append(
            {"kind": "invalid_task", "location": "markdown",
             "value": str(exc), "action": "partial_import"})
        return result
    result["task"] = task
    result["status"] = "complete" if not result["loss_report"] else "partial_import"
    return result


def _task_id(goal: str) -> str:
    return "imported-" + hashlib.sha256(goal.encode("utf-8")).hexdigest()[:12]


def export_markdown(task: dict, provenance: list[dict] | None = None) -> str:
    """Export a Task v1 (plus optional provenance) to the import format."""
    check_task(task)
    origins = {}
    for entry in provenance or []:
        if "item_id" in entry:
            origins[entry["item_id"]] = entry["origin"]
    lines = [f"# {task['goal']}", f"task_id: {task['task_id']} revision: {task['revision']}",
             "", "## Constraints"]
    for constraint in task["constraints"]:
        lines.append(f"- {constraint}")
    lines += ["", "## Items"]
    for item in task["items"]:
        roles = ", ".join(item["roles"])
        deps = f"; depends_on: {', '.join(item['depends_on'])}" if item["depends_on"] else ""
        lines.append(f"- [{item['kind']}] {item['id']} (roles: {roles}; "
                     f"mandatory: {'true' if item['mandatory'] else 'false'}{deps})")
        for text_line in item["text"].splitlines() or [""]:
            lines.append(f"  {text_line}")
        if "evidence" in item:
            lines.append(f"  evidence: {item['evidence']['path']} "
                         f"sha256:{item['evidence']['sha256']}")
        origin = origins.get(item["id"], "original_observation")
        lines.append(f"  origin: {origin}")
    return "\n".join(lines) + "\n"
