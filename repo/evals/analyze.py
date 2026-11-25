"""R2-08: paired statistics and cost/quality curves.

Methods (specs/EVALUATION.md §10, preregistration v1.2.2):
- Base task is the cluster. Seeds and handoff counts are within-task
  repeats: each task contributes one paired difference d_i (mean over its
  replicates); replicating a task never increases the base n.
- Primary: paired success-rate difference, 10,000-replicate paired
  cluster bootstrap with a fixed seed; 95% two-sided interval. The
  bootstrap interval is DESCRIPTIVE ONLY (preregistration v1.2.2).
- Non-inferiority (delta=0.05) is governed by the Clopper-Pearson paired
  conservative interval: pass only if its lower bound > -0.05 AND its
  width <= 0.20 AND at least one discordant pair exists (non-degenerate).
  A wide or degenerate conservative interval is inconclusive, never
  evidence. (FIX-R1: the v1.2.0 bootstrap-only rule overstated certainty
  at n=12 with one discordant pair; the v1.2.0 verdict is reclassified
  pass -> inconclusive under the governing rule. Numbers unchanged.)
- Small-sample check: Clopper-Pearson paired conservative interval
  (97.5% each side, Bonferroni joint >=95%), via stdlib binomial-CDF
  bisection. Degenerate or wide intervals are inconclusive.
- Cost/latency: same paired cluster differences; missing cost is
  excluded and counted, never set to 0.
- With no live results, the report is no_evidence: no curve is invented.
  The CSV is always recomputable from the raw results file it cites.
- Arm labels: the primary baseline is "plain_handoff" (preregistration
  v1.2.2, FIX-R2: real host native compaction never ran, so per
  specs/EVALUATION.md §10 the primary comparison is RelayLint vs Plain
  handoff; "native_full_context" is a secondary comparison, reported
  alongside but never the primary). Live rows collected under
  preregistration v1.2.0 carry the legacy label "native" and are mapped
  at read time (LEGACY_ARM_LABELS); raw rows are frozen evidence and are
  not rewritten.
- Statistical procedure frozen (preregistration v1.2.2, FIX-R2): each
  Clopper-Pearson side interval is two-sided at 97.5% (alpha=0.0125 per
  tail), so the Bonferroni joint coverage of the paired conservative
  interval is >=95%. The previous default alpha=0.025 gave 95% two-sided
  side intervals (joint >=90%) and was corrected after final review R2
  (P1-02); the v1.2.0 secondary interval widens from [-0.263, 0.385] to
  [-0.305, 0.427] under the corrected alpha. Heldout/confirmatory runs
  must use this procedure unchanged.
"""
from __future__ import annotations

import csv
import json
import math
import random
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
DELTA = 0.05
BOOTSTRAP_REPLICATES = 10000
BOOTSTRAP_SEED = 20261115
# preregistration v1.2.2: a decisive non-inferiority verdict needs a
# conservative interval no wider than 20 percentage points.
CONSERVATIVE_MAX_WIDTH = 0.20
# preregistration v1.2.2 (FIX-R2): each Clopper-Pearson side interval is
# two-sided at 97.5%, i.e. alpha=0.0125 per tail; two such intervals give
# Bonferroni joint coverage >=95%. (The previous default alpha=0.025 gave
# 95% two-sided side intervals, joint >=90% only.)
CP_ALPHA = 0.0125
# preregistration v1.2.2 (FIX-R2, P2-05): real host native compaction never
# ran, so the primary comparison is RelayLint vs Plain handoff.
# "native_full_context" is a secondary comparison, never the primary.
PRIMARY_BASELINE = "plain_handoff"
SECONDARY_BASELINE = "native_full_context"
# Legacy arm labels in frozen live rows (preregistration v1.2.0), mapped
# at read time. Raw rows are never rewritten.
LEGACY_ARM_LABELS = {"native": "native_full_context"}


def canonical_arm(arm: str) -> str:
    return LEGACY_ARM_LABELS.get(arm, arm)


