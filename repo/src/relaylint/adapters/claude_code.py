"""Claude Code adapter (R1-04) -- contract-only in R1.

Live status: NOT_RUN / blocked_external (no Claude Code binary/host session on this machine;
needs Sam's PC, same as P025 T015. FIX-R1 did not attempt it and does not claim it.)
The adapter therefore only:
* generates a reviewable MCP stdio config snippet (args as an array, never
  shell-joined) from the verified capability profile;
* delegates handoff to the explicit adapter (prepare -> validate -> adopt);
* reports hook status as UNVERIFIED and never acts on a hook event: a
  hook event is observed, never trusted to change task state. Duplicate,
  timed-out or missing hooks cannot drop a task or duplicate a Store event.

additionalContext is append-only: this adapter never claims it replaces
host context. See specs/COMPATIBILITY.md section 3.1.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

from ..capabilities import load_profile
from .explicit import HandoffError, RequestBoundary, adopt, prepare

HOST_ID = "claude-code"
REPO = Path(__file__).resolve().parents[3]
HOOKS = ("SessionStart", "PreCompact", "PostCompact")


def profile(hosts_dir: Path | None = None) -> dict:
    return load_profile((hosts_dir or REPO / "hosts") / f"{HOST_ID}.json")


def config_snippet(python_exe: str | Path, root: str | Path,
                   hosts_dir: Path | None = None) -> dict:
    """MCP stdio registration for Claude Code (reviewable, no shell join)."""
    mode = profile(hosts_dir)["mode"]
    if mode == "unsupported":
        raise HandoffError("unsupported_host", "Claude Code profile says unsupported")
    python_exe = str(Path(python_exe).resolve())
    root = str(Path(root).resolve())
    return {
        "host": HOST_ID, "mode": mode,
        "transport": "stdio",
        "command": python_exe,
        "args": ["-m", "relaylint", "serve", "--root", root],
        "env": {"PYTHONIOENCODING": "utf-8"},
        "cli_equivalent": ["claude", "mcp", "add", "--transport", "stdio",
                           "relaylint", "--", python_exe, "-m", "relaylint",
                           "serve", "--root", root],
        "note": ("additionalContext is append-only; this config adds an MCP "
                 "server, it does not replace host context."),
    }


def hook_status(hosts_dir: Path | None = None) -> dict:
    """Hook availability: documented, never live-verified in R1."""
    return {"host": HOST_ID, "mode": profile(hosts_dir)["mode"],
            "hooks": {name: {"state": "unverified",
                             "action": "none",
                             "reason": "documented in C02 but no live host run in R1"}
                      for name in HOOKS},
            "note": ("Hooks are observe-only for this adapter; a missing, "
                     "duplicate or timed-out hook never changes task state.")}


def handle_hook_event(event: dict, *, store_path: Path | None = None) -> dict:
    """Handle a (possibly synthetic) hook event without side effects.

    Returns a no-op record. It never writes to the Store, never drops a
    task, and never adopts a pack: hook delivery is untrusted transport.
    """
    hook = event.get("hook") if isinstance(event, dict) else None
    return {"host": HOST_ID, "hook": hook, "action": "none",
            "task_preserved": True, "store_write": False,
            "reason": "hooks unverified; explicit MCP/CLI only",
            "duplicate": bool(event.get("duplicate")) if isinstance(event, dict) else False,
            "timed_out": bool(event.get("timed_out")) if isinstance(event, dict) else False}


def handoff(*, store_path: Path, task_id: str, root: Path,
            boundary: RequestBoundary, previous_context: Any = None) -> dict:
    """Explicit handoff through the shared adapter (mode from profile)."""
    prepared = prepare(store_path=Path(store_path), task_id=task_id, root=Path(root),
                       role=boundary.expected_role,
                       budget_bytes=boundary.expected_budget_bytes)
    return adopt(prepared, boundary, store_path=Path(store_path), root=Path(root),
                 previous_context=previous_context)


def runbook() -> str:
    return """Claude Code live runbook (NOT RUN in R1 -- reproduce on a machine with Claude Code):
1. Record versions: `claude --version`, OS, Python, `pip show mcp`, RelayLint commit.
2. Register: `claude mcp add --transport stdio relaylint -- <venv-python> -m relaylint serve --root <demo-root>`
   (use config_snippet() output; args as an array, never shell-joined).
3. In Claude Code, run relaylint_check on a demo task (structure only), then
   relaylint_compile for role worker, then relaylint_inspect; confirm the pack
   appears in the observable input path and is not truncated.
4. Start a new session; hand it the pack and ask for one automatically
   verifiable action; check task_id/role/constraints/evidence with the
   independent validator (not the agent's self-report).
5. Change one evidence byte, re-run relaylint_check: expect a concrete stale
   diagnosis. Re-collect evidence before continuing.
6. Force mandatory-over-budget: expect an explainable failure, no silent drop.
7. Kill the server mid-session and restart: the Store must still load the head.
8. Record hook behaviour: SessionStart / PreCompact / PostCompact delivery,
   timeout and duplicate delivery; a missed hook must not drop the task.
Only after steps 1-8 pass on the real host may live status leave not_run.
"""
