"""Full-context baseline arm (renamed from "native" in FIX-R1).

The arm is NOT native compaction. Two paths, kept strictly separate:
- run_on_host(): the REAL host native compaction/continuation path. It
  requires a live host session and raises NotRunHostUnavailable here.
  A simulated summary is NEVER presented as native.
- assemble_full_context(): a deterministic OFFLINE stand-in (full available
  context, no model call) used only to exercise the pipeline and the
  result contract. Its label says offline_deterministic; it supports no
  claim about native quality or cost.
The arm label is "native_full_context" (preregistration v1.2.1); live rows
collected under v1.2.0 carry the legacy label "native" and are mapped at
read time by evals/analyze.py (LEGACY_ARM_LABELS). Numbers unchanged.
"""
from __future__ import annotations

from . import NotRunHostUnavailable, result_contract, same_start_conditions


def run_on_host(task, role, budget_bytes, host=None):
    """Real native compaction. Not available in this environment."""
    raise NotRunHostUnavailable(
        "not_run_host_unavailable: no live host session (claude/codex binary "
        "session) and live_budget_usd=0; native arm not executed, not scored 0")


def assemble_full_context(task, role, budget_bytes):
    """Deterministic offline full-context assembly (NOT native)."""
    same_start_conditions(task, role, budget_bytes)
    lines = [f"Goal: {task['goal']}"]
    for item in task["items"]:
        if role in item["roles"]:
            lines.append(f"[{item['kind']}] {item['id']}: {item['text']}")
    context = "\n".join(lines)
    status = "ok" if len(context.encode("utf-8")) <= budget_bytes else "budget_exceeded"
    return result_contract("native_full_context", task["task_id"], status, context,
                           "offline_deterministic_full_context")


def run(task, role, budget_bytes, host=None):
    """Default entry: try the real host path; record not_run, never fake it."""
    try:
        return run_on_host(task, role, budget_bytes, host=host)
    except NotRunHostUnavailable as exc:
        return result_contract("native_full_context", task["task_id"], "not_run", "",
                               "not_run_host_unavailable", error=str(exc))