def paired_mean_difference(a, b):
    """Mean of per-task paired differences. a, b: per-base-task outcomes."""
    if len(a) != len(b) or not a:
        raise ValueError("paired lists must be non-empty and equal length")
    return sum(x - y for x, y in zip(a, b)) / len(a)


def _task_differences(results):
    """results: list of {task_id, arm_a, arm_b} per-task mean outcomes.
    Returns (task_ids, d_i list)."""
    ids, diffs = [], []
    for row in results:
        ids.append(row["task_id"])
        diffs.append(row["arm_a"] - row["arm_b"])
    return ids, diffs


def cluster_bootstrap_ci(diffs, replicates=BOOTSTRAP_REPLICATES, seed=BOOTSTRAP_SEED):
    """Paired cluster bootstrap over base tasks. Returns (lo, hi, means)."""
    n = len(diffs)
    if n < 2:
        return None, None, []
    rng = random.Random(seed)
    means = []
    for _ in range(replicates):
        sample = [diffs[rng.randrange(n)] for _ in range(n)]
        means.append(sum(sample) / n)
    means.sort()
    lo = means[int(0.025 * replicates)]
    hi = means[int(0.975 * replicates) - 1]
    return lo, hi, means


def _binom_cdf(k, n, p):
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k + 1))


def _binom_sf(k, n, p):
    # P(X >= k)
    return 1 - _binom_cdf(k - 1, n, p) if k > 0 else 1.0


def clopper_pearson(k, n, alpha=CP_ALPHA):
    """Two-sided Clopper-Pearson interval at 1-2*alpha via bisection.

    Default alpha=0.0125 gives a 97.5% two-sided interval. The paired
    conservative interval combines two such intervals, so its Bonferroni
    joint coverage is >=95% (preregistration v1.2.2, FIX-R2 after final
    review R2 P1-02; the previous default 0.025 gave 95% two-sided
    intervals, joint >=90% only, and did not match the spec).
    """
    if n == 0:
        return 0.0, 1.0
    if k == 0:
        lo = 0.0
    else:
        lo, hi = 0.0, 1.0
        for _ in range(200):
            mid = (lo + hi) / 2
            if _binom_sf(k, n, mid) > alpha:
                hi = mid
            else:
                lo = mid
        lo = (lo + hi) / 2
    if k == n:
        hi = 1.0
    else:
        lo2, hi2 = 0.0, 1.0
        for _ in range(200):
            mid = (lo2 + hi2) / 2
            if _binom_cdf(k, n, mid) > alpha:
                lo2 = mid
            else:
                hi2 = mid
        hi = (lo2 + hi2) / 2
    return lo, hi


def paired_conservative_interval(a, b):
    """Conservative paired interval from discordant counts (§10 step 5)."""
    if len(a) != len(b) or not a:
        raise ValueError("paired lists must be non-empty and equal length")
    n = len(a)
    discord_b = sum(1 for x, y in zip(a, b) if x == 1 and y == 0)
    discord_c = sum(1 for x, y in zip(a, b) if x == 0 and y == 1)
    lb_b, ub_b = clopper_pearson(discord_b, n)
    lb_c, ub_c = clopper_pearson(discord_c, n)
    lo = max(-1.0, lb_b - ub_c)
    hi = min(1.0, ub_b - lb_c)
    return lo, hi, {"n": n, "discordant_relaylint_only": discord_b,
                    "discordant_baseline_only": discord_c}


