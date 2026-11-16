"""Codex adapter (R1-05).

Live status: LIVE-VERIFIED for MCP adoption (FIX-R1, 2026-11-15; evidence
repo/reports/live/adoption-v1.2.1.json). A real Codex session
(codex-cli 0.164.0-alpha.9, model gpt-6-luna) registered the RelayLint MCP
server, called relaylint_check / relaylint_compile / relaylint_inspect /
relaylint_read, validated a prepared pack via relaylint_check(candidate=...)
(valid=true), adopted it (one verifiable file action), and was correctly
refused a stale pack after one evidence byte changed ("evidence hash
mismatch", no action taken). 3 live calls, 91,487 tokens, cost unknown.
The adapter therefore:
* generates a reviewable MCP registration (CLI args + TOML) from the
  verified capability profile;
* delegates handoff to the explicit adapter;
* treats provider compaction state as OPAQUE: it is never parsed, never
  exported as portable plaintext, and stays in the originating host.
  Only the observable Task/evidence pack is exported (AC-29).
* reports hooks as documented-but-unverified; model-request hook output
  is diagnostic only and cannot rewrite request context (C05).

Local prompt overrides are kept separate from the default provider
compaction path; this adapter never claims a compact_prompt change
controls default remote compaction.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from ..capabilities import load_profile
from .explicit import HandoffError, RequestBoundary, adopt, prepare

HOST_ID = "codex"
REPO = Path(__file__).resolve().parents[3]
HOOKS = ("SessionStart", "PreCompact", "PostCompact")


def profile(hosts_dir: Path | None = None) -> dict:
    return load_profile((hosts_dir or REPO / "hosts") / f"{HOST_ID}.json")


def config_snippet(python_exe: str | Path, root: str | Path,
                   hosts_dir: Path | None = None) -> dict:
    """MCP registration for Codex: CLI form + TOML form (same parameters)."""
    mode = profile(hosts_dir)["mode"]
    if mode == "unsupported":
        raise HandoffError("unsupported_host", "Codex profile says unsupported")
    python_exe = str(Path(python_exe).resolve())
    root = str(Path(root).resolve())
    args = ["-m", "relaylint", "serve", "--root", root]
    toml = (
        "[mcp_servers.relaylint]\n"
        f"command = {json.dumps(python_exe)}\n"
        f"args = {json.dumps(args)}\n"
        "env = { PYTHONIOENCODING = \"utf-8\" }\n"
    )
    return {
        "host": HOST_ID, "mode": mode,
        "transport": "stdio",
        "command": python_exe, "args": args,
        "env": {"PYTHONIOENCODING": "utf-8"},
        "cli_equivalent": ["codex", "mcp", "add", "relaylint", "--",
                           python_exe, *args],
        "toml": toml,
        "note": ("Project config loads only in trusted projects; stdio first, "
                 "no HTTP/OAuth path in the minimal adapter."),
    }


def hook_status(hosts_dir: Path | None = None) -> dict:
    return {"host": HOST_ID, "mode": profile(hosts_dir)["mode"],
            "hooks": {name: {"state": "unverified",
                             "action": "none",
                             "reason": "documented in C05 but no live host run in R1"}
                      for name in HOOKS},
            "model_request_hooks": {
                "state": "unsupported",
                "reason": "PreModelRequest/PostModelRequest output is diagnostic only; "
                          "it cannot rewrite request context or block requests (C05)."},
            "note": "Hooks are observe-only for this adapter; a missed hook never changes task state."}


def handle_hook_event(event: dict, *, store_path: Path | None = None) -> dict:
    hook = event.get("hook") if isinstance(event, dict) else None
    return {"host": HOST_ID, "hook": hook, "action": "none",
            "task_preserved": True, "store_write": False,
            "reason": "hooks unverified; explicit MCP/CLI only",
            "duplicate": bool(event.get("duplicate")) if isinstance(event, dict) else False,
            "timed_out": bool(event.get("timed_out")) if isinstance(event, dict) else False}


def export_for_handoff(pack: dict, *, opaque_state: Any = None) -> dict:
    """Export only the observable pack; keep opaque state in the host.

    ``opaque_state`` is accepted but never inspected, serialised, or
    copied into the export: it cannot be treated as portable plaintext.
    """
    return {"pack": pack,
            "opaque_state": {"portable": False, "kept_in_host": True,
                             "exported": False,
                             "note": ("Provider compaction state stays in the "
                                      "originating host; it was not read.")},
            "host_action": "adopt_in_host_boundary"}


def handoff(*, store_path: Path, task_id: str, root: Path,
            boundary: RequestBoundary, previous_context: Any = None,
            opaque_state: Any = None) -> dict:
    """Explicit handoff through the shared adapter; opaque state untouched."""
    prepared = prepare(store_path=Path(store_path), task_id=task_id, root=Path(root),
                       role=boundary.expected_role,
                       budget_bytes=boundary.expected_budget_bytes)
    adopted = adopt(prepared, boundary, store_path=Path(store_path), root=Path(root),
                    previous_context=previous_context)
    exported = export_for_handoff(adopted["pack"], opaque_state=opaque_state)
    return {**adopted, "export": exported}


def runbook() -> str:
    return """Codex live runbook (steps 1-6 RUN in FIX-R1, 2026-11-15 -- evidence
repo/reports/live/adoption-v1.2.1.json; steps 7-9 still NOT RUN):
1. Record versions: `codex --version` (this machine: codex-cli 0.164.0-alpha.9),
   OS, Python, `pip show mcp`, RelayLint commit. Note the spec read 0.167.0-alpha.4.
2. Register: `codex mcp add relaylint -- <venv-python> -m relaylint serve --root <demo-root>`
   (or the TOML form from config_snippet(); project config loads only in trusted projects).
   RUN: registered globally for the adoption run, removed afterwards; the
   user config was restored byte-identical. MCP traffic was logged by
   repo/tools/mcp_log_wrapper.py (stdio tee; never modifies traffic).
3. Start a Codex session; run relaylint_check (structure only), relaylint_compile,
   relaylint_inspect; confirm the pack is observable and not truncated.
   RUN: session A made all 4 calls (incl. relaylint_read); compile result
   matched the locally compiled reference pack exactly (pack_sha256 equal).
   Finding: the model's manual copy of the pack to a file had a 1-field
   transcription error, caught by the pack receipt on re-validation.
4. New session, same task: hand over the pack, ask for one automatically
   verifiable action; verify task_id/role/constraints/evidence with the
   independent validator, not the agent's self-report.
   RUN: session B validated the pack via relaylint_check(candidate=...)
   (valid=true) and wrote adoption-result.txt with the exact required lines.
5. Change one evidence byte, re-check: expect a concrete stale diagnosis.
   RUN: session C, evidence mutated, relaylint_check(candidate=stale pack)
   returned isError 'evidence hash mismatch'; the model reported it and
   wrote no file; adoption-result.txt unchanged (sha verified).
6. Mandatory-over-budget: expect an explainable failure, no silent drop.
   RUN (offline, part of the R0/R1 suite): compile with budget 1 byte raises
   BudgetError; NOT re-run live on the host.
7. Present an opaque compaction object: the adapter must export only the
   observable pack and keep the opaque object in the host (AC-29).
   NOT RUN live (offline unit coverage only).
8. Record hook delivery (SessionStart/PreCompact/PostCompact, MCP tool hooks),
   timeout and duplicate delivery; a missed hook must not drop the task.
   NOT RUN.
9. Confirm the default provider compaction path is untouched by any local
   prompt override; record both paths separately.
   NOT RUN.
"""
