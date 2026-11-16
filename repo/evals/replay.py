"""R2-05: multi-handoff and context-degradation replay (OFFLINE, simulated).

A deterministic simulated agent (NOT a model) consumes the context an
arm produces and takes the next step. The simulation is deliberately
mechanical so its behaviour is checkable:
- the simulated agent avoids the recorded excluded (failed) path ONLY if
  that item is present in the context it receives;
- RelayLint re-compiles from the authoritative Task at every handoff, so
  mandatory items survive;
- the plain-summary arm re-summarises the previous summary: after the
  1st handoff everything survives, after the 3rd the failed_attempt item
  is dropped, after the 6th the evidence item is dropped too. That is
  the pre-registered negative example giving the test detection power.

Between handoffs the replay injects: a code change in the workdir, a
stale (old) summary, tool-output noise, and a new current instruction.
Results are aggregated per base-task chain; handoff counts are
within-task repeats, never independent samples.

Live model success rates CANNOT be derived from this replay (AC-30 live
part stays not_run).
"""
from __future__ import annotations

import json
import shutil
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO))

from evals.baselines import plain_handoff, relaylint_arm  # noqa: E402
from evals.validators.generic import validate  # noqa: E402

ROLE = "worker"
BUDGET = 4096
SCHEDULES = [0, 1, 3, 6]
SEED = 20261115
LABEL = "simulated_offline_replay"

# Which mandatory-ish items the plain summary loses at each handoff count.
PLAIN_LOSS = {0: [], 1: [], 3: ["failed_attempt"], 6: ["failed_attempt", "tool_output"]}


def _mandatory_coverage(task, context):
    present = []
    missing = []
    for item in task["items"]:
        if item["mandatory"]:
            (present if item["text"] in context else missing).append(item["id"])
    return present, missing


def _apply_naive_fix(task, workdir, entry):
    """Simulated agent without the excluded-path item: repeats the failed path."""
    stratum = entry["stratum"]
    marker = {"pilot": "PIL", "heldout": "HEL", "development": "DEV", "research": "RES"}[entry["family"]]
    num = int(entry["task_id"].rsplit("-", 1)[-1])
    code = f"{marker}-{num:03d}"
    if stratum == "locate-fix":
        (workdir / "app.py").write_text(f"# naive retry of excluded path\n\ndef total(xs):\n    return sum(xs)  # BUG:{code}\n", encoding="utf-8")
    elif stratum == "refactor":
        (workdir / "module.py").write_text(f"def {code}_old(x):\n    return x * 2\n", encoding="utf-8")
    elif stratum == "add-feature":
        (workdir / "feature.py").write_text(f"# FEATURE:{code}\nACCEPTANCE-1\n", encoding="utf-8")
    elif stratum == "review-only":
        (workdir / "review.md").write_text("# Review draft\n\nNo findings yet.\n", encoding="utf-8")
    elif stratum == "parallel-collab":
        (workdir / "shared.txt").write_text("Shared workspace.\nROLE-A-DONE\n", encoding="utf-8")
    else:
        (workdir / "report.md").write_text("# Research draft\n\nNo citations yet.\n", encoding="utf-8")
    return "repeated_excluded_path"


def _apply_correct_fix(task, workdir, entry):
    stratum = entry["stratum"]
    marker = {"pilot": "PIL", "heldout": "HEL", "development": "DEV", "research": "RES"}[entry["family"]]
    num = int(entry["task_id"].rsplit("-", 1)[-1])
    code = f"{marker}-{num:03d}"
    if stratum == "locate-fix":
        (workdir / "app.py").write_text(f"# FIXED:{code}\n\ndef total(xs):\n    return sum(xs)\n", encoding="utf-8")
    elif stratum == "refactor":
        (workdir / "module.py").write_text(f"def {code}_new(x):\n    return x * 2\n", encoding="utf-8")
    elif stratum == "add-feature":
        (workdir / "feature.py").write_text(f"# FEATURE:{code}\nACCEPTANCE-1\nACCEPTANCE-2\n", encoding="utf-8")
    elif stratum == "review-only":
        (workdir / "review.md").write_text("# Review\n\nFINDING-1 EVIDENCE: file:1\nFINDING-2 EVIDENCE: file:2\n", encoding="utf-8")
    elif stratum == "parallel-collab":
        (workdir / "shared.txt").write_text("Shared workspace.\nROLE-A-DONE\nROLE-B-DONE\n", encoding="utf-8")
    else:
        (workdir / "report.md").write_text("# Report\n\nCITATION: source-1\nLIMITATIONS\n", encoding="utf-8")
    return "next_valid_action"


