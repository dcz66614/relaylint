# R3 — Heldout Confirmatory Run Summary (v1.3.0)

**Date:** 2026-11-16 (UTC). **Authorisation:** Sam approved the run 2026-11-16 ~00:26 GMT
("批了，跑 heldout 确认性运行"): 60 heldout tasks × 3 arms = 180 runs, hard token cap
5,000,000, cost unknown (gpt-6-luna has no public price; `observable_cost_usd` is
always `null`, never 0).

**Preregistration:** `repo/evals/preregistration-v1.3.0.json` (registry v1.3.0), frozen
BEFORE any heldout live call. Statistical procedure is preregistration v1.2.2 verbatim
(CP_ALPHA 0.0125; each side 97.5% two-sided; Bonferroni joint ≥95%; conservative
interval governs; bootstrap 10,000 replicates, seed 20261115, descriptive only;
δ=0.05; width ≤0.20; ≥1 discordant pair; fail-closed verdict). Primary baseline
`plain_handoff`; secondary `native_full_context` (real native compaction never ran).

## Step 0 — Heldout task revision (revision 2)

60 heldout tasks raised revision 1 → 2 by the FIX-R1 method: each task now states its
mandatory acceptance item in the task context (add-feature markers, locate-fix
BUG/FIXED markers, refactor old/new function names + DO-NOT-TOUCH, review-only
FINDING/EVIDENCE, parallel-collab ROLE-A/B-DONE). `hidden_test.py` and
`acceptance.json` unchanged for all 108 tasks; all three arms take the same
`task.json`. Registry v1.3.0.

Hash diff v1.2.0 → v1.3.0: exactly 61 files changed (60 heldout `task.json` +
`registry.json`); pilot/development/research byte-identical (0 changes); registry
hashes match files (0 mismatches); heldout revisions all 2, pilot still 2.

Derivability: new `repo/tests/test_heldout_derivable.py` (4 tests, 60 tasks covered)
passes 4/4; `test_pilot_derivable.py` passes 4/4.

## Step 1 — Preregistration freeze

`preregistration-v1.3.0.json` published and canonical `preregistration.json` synced
before any live run. `frozen_statistical_procedure` and `non_inferiority` blocks
verified identical to v1.2.2. Token cap 5,000,000; `live_budget_usd: null` (no dollar
budget set; cost unknown).

## Step 2 — Harness probe: PASS

`repo/evals/probe_heldout.py`: scratch task, `hello.txt` `hello\n` → `PROBE-OK-130`
on disk, exit 0, 22.6 s, **12,844 tokens**, recorded as the first call in
`token-ledger-v1.3.0.json`. (An initial "fail" verdict was a criterion error in my
own check — exact-bytes comparison including a trailing newline — corrected to
stripped-content comparison on the same single call; no re-run, no double count.)

## Step 3 — 180 runs: COMPLETE

- **180/180 runs complete** (180 unique `(task_id, arm)` rows), all status `completed`.
- **Per-arm success:** `native_full_context` 59/60, `plain_handoff` 60/60,
  `relaylint` 60/60.
- **The single failure:** `heldout-parallel-collab-015` `native_full_context`
  (validator_verdict `fail`, exit_code 0, 1 attempt; model failure, not a transport
  failure, so no retry under the preregistered policy).
- **Tokens:** 4,277,340 / 5,000,000 (85.5%). Guard never triggered. 181 live calls
  (180 runs + probe), 0 estimated token lines, 0 retries, 0 transport failures.
- **Per-arm tokens:** native 1,421,893; plain 1,422,261; relaylint 1,420,342 —
  effectively equal (within 0.13%). Mean latency ~15 s/run.
- **Interruption:** the first runner invocation was killed by SIGTERM at 176/180
  when the VM restarted (~01:13 UTC; `uptime` showed "up 0 min"). The runner is
  resume-safe; the relaunch skipped the 176 completed rows and finished the
  remaining 4 runs (exit 0). The in-flight call at kill time
  (`heldout-review-only-054` `relaylint`) never returned a token line, so its
  tokens are uncounted and **unknown, not 0**; the ledger counts only the 181
  completed calls. No row was duplicated or lost (ledger sum check passes).

Raw rows: `repo/reports/live/pilot-v1.3.0.jsonl`; ledger:
`repo/reports/live/token-ledger-v1.3.0.json`; run records:
`repo/reports/live/runs-v1.3.0/` (180 arm dirs); driver log:
`repo/reports/live/heldout-driver.log`. v1.2.0 pilot rows stay archived separately
and were never merged with heldout rows.

