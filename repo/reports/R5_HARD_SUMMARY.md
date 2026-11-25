# R5 — Div Confirmatory Run Summary (v1.5.0)

**Date:** 2026-11-16 (UTC). **Authorisation:** Sam instructed
2026-11-16 ~21:58 GMT: "继续啊 别停 直到终审通过" (continue until
final review passes). Final review R5 (2026-11-16 ~18:21 GMT) gave
FINAL_VERDICT: **FAIL, v1.4.0 only** (does NOT revoke the R4 PASS for
v1.2.3); FIX-R5 fixed all of it (div pool, semantic review-only
checks, P2-01..05) and froze preregistration v1.5.0 before any div
live call. This round re-runs the confirmatory experiment on the new
div pool: 100 div tasks × 3 arms = 300 runs, div token cap 7,500,000,
cost unknown (gpt-6-luna has no public price; `observable_cost_usd`
is always `null`, never 0).

**Preregistration:** `repo/evals/preregistration-v1.5.0.json`
(registry v1.5.0), frozen BEFORE any div live call. Statistical
procedure is preregistration v1.2.2 verbatim (CP_ALPHA 0.0125; each
side 97.5% two-sided; Bonferroni joint ≥95%; conservative interval
governs; bootstrap 10,000 replicates, seed 20261115, descriptive
only; δ=0.05; width ≤0.20; ≥1 discordant pair; fail-closed verdict),
except the P2-01 validation layer in `analyze.py`
(`non_inferiority_verdict()` now requires a non-bool int ≥ 1).
Primary baseline `plain_handoff`; secondary `native_full_context`
(real native compaction never ran).

## Step 0 — New div task pool (100 tasks, all offline)

100 independently authored tasks, new namespace `div-*`, 5 strata ×
20 (add-feature / locate-fix / parallel-collab / refactor /
review-only), revision 2 from birth. The 100 hard tasks were NOT
reused (they ran in R4 and were found in R5 to be 5 templates × 20
copies, effective n = 5 clusters); their 300 rows are retained as a
5-template parameterised experiment and never merged with div rows.
Same harness structure (task.json + hidden_test.py + acceptance.json,
same three arms, same blinded validator). Each div scenario has its
own slug, function names, operations/bugs/acceptance assertions; the
renderer supplies only shared scaffolding. Full detail:
`repo/reports/FIX_R5.md`.

- **Template/instance separation** — every task records its own
  `template_id`: div tasks are all unique (`div-{stratum}-{slug}`,
  100/100); hard tasks record `hard-{stratum}` (5 templates — the R5
  finding, now visible). `tests/test_div_derivable.py` asserts the
  100 unique div template_ids and the 5 hard templates.
- **Dedup + leak audit** (`repo/evals/div_leak_audit.py`, R2-09
  method, run BEFORE any live run, exit 0):
  20/20 distinct digit-normalised task.json bodies per stratum,
  20/20 distinct digit-normalised hidden_test.py bodies per stratum,
  100/100 unique root-cause strings, 100/100 unique template_ids,
  intra-pool max goal Jaccard 0.7297 (digit-stripped 0.7714, < 0.8),
  cross-family max goal Jaccard 0.4 (digit-stripped 0.3947), 0 shared
  (repo, root_cause) pairs, 0 cross-family marker leaks, 0 hard-code
  scan hits. Report: `repo/reports/benchmark-audit-v1.5.0.json`.
  (Full-text Jaccard max 0.9224 is informational only: the full task
  text is dominated by identical Task-v1 scaffolding by design; the
  decisive dedup proof is the digit-normalised body distinctness.)
- **Derivability** — new `repo/tests/test_div_derivable.py` (5 tests,
  100 tasks covered) passes 5/5; pilot/heldout/hard derivability
  tests still pass after their registry-version assertions were
  bumped to 1.5.0.
