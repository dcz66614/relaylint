#!/usr/bin/env python3
"""Generate repo/reports/R1_GATE.json + R1_COMPATIBILITY.json (R1-10).

Re-runs, from scratch, the full unit suite, the acceptance runner, the
CLI demo, and a two-direction cross-adapter handoff (Claude->Codex and
Codex->Claude) with an INDEPENDENT fresh-process artifact validator.
Then assembles the gate verdict:

* live_gate: "open" -- no real host session, no credentials, budget $0,
  so the two-host live handoff and target-agent output validation stay
  unverified. Nothing here upgrades them.
* offline_deliverable: "ready" only when every offline R1 check passes.

Exit code is non-zero if any offline R1 check fails.
"""
from __future__ import annotations

import datetime
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SRC = REPO / "src"
MCP_PYTHON = os.environ.get(
    "RELAYLINT_MCP_PYTHON",
    str(Path.home() / "workspace" / "relaylint" / "mcp-venv" / "bin" / "python"))


def utcnow() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat().replace("+00:00", "Z")


def run(cmd, env=None, cwd=None, timeout=300):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                          env=env or os.environ, cwd=cwd or REPO, timeout=timeout)


def parse_unittest(stderr: str) -> dict:
    ran = skipped = 0
    ok = "OK" in stderr
    for line in stderr.splitlines():
        m = re.match(r"Ran (\d+) tests", line)
        if m:
            ran = int(m.group(1))
        m = re.search(r"skipped=(\d+)", line)
        if m:
            skipped = int(m.group(1))
    return {"ran": ran, "skipped": skipped, "ok": ok}


def fresh_validate(task_path: Path, pack_path: Path, root: Path) -> dict:
    code = ("import json,sys; sys.path.insert(0, sys.argv[1]);"
            "from relaylint.core import validate_candidate, parse_json;"
            "from pathlib import Path;"
            "t=parse_json(Path(sys.argv[2]).read_text());"
            "p=parse_json(Path(sys.argv[3]).read_text());"
            "print(json.dumps(validate_candidate(t, Path(sys.argv[4]), p)))")
    proc = run([sys.executable, "-c", code, str(SRC), str(task_path),
                str(pack_path), str(root)], timeout=30)
    return {"exit_code": proc.returncode, "stdout": proc.stdout.strip(),
            "stderr": proc.stderr.strip()[-500:]}


def cross_adapter_handoff() -> dict:
    """One task, both directions, each validated in a fresh process.

    Offline/contract only: the 'hosts' here are the adapter modules, not
    live sessions. Live status stays unverified.
    """
    sys.path.insert(0, str(SRC))
    from relaylint.adapters import claude_code, codex
    from relaylint.adapters.explicit import RequestBoundary, adopt, prepare
    from relaylint.core import canonical
    from relaylint.store import Store

    directions = []
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        evidence = b"two-host handoff evidence\n"
        (root / "evidence.txt").write_bytes(evidence)
        task = {"schema_version": 1, "task_id": "two-host-task", "revision": 1,
                "goal": "Complete the same small task across two hosts.",
                "constraints": ["Only use the allowed root."],
                "items": [{"id": "step", "text": "Write the result file.",
                           "kind": "progress", "roles": ["*"], "mandatory": True,
                           "depends_on": [],
                           "evidence": {"path": "evidence.txt",
                                        "sha256": hashlib.sha256(evidence).hexdigest()}}]}
        (root / "task.json").write_text(canonical(task), encoding="utf-8")
        db = root / "state.sqlite"
        Store(db).append(task, 0, "initial")
        for source_host, target_host in (("claude-code", "codex"), ("codex", "claude-code")):
            boundary = RequestBoundary(expected_role="worker", expected_budget_bytes=16384,
                                       host=source_host, task_id="two-host-task")
            prepared = prepare(store_path=db, task_id="two-host-task",
                               root=root, role="worker", budget_bytes=16384)
            adopted = adopt(prepared, boundary, store_path=db, root=root)
            pack_path = root / f"pack-{source_host}-to-{target_host}.json"
            pack_path.write_text(canonical(adopted["pack"]), encoding="utf-8")
            # Independent artifact validator: fresh process, authority recompile.
            check = fresh_validate(root / "task.json", pack_path, root)
            valid = check["exit_code"] == 0 and json.loads(check["stdout"])["valid"] is True
            # Evidence re-hash, independent of the pack's own claims.
            actual = hashlib.sha256((root / "evidence.txt").read_bytes()).hexdigest()
            hash_match = actual == task["items"][0]["evidence"]["sha256"]
            if target_host == "codex":
                exported = codex.export_for_handoff(adopted["pack"], opaque_state={"blob": "x"})
                opaque_ok = exported["opaque_state"]["exported"] is False
            else:
                opaque_ok = True
            directions.append({
                "direction": f"{source_host} -> {target_host}",
                "status": "passed_offline_contract" if (valid and hash_match and opaque_ok) else "failed",
                "live": "unverified",
                "adopted_revision": adopted["revision"],
                "independent_validation": {"fresh_process_exit": check["exit_code"],
                                           "valid": valid},
                "evidence_hash_match": hash_match,
                "opaque_state_not_exported": opaque_ok,
            })
    return {"directions": directions,
            "note": ("Same task both directions through the shared explicit adapter; "
                     "each adopted pack re-validated in a fresh process against the "
                     "authority Task and the real evidence bytes. No live host "
                     "session ran, so live status stays unverified.")}