## Step 4 — Paired analysis (frozen `evals/analyze.py`, unmodified)

Command: `python evals/analyze.py --live repo/reports/live/pilot-v1.3.0.jsonl
--analysis repo/reports/analysis-v1.3.0.json --csv repo/reports/quality-cost-v1.3.0.csv`
(exit 0; `analyzed: base_n=60 mean_diff=0.0`).

### Primary: relaylint − plain_handoff

| Metric | Value |
|---|---|
| base_n | 60 |
| Paired mean difference | 0.0 |
| Bootstrap 95% CI (descriptive only) | [0.0, 0.0] |
| Conservative interval | [−0.070, +0.070] |
| Conservative width (max 0.20) | 0.141 ✓ |
| Discordant pairs | 0 relaylint-only, 0 baseline-only |
| **Non-inferiority** | **INCONCLUSIVE** |

Fails two of the three preregistered conditions: conservative lower bound −0.070
is not > −0.05, and there are 0 discordant pairs (degenerate comparison — both
arms 60/60, so no task separates them).

### Secondary: relaylint − native_full_context

| Metric | Value |
|---|---|
| base_n | 60 |
| Paired mean difference | +0.0167 (1/60) |
| Bootstrap 95% CI (descriptive only) | [0.0, 0.05] |
| Conservative interval | [−0.070, +0.102] |
| Conservative width (max 0.20) | 0.172 ✓ |
| Discordant pairs | 1 relaylint-only, 0 baseline-only |
| **Non-inferiority** | **INCONCLUSIVE** |

Fails one condition: conservative lower bound −0.070 is not > −0.05. Width and
discordant-count conditions pass. The single discordant pair is
`heldout-parallel-collab-015` (native failed, relaylint succeeded).

### What this means, honestly

Relaylint never lost a task: its point estimate is 0.0 against plain_handoff and
+0.0167 against native_full_context, and the only discordant pair in the whole
180-run experiment favours relaylint. But the preregistered rule is fail-closed
and the conservative Clopper–Pearson lower bounds sit at about −0.070, inside
the −0.05 margin. With 60 tasks at near-ceiling success rates (179/180 overall),
the intervals cannot clear the margin — the same ceiling that makes the product
look good makes the formal claim unprovable at this n. **No superiority claim,
no non-inferiority claim, no cost-saving claim.** `cost_saving_claim_allowed:
false` in the analysis and the gate.

### Analyzer label quirk (known, documented)

`evals/analyze.py` is frozen and hardcodes `preregistration_version: "1.2.2"` and
a `baseline_label_note` mentioning `pilot-v1.2.0.jsonl`. The statistical procedure
it implements is v1.2.2 verbatim, carried unchanged into preregistration v1.3.0;
this run's preregistration is v1.3.0, and `analysis-v1.3.0.json`'s
`recomputable_from` correctly names `pilot-v1.3.0.jsonl`. The label was not edited
(the analyzer is frozen); the mapping is recorded here and in `R2_GATE.json`.

## Gate state (R3)

`repo/reports/R2_GATE.json` updated to gate R3, three states kept separate:

- **engineering:** `passed_local` (full suite 228 tests OK, skipped=1;
  acceptance 31/31, required_failed=[]).
- **live_evidence:** `complete_heldout` (180/180 runs, harness validated).
- **comparative_claims:** `inconclusive_heldout` (both comparisons inconclusive
  under the governing conservative rule).
- **verdict:** `not_ready_live` — no live product advantage claim is ready.

Full suite re-run after the analysis: Ran 228 tests, OK (skipped=1)
(`repo/reports/gate-unittest-v1.3.0.txt`). Acceptance runner exit 0, 31/31.

## Delivery

Delivery v1.3.0: `RelayLint_R3_Heldout_v1.3.0_Delivery_2026-11-16.zip` (see
`repo/reports/R3_DELIVERY.md` for file count, bytes, sha256, testzip and the
Drive upload result). v1.2.0 pilot files stay archived separately in the package
and in their own delivery ZIP; they were never merged into this run.

## Still open

- Non-inferiority is inconclusive at n=60 under the preregistered conservative
  rule. A larger n, a different margin, or a different design would be a new
  preregistration decision for Sam — not something to re-cut from these numbers.
- Cost remains unknown (no gpt-6-luna price); no cost claim of any kind.
- P2-R4-01 (verdict function lacks type/range validation) is still left for a
  later round; `analyze.py` was not modified in R3.
- The GitHub upload workflow is a separate line, blocked on the connector 403
  (Sam must create the empty private repo `dcz66614/relaylint` manually); untouched
  by this run.