- **Review-only semantic checks (P1-01 fix)** — the hidden test now
  requires the buggy function name AND at least one defect descriptor
  in words in review.md, and the legacy helper name AND a legacy word.
  Negative controls (`repo/evals/negative_controls/div_negative_controls.py`,
  in the delivery package): marker-only workdirs 0 pass / 100 fail,
  correct reference workdirs 100 pass / 0 fail; review-only semantic
  proof True (all 20 marker-only fail on the hidden-test semantic
  check only). Report:
  `repo/reports/div-negative-controls-v1.5.0.json`.
- **Non-div byte identity** — regenerating with v1.5.0 leaves all
  non-div task.json, hidden_test.py and workdir starter files
  byte-identical; the only changed non-div files are the 208
  acceptance.json files (each gaining exactly one new key,
  `template_id`) and registry.json.

## Step 1 — Preregistration freeze

`preregistration-v1.5.0.json` published and canonical
`preregistration.json` synced before any div live call.
`frozen_statistical_procedure` and `non_inferiority` blocks verified
identical to v1.4.0 (and hence v1.2.2) field-by-field. Token cap
7,500,000; `live_budget_usd: null` (no dollar budget set; cost
unknown).

## Step 2 — Harness probe: PASS

`repo/evals/probe_div.py`: scratch task, `hello.txt` `hello\n` →
`PROBE-OK-150` on disk, exit 0, 26.8 s, **25,561 tokens**, recorded as
the first call in `token-ledger-v1.5.0.json`
(`repo/reports/live/probe-v1.5.0.json`).

## Step 2a — Harness fix found by the run coordinator (before any div live call)

`repo/evals/live_div.py` line 143 read tasks from
`evals/tasks/hard/` while `TASKS` listed `evals/tasks/div/` (copied
from `live_hard.py`); it would have crashed with FileNotFoundError on
the first task. Fixed to `evals/tasks/div/` (one line, one fix,
before any div live call — the probe had already passed and no div
tokens had been spent). No task, validator, prompt, model or
preregistration change; the probe and the 300 runs below all ran
against the fixed harness. The docstring's stale "v1.4.0 hard
archive" wording for the v1.5.0 paths was left untouched (cosmetic
only).

## Step 3 — 300 runs: COMPLETE

- **300/300 runs complete** (300 unique `(task_id, arm)` rows), all
  status `completed`, all 1 attempt, exit code 0 throughout.
- **Per-arm success:** `native_full_context` 97/100, `plain_handoff`
  96/100, `relaylint` 97/100.
- **Per-stratum success:** add-feature native 20/20, plain 19/20,
  relaylint 20/20; locate-fix 20/20 all arms; parallel-collab 20/20
  all arms; refactor 20/20 all arms; review-only 17/20 all arms.
  All 10 failures sit in two strata: review-only (3 per arm) and one
  add-feature plain_handoff miss. Two review-only tasks fail on all
  three arms (`div-review-only-009`, `div-review-only-094`); the
  remaining review-only failures are single-arm misses
  (`div-review-only-019` plain only, `div-review-only-039` native
  only, `div-review-only-044` relaylint only).
- **Tokens:** 5,739,129 / 7,500,000 (76.5%). Guard never triggered.
  301 live calls (300 runs + probe), 0 estimated token lines, 0
  retries, 0 transport failures, 0 timeouts.
- **Per-arm tokens:** native 1,810,936; plain 1,917,466; relaylint
  1,985,166 — relaylint used ~3.5% more tokens than plain_handoff.
  Mean 19,067 tokens per live call (5,739,129 / 301 calls including
  the probe); mean 19,045 tokens per formal run (5,713,568 / 300
  runs, probe excluded). Mean latency ~15.1 s/run.
- **Token trajectory (why the cap was not the binding constraint
  after all):** the first 65 runs averaged ~33.8k/run (add-feature
  prompts ran ~28–42k), which projected to ~10M for 300 runs; later
  strata ran ~14k/run, so the running mean fell to ~19k and the run
  finished at 76.5% of cap. No mid-run change was made on the basis
  of this trajectory — the guard, not a judgement call, was the stop
  rule, and it never fired.