def non_inferiority_verdict(cons_lo, cons_hi, discordant_total=None):
    """Governing rule (preregistration v1.2.2).

    The Clopper-Pearson paired conservative interval governs; the
    bootstrap interval is descriptive only and never decides the verdict.
    Each Clopper-Pearson side interval is 97.5% two-sided (alpha=0.0125),
    Bonferroni joint coverage >=95%.
    Pass requires all three: conservative lower bound > -DELTA,
    conservative width <= CONSERVATIVE_MAX_WIDTH, and at least one
    discordant pair (a zero-discordance interval is degenerate).
    Anything else is inconclusive, never a pass.

    Fail-closed on missing evidence (FIX-R3, final review R3 P1-02-R3):
    discordant_total=None means "not supplied", and it is treated exactly
    like 0 — inconclusive. The previous code only rejected an explicitly
    supplied 0, so non_inferiority_verdict(0.0, 0.10) with the argument
    omitted returned "pass" although no discordant pair was evidenced.
    A verdict function must never pass on evidence it was not given.

    FIX-R5 (final review R5 P2-01 = P2-R4-01): discordant_total must
    be a non-bool integer >= 1. Python's == lets True (True == 1),
    0.5 and "1" slip past the old `== 0` check, so an invalid
    discordant count could return "pass" when the interval conditions
    hold. Anything that is not a non-bool int >= 1 is inconclusive.
    This is a validation layer only: for legal inputs (non-bool int
    >= 1, or None/0) the output is unchanged.
    """
    if cons_lo is None or cons_hi is None:
        return "inconclusive"
    if type(discordant_total) is not int or discordant_total < 1:
        return "inconclusive"
    if (cons_hi - cons_lo) > CONSERVATIVE_MAX_WIDTH:
        return "inconclusive"
    return "pass" if cons_lo > -DELTA else "inconclusive"


def analyze_paired(results, cost_rows=None):
    """Full paired analysis over per-base-task rows.

    results: [{task_id, arm_a, arm_b}] with per-task mean success (0..1).
    cost_rows: [{task_id, cost_a, cost_b}] with None for missing cost.
    """
    ids, diffs = _task_differences(results)
    mean_diff = sum(diffs) / len(diffs)
    lo, hi, _ = cluster_bootstrap_ci(diffs)
    cons_lo, cons_hi, disc = paired_conservative_interval(
        [r["arm_a"] for r in results], [r["arm_b"] for r in results]) \
        if all(r["arm_a"] in (0, 1) and r["arm_b"] in (0, 1) for r in results) else (None, None, None)
    out = {
        "base_n": len(results), "task_ids": ids,
        "paired_mean_difference": mean_diff,
        "bootstrap_95_ci": [lo, hi] if lo is not None else None,
        "bootstrap_replicates": BOOTSTRAP_REPLICATES, "bootstrap_seed": BOOTSTRAP_SEED,
        "bootstrap_role": "descriptive only; never decides non-inferiority (preregistration v1.2.2)",
        "conservative_interval": [cons_lo, cons_hi] if cons_lo is not None else None,
        "conservative_interval_width": (cons_hi - cons_lo) if cons_lo is not None else None,
        "conservative_max_width": CONSERVATIVE_MAX_WIDTH,
        "conservative_interval_coverage": ("each Clopper-Pearson side interval is 97.5% "
                                           "two-sided (alpha=0.0125); Bonferroni joint "
                                           "coverage >=95% (preregistration v1.2.2)"),
        "discordant": disc,
        "non_inferiority_delta": DELTA,
        "non_inferiority": non_inferiority_verdict(
            cons_lo, cons_hi,
            (disc["discordant_relaylint_only"] + disc["discordant_baseline_only"])
            if disc else None),
        "non_inferiority_rule": ("conservative_interval_governs (preregistration v1.2.2): "
                                 "pass requires conservative lower bound > -0.05 AND width <= 0.20 "
                                 "AND at least one discordant pair; each Clopper-Pearson side "
                                 "interval is 97.5% two-sided (alpha=0.0125), Bonferroni joint >=95%"),
        "primary_baseline": PRIMARY_BASELINE,
    }
    if cost_rows is not None:
        observed = [r for r in cost_rows if r.get("cost_a") is not None and r.get("cost_b") is not None]
        missing = len(cost_rows) - len(observed)
        if observed:
            cdiffs = [r["cost_a"] - r["cost_b"] for r in observed]
            clo, chi, _ = cluster_bootstrap_ci(cdiffs)
            out["cost"] = {"observed_n": len(observed), "missing_n": missing,
                           "paired_mean_cost_difference": sum(cdiffs) / len(cdiffs),
                           "bootstrap_95_ci": [clo, chi] if clo is not None else None}
        else:
            out["cost"] = {"observed_n": 0, "missing_n": missing,
                           "paired_mean_cost_difference": None,
                           "bootstrap_95_ci": None}
    return out


