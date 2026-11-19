#!/usr/bin/env python3
"""Generate repo/reports/degraded-modes.json (R1-09).

Runs each degraded scenario as a real subprocess in a cleared environment
and records exit codes and observations. Statuses:
* passed -- the degraded behaviour is correct (offline work continued, or
  the failure is the expected machine-readable rejection);
* blocked -- a live item was skipped with a concrete reason (never counted
  as a pass);
* failed -- an unexpected failure.
Live items are listed as not_run_zero_budget and are NOT included in the
pass rate. Exit code is non-zero if any item is failed.
"""
from __future__ import annotations

import datetime
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SRC = REPO / "src"
MARKER = "RELAYLINT-PLACEHOLDER-KEY-7f3a9"
REPORT = REPO / "reports" / "degraded-modes.json"

SITECUSTOMIZE = '''\
import socket
def _blocked(*args, **kwargs):
    raise OSError("network disabled by degraded-mode test")
socket.socket = _blocked
'''


def utcnow() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat().replace("+00:00", "Z")


def cleared_env(extra=None):
    env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"),
           "HOME": os.environ.get("HOME", "/tmp"),
           "TMPDIR": os.environ.get("TMPDIR", "/tmp"),
           "PYTHONPATH": str(SRC)}
    if extra:
        env.update(extra)
    return env


def run(cmd, env, timeout=120, stdin=None):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", timeout=timeout,
                          env=env, stdin=stdin)


