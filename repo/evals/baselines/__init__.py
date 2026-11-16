"""Fair baseline arms. Every arm consumes the same Task dict, role and
budget and returns the same result contract. No arm gets oracle answers
or extra information; no arm is deliberately weakened.
"""
from __future__ import annotations

RESULT_KEYS = ("arm", "task_id", "status", "context", "context_bytes",
               "envelope_bytes", "label", "error")


class NotRunHostUnavailable(RuntimeError):
    """A real-host arm cannot run here (no host session / credentials)."""


def result_contract(arm, task_id, status, context, label, error=None):
    ctx = context if isinstance(context, str) else ""
    return {
        "arm": arm, "task_id": task_id, "status": status, "context": ctx,
        "context_bytes": len(ctx.encode("utf-8")),
        "envelope_bytes": len(ctx.encode("utf-8")),
        "label": label, "error": error,
    }


def same_start_conditions(task, role, budget_bytes):
    """The shared starting point every arm must honour."""
    return {"task_id": task["task_id"], "revision": task["revision"],
            "role": role, "budget_bytes": budget_bytes,
            "tool_permissions": "same for all arms (recorded, not enforced here)",
            "base_knowledge": "same task items only", "max_retries": 3}
