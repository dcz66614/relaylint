#!/usr/bin/env python3
"""Generate repo/reports/hosts/{claude-code,codex}.json (R1-04/R1-05).

Runs the contract test modules for real, records local binary observations
(`codex --version`, `codex mcp --help`, `which claude`), and writes one
report per host. Live status is not_run_host_unavailable for both: no real
host session/handoff has run. Exit code is non-zero if any contract test
fails.
"""
from __future__ import annotations

import datetime
import json
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))

from relaylint.adapters import claude_code, codex  # noqa: E402


def utcnow() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat().replace("+00:00", "Z")


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", timeout=120, **kw)


def main() -> int:
    out_dir = REPO / "reports" / "hosts"
    out_dir.mkdir(parents=True, exist_ok=True)

    tests = run([sys.executable, "-m", "unittest",
                 "tests.test_claude_contract", "tests.test_codex_contract", "-v"],
                cwd=REPO, env={**__import__("os").environ, "PYTHONPATH": str(REPO / "src")})
    # unittest -v prints "Ran N tests" to stderr.
    ran = 0
    for line in tests.stderr.splitlines():
        if line.startswith("Ran "):
            ran = int(line.split()[1])
    contract = {"command_args": [sys.executable, "-m", "unittest",
                                 "tests.test_claude_contract",
                                 "tests.test_codex_contract", "-v"],
                "working_directory": str(REPO), "exit_code": tests.returncode,
                "assertion_result": f"Ran {ran} contract tests, exit {tests.returncode}",
                "evidence_tail": tests.stderr.strip().splitlines()[-3:]}

    codex_version = run(["codex", "--version"])
    codex_mcp_help = run(["codex", "mcp", "--help"])
    reports = {
        "claude-code": {
            "task": "R1-04",
            "host": "claude-code",
            "live_status": "not_run_host_unavailable",
            "live_reason": ("No Claude Code binary on this machine (which claude: not found); "
                            "no live host session has run. Contract tests only."),
            "local_observations": {
                "which_claude": {"exit_code": 1 if shutil.which("claude") is None else 0,
                                 "result": shutil.which("claude") or "not found on PATH"},
            },
            "profile_mode": claude_code.profile()["mode"],
            "hook_status": claude_code.hook_status(),
            "config_snippet": claude_code.config_snippet(sys.executable, REPO / "examples" / "cli"),
            "runbook": claude_code.runbook(),
            "contract_tests": contract,
            "generated_at": utcnow(),
        },
        "codex": {
            "task": "R1-05",
            "host": "codex",
            "live_status": "not_run_host_unavailable",
            "live_reason": ("Codex CLI binary is present (codex-cli 0.164.0-alpha.9) but no "
                            "live Codex session/handoff has run. Contract tests only."),
            "local_observations": {
                "codex_version": {"command_args": ["codex", "--version"],
                                  "exit_code": codex_version.returncode,
                                  "stdout": codex_version.stdout.strip()},
                "codex_mcp_help": {"command_args": ["codex", "mcp", "--help"],
                                   "exit_code": codex_mcp_help.returncode,
                                   "stdout_head": codex_mcp_help.stdout.strip().splitlines()[:2]},
            },
            "profile_mode": codex.profile()["mode"],
            "hook_status": codex.hook_status(),
            "config_snippet": codex.config_snippet(sys.executable, REPO / "examples" / "cli"),
            "opaque_compaction": ("Opaque provider state is never parsed or exported; "
                                  "only the observable Task/evidence pack is exported (AC-29)."),
            "runbook": codex.runbook(),
            "contract_tests": contract,
            "generated_at": utcnow(),
        },
    }
    for host_id, report in reports.items():
        path = out_dir / f"{host_id}.json"
        path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"wrote {path}; live_status={report['live_status']}")
    print(f"contract tests exit={tests.returncode}, ran={ran}")
    return tests.returncode


if __name__ == "__main__":
    raise SystemExit(main())
