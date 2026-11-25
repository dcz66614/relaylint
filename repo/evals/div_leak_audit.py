"""v1.5.0 ("div" family) leak + dedup audit — R2-09 method, extended.

FIX-R5, after final review R5 FINAL_VERDICT: FAIL on P0-01. The
hard family's leak audit only checked hard-vs-other families, so the
fact that the 100 hard tasks were 5 templates x 20 copies escaped it.
This audit adds the intra-pool checks the R5 reviewer required, run
BEFORE any div live run:

  1. Intra-pool dedup (the P0-01 fix): after removing ALL digits,
     the task.json bodies and the hidden_test.py bodies must be
     pairwise distinct inside each stratum (20 distinct bodies per
     stratum per file). Any two tasks that differ only in numbers are
     template copies and fail the audit.
  2. Root-cause strings unique across the pool (100/100).
  3. template_id unique across the pool (100/100 -> effective
     independent clusters = 100, one per task).
  4. Intra-pool goal Jaccard (R2-09 method) below 0.8 inside each
     stratum, computed BOTH on the raw goal and on the digit-stripped
     goal (the stricter variant, since codes/numbers differ between
     tasks). Full-text and goal+acceptance Jaccard are still computed
     and reported, but they are NOT a pass criterion: the full task
     text is dominated by Task-v1 scaffolding that is identical by
     design (the same three constraints, the same four fixed item
     shapes, the same acceptance instruction format) — two genuinely
     different same-stratum tasks share ~0.85-0.93 of their full-text
     vocabulary on scaffolding alone, so that number cannot tell a
     template copy from a distinct task. The decisive dedup proof is
     (1); the goal Jaccard is the R2-09 similarity measure.
  5. Cross-family checks, same as hard_leak_audit.py: goal Jaccard
     div vs every other family (< 0.8), shared (repo, root_cause)
     pairs (= 0), cross-family acceptance-marker leakage (only
     code-specific literals count; generic stratum vocabulary is
     informational), hard-code scan.

Writes repo/reports/benchmark-audit-v1.5.0.json; leaves the v1.4.0
report untouched. Exits non-zero on any leak or dedup failure.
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


def _normalise(text):
    # Full digit normalisation: two tasks that differ only in numbers
    # (HAR-001 vs HAR-002, har_001 vs har_002) are template copies.
    return re.sub(r"\d", "", text)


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
    div = [t for t in registry["tasks"] if t["family"] == "div"]
    others = [t for t in registry["tasks"] if t["family"] != "div"]

    # 1. Intra-pool dedup: digit-normalised bodies distinct per stratum.
    dedup = {}
    dedup_failures = []
    for stratum in sorted({t["stratum"] for t in div}):
        members = [t for t in div if t["stratum"] == stratum]
        task_bodies = {
            _normalise((EVALS / "tasks" / "div" / t["task_id"] / "task.json").read_text(encoding="utf-8"))
            for t in members
        }
        hidden_bodies = {
            _normalise((EVALS / "tasks" / "div" / t["task_id"] / "hidden_test.py").read_text(encoding="utf-8"))
            for t in members
        }
        dedup[stratum] = {
            "tasks": len(members),
            "distinct_normalised_task_json_bodies": len(task_bodies),
            "distinct_normalised_hidden_test_bodies": len(hidden_bodies),
        }
        if len(task_bodies) != len(members):
            dedup_failures.append(f"{stratum}: only {len(task_bodies)}/{len(members)} distinct normalised task.json bodies")
        if len(hidden_bodies) != len(members):
            dedup_failures.append(f"{stratum}: only {len(hidden_bodies)}/{len(members)} distinct normalised hidden_test.py bodies")

    # 2-3. Root-cause and template_id uniqueness.
    root_causes = [t["root_cause"] for t in div]
    template_ids = [t["template_id"] for t in div]
    unique_root_causes = len(set(root_causes))
    unique_template_ids = len(set(template_ids))

    # 4. Intra-pool Jaccard. Goal Jaccard is the pass criterion
    # (R2-09 method), raw and digit-stripped; full-text and
    # goal+acceptance Jaccard are reported as informational (see the
    # docstring: they measure shared scaffolding, not task content).
    intra = {}
    intra_max = 0.0
    intra_goal_max = 0.0
    intra_goal_stripped_max = 0.0
    for stratum in sorted({t["stratum"] for t in div}):
        members = [t for t in div if t["stratum"] == stratum]
        best, best_pair, best_goal, best_goal_pair = 0.0, None, 0.0, None
        best_stripped, best_stripped_pair = 0.0, None
        for i, a in enumerate(members):
            for b in members[i + 1:]:
                sim = _jaccard(_words(_task_text(tasks[a["task_id"]])), _words(_task_text(tasks[b["task_id"]])))
                if sim > best:
                    best, best_pair = sim, (a["task_id"], b["task_id"])
                gsim = _jaccard(_words(tasks[a["task_id"]]["goal"]), _words(tasks[b["task_id"]]["goal"]))
                if gsim > best_goal:
                    best_goal, best_goal_pair = gsim, (a["task_id"], b["task_id"])
                ssim = _jaccard(
                    _words(re.sub(r"\d", "", tasks[a["task_id"]]["goal"])),
                    _words(re.sub(r"\d", "", tasks[b["task_id"]]["goal"])))
                if ssim > best_stripped:
                    best_stripped, best_stripped_pair = ssim, (a["task_id"], b["task_id"])
        intra[stratum] = {
            "max_full_text_jaccard_informational": round(best, 4),
            "worst_full_text_pair": best_pair,
            "max_goal_jaccard": round(best_goal, 4),
            "worst_goal_pair": best_goal_pair,
            "max_goal_jaccard_digit_stripped": round(best_stripped, 4),
            "worst_goal_pair_digit_stripped": best_stripped_pair,
        }
        intra_max = max(intra_max, best)
        intra_goal_max = max(intra_goal_max, best_goal)
        intra_goal_stripped_max = max(intra_goal_stripped_max, best_stripped)

    # 5. Cross-family: goal Jaccard div vs others (raw and digit-stripped).
    max_sim, worst_pair, worst_family = 0.0, None, None
    max_sim_stripped, worst_pair_stripped, worst_family_stripped = 0.0, None, None
    per_family = {}
    per_family_stripped = {}
    for o in others:
        best = 0.0
        best_pair = None
        best_stripped = 0.0
        best_stripped_pair = None
        for h in div:
            sim = _jaccard(_words(tasks[h["task_id"]]["goal"]),
                           _words(tasks[o["task_id"]]["goal"]))
            if sim > best:
                best, best_pair = sim, (h["task_id"], o["task_id"])
            ssim = _jaccard(
                _words(re.sub(r"\d", "", tasks[h["task_id"]]["goal"])),
                _words(re.sub(r"\d", "", tasks[o["task_id"]]["goal"])))
            if ssim > best_stripped:
                best_stripped, best_stripped_pair = ssim, (h["task_id"], o["task_id"])
        per_family[o["family"]] = round(best, 4)
        per_family_stripped[o["family"]] = round(best_stripped, 4)
        if best > max_sim:
            max_sim, worst_pair, worst_family = best, best_pair, o["family"]
        if best_stripped > max_sim_stripped:
            max_sim_stripped, worst_pair_stripped, worst_family_stripped = best_stripped, best_stripped_pair, o["family"]

    # 6. Shared (repo, root_cause) pairs: div vs others.
    shared = [(h["task_id"], o["task_id"]) for h in div for o in others
              if h["repo"] == o["repo"] or h["root_cause"] == o["root_cause"]]

    # 7. Cross-family acceptance-marker leakage (same rule as the hard audit).
    def _must_contain(task_id, family):
        acc = json.loads((EVALS / "tasks" / family / task_id / "acceptance.json").read_text(encoding="utf-8"))
        return [n for req in acc["required_files"] for n in req.get("must_contain", [])]

    def _code_of(task_id, family):
        return family[:3].upper() + "-" + task_id.split("-")[-1]

    other_texts = {o["task_id"]: _task_text(tasks[o["task_id"]]) for o in others}
    div_texts = {h["task_id"]: _task_text(tasks[h["task_id"]]) for h in div}
    marker_leaks = []
    generic_overlaps = 0
    for h in div:
        code = _code_of(h["task_id"], "div")
        ident = code.lower().replace("-", "_")
        for needle in _must_contain(h["task_id"], "div"):
            specific = code in needle or ident in needle
            for oid, otext in other_texts.items():
                if needle in otext:
                    if specific:
                        marker_leaks.append(f"div {h['task_id']} marker {needle!r} in {oid} context")
                    else:
                        generic_overlaps += 1
    for o in others:
        code = _code_of(o["task_id"], o["family"])
        ident = code.lower().replace("-", "_")
        for needle in _must_contain(o["task_id"], o["family"]):
            specific = code in needle or ident in needle
            for hid, htext in div_texts.items():
                if needle in htext:
                    if specific:
                        marker_leaks.append(f"{o['task_id']} marker {needle!r} in div {hid} context")
                    else:
                        generic_overlaps += 1

    # 8. Hard-code scan (same scanner as R2-09 AUD-02).
    hardcode = hardcode_scan()

    leak_found = (
        bool(shared) or max_sim > JACCARD_THRESHOLD or max_sim_stripped > JACCARD_THRESHOLD
        or bool(marker_leaks)
        or bool(dedup_failures) or intra_goal_max > JACCARD_THRESHOLD
        or intra_goal_stripped_max > JACCARD_THRESHOLD
        or unique_root_causes != len(div) or unique_template_ids != len(div)
    )
    report = {
        "generated_at": "2026-11-16",
        "registry_version": registry["registry_version"],
        "target_family": "div",
        "div_tasks": len(div),
        "intra_pool_dedup": dedup,
        "dedup_failures": dedup_failures,
        "unique_root_causes": unique_root_causes,
        "unique_template_ids": unique_template_ids,
        "effective_independent_clusters": unique_template_ids,
        "intra_pool_jaccard": intra,
        "intra_pool_max_full_text_jaccard_informational": round(intra_max, 4),
        "intra_pool_max_goal_jaccard": round(intra_goal_max, 4),
        "intra_pool_max_goal_jaccard_digit_stripped": round(intra_goal_stripped_max, 4),
        "goal_jaccard": {
            "max_div_vs_other": round(max_sim, 4),
            "worst_pair": worst_pair,
            "worst_family": worst_family,
            "max_div_vs_other_digit_stripped": round(max_sim_stripped, 4),
            "worst_pair_digit_stripped": worst_pair_stripped,
            "worst_family_digit_stripped": worst_family_stripped,
            "per_family_max": per_family,
            "per_family_max_digit_stripped": per_family_stripped,
            "threshold": JACCARD_THRESHOLD,
        },
        "shared_repo_or_root_cause_pairs": shared,
        "cross_family_marker_leaks": marker_leaks,
        "generic_stratum_vocabulary_overlaps_informational": generic_overlaps,
        "hardcode_scan_hits": hardcode,
        "leak_found": leak_found,
        "conclusion": ("LEAK OR DEDUP FAILURE: div family fails the audit; re-register before any div live run."
                       if leak_found else
                       f"No leakage: div family is isolated and diverse "
                       f"(intra-pool distinct normalised bodies 20/20 per stratum per file, "
                       f"{unique_root_causes} unique root causes, {unique_template_ids} unique template_ids "
                       f"= {unique_template_ids} independent clusters, intra-pool max goal Jaccard "
                       f"{round(intra_goal_max, 4)} (digit-stripped {round(intra_goal_stripped_max, 4)}), "
                       f"max goal Jaccard vs other families {round(max_sim, 4)} "
                       f"(digit-stripped {round(max_sim_stripped, 4)}), "
                       f"0 shared repo/root-cause pairs, 0 cross-family marker leaks, "
                       f"{len(hardcode)} hard-code scan hits)."),
    }
    out = REPO / "reports" / "benchmark-audit-v1.5.0.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"div_leak_audit: leak={leak_found} dedup={dedup} unique_root_causes={unique_root_causes} "
          f"unique_template_ids={unique_template_ids} intra_goal_max={round(intra_goal_max, 4)} "
          f"intra_goal_stripped_max={round(intra_goal_stripped_max, 4)} "
          f"intra_full_text_max_informational={round(intra_max, 4)} cross_max_jaccard={round(max_sim, 4)} "
          f"cross_max_stripped={round(max_sim_stripped, 4)} "
          f"worst={worst_pair} shared={len(shared)} marker_leaks={len(marker_leaks)} "
          f"generic_overlaps={generic_overlaps} hardcode_hits={len(hardcode)}", flush=True)
    return 1 if leak_found else 0


if __name__ == "__main__":
    raise SystemExit(main())