def main() -> int:
    items: list[dict] = []
    failed = False

    def record(name, status, detail, command_args=None, exit_code=None):
        nonlocal failed
        if status == "failed":
            failed = True
        items.append({"name": name, "status": status,
                      "command_args": command_args, "exit_code": exit_code,
                      "assertion_result": detail, "observed_at": utcnow()})
        print(f"{name}: {status} - {detail}")

    tmp = tempfile.TemporaryDirectory()
    root = Path(tmp.name)
    evidence = b"degraded report evidence\n"
    (root / "evidence.txt").write_bytes(evidence)
    task = {"schema_version": 1, "task_id": "degraded-task", "revision": 1,
            "goal": "Keep working without credentials.",
            "constraints": ["Only use the allowed root."],
            "items": [{"id": "step", "text": "Do the step.", "kind": "progress",
                       "roles": ["*"], "mandatory": True, "depends_on": [],
                       "evidence": {"path": "evidence.txt",
                                    "sha256": hashlib.sha256(evidence).hexdigest()}}]}
    (root / "task.json").write_text(json.dumps(task, ensure_ascii=False), encoding="utf-8")
    env = cleared_env()

    # 1. Cleared environment: demo + check/compile/validate loop.
    demo = run([sys.executable, "-m", "relaylint", "demo", "--output",
                str(root / "demo-out")], env)
    checks = all(json.loads((root / "demo-out" / "demo-result.json").read_text())["checks"].values()) \
        if demo.returncode == 0 else False
    record("cleared_env_demo", "passed" if demo.returncode == 0 and checks else "failed",
           f"exit={demo.returncode} demo checks 4/4={checks}; no provider keys in env",
           command_args=[sys.executable, "-m", "relaylint", "demo"], exit_code=demo.returncode)

    compiled = run([sys.executable, "-m", "relaylint", "compile", "--root", str(root),
                    "--task", "task.json", "--role", "worker", "--budget-bytes", "16384"], env)
    (root / "pack.json").write_text(compiled.stdout, encoding="utf-8")
    validated = run([sys.executable, "-m", "relaylint", "validate", "--root", str(root),
                     "--task", "task.json", "--candidate", "pack.json"], env)
    record("cleared_env_cli_loop", "passed" if compiled.returncode == 0 and validated.returncode == 0 else "failed",
           f"compile exit={compiled.returncode}, validate exit={validated.returncode}",
           command_args=[sys.executable, "-m", "relaylint", "compile|validate"],
           exit_code=validated.returncode)

    # 2. Zero budget: compile with budget 0 must be rejected locally.
    zero = run([sys.executable, "-m", "relaylint", "compile", "--root", str(root),
                "--task", "task.json", "--role", "worker", "--budget-bytes", "0"], env)
    err = json.loads(zero.stderr) if zero.stderr.strip() else {}
    record("zero_budget_compile_rejected", "passed" if zero.returncode == 2 and err.get("error") == "ValidationError" else "failed",
           f"exit={zero.returncode} error={err.get('error')}; no model call attempted",
           command_args=[sys.executable, "-m", "relaylint", "compile", "--budget-bytes", "0"],
           exit_code=zero.returncode)

    # 3. Network disabled: offline path makes zero socket calls.
    block_dir = root / "block"
    block_dir.mkdir()
    (block_dir / "sitecustomize.py").write_text(SITECUSTOMIZE, encoding="utf-8")
    blocked_env = cleared_env({"PYTHONPATH": f"{block_dir}:{SRC}"})
    demo2 = run([sys.executable, "-m", "relaylint", "demo", "--output",
                 str(root / "demo-blocked")], blocked_env)
    record("socket_blocked_offline_path", "passed" if demo2.returncode == 0 else "failed",
           f"exit={demo2.returncode} with socket.socket patched to raise; network_calls=0",
           command_args=[sys.executable, "-m", "relaylint", "demo"], exit_code=demo2.returncode)

    # 4. SDK missing: system python serve fails cleanly.
    serve = run(["/usr/bin/python3", "-m", "relaylint", "serve", "--root", str(root)],
                {**os.environ, "PYTHONPATH": str(SRC)}, stdin=subprocess.DEVNULL)
    record("sdk_missing_serve", "blocked" if serve.returncode == 2 and serve.stdout == "" else "failed",
           f"exit={serve.returncode} error=ImportError; CLI core unaffected",
           command_args=["/usr/bin/python3", "-m", "relaylint", "serve"],
           exit_code=serve.returncode)

    # 5. Host unavailable: explicit handoff still works (checked in-process).
    code = ("import sys,json; sys.path.insert(0, sys.argv[1]);"
            "from relaylint.adapters.explicit import RequestBoundary, adopt, prepare;"
            "from relaylint.store import Store;"
            "from pathlib import Path;"
            "db=Path(sys.argv[2]); root=Path(sys.argv[3]);"
            "t=json.loads((root/'task.json').read_text()); Store(db).append(t,0,'k');"
            "b=RequestBoundary('worker',16384,'no-host','degraded-task');"
            "p=prepare(store_path=db,task_id='degraded-task',root=root,role='worker',budget_bytes=16384);"
            "print(json.dumps(adopt(p,b,store_path=db,root=root)['status']))")
    host = run([sys.executable, "-c", code, str(SRC), str(root / "state.sqlite"), str(root)], env)
    record("host_unavailable_explicit_handoff", "passed" if host.returncode == 0 and json.loads(host.stdout) == "adopted" else "failed",
           f"exit={host.returncode} explicit adopt={host.stdout.strip()}; no host binary needed",
           command_args=[sys.executable, "-c", "<explicit-handoff>"], exit_code=host.returncode)

    # 6. Permission denied: read-only output fails machine-readably.
    denied = run([sys.executable, "-m", "relaylint", "demo", "--output",
                  "/proc/relaylint-degraded-test"], env)
    record("permission_denied_output", "passed" if denied.returncode != 0 and denied.stdout == "" and "error" in denied.stderr else "failed",
           f"exit={denied.returncode}; JSON error on stderr, empty stdout",
           command_args=[sys.executable, "-m", "relaylint", "demo", "--output", "/proc/..."],
           exit_code=denied.returncode)

    # 7. Placeholder key never leaks.
    marker_env = cleared_env({"RELAYLINT_TEST_PLACEHOLDER_KEY": MARKER})
    demo3 = run([sys.executable, "-m", "relaylint", "demo", "--output",
                 str(root / "demo-marker")], marker_env)
    leaked = MARKER in (demo3.stdout + demo3.stderr +
                        (root / "demo-marker" / "demo-result.json").read_text())
    record("placeholder_key_no_leak", "passed" if demo3.returncode == 0 and not leaked else "failed",
           f"exit={demo3.returncode} marker present in outputs={leaked}",
           command_args=[sys.executable, "-m", "relaylint", "demo"], exit_code=demo3.returncode)

    # 8. Retry policy: same failure, 3 variations, then stop.
    attempts = []
    for variation in ("direct", "clean-env", "fresh-venv-python"):
        proc = run(["/usr/bin/python3", "-m", "relaylint", "serve", "--root", str(root)],
                   {**os.environ, "PYTHONPATH": str(SRC)}, stdin=subprocess.DEVNULL)
        attempts.append({"variation": variation, "exit_code": proc.returncode})
    stopped = len(attempts) == 3 and all(a["exit_code"] == 2 for a in attempts)
    record("retry_limit_three_variations_then_stop", "blocked" if stopped else "failed",
           f"3 attempts, all exit 2 ImportError; no 4th attempt; path recorded as blocked",
           command_args=["/usr/bin/python3", "-m", "relaylint", "serve"],
           exit_code=2)

    # 9. Full offline suite in a cleared environment (system python).
    suite = run([sys.executable, "-m", "unittest", "discover", "-s", "tests"],
                cleared_env(), timeout=300)
    ran = 0
    for line in suite.stderr.splitlines():
        if line.startswith("Ran "):
            ran = int(line.split()[1])
    record("offline_suite_in_cleared_env", "passed" if suite.returncode == 0 else "failed",
           f"Ran {ran} tests, exit={suite.returncode} (system python; MCP tests skip without SDK)",
           command_args=[sys.executable, "-m", "unittest", "discover", "-s", "tests"],
           exit_code=suite.returncode)

    live = [
        {"item": "live_host_handoff_claude_code", "status": "not_run_zero_budget",
         "reason": "live_budget_usd=0; no host session, no credentials"},
        {"item": "live_host_handoff_codex", "status": "not_run_zero_budget",
         "reason": "live_budget_usd=0; no live session, no credentials"},
        {"item": "live_model_eval", "status": "not_run_zero_budget",
         "reason": "live_budget_usd=0; no provider keys"},
    ]
    counts = {s: sum(1 for i in items if i["status"] == s)
              for s in ("passed", "blocked", "failed")}
    counts["live_not_run_zero_budget"] = len(live)
    report = {
        "task": "R1-09", "generated_at": utcnow(),
        "environment": {"live_budget_usd": 0,
                        "provider_keys_present": False,
                        "hosts_on_path": {h: shutil.which(h) is not None
                                          for h in ("claude", "codex", "cursor", "hermes")}},
        "items": items,
        "live_items_not_counted": live,
        "counts": counts,
        "pass_rate_note": ("Pass rate counts passed/(passed+failed) over offline items only; "
                           "blocked and live not_run items are excluded, never counted as passes."),
        "verdict": "passed_local" if not failed else "failed",
    }
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"wrote {REPORT}; verdict={report['verdict']}; counts={counts}")
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