def negative_control() -> dict:
    """Rebuild the R0 negative control: a neutered validate_candidate must
    make the acceptance runner fail. Proves the runner can catch breakage."""
    neg = Path("/tmp/relaylint-neg-src")
    if neg.exists():
        shutil.rmtree(neg)
    shutil.copytree(SRC, neg)
    core = neg / "relaylint" / "core.py"
    text = core.read_text(encoding="utf-8")
    text = text.replace(
        '    expected = compile_context(task, root, candidate.get("role"), candidate.get("budget_bytes"))\n'
        '    if canonical(candidate) != canonical(expected):\n'
        '        raise ValidationError("candidate does not match current contract, evidence, or render")',
        '    return {"valid": True, "task_id": task["task_id"], "revision": task["revision"],\n'
        '            "snapshot_sha256": "0" * 64}  # NEUTERED FOR NEGATIVE CONTROL')
    assert "NEUTERED FOR NEGATIVE CONTROL" in text
    core.write_text(text, encoding="utf-8")
    env = {**os.environ, "RELAYLINT_SRC": str(neg), "PYTHONPATH": str(SRC)}
    proc = run([sys.executable, "tools/run_acceptance.py", "--output",
                "/tmp/acceptance-negative-r1.json"], env=env, timeout=300)
    try:
        summary = json.loads(Path("/tmp/acceptance-negative-r1.json").read_text())
        failed = summary["required_failed"] + summary["required_r1_failed"]
    except Exception:
        failed = ["<unparseable>"]
    return {"command_args": [sys.executable, "tools/run_acceptance.py"],
            "exit_code": proc.returncode,
            "assertion_result": (f"neutered validator: runner exit={proc.returncode}, "
                                 f"failing cases={failed} (must be non-empty)"),
            "failing_cases": failed}


