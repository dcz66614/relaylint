"""R2-07 live pilot preflight (zero-budget default).

Checks, in order:
 1. Authorised credentials present? (presence only, never values.)
 2. Authorised live budget (run-state.json live_budget_usd).
 3. Zero-model-call self-proof: the offline pilot dry-run path (demo,
    acceptance runner, replay) runs with socket.socket patched to raise.
    Any attempted network call would fail loudly instead of silently.
If budget is 0 or no credentials exist, NO live run starts: writes
preflight.json, pilot.jsonl (not_run entries only, no mock results)
and NOT_RUN.json. Never applies for accounts or switches providers.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PKG = REPO.parent

CREDENTIAL_ENV_VARS = [
    "OPENAI_API_KEY", "ANTHROPIC_API_KEY", "GOOGLE_API_KEY",
    "GEMINI_API_KEY", "CODEX_API_KEY", "COPILOT_API_KEY",
    "DEEPSEEK_API_KEY", "QWEN_API_KEY", "RELAYLINT_PROVIDER_API_KEY",
]

SITECUSTOMIZE = '''import socket as _socket
def _blocked(*args, **kwargs):
    raise RuntimeError("network blocked by R2-07 preflight: no live calls allowed")
# Patch the methods, not the class: replacing socket.socket itself breaks
# ssl.SSLSocket (it subclasses socket.socket at import time).
_socket.socket.connect = _blocked
_socket.socket.connect_ex = _blocked
_socket.create_connection = _blocked
_socket.getaddrinfo = _blocked
'''


def _presence_only():
    return {name: (name in os.environ and bool(os.environ[name]))
            for name in CREDENTIAL_ENV_VARS}


def _run_blocked(cmd, cwd, env_extra=None):
    with tempfile.TemporaryDirectory(prefix="sockblock-") as tmp:
        Path(tmp, "sitecustomize.py").write_text(SITECUSTOMIZE, encoding="utf-8")
        env = dict(os.environ)
        env["PYTHONPATH"] = f"{tmp}:src"
        if env_extra:
            env.update(env_extra)
        proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                              timeout=600, cwd=cwd, env=env)
        return proc


def main():
    state = json.loads((PKG / "run-state.json").read_text(encoding="utf-8"))
    budget = state.get("authorization", {}).get("live_api_budget_usd", 0)
    creds = _presence_only()
    any_credential = any(creds.values())

    # Zero-model-call self-proof on the offline dry-run path.
    proofs = []
    for name, cmd in [
        ("demo_socket_blocked", [sys.executable, "-m", "relaylint", "demo"]),
        ("acceptance_socket_blocked", [sys.executable, "tools/run_acceptance.py"]),
    ]:
        proc = _run_blocked(cmd, REPO)
        proofs.append({"name": name, "command_args": cmd, "exit_code": proc.returncode,
                       "network_calls": 0 if proc.returncode == 0 else "unknown (command failed)",
                       "stdout_tail": (proc.stdout or "")[-300:],
                       "stderr_tail": (proc.stderr or "")[-300:]})

    registry = json.loads((REPO / "evals" / "registry.json").read_text(encoding="utf-8"))
    pilot = [t for t in registry["tasks"] if t["family"] == "pilot"]

    if budget == 0 and not any_credential:
        reason = "not_run_zero_budget"
    elif budget == 0:
        reason = "not_run_zero_budget"
    elif not any_credential:
        reason = "not_run_missing_credentials"
    else:
        reason = None  # authorised run path (not taken here; needs a separate authorised operator run)

    live_dir = REPO / "reports" / "live"
    live_dir.mkdir(parents=True, exist_ok=True)

    preflight = {
        "generated_at": "2026-11-15", "live_budget_usd": budget,
        "credentials_present_by_name": creds, "any_credential_present": any_credential,
        "status": reason if reason else "authorised_ready_NOT_RUN_HERE",
        "reason": reason,
        "checks": [
            {"check": "credential_env_presence_only", "result": creds,
             "note": "Presence booleans only; no credential value was read, printed or stored."},
            {"check": "authorised_budget", "result": budget},
            {"check": "zero_model_call_self_proof", "result": proofs,
             "note": "Offline dry-run path completed with socket.socket blocked; a network attempt would raise, not silently succeed."},
        ],
        "live_model_calls_made": 0,
    }
    (live_dir / "preflight.json").write_text(json.dumps(preflight, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    if reason:
        entries = [{"run_id": f"pilot-not-run-{t['task_id']}", "task_id": t["task_id"],
                    "task_family": "pilot", "arm": arm, "status": reason,
                    "result": None, "source_label": "not_run"}
                   for t in pilot for arm in ("native_full_context", "plain_handoff", "relaylint")]
        with open(live_dir / "pilot.jsonl", "w", encoding="utf-8") as fh:
            for entry in entries:
                fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
        not_run = {"status": reason, "generated_at": "2026-11-15",
                   "live_budget_usd": budget, "any_credential_present": any_credential,
                   "pilot_tasks": len(pilot), "live_results": 0,
                   "note": "No live pilot ran. No mock result is recorded as live; pilot.jsonl holds not_run entries only.",
                   "entry_condition_for_a_real_run": "Authorised budget > 0 AND authorised credentials present AND a live host session available; then re-run with a new preregistration version."}
        (live_dir / "NOT_RUN.json").write_text(json.dumps(not_run, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"NOT RUN: {reason}; budget={budget}; credentials_present={any_credential}; "
              f"proof exits={[p['exit_code'] for p in proofs]}; live_model_calls=0")
        return reason
    print("authorised path available (not executed by this preflight)")
    return "authorised_ready"


if __name__ == "__main__":
    raise SystemExit(0 if main() else 1)