- **No interruption this round:** one runner invocation, ~76 min
  (first call 2026-11-16T22:27:58Z, last call 2026-11-16T23:43:58Z),
  no VM restart.

Raw rows: `repo/reports/live/pilot-v1.5.0.jsonl`; ledger:
`repo/reports/live/token-ledger-v1.5.0.json`; run records:
`repo/reports/live/runs-v1.5.0/` (300 arm dirs); driver log:
`repo/reports/live/div-driver.log`; run record:
`repo/reports/live/LIVE_RUN_v1.5.0.json`. v1.2.0 pilot, v1.3.0
heldout and v1.4.0 hard rows stay archived separately and were never
merged with div rows.

## Step 4 — Paired analysis (frozen `evals/analyze.py`, `--preregistration-version 1.5.0`)

Command: `python evals/analyze.py --live reports/live/pilot-v1.5.0.jsonl
--analysis reports/analysis-v1.5.0.json --csv reports/quality-cost-v1.5.0.csv
--preregistration-version 1.5.0` (exit 0; `analyzed: base_n=100
mean_diff=0.01`). Output `preregistration_version` is 1.5.0 and the
procedure strings still say v1.2.2 (correct — they describe the
frozen procedure, not the experiment, per FIX-R5 P2-04).

### Primary: relaylint − plain_handoff

| Metric | Value |
|---|---|
| base_n | 100 |
| Paired mean difference | +0.01 |
| Bootstrap 95% CI (descriptive only) | [−0.02, +0.05] |
| Conservative interval | [−0.060, +0.079] |
| Conservative width (max 0.20) | 0.139 ✓ |
| Discordant pairs | 2 relaylint-only, 1 baseline-only |
| **Non-inferiority** | **INCONCLUSIVE** |

Fails one preregistered condition: conservative lower bound −0.060
≤ −0.05 (width 0.139 ≤ 0.20 ✓, 3 discordant pairs ✓). The
discordant pairs are `div-add-feature-013` and
`div-review-only-019` (relaylint succeeded, plain_handoff failed)
and `div-review-only-044` (plain_handoff succeeded, relaylint
failed).

### Secondary: relaylint − native_full_context

| Metric | Value |
|---|---|
| base_n | 100 |
| Paired mean difference | 0.00 |
| Bootstrap 95% CI (descriptive only) | [−0.03, +0.03] |
| Conservative interval | [−0.062, +0.062] |
| Conservative width (max 0.20) | 0.124 ✓ |
| Discordant pairs | 1 relaylint-only, 1 baseline-only |
| **Non-inferiority** | **INCONCLUSIVE** |

Fails one preregistered condition: conservative lower bound −0.062
≤ −0.05 (width 0.124 ≤ 0.20 ✓, 2 discordant pairs ✓). The
discordant pairs are `div-review-only-039` (relaylint succeeded,
native_full_context failed) and `div-review-only-044`
(native_full_context succeeded, relaylint failed).

### What this means, honestly

Non-inferiority is **inconclusive on both comparisons** under the
frozen governing rule — the div re-run does NOT reproduce the R4
rule-pass, and the R4 pass remains voided as a confirmatory
conclusion (R5 P0-01) regardless. The honest read:

- The pool landed **near ceiling again** (per-arm 96–97%), still
  above the ~80–90% design target — the same failure mode as R4,
  now on a genuinely diverse pool (100 unique template_ids). Four of
  the five strata are at 100% on every arm; only review-only
  separates the arms at all, and two of its tasks fail every arm.
