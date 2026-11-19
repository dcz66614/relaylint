#!/usr/bin/env python3
"""Generate repo/reports/platforms/{linux,windows,macos}.json (R1-07).

Linux items run for real on this machine (fresh wheel rebuild, venv
install + demo in a spaced/CJK path, MCP stdio via the real SDK,
SQLite restart). Windows/macOS items are pure path-parse contracts only
and stay ``unverified`` -- a Linux contract pass never upgrades them.
Exit code is non-zero if any Linux real check or contract test fails.
"""
from __future__ import annotations

import datetime
import hashlib
import json
import os
import platform
import sqlite3
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
OUT = REPO / "reports" / "platforms"


def utcnow() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat().replace("+00:00", "Z")


def run(cmd, env=None, cwd=None, timeout=300):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                          env=env or os.environ, cwd=cwd or REPO, timeout=timeout)


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    failed = False
    checks: list[dict] = []

    def record(name, proc, detail):
        nonlocal failed
        ok = proc.returncode == 0
        if not ok:
            failed = True
        checks.append({"name": name, "command_args": list(proc.args),
                       "working_directory": str(REPO), "exit_code": proc.returncode,
                       "assertion_result": detail, "status": "pass" if ok else "fail",
                       "observed_at": utcnow()})
        print(f"{name}: {'pass' if ok else 'FAIL'} - {detail}")

    # 1. Rebuild the wheel from current source so the install check tests
    #    this code, not the R0 wheel.
    wheel = run([sys.executable, "-m", "pip", "wheel", "--no-deps",
                 "--no-build-isolation", "-w", "dist", "."])
    wheels = sorted((REPO / "dist").glob("relaylint-*.whl"))
    sha = hashlib.sha256(wheels[-1].read_bytes()).hexdigest() if wheels else None
    record("rebuild_wheel", wheel,
           f"exit={wheel.returncode} wheel={wheels[-1].name if wheels else None} "
           f"sha256={sha[:16] if sha else None}...")

    # 2. Full path-portability suite under the MCP venv python so the MCP
    #    test runs instead of skipping.
    mcp_python = os.environ.get("RELAYLINT_MCP_PYTHON",
                                str(Path.home() / "workspace" / "relaylint" / "mcp-venv" / "bin" / "python"))
    env = {**os.environ, "PYTHONPATH": str(REPO / "src"),
           "RELAYLINT_MCP_PYTHON": mcp_python}
    suite = run([mcp_python, "-m", "unittest", "tests.test_path_portability", "-v"],
                env=env)
    ran = ok_count = 0
    for line in suite.stderr.splitlines():
        if line.startswith("Ran "):
            ran = int(line.split()[1])
        if line.strip() == "OK":
            ok_count = ran
    record("linux_path_portability_suite", suite,
           f"Ran {ran} tests, exit={suite.returncode}; "
           f"stdout tail: {suite.stderr.strip().splitlines()[-1] if suite.stderr.strip() else ''}")

    # 3. Pure contract class on its own (shared by the windows/macos reports).
    contract = run([sys.executable, "-m", "unittest",
                    "tests.test_path_portability.PurePathContractTests", "-v"],
                   env={**os.environ, "PYTHONPATH": str(REPO / "src")})
    contract_ran = 0
    for line in contract.stderr.splitlines():
        if line.startswith("Ran "):
            contract_ran = int(line.split()[1])
    if contract.returncode != 0:
        failed = True

    linux = {
        "task": "R1-07", "platform": "linux",
        "status": "passed_local" if not failed else "failed",
        "environment": {
            "os": platform.platform(), "python": sys.version.split()[0],
            "sqlite": sqlite3.sqlite_version,
            "mcp_sdk_python": mcp_python,
        },
        "wheel": {"file": wheels[-1].name if wheels else None, "sha256": sha},
        "checks": checks,
        "counts": {"ran": ran, "passed": ok_count},
        "generated_at": utcnow(),
    }
    (OUT / "linux.json").write_text(json.dumps(linux, ensure_ascii=False, indent=2),
                                    encoding="utf-8")
    print(f"wrote {OUT / 'linux.json'}")

    contract_note = (
        f"Pure path-parse contract only: {contract_ran} tests, exit {contract.returncode}. "
        "No real Windows/macOS execution environment exists on this machine; "
        "no install, MCP stdio, SQLite restart or symlink behaviour was run there.")
    for name, os_name in (("windows", "Windows"), ("macos", "macOS")):
        report = {
            "task": "R1-07", "platform": name, "status": "unverified",
            "reason": (f"No {os_name} execution environment on this machine. "
                       "Linux contract tests do not prove OS behaviour."),
            "contract_checks": {
                "command_args": [sys.executable, "-m", "unittest",
                                 "tests.test_path_portability.PurePathContractTests", "-v"],
                "exit_code": contract.returncode, "ran": contract_ran,
                "assertion_result": contract_note,
            },
            "not_run": ["install", "mcp_stdio", "spaced_cjk_paths", "sqlite_restart",
                        "symlink_junction_escape", "powershell_commands"],
            "generated_at": utcnow(),
        }
        (OUT / f"{name}.json").write_text(json.dumps(report, ensure_ascii=False, indent=2),
                                          encoding="utf-8")
        print(f"wrote {OUT / name}.json (unverified)")
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