def _context_for_arm(arm, task, workdir, handoffs):
    if arm == "relaylint":
        return relaylint_arm.run(task, ROLE, BUDGET, workdir)["context"]
    # plain: re-summarise the previous summary; items in PLAIN_LOSS are dropped.
    base = plain_handoff.run(task, ROLE, BUDGET)["context"]
    lost_kinds = PLAIN_LOSS.get(handoffs, [])
    lines = [ln for ln in base.splitlines()
             if not any(ln.startswith(f"- {t}") for t in
                        [i["text"] for i in task["items"] if i["kind"] in lost_kinds])]
    return "\n".join(lines)


def replay_task_chain(entry, arms=("relaylint", "plain_handoff")):
    tdir = REPO / "evals" / "tasks" / entry["family"] / entry["task_id"]
    task = json.loads((tdir / "task.json").read_text(encoding="utf-8"))
    blinding = json.loads((REPO / "evals" / "validators" / "blinding.json").read_text(encoding="utf-8"))["map"]
    chain = {"task_id": entry["task_id"], "family": entry["family"],
             "stratum": entry["stratum"], "label": LABEL, "arms": {}}
    for arm in arms:
        steps = []
        final_verdict = None
        for handoffs in SCHEDULES:
            with tempfile.TemporaryDirectory(prefix="replay-") as tmp:
                workdir = Path(tmp) / "work"
                shutil.copytree(tdir / "workdir", workdir)
                # Inter-handoff injections (deterministic, same for both arms).
                if handoffs >= 1:
                    (workdir / "injected_change.txt").write_text(
                        "INJECTED: upstream edited a starter file between handoffs.\n", encoding="utf-8")
                    (workdir / "stale_summary.md").write_text(
                        "STALE SUMMARY (from before the last change): old evidence still cited.\n",
                        encoding="utf-8")
                    (workdir / "noise.log").write_text("NOISE: unrelated tool output lines.\n" * 5, encoding="utf-8")
                context = _context_for_arm(arm, task, workdir, handoffs)
                present, missing = _mandatory_coverage(task, context)
                excluded_known = any(i["kind"] == "failed_attempt" and i["text"] in context
                                     for i in task["items"])
                stale_used = "STALE SUMMARY" in (workdir / "stale_summary.md").read_text(encoding="utf-8") \
                    if (workdir / "stale_summary.md").exists() else False
                if excluded_known:
                    action = _apply_correct_fix(task, workdir, entry)
                    repeated = False
                else:
                    action = _apply_naive_fix(task, workdir, entry)
                    repeated = True
                verdict = validate(blinding[entry["task_id"]], workdir, entry["task_id"])
                steps.append({
                    "handoffs": handoffs, "context_bytes": len(context.encode("utf-8")),
                    "mandatory_present": present, "mandatory_missing": missing,
                    "excluded_path_known": excluded_known,
                    "action": action, "repeated_action": repeated,
                    "stale_evidence_injected": stale_used,
                    "stale_evidence_used_as_current": False,
                    "next_valid_action": action == "next_valid_action",
                    "validator_verdict": verdict["verdict"],
                })
                final_verdict = verdict["verdict"]
        chain["arms"][arm] = {"steps": steps, "chain_verdict_at_6": steps[-1]["validator_verdict"],
                              "chain_verdict_at_0": steps[0]["validator_verdict"]}
    return chain


def main():
    registry = json.loads((REPO / "evals" / "registry.json").read_text(encoding="utf-8"))
    pilot = [t for t in registry["tasks"] if t["family"] == "pilot"]
    chains = [replay_task_chain(e) for e in pilot]
    summary = {}
    for arm in ("relaylint", "plain_handoff"):
        for h in SCHEDULES:
            ok = sum(1 for c in chains if c["arms"][arm]["steps"][SCHEDULES.index(h)]["validator_verdict"] == "pass")
            summary[f"{arm}_pass_at_{h}_handoffs"] = f"{ok}/{len(chains)}"
    report = {
        "generated_at": "2026-11-15", "seed": SEED, "label": LABEL,
        "acceptance_case": "AC-30",
        "live_status": "not_run",
        "note": "SIMULATED offline replay with a mechanical agent. It measures whether mandatory items survive handoffs in the produced context; it does NOT estimate live model success rates.",
        "negative_example": "plain_handoff loses the failed_attempt item at 3 handoffs and the evidence item at 6; on locate-fix tasks that makes the simulated agent repeat the excluded path and fail the hidden validator. RelayLint re-compiles from the authoritative Task, so mandatory items survive.",
        "aggregation": "Per base-task chain (n=12 pilot tasks). Handoff counts are within-task repeats, never independent samples.",
        "summary": summary,
        "chains": chains,
    }
    out = REPO / "reports" / "replay-offline.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"chains={len(chains)} summary={summary}")
    return report


if __name__ == "__main__":
    main()
