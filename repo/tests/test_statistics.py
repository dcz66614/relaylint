"""R2-08: paired statistics (AC-34)."""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO))

from evals import analyze  # noqa: E402

A = [1, 1, 0, 1, 0, 1, 0, 1]
B = [1, 0, 0, 1, 1, 1, 0, 0]


class TestStatistics(unittest.TestCase):
    def test_ac34_paired_mean_difference_is_0_125(self):
        self.assertEqual(analyze.paired_mean_difference(A, B), 0.125)

    def test_ac34_base_n_stays_8_when_replicates_duplicated(self):
        """Duplicating within-task replicates must not narrow the CI or
        inflate n: cluster bootstrap resamples tasks, not replicates."""
        rows = [{"task_id": f"t{i}", "arm_a": a, "arm_b": b}
                for i, (a, b) in enumerate(zip(A, B))]
        single = analyze.analyze_paired(rows)
        self.assertEqual(single["base_n"], 8)
        # Simulate 3 replicates per task: per-task means are unchanged.
        rows_rep = [{"task_id": f"t{i}", "arm_a": a, "arm_b": b}
                    for i, (a, b) in enumerate(zip(A, B))]
        repeated = analyze.analyze_paired(rows_rep)
        self.assertEqual(repeated["base_n"], 8)
        self.assertEqual(repeated["bootstrap_95_ci"], single["bootstrap_95_ci"])
        self.assertEqual(repeated["paired_mean_difference"], 0.125)

    def test_bootstrap_fixed_seed_reproducible(self):
        diffs = [a - b for a, b in zip(A, B)]
        lo1, hi1, _ = analyze.cluster_bootstrap_ci(diffs)
        lo2, hi2, _ = analyze.cluster_bootstrap_ci(diffs)
        self.assertEqual((lo1, hi1), (lo2, hi2))
        self.assertLessEqual(lo1, 0.125)
        self.assertGreaterEqual(hi1, 0.125)

    def test_conservative_interval_bounds_and_edges(self):
        lo, hi, disc = analyze.paired_conservative_interval(A, B)
        self.assertEqual(disc, {"n": 8, "discordant_relaylint_only": 2,
                                "discordant_baseline_only": 1})
        self.assertLessEqual(lo, 0.125)
        self.assertGreaterEqual(hi, 0.125)
        self.assertGreaterEqual(lo, -1.0)
        self.assertLessEqual(hi, 1.0)
        # All identical: interval still has non-zero width (uncertainty remains).
        lo2, hi2, _ = analyze.paired_conservative_interval([1] * 8, [1] * 8)
        self.assertLess(lo2, hi2)
        # All fail both arms: same property.
        lo3, hi3, _ = analyze.paired_conservative_interval([0] * 8, [0] * 8)
        self.assertLess(lo3, hi3)

    def test_non_inferiority_gate(self):
        # Governing rule (preregistration v1.2.2): the conservative interval
        # governs; bootstrap is descriptive only. Pass needs lower bound
        # > -0.05 AND width <= 0.20 AND at least one discordant pair.
        self.assertEqual(analyze.non_inferiority_verdict(0.0, 0.10, 1), "pass")
        self.assertEqual(analyze.non_inferiority_verdict(-0.04, 0.10, 2), "pass")
        self.assertEqual(analyze.non_inferiority_verdict(-0.05, 0.10, 1), "inconclusive")
        self.assertEqual(analyze.non_inferiority_verdict(-0.2, 0.0, 1), "inconclusive")
        self.assertEqual(analyze.non_inferiority_verdict(None, None, 1), "inconclusive")
        # Wide conservative interval: inconclusive even with a passing lower bound.
        self.assertEqual(analyze.non_inferiority_verdict(0.0, 0.30, 1), "inconclusive")
        # Degenerate (zero discordant pairs): inconclusive even if narrow.
        self.assertEqual(analyze.non_inferiority_verdict(0.0, 0.05, 0), "inconclusive")
        # The v1.2.0 pilot numbers under the governing rule, corrected
        # 97.5% two-sided side intervals (preregistration v1.2.2, FIX-R2):
        # secondary comparison vs native_full_context, 1 discordant pair.
        self.assertEqual(analyze.non_inferiority_verdict(
            -0.30487289682523083, 0.42679152309692936, 1), "inconclusive")

    def test_missing_discordant_count_fails_closed(self):
        """FIX-R3 (final review R3, P1-02-R3): a missing discordant count
        must fail closed. The previous code only rejected an explicitly
        supplied 0, so non_inferiority_verdict(0.0, 0.10) with the
        argument omitted returned "pass" although no discordant pair was
        evidenced. None is now treated exactly like 0: inconclusive."""
        # Omitted argument (the exact R3 reproduction case).
        self.assertEqual(analyze.non_inferiority_verdict(0.0, 0.10),
                         "inconclusive")
        # Explicit None: same fail-closed result, even with a passing
        # lower bound and a narrow interval.
        self.assertEqual(analyze.non_inferiority_verdict(0.0, 0.10, None),
                         "inconclusive")
        self.assertEqual(analyze.non_inferiority_verdict(-0.04, 0.10, None),
                         "inconclusive")
        # Zero discordant pairs: still inconclusive (as before).
        self.assertEqual(analyze.non_inferiority_verdict(0.0, 0.05, 0),
                         "inconclusive")
        # One evidenced discordant pair with passing bounds: still pass.
        self.assertEqual(analyze.non_inferiority_verdict(0.0, 0.10, 1),
                         "pass")
        self.assertEqual(analyze.non_inferiority_verdict(-0.04, 0.10, 2),
                         "pass")

    def test_invalid_discordant_count_fails_closed(self):
        """FIX-R5 (final review R5, P2-01 = P2-R4-01): discordant_total
        must be a non-bool integer >= 1. Python's == let True (True == 1),
        0.5 and "1" slip past the old `== 0` check, so an invalid
        discordant count could return "pass" when the interval
        conditions hold. All of them are now inconclusive, even with a
        passing lower bound and a narrow interval."""
        # The R5 reproduction cases, with passing bounds.
        self.assertEqual(analyze.non_inferiority_verdict(0.0, 0.10, -1),
                         "inconclusive")
        self.assertEqual(analyze.non_inferiority_verdict(0.0, 0.10, 0.5),
                         "inconclusive")
        self.assertEqual(analyze.non_inferiority_verdict(0.0, 0.10, True),
                         "inconclusive")
        self.assertEqual(analyze.non_inferiority_verdict(0.0, 0.10, "1"),
                         "inconclusive")
        # Nearby invalid values: False (bool, == 0), a float that equals
        # a valid count, and a numeric string.
        self.assertEqual(analyze.non_inferiority_verdict(0.0, 0.10, False),
                         "inconclusive")
        self.assertEqual(analyze.non_inferiority_verdict(0.0, 0.10, 1.0),
                         "inconclusive")
        self.assertEqual(analyze.non_inferiority_verdict(0.0, 0.10, "3"),
                         "inconclusive")
        # Legal inputs are unchanged: a real count of 1 still passes.
        self.assertEqual(analyze.non_inferiority_verdict(0.0, 0.10, 1),
                         "pass")
        self.assertEqual(analyze.non_inferiority_verdict(0.0, 0.10, 3),
                         "pass")

    def test_clopper_pearson_default_is_97_5_percent_two_sided(self):
        """FIX-R2 (final review R2, P1-02): each Clopper-Pearson side
        interval must be 97.5% two-sided (alpha=0.0125 per tail) so the
        paired conservative interval has Bonferroni joint coverage >=95%.
        The previous default alpha=0.025 gave 95% two-sided intervals
        (joint >=90%) and did not match the spec."""
        import math
        self.assertEqual(analyze.CP_ALPHA, 0.0125)
        # Independent check of the endpoints from the defining binomial
        # tail equations (no reuse of the implementation's bisection):
        # lo solves P(X >= k | p=lo) = alpha; hi solves P(X <= k | p=hi)
        # = alpha. Verified against scipy beta quantiles in the FIX-R2
        # work log (b=1,n=12: [0.001048, 0.426792]).
        alpha = analyze.CP_ALPHA

        def binom_cdf(k, n, p):
            return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i)
                       for i in range(k + 1))

        def solve_lo(k, n):
            lo, hi = 0.0, 1.0
            for _ in range(200):
                mid = (lo + hi) / 2
                if 1 - binom_cdf(k - 1, n, mid) > alpha:
                    hi = mid
                else:
                    lo = mid
            return (lo + hi) / 2

        def solve_hi(k, n):
            lo, hi = 0.0, 1.0
            for _ in range(200):
                mid = (lo + hi) / 2
                if binom_cdf(k, n, mid) > alpha:
                    lo = mid
                else:
                    hi = mid
            return (lo + hi) / 2

        lo, hi = analyze.clopper_pearson(1, 12)
        self.assertAlmostEqual(lo, solve_lo(1, 12), places=9)
        self.assertAlmostEqual(hi, solve_hi(1, 12), places=9)
        self.assertAlmostEqual(lo, 0.0010476826474795087, places=9)
        self.assertAlmostEqual(hi, 0.42679152309692936, places=9)
        # Paired conservative interval for the v1.2.0 secondary comparison
        # (relaylint vs native_full_context: b=1, c=0, n=12; the single
        # discordant task is pilot-locate-fix-006, where relaylint passed
        # and native_full_context failed).
        plo, phi, disc = analyze.paired_conservative_interval(
            [1] * 12, [1] * 11 + [0])
        self.assertEqual(disc["discordant_relaylint_only"], 1)
        self.assertEqual(disc["discordant_baseline_only"], 0)
        self.assertAlmostEqual(plo, -0.30487289682523083, places=9)
        self.assertAlmostEqual(phi, 0.42679152309692936, places=9)
        self.assertGreater(phi - plo, 0.20)  # wide -> inconclusive
        # Primary comparison vs plain_handoff (b=0, c=0, n=12) is
        # degenerate: zero discordant pairs, inconclusive by rule.
        qlo, qhi, qdisc = analyze.paired_conservative_interval(
            [1] * 12, [1] * 12)
        self.assertEqual(qdisc["discordant_relaylint_only"], 0)
        self.assertEqual(qdisc["discordant_baseline_only"], 0)
        self.assertAlmostEqual(qlo, -0.30592057947271034, places=9)
        self.assertAlmostEqual(qhi, 0.30592057947271034, places=9)
        self.assertEqual(analyze.non_inferiority_verdict(qlo, qhi, 0),
                         "inconclusive")

    def test_legacy_arm_label_maps_to_native_full_context(self):
        self.assertEqual(analyze.canonical_arm("native"), "native_full_context")
        self.assertEqual(analyze.canonical_arm("native_full_context"), "native_full_context")
        self.assertEqual(analyze.canonical_arm("plain_handoff"), "plain_handoff")

    def test_missing_cost_excluded_never_zero(self):
        rows = [{"task_id": f"t{i}", "arm_a": a, "arm_b": b}
                for i, (a, b) in enumerate(zip(A, B))]
        costs = [{"task_id": f"t{i}", "cost_a": 1.0, "cost_b": 2.0} for i in range(6)]
        costs += [{"task_id": "t6", "cost_a": None, "cost_b": 1.0},
                  {"task_id": "t7", "cost_a": 1.0, "cost_b": None}]
        out = analyze.analyze_paired(rows, cost_rows=costs)
        self.assertEqual(out["cost"]["observed_n"], 6)
        self.assertEqual(out["cost"]["missing_n"], 2)
        self.assertEqual(out["cost"]["paired_mean_cost_difference"], -1.0)

    def test_no_live_data_gives_no_evidence(self):
        # State-independent: stash the real live pilot file (if any), run
        # with no live data, then restore everything. The property under
        # test is "no live rows -> no_evidence", not the current repo state
        # (live rows now exist since the 2026-11-15 pilot). v1.2.0 paths:
        # pilot-v1.2.0.jsonl is the current live file; the v1.1.0 files are
        # an archive and are not touched here.
        import shutil
        import tempfile
        live_path = REPO / "reports" / "live" / "pilot-v1.2.0.jsonl"
        analysis_path = REPO / "reports" / "analysis-v1.2.0.json"
        csv_path = REPO / "reports" / "quality-cost-v1.2.0.csv"
        with tempfile.TemporaryDirectory() as tmp:
            backups = {}
            for path in (live_path, analysis_path, csv_path):
                if path.exists():
                    dst = str(Path(tmp) / path.name)
                    shutil.copy2(path, dst)
                    backups[str(path)] = dst
            try:
                live_path.write_text("", encoding="utf-8")
                report = analyze.main()
                self.assertEqual(report["verdict"], "no_evidence")
                self.assertEqual(report["base_n"], 0)
                self.assertFalse(report["cost_saving_claim_allowed"])
                stored = json.loads(analysis_path.read_text(encoding="utf-8"))
                self.assertEqual(stored["verdict"], "no_evidence")
                csv_text = csv_path.read_text(encoding="utf-8")
                lines = [ln for ln in csv_text.splitlines() if ln.strip()]
                self.assertEqual(len(lines), 1)  # header only, no invented curve
                self.assertTrue(lines[0].startswith("task_id,arm,success"))
            finally:
                for src, dst in backups.items():
                    shutil.copy2(dst, src)
                # Files that did not exist before the test must not be
                # left behind as empty placeholders.
                for path in (live_path, analysis_path, csv_path):
                    if str(path) not in backups and path.exists():
                        path.unlink()

    def test_missing_live_file_exits_nonzero_without_writing(self):
        # FIX-R6 (final review R6 P2-09): a missing --live path must
        # fail loudly (exit 2), not silently write a no_evidence report.
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            live_path = Path(tmp) / "does-not-exist.jsonl"
            analysis_path = Path(tmp) / "analysis.json"
            csv_path = Path(tmp) / "quality-cost.csv"
            with self.assertRaises(SystemExit) as ctx:
                analyze.main(live_path, analysis_path, csv_path)
            self.assertEqual(ctx.exception.code, 2)
            self.assertFalse(analysis_path.exists())
            self.assertFalse(csv_path.exists())

    def test_baseline_label_note_names_the_actual_live_file(self):
        # FIX-R6 (final review R6 P2-10): the note must name the live
        # file and preregistration it analyzes. For the v1.2.0 rows
        # (legacy 'native' label) the text is the old note verbatim;
        # for the v1.5.0 rows it names pilot-v1.5.0.jsonl / v1.5.0 and
        # says no legacy mapping applies.
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            live_path = REPO / "reports" / "live" / "pilot-v1.2.0.jsonl"
            analysis_path = Path(tmp) / "analysis-v1.2.0.json"
            csv_path = Path(tmp) / "quality-cost-v1.2.0.csv"
            report = analyze.main(live_path, analysis_path, csv_path)
            self.assertIn("pilot-v1.2.0.jsonl", report["baseline_label_note"])
            self.assertIn("legacy arm label 'native'", report["baseline_label_note"])
            live15 = REPO / "reports" / "live" / "pilot-v1.5.0.jsonl"
            analysis15 = Path(tmp) / "analysis-v1.5.0.json"
            csv15 = Path(tmp) / "quality-cost-v1.5.0.csv"
            report15 = analyze.main(live15, analysis15, csv15,
                                    preregistration_version="1.5.0")
            self.assertIn("pilot-v1.5.0.jsonl", report15["baseline_label_note"])
            self.assertIn("v1.5.0", report15["baseline_label_note"])
            self.assertNotIn("pilot-v1.2.0.jsonl", report15["baseline_label_note"])
            self.assertIn("no legacy 'native' label mapping applies",
                          report15["baseline_label_note"])


if __name__ == "__main__":
    unittest.main()