def read_live_results(path: Path):
    rows = []
    if not path.exists():
        return rows
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            rows.append(json.loads(line))
    return [r for r in rows if r.get("result") is not None]


def main(live_path=None, analysis_path=None, csv_path=None, preregistration_version="1.2.2"):
    # FIX-R5 (final review R5 P2-04): preregistration_version is the
    # EXPERIMENT's preregistration version, not the analyzer's. The
    # statistical procedure is frozen at v1.2.2 (see the module
    # docstring and the procedure strings below, which correctly keep
    # saying v1.2.2), but the label on the output must name the
    # experiment it analyzes. Default "1.2.2" keeps old re-runs
    # byte-identical; the v1.5.0 run passes --preregistration-version 1.5.0.
    live_path = live_path or REPO / "reports" / "live" / "pilot-v1.2.0.jsonl"
    analysis_path = analysis_path or REPO / "reports" / "analysis-v1.2.0.json"
    csv_path = csv_path or REPO / "reports" / "quality-cost-v1.2.0.csv"
    # FIX-R6 (final review R6 P2-09): a missing --live file is an error,
    # not an empty dataset. The no_evidence report is only for a file
    # that exists but holds no live rows (AC-34 test). Failing loudly
    # here stops a typo'd path from silently writing a no_evidence
    # report over real analysis files.
    if not live_path.exists():
        print(f"error: live results file not found: {live_path}", file=sys.stderr)
        raise SystemExit(2)
    live = read_live_results(live_path)
    if not live:
        report = {
            "generated_at": "2026-11-15", "verdict": "no_evidence",
            "primary_baseline": PRIMARY_BASELINE,
            "note": "No live results exist (pilot-v1.2.0.jsonl holds no live rows yet). "
                    "No curve, interval or saving is reported; the paired analysis "
                    "is defined and unit-tested (AC-34) but has no data to run on.",
            "recomputable_from": f"repo/reports/live/{live_path.name}",
            "preregistration_version": preregistration_version,
            "base_n": 0, "paired_mean_difference": None,
            "bootstrap_95_ci": None, "conservative_interval": None,
            "non_inferiority": "inconclusive",
            "non_inferiority_rule": ("conservative_interval_governs (preregistration v1.2.2); "
                                     "bootstrap_95_ci is descriptive only; each Clopper-Pearson "
                                     "side interval is 97.5% two-sided (alpha=0.0125)"),
            "cost_saving_claim_allowed": False,
            "quality_cost_csv_rows": 0,
        }
        analysis_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        with open(csv_path, "w", newline="", encoding="utf-8") as fh:
            writer = csv.writer(fh)
            writer.writerow(["task_id", "arm", "success", "observable_cost_usd",
                             "latency_ms", "source_label"])
        print("no_evidence: 0 live results; analysis.json + quality-cost.csv (header only) written")
        return report
    # Live path (not reached while budget is 0): aggregate per base task.
    # Raw rows keep their frozen arm labels; legacy labels are mapped here.
    # Primary comparison (preregistration v1.2.2): RelayLint vs plain_handoff
    # (real host native compaction never ran). The native_full_context arm
    # is a secondary comparison, reported alongside but never the primary.
    by_task: dict[str, dict] = {}
    for row in live:
        by_task.setdefault(row["task_id"], {})[canonical_arm(row["arm"])] = row["result"]
    results = [{"task_id": tid, "arm_a": v.get("relaylint", {}).get("success", 0),
                "arm_b": v.get(PRIMARY_BASELINE, {}).get("success", 0)}
               for tid, v in sorted(by_task.items())]
    paired = analyze_paired(results)
    results_secondary = [{"task_id": tid, "arm_a": v.get("relaylint", {}).get("success", 0),
                          "arm_b": v.get(SECONDARY_BASELINE, {}).get("success", 0)}
                         for tid, v in sorted(by_task.items())]
    secondary = analyze_paired(results_secondary)
    secondary.pop("primary_baseline", None)
    secondary["comparison"] = "secondary vs native_full_context (never the primary)"
    paired["secondary_comparisons"] = {SECONDARY_BASELINE: secondary}
    paired["verdict"] = "analyzed"
    paired["preregistration_version"] = preregistration_version
    # FIX-R6 (final review R6 P2-10): the note must name the experiment
    # it analyzes. The old hardcoded text named pilot-v1.2.0.jsonl and
    # the legacy 'native' label for every version, which is wrong for
    # v1.3.0+ rows (they already carry 'native_full_context'). The
    # procedure stays frozen at v1.2.2; only the provenance part is
    # dynamic, and it is derived from the actual rows and the live
    # filename (the collection preregistration, e.g. v1.5.0 for
    # pilot-v1.5.0.jsonl — NOT the --preregistration-version flag,
    # which the v1.3.0/v1.4.0 re-runs left at its 1.2.2 default).
    # For the v1.2.0 invocation the text is byte-identical to the old
    # note.
    has_legacy_label = any(row.get("arm") == "native" for row in live)
    collected = re.search(r"v(\d+\.\d+\.\d+)", live_path.stem)
    collected_version = collected.group(1) if collected else preregistration_version
    if has_legacy_label:
        label_part = (f"Raw live rows ({live_path.name}) carry the legacy arm label "
                      f"'native' (frozen at collection under preregistration "
                      f"v{collected_version}); mapped to 'native_full_context' "
                      f"at read time. ")
    else:
        label_part = (f"Raw live rows ({live_path.name}) already carry the "
                      f"'native_full_context' arm label (collected under preregistration "
                      f"v{collected_version}); no legacy 'native' label mapping "
                      f"applies. ")
    paired["baseline_label_note"] = ("Primary baseline is plain_handoff (preregistration "
                                    "v1.2.2: real host native compaction never ran). "
                                    "native_full_context is a secondary comparison. " +
                                    label_part + "Numbers unchanged.")
    paired["supersedes"] = ("v1.1.0 live analysis (base_n=2, inconclusive) archived at "
                            "repo/reports/analysis-v1.1.0.json; v1.1.x live rows in "
                            "repo/reports/live/pilot.jsonl are never merged with v1.2.0 rows")
    paired["cost_saving_claim_allowed"] = (
        paired["non_inferiority"] == "pass" and paired.get("cost") is not None)
    paired["recomputable_from"] = f"repo/reports/live/{live_path.name}"
    analysis_path.write_text(json.dumps(paired, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with open(csv_path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["task_id", "arm", "success", "observable_cost_usd", "latency_ms", "source_label"])
        for row in live:
            writer.writerow([row["task_id"], canonical_arm(row["arm"]), row["result"].get("success"),
                             row["result"].get("observable_cost_usd"),
                             row["result"].get("latency_ms"), "live"])
    print(f"analyzed: base_n={paired['base_n']} mean_diff={paired['paired_mean_difference']}")
    return paired


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", default=None)
    parser.add_argument("--analysis", default=None)
    parser.add_argument("--csv", default=None)
    parser.add_argument("--preregistration-version", default="1.2.2",
                        help="experiment preregistration version to label the output with "
                             "(default 1.2.2; the statistical procedure stays frozen at v1.2.2)")
    args = parser.parse_args()
    main(Path(args.live) if args.live else None,
         Path(args.analysis) if args.analysis else None,
         Path(args.csv) if args.csv else None,
         preregistration_version=args.preregistration_version)
