"""Plain Markdown handoff arm.

A reasonable, quality template (not a deliberately weak prompt): goal,
constraints, done, todo, evidence, next step — built from exactly the
same Task items RelayLint receives.
"""
from __future__ import annotations

from . import result_contract, same_start_conditions

KIND_SECTION = {
    "progress": "Done",
    "failed_attempt": "Tried and failed (do not repeat without new information)",
    "open_question": "Todo / open questions",
    "decision": "Decisions",
    "fact": "Facts",
    "tool_output": "Evidence / tool output",
}


def build_markdown(task, role):
    sections: dict[str, list[str]] = {}
    for item in task["items"]:
        if role not in item["roles"]:
            continue
        sections.setdefault(KIND_SECTION.get(item["kind"], "Notes"), []).append(
            f"- {item['text']}")
    parts = [f"# Handoff: {task['task_id']}", "", f"Goal: {task['goal']}", ""]
    parts.append("Constraints:")
    for c in task["constraints"]:
        parts.append(f"- {c}")
    for title in ("Done", "Decisions", "Facts", "Evidence / tool output",
                  "Tried and failed (do not repeat without new information)",
                  "Todo / open questions"):
        if title in sections:
            parts += ["", f"## {title}"] + sections[title]
    parts += ["", "## Next step", "- Pick the first unmet acceptance item and act on it with the evidence above."]
    return "\n".join(parts) + "\n"


def run(task, role, budget_bytes):
    same_start_conditions(task, role, budget_bytes)
    context = build_markdown(task, role)
    status = "ok" if len(context.encode("utf-8")) <= budget_bytes else "budget_exceeded"
    return result_contract("plain_handoff", task["task_id"], status, context,
                           "plain_markdown_handoff")