- The decisive difference from R4 is not the point estimates
  (+0.01 / 0.00, essentially the same as R4's +0.01 / +0.04) but the
  **direction of the discordant pairs**: R4 had 1–4 relaylint-only
  discordant pairs and zero baseline-only; the div run has a
  baseline-only discordant pair in BOTH comparisons
  (`div-review-only-044`, where relaylint alone fails). That single
  task pushes both conservative lower bounds just inside the −0.05
  margin (−0.060 / −0.062). The rule is fail-closed and the verdict
  follows it.
- **No superiority claim**: the point estimates (+0.01 / 0.00) are
  negligible and both bootstrap intervals include 0.0.
- **No cost-saving claim**: cost is unknown (no gpt-6-luna price);
  relaylint actually used ~3.5% more tokens than plain_handoff in
  this round, so even a token-count proxy would not support a saving.
  `cost_saving_claim_allowed: false` in the analysis and the gate.
- The div pool did what FIX-R5 designed it to do — it removed the
  template-copy confound (100 independent clusters, dedup audit
  20/20) and the review-only label-only hole (marker-only 0/100,
  semantic checks bite: all three arms fail 3/20 review-only). The
  inconclusive verdict is a property of the evidence (near-ceiling
  success + a relaylint-only loss), not of the pool's independence.

## Gate state (R5 post-run)

`repo/reports/R2_GATE.json` updated to gate R5-post-run, three states
kept separate:

- **engineering:** `passed_local` (full suite 238 tests OK, skipped=1;
  acceptance 31/31, required_failed=[]).
- **live_evidence:** `complete_div_inconclusive` (300/300 div runs,
  harness validated, probe PASS).
- **comparative_claims:** `unproven` (both comparisons inconclusive
  under the governing conservative rule at n=100 on the div pool).
- **verdict:** `inconclusive` — the div run does not establish
  non-inferiority; final review R5's FAIL (v1.4.0 only) still stands
  until a NEW final-review conversation judges this v1.5.0 delivery.

Full suite re-run after the analysis: Ran 238 tests, OK (skipped=1)
(`repo/reports/gate-unittest-v1.5.0.txt`). Acceptance runner exit 0, 31/31.

## Delivery

Delivery v1.5.0: `RelayLint_R5_Hard_v1.5.0_Delivery_2026-11-16.zip`
— 7,776 entries, 6,949,652 bytes, SHA-256
`1254046c37f7a28cd31e21e25f08beec6a7b555d2627a962dd1bd316aff92ec0`,
testzip clean; manifest 7,774 files / 12,186,991 bytes. Drive upload:
RelayLint folder (id `1kU6waFYUWNkEVxboiMufhBCEcOBbTAcS`), ZIP fileId
`1aYmqGhPReZVZ30zzypFPjjhy6bTydorT`; 13 new evidence files uploaded,
3 replaced in place (see `repo/reports/R5_DELIVERY.md` for the full
record — [FIX-R6 P2-07] this paragraph previously carried placeholder
text asking the run coordinator to fill these numbers in later; the
numbers are now written here, and `R5_DELIVERY.md` itself is included
in the v1.5.1 delivery ZIP). v1.2.0 pilot, v1.3.0 heldout and
v1.4.0 hard files stay archived separately in the package and in
their own delivery ZIPs; they were never merged into this run.

## Still open

- Non-inferiority is NOT established on the div pool (both
  comparisons inconclusive, lower bounds −0.060 / −0.062 vs the
  −0.05 margin). The next step is a decision for the parent agent /
  Sam — e.g. a harder pool, a larger n, or a narrower claim — not
  another run on this pool under this preregistration.
- Cost remains unknown (no gpt-6-luna price); no cost claim of any kind.
- Claude Code adoption is still blocked_external (not installed on
  this machine; needs Sam's PC); hooks unverified; Windows/macOS and
  competitor runs not done — all recorded as known limitations, never
  claimed as covered.
- The GitHub upload line is separate (v1.2.3 package, not v1.5.0);
  untouched by this run. CI Windows/macOS is Sam's call, untouched.
