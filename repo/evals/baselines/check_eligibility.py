"""R2-02 eligibility runner: runs every arm over the pilot tasks offline
and writes repo/reports/baseline-eligibility.json. Native real-host runs
are recorded not_run; only the labelled offline deterministic path runs.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO))

from evals.baselines import native_full_context, plain_handoff, relaylint_arm  # noqa: E402

ROLE = "worker"
BUDGET = 4096


def main():
    registry = json.loads((REPO / "evals" / "registry.json").read_text(encoding="utf-8"))
    competitors = json.loads((REPO / "evals" / "baselines" / "competitors" / "competitors.json").read_text(encoding="utf-8"))
    pilot = [t for t in registry["tasks"] if t["family"] == "pilot"]
    rows = []
    for entry in pilot:
        tdir = REPO / "evals" / "tasks" / "pilot" / entry["task_id"]
        task = json.loads((tdir / "task.json").read_text(encoding="utf-8"))
        rows.append({
            "task_id": entry["task_id"],
            "native_real_host": native_full_context.run(task, ROLE, BUDGET),
            "native_full_context_offline_deterministic": native_full_context.assemble_full_context(task, ROLE, BUDGET),
            "plain_handoff": plain_handoff.run(task, ROLE, BUDGET),
            "relaylint": relaylint_arm.run(task, ROLE, BUDGET, tdir / "workdir"),
        })
    report = {
        "generated_at": "2026-11-15", "role": ROLE, "budget_bytes": BUDGET,
        "arms": {
            "native_full_context": "real native-compaction path not_run_host_unavailable; offline deterministic full-context path available for pipeline checks only",
            "plain_handoff": "ok offline (Markdown template from the same task items)",
            "relaylint": "ok offline (core compile_context)",
            "nearest_competitor": "NOT_RUN for all 5 locked competitors; never scored 0",
        },
        "same_start_conditions": "Same task, role, budget, tool permissions, base knowledge, output budget, max retries (3) for every arm.",
        "competitors": competitors,
        "pilot_tasks": rows,
        "comparative_claim": "NONE: no live arm ran; no superiority claim over native_full_context or any competitor is supported.",
    }
    out = REPO / "reports" / "baseline-eligibility.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    counts = {k: sum(1 for r in rows if r[k]["status"] == "ok") for k in
              ("native_full_context_offline_deterministic", "plain_handoff", "relaylint")}
    print(f"pilot tasks={len(rows)} ok counts={counts} "
          f"native_real_host not_run={sum(1 for r in rows if r['native_real_host']['status'] == 'not_run')}")
    return report


if __name__ == "__main__":
    main()
