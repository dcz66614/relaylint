"""R4 (v1.4.0) leak audit for the new "hard" family — R2-09 method.

Same method as evals/negative_controls/run_audit.py (R2-09 AUD-01):
goal word-set Jaccard between the target family and every other family
(threshold 0.8), plus shared (repo, root_cause) pairs. Extended for the
hard family with one extra check the R2-09 audit did not need: cross-
family acceptance-marker leakage — a hard task's must_contain literals
must not appear in any other family's task context (and vice versa), so
no family hands another family its answers.

Writes repo/reports/benchmark-audit-v1.4.0.json; leaves the R2
benchmark-audit.json untouched. Exits non-zero when a leak is found.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
EVALS = REPO / "evals"
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO))

from evals.negative_controls.run_audit import hardcode_scan  # noqa: E402

JACCARD_THRESHOLD = 0.8


def _words(text):
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def _jaccard(a, b):
    return len(a & b) / len(a | b) if a | b else 0.0


def _task_jsons(registry):
    out = {}
    for t in registry["tasks"]:
        out[t["task_id"]] = json.loads(
            (EVALS / "tasks" / t["family"] / t["task_id"] / "task.json").read_text(encoding="utf-8"))
    return out


def _task_text(task):
    parts = [task["goal"]] + list(task.get("constraints", []))
    parts += [item["text"] for item in task["items"]]
    return "\n".join(parts)


def main() -> int:
    registry = json.loads((EVALS / "registry.json").read_text(encoding="utf-8"))
    tasks = _task_jsons(registry)
    hard = [t for t in registry["tasks"] if t["family"] == "hard"]
    others = [t for t in registry["tasks"] if t["family"] != "hard"]

    # 1. Goal Jaccard: hard vs every other family.
    max_sim, worst_pair, worst_family = 0.0, None, None
    per_family = {}
    for o in others:
        best = 0.0
        best_pair = None
        for h in hard:
            sim = _jaccard(_words(tasks[h["task_id"]]["goal"]),
                           _words(tasks[o["task_id"]]["goal"]))
            if sim > best:
                best, best_pair = sim, (h["task_id"], o["task_id"])
        per_family[o["family"]] = round(best, 4)
        if best > max_sim:
            max_sim, worst_pair, worst_family = best, best_pair, o["family"]

    # 2. Shared (repo, root_cause) pairs: hard vs others.
    shared = [(h["task_id"], o["task_id"]) for h in hard for o in others
              if h["repo"] == o["repo"] or h["root_cause"] == o["root_cause"]]

    # 3. Cross-family acceptance-marker leakage. Only CODE-SPECIFIC
    # literals can leak an answer: a needle that embeds the task's own
    # unique code (HAR-xxx) or identifier (har_xxx). Generic stratum
    # vocabulary (ACCEPTANCE-1, FINDING-1, ROLE-A-DONE, DO-NOT-TOUCH,
    # 'def add_numbers(') is shared BY DESIGN across families — pilot
    # and heldout already share it, and it names no task-specific
    # answer. Those overlaps are counted separately as informational.
    def _must_contain(task_id, family):
        acc = json.loads((EVALS / "tasks" / family / task_id / "acceptance.json").read_text(encoding="utf-8"))
        return [n for req in acc["required_files"] for n in req.get("must_contain", [])]

    def _code_of(task_id, family):
        # task_id is {family}-{stratum}-{index:03d}; code is e.g. HAR-001
        return family[:3].upper() + "-" + task_id.split("-")[-1]

    other_texts = {o["task_id"]: _task_text(tasks[o["task_id"]]) for o in others}
    hard_texts = {h["task_id"]: _task_text(tasks[h["task_id"]]) for h in hard}
    marker_leaks = []
    generic_overlaps = 0
    for h in hard:
        code = _code_of(h["task_id"], "hard")
        ident = code.lower().replace("-", "_")
        for needle in _must_contain(h["task_id"], "hard"):
            specific = code in needle or ident in needle
            for oid, otext in other_texts.items():
                if needle in otext:
                    if specific:
                        marker_leaks.append(f"hard {h['task_id']} marker {needle!r} in {oid} context")
                    else:
                        generic_overlaps += 1
    for o in others:
        code = _code_of(o["task_id"], o["family"])
        ident = code.lower().replace("-", "_")
        for needle in _must_contain(o["task_id"], o["family"]):
            specific = code in needle or ident in needle
            for hid, htext in hard_texts.items():
                if needle in htext:
                    if specific:
                        marker_leaks.append(f"{o['task_id']} marker {needle!r} in hard {hid} context")
                    else:
                        generic_overlaps += 1

    # 4. Hard-code scan (same scanner as R2-09 AUD-02).
    hardcode = hardcode_scan()

    leak_found = bool(shared) or max_sim > JACCARD_THRESHOLD or bool(marker_leaks)
    report = {
        "generated_at": "2026-11-16",
        "registry_version": registry["registry_version"],
        "target_family": "hard",
        "hard_tasks": len(hard),
        "goal_jaccard": {
            "max_hard_vs_other": round(max_sim, 4),
            "worst_pair": worst_pair,
            "worst_family": worst_family,
            "per_family_max": per_family,
            "threshold": JACCARD_THRESHOLD,
        },
        "shared_repo_or_root_cause_pairs": shared,
        "cross_family_marker_leaks": marker_leaks,
        "generic_stratum_vocabulary_overlaps_informational": generic_overlaps,
        "hardcode_scan_hits": hardcode,
        "leak_found": leak_found,
        "conclusion": ("LEAK FOUND: hard family leaks into another family; re-register before any hard live run."
                       if leak_found else
                       "No leakage: hard family is isolated from all other families "
                       f"(max goal Jaccard {round(max_sim, 4)}, 0 shared repo/root-cause pairs, "
                       f"0 cross-family marker leaks, {len(hardcode)} hard-code scan hits)."),
    }
    out = REPO / "reports" / "benchmark-audit-v1.4.0.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"hard_leak_audit: leak={leak_found} max_jaccard={round(max_sim, 4)} "
          f"worst={worst_pair} shared={len(shared)} marker_leaks={len(marker_leaks)} "
          f"generic_overlaps={generic_overlaps} hardcode_hits={len(hardcode)}", flush=True)
    return 1 if leak_found else 0


if __name__ == "__main__":
    raise SystemExit(main())