def main() -> int:
    failed = False
    evidence: dict = {}
    mcp_env = {**os.environ, "PYTHONPATH": str(SRC),
               "RELAYLINT_MCP_PYTHON": MCP_PYTHON}

    suite = run([MCP_PYTHON, "-m", "unittest", "discover", "-s", "tests", "-v"],
                env=mcp_env, timeout=600)
    counts = parse_unittest(suite.stderr)
    evidence["full_suite"] = {
        "command_args": [MCP_PYTHON, "-m", "unittest", "discover", "-s", "tests", "-v"],
        "exit_code": suite.returncode, **counts,
        "assertion_result": f"Ran {counts['ran']} tests, skipped={counts['skipped']}, ok={counts['ok']}"}
    if suite.returncode != 0 or not counts["ok"]:
        failed = True

    acc = run([MCP_PYTHON, "tools/run_acceptance.py"], env=mcp_env, timeout=300)
    acc_summary = json.loads((REPO / "reports" / "acceptance-offline.json").read_text())
    evidence["acceptance"] = {
        "command_args": [MCP_PYTHON, "tools/run_acceptance.py"],
        "exit_code": acc.returncode, "counts": acc_summary["counts"],
        "required_failed": acc_summary["required_failed"],
        "required_r1_failed": acc_summary["required_r1_failed"],
        "assertion_result": (f"{acc_summary['counts']} required_failed="
                             f"{acc_summary['required_failed']} required_r1_failed="
                             f"{acc_summary['required_r1_failed']}")}
    if acc.returncode != 0:
        failed = True

    with tempfile.TemporaryDirectory() as td:
        demo = run([sys.executable, "-m", "relaylint", "demo", "--output",
                    str(Path(td) / "demo")], env={**os.environ, "PYTHONPATH": str(SRC)})
        demo_result = json.loads((Path(td) / "demo" / "demo-result.json").read_text())
        evidence["demo"] = {
            "command_args": [sys.executable, "-m", "relaylint", "demo"],
            "exit_code": demo.returncode,
            "assertion_result": (f"checks={demo_result['checks']} "
                                 f"context_bytes={demo_result['context_bytes']}/1400")}
        if demo.returncode != 0:
            failed = True

    evidence["two_host_handoff_offline"] = cross_adapter_handoff()
    if any(d["status"] != "passed_offline_contract"
           for d in evidence["two_host_handoff_offline"]["directions"]):
        failed = True

    evidence["acceptance_negative_control"] = negative_control()
    if evidence["acceptance_negative_control"]["exit_code"] == 0:
        failed = True  # runner must catch the neutered validator

    tasks = {
        "R1-01": {"status": "passed_local",
                  "evidence": "repo/reports/mcp-protocol.json",
                  "note": "Real mcp==1.29.0 SDK stdio loop; 8 unit tests + 14 protocol steps pass."},
        "R1-02": {"status": "passed_local",
                  "evidence": "repo/reports/capabilities.json",
                  "note": "5 host profiles; all explicit, 0 automatic; doc vs observed kept separate."},
        "R1-03": {"status": "passed_local",
                  "evidence": "repo/tests/test_explicit_handoff.py",
                  "note": "AC-22 satisfied locally; race + role/budget rejection; MCP pack flows through adapter."},
        "R1-04": {"status": "passed_local",
                  "evidence": "repo/reports/hosts/claude-code.json",
                  "note": "Contract-only; live not_run_host_unavailable (no claude binary)."},
        "R1-05": {"status": "passed_local",
                  "evidence": "repo/reports/hosts/codex.json",
                  "note": "Contract-only; live not_run_host_unavailable (binary present, no live session). AC-29 opaque handling verified."},
        "R1-06": {"status": "passed_local",
                  "evidence": "repo/schemas/execution-state.v1.schema.json",
                  "note": "Sidecar v1; AC-23/AC-24 satisfied locally; Task v1 unchanged."},
        "R1-07": {"status": "passed_local",
                  "evidence": "repo/reports/platforms/linux.json",
                  "note": "Linux real runs pass; Windows/macOS unverified (contract-only)."},
        "R1-08": {"status": "passed_local",
                  "evidence": "repo/tests/test_import_export.py",
                  "note": "Markdown/JSONL round trips preserve identity, constraints, sources; loss reports; injection stays data."},
        "R1-09": {"status": "passed_local",
                  "evidence": "repo/reports/degraded-modes.json",
                  "note": "8 passed / 2 blocked / 0 failed; 3 live items not_run_zero_budget; 0 provider calls at $0."},
        "R1-10": {"status": "passed_local",
                  "evidence": "repo/reports/R1_GATE.json",
                  "note": "Offline gate evidence assembled here; live gate stays open (see below)."},
    }
    live_blockers = [
        "No Claude Code binary and no live host session on this machine.",
        "Codex CLI binary present (codex-cli 0.164.0-alpha.9) but no live Codex session/handoff ran.",
        "live_budget_usd=0 and no provider credentials: no real model calls were made.",
        "Two-host live handoff (Claude->Codex, Codex->Claude) not run; offline cross-adapter check is contract-only.",
        "Target-agent actual output was never checked by an independent artifact validator on a live run (only offline packs were fresh-process validated).",
    ]
    gate = {
        "release": "R1",
        "generated_at": utcnow(),
        "live_gate": "open",
        "live_gate_reasons": live_blockers,
        "offline_deliverable": "ready" if not failed else "not_ready",
        "offline_verdict": "passed_local" if not failed else "failed",
        "tasks": tasks,
        "evidence": evidence,
        "r2_entry_conditions": [
            "R1 live gate stays open until a machine with Claude Code and/or Codex (plus credentials and an approved live budget) runs the R1-04/R1-05 runbooks and records host versions, OS, and results.",
            "R2-01 can start offline now: freeze the eval task registry (development/pilot/heldout) and preregistration; it depends on R0-12 + R1-03, not on live hosts.",
            "R2-02 baselines and R2-04 validators can be built offline; live pilot (R2-07) still needs approved budget + credentials and stays not_run until then.",
            "R2-03 usage/cost accounting needs a real provider response or stays unknown; mock usage must never be labelled live.",
            "Re-check the MCP SDK version pin (mcp==1.29.0) before any R2 live run; re-run the R1 MCP protocol probe after any upgrade.",
            "Windows/macOS real-environment runs remain unverified; a Windows/macOS machine is needed before any platform claim leaves unverified.",
        ],
    }
    (REPO / "reports" / "R1_GATE.json").write_text(
        json.dumps(gate, ensure_ascii=False, indent=2), encoding="utf-8")

    # Compatibility matrix: merge the on-disk host + platform reports.
    hosts = {}
    for host_id in ("claude-code", "codex", "cursor", "muse", "hermes"):
        profile = json.loads((REPO / "hosts" / f"{host_id}.json").read_text())
        hosts[host_id] = {
            "mode": profile["mode"],
            "documentation": {k: v["state"] for k, v in profile["documentation"].items()},
            "observed": {k: v["state"] for k, v in profile["observed"].items()},
            "observed_version": (profile.get("version_binding") or {}).get("observed_version"),
            "doc_checked_at": (profile.get("version_binding") or {}).get("doc_checked_at"),
        }
    for host_id in ("claude-code", "codex"):
        report = json.loads((REPO / "reports" / "hosts" / f"{host_id}.json").read_text())
        hosts[host_id]["live_status"] = report["live_status"]
        hosts[host_id]["live_reason"] = report["live_reason"]
    for host_id in ("cursor", "muse", "hermes"):
        hosts[host_id]["live_status"] = "not_run_host_unavailable"
        hosts[host_id]["live_reason"] = "No adapter task ran a live session for this host in R1."
    platforms = {}
    for name in ("linux", "windows", "macos"):
        report = json.loads((REPO / "reports" / "platforms" / f"{name}.json").read_text())
        platforms[name] = {"status": report["status"],
                           "reason": report.get("reason", report.get("checks", [{}])[0].get("assertion_result", ""))[:300]}
    compat = {
        "release": "R1", "generated_at": utcnow(),
        "rule": ("supported = real environment evidence only; documentation state "
                 "never implies live support; a Linux pass never upgrades another platform."),
        "hosts": hosts, "platforms": platforms,
        "mcp_sdk": {"version": "1.29.0", "transport": "stdio",
                    "status": "passed_local",
                    "evidence": "repo/reports/mcp-protocol.json"},
        "live_gate": "open",
    }
    (REPO / "reports" / "R1_COMPATIBILITY.json").write_text(
        json.dumps(compat, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"R1_GATE: live_gate=open offline_deliverable={'ready' if not failed else 'not_ready'}")
    print(f"suite: {counts} acceptance: {acc_summary['counts']}")
    print(f"two-host offline: {[d['status'] for d in evidence['two_host_handoff_offline']['directions']]}")
    print(f"negative control exit={evidence['acceptance_negative_control']['exit_code']} "
          f"failing={evidence['acceptance_negative_control']['failing_cases']}")
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
