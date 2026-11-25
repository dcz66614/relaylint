# R4 — Hard Confirmatory Run Summary (v1.4.0)

**Date:** 2026-11-16 (UTC). **Authorisation:** Sam delegated the heldout
next-step choice to Muse 2026-11-16 ~11:22 GMT ("这个你自己决定"); Muse
chose option C (harder task pool). Sam confirmed ~11:25 GMT that the C
round uses gpt-6-luna (cheapest) and the budget is Muse's call, not too
much: 100 hard tasks × 3 arms = 300 runs, hard token cap 7,500,000,
cost unknown (gpt-6-luna has no public price; `observable_cost_usd` is
always `null`, never 0).

**Preregistration:** `repo/evals/preregistration-v1.4.0.json` (registry
v1.4.0), frozen BEFORE any hard live call. Statistical procedure is
preregistration v1.2.2 verbatim (CP_ALPHA 0.0125; each side 97.5%
two-sided; Bonferroni joint ≥95%; conservative interval governs;
bootstrap 10,000 replicates, seed 20261115, descriptive only; δ=0.05;
width ≤0.20; ≥1 discordant pair; fail-closed verdict). Primary baseline
`plain_handoff`; secondary `native_full_context` (real native compaction
never ran).

## Step 0 — New hard task pool (100 tasks, all offline)

100 brand-new tasks, new namespace `hard-*` (code `HAR-001`–`HAR-100`),
5 strata × 20 (locate-fix / refactor / add-feature / review-only /
parallel-collab), revision 2 from birth. The 60 heldout tasks were NOT
reused (they ran in R3 and are no longer pristine). Same harness
structure (task.json + hidden_test.py + acceptance.json, same three
arms, same blinded validator), with 2–3 difficulty levers per task the
easy families lack:

- **Multi-file edits** — locate-fix spans app.py + utils.py; refactor
  renames in module.py AND updates the caller in client.py; add-feature
  spans feature.py + ops.py; review-only cites two files.
- **Behavioural hidden tests** — the hidden test imports the model's
  code and runs it (total([])==0, add_numbers(2,3)==5, double(4)==8,
  har_002_new(3)==6, client.run(3)==6). Markers alone never pass.
- **Decoys and buried details** — refactor has a `har_002_older`
  function that must stay untouched; locate-fix has a VERSION constant
  (1→2) buried beside the main fix; review-only has a planted false
  `IMPLEMENTED` claim to remove; parallel-collab has a `ROLE-C-DONE`
  line to remove and an A-before-B ordering requirement.

Hash diff v1.3.0 → v1.4.0 (full delivery tree, not the task corpus
alone): 16 files modified, 2,697 files added, 0 deleted. The 16
modified files are MANIFEST.json, SHA256SUMS.txt,
repo/evals/generate_tasks.py, repo/evals/preregistration.json,
repo/evals/registry.json, repo/evals/validators/blinding.json,
repo/reports/GITHUB_UPLOAD.md, repo/reports/R2_GATE.json,
repo/reports/acceptance-offline.json,
repo/reports/concurrency.json,
repo/tests/test_eval_oracles.py,
repo/tests/test_eval_registry.py,
repo/tests/test_heldout_derivable.py,
repo/tests/test_pilot_derivable.py, run-state.json,
tools/generate_manifest.py. Added: 2,160 files under runs-v1.4.0/,
520 under tasks/hard/, and 17 others (hard_leak_audit.py,
live_hard.py, probe_hard.py, preregistration-v1.4.0.json,
test_hard_derivable.py, R4_HARD_SUMMARY.md, R3_DELIVERY.md,
R3_NEXT_OPTIONS.md, analysis-v1.4.0.json, benchmark-audit-v1.4.0.json,
gate-unittest-v1.4.0.txt, quality-cost-v1.4.0.csv,
LIVE_RUN_v1.4.0.json, hard-driver.log, pilot-v1.4.0.jsonl,
probe-v1.4.0.json, token-ledger-v1.4.0.json). Task files for
pilot/heldout/development/research are byte-identical (0 changes, 0
deletions). [FIX-R5 P2-03: the earlier text said "exactly 1 file
changed (registry.json) + 520 files added" — that was the task-corpus
diff only, not the whole delivery tree. FIX-R6 P2-03: the count was
then written as 14 modified; direct comparison of the v1.3.0 and
v1.4.0 delivery ZIPs gives 16 — the two missed files are
repo/reports/concurrency.json (temporary-path changes) and
repo/tests/test_eval_oracles.py (task count 108 → 208).]

Derivability: new `repo/tests/test_hard_derivable.py` (4 tests, 100
tasks covered) passes 4/4; `test_pilot_derivable.py` and
`test_heldout_derivable.py` still 4/4 each after the registry version
bump to 1.4.0.

Leak audit (`repo/evals/hard_leak_audit.py`, R2-09 method): max goal
Jaccard hard vs other families **0.3077** (worst hard-locate-fix-001 vs
pilot-locate-fix-001, threshold 0.8); 0 shared repo/root-cause pairs;
0 code-specific cross-family marker leaks (3,940 generic
stratum-vocabulary overlaps are by design — pilot and heldout already
share ACCEPTANCE-1 / FINDING-1 / ROLE-A-DONE / DO-NOT-TOUCH); 0
hard-code scan hits. Report: `repo/reports/benchmark-audit-v1.4.0.json`.

Validator smoke test (offline, `/tmp/rl-r4/smoke_hard_validator.py`):
for one task per stratum, a CORRECT workdir passes and a MARKERS-ONLY
workdir (all markers right, behaviour wrong) fails — 5/5 correct pass,
4/5 markers-only fail. The behavioural checks bite on add-feature,
locate-fix, refactor and parallel-collab. [FIX-R5 P2-03 correction:
the earlier text claimed markers-only failed 5/5. It does not hold
for review-only: the review-only sample's markers-only workdir PASSED
its validator (the R5 P1-01 defect — the review-only hidden test
checked labels, evidence filenames and "IMPLEMENTED" removal only, so
a workdir with bare FINDING-1/FINDING-2 labels and evidence lines
passed). The R5 div pool fixes this with semantic checks; see
repo/reports/div-negative-controls-v1.5.0.json, where marker-only
fails 100/100 including all 20 review-only.]

## Step 1 — Preregistration freeze

`preregistration-v1.4.0.json` published and canonical
`preregistration.json` synced before any live run. `frozen_statistical_procedure`
and `non_inferiority` blocks verified identical to v1.3.0 (and hence
v1.2.2). Token cap 7,500,000; `live_budget_usd: null` (no dollar budget
set; cost unknown).

## Step 2 — Harness probe: PASS

`repo/evals/probe_hard.py`: scratch task, `hello.txt` `hello\n` →
`PROBE-OK-140` on disk, exit 0, 19.2 s, **25,794 tokens**, recorded as
the first call in `token-ledger-v1.4.0.json`.

## Step 3 — 300 runs: COMPLETE

- **300/300 runs complete** (300 unique `(task_id, arm)` rows), all
  status `completed`, all 1 attempt.
- **Per-arm success:** `native_full_context` 96/100, `plain_handoff`
  99/100, `relaylint` 100/100.
- **Per-stratum success:** locate-fix 20/20 all arms; refactor native
  17/20, plain 19/20, relaylint 20/20; add-feature native 19/20, plain
  20/20, relaylint 20/20; review-only 20/20 all arms; parallel-collab
  20/20 all arms. The failures concentrate in refactor (and one
  add-feature native miss) — the multi-file rename + caller update is
  where the arms actually separate.
- **Tokens:** 6,104,600 / 7,500,000 (81.4%). Guard never triggered.
  301 live calls (300 runs + probe), 0 estimated token lines, 0
  retries, 0 transport failures.
- **Per-arm tokens:** native 1,957,167; plain 1,989,112; relaylint
  2,132,527 — relaylint used ~7% more tokens than plain_handoff.
  Mean 20,281 tokens per live call (6,104,600 / 301 calls including
  the probe); mean 20,263 tokens per formal run (6,078,806 / 300
  runs, probe excluded). [FIX-R5 P2-03: the earlier text gave only
  the 20,281 figure without stating its basis.]
  Mean latency ~12.9 s/run.
- **No interruption this round:** one runner invocation, ~66 min
  (first call 11:34:23Z, last call 12:39:42Z), no VM restart.

Raw rows: `repo/reports/live/pilot-v1.4.0.jsonl`; ledger:
`repo/reports/live/token-ledger-v1.4.0.json`; run records:
`repo/reports/live/runs-v1.4.0/` (300 arm dirs); driver log:
`repo/reports/live/hard-driver.log`. v1.2.0 pilot and v1.3.0 heldout
rows stay archived separately and were never merged with hard rows.

## Step 4 — Paired analysis (frozen `evals/analyze.py`, unmodified)

Command: `python evals/analyze.py --live reports/live/pilot-v1.4.0.jsonl
--analysis reports/analysis-v1.4.0.json --csv reports/quality-cost-v1.4.0.csv`
(exit 0; `analyzed: base_n=100 mean_diff=0.01`).

### Primary: relaylint − plain_handoff

| Metric | Value |
|---|---|
| base_n | 100 |
| Paired mean difference | +0.01 |
| Bootstrap 95% CI (descriptive only) | [0.0, 0.03] |
| Conservative interval | [−0.043, +0.062] |
| Conservative width (max 0.20) | 0.105 ✓ |
| Discordant pairs | 1 relaylint-only, 0 baseline-only |
| **Non-inferiority** | **PASS** |

Passes all three preregistered conditions: conservative lower bound
−0.043 > −0.05, width 0.105 ≤ 0.20, 1 discordant pair (non-degenerate).
The single discordant pair is `hard-refactor-072` (relaylint succeeded,
plain_handoff failed).

### Secondary: relaylint − native_full_context

| Metric | Value |
|---|---|
| base_n | 100 |
| Paired mean difference | +0.04 |
| Bootstrap 95% CI (descriptive only) | [0.01, 0.08] |
| Conservative interval | [−0.034, +0.109] |
| Conservative width (max 0.20) | 0.143 ✓ |
| Discordant pairs | 4 relaylint-only, 0 baseline-only |
| **Non-inferiority** | **PASS** |

Passes all three conditions: lower bound −0.034 > −0.05, width 0.143
≤ 0.20, 4 discordant pairs. The four discordant pairs are
`hard-add-feature-093`, `hard-refactor-022`, `hard-refactor-067`,
`hard-refactor-072` (relaylint succeeded, native_full_context failed).

### What this means, honestly

Non-inferiority **passes on both comparisons** under the frozen
governing rule — the first pass at any scale in this project (pilot
n=12 and heldout n=60 were both inconclusive). But the margins are
honest, not wide:

- The primary pass is carried by a **single discordant pair**
  (lower bound −0.043 against a −0.05 margin). One task the other way
  would have flipped it. This is a pass under the preregistered rule,
  not a demonstration of a large advantage.
- The secondary pass is sturdier (4 discordant pairs, lower bound
  −0.034), but it is against `native_full_context` — a full-context
  stand-in, not real host native compaction, which never ran.
- The pool landed **easier than the ~80–90% design target**
  (per-arm 96–100%). It still produced the discordant pairs the design
  needed, but the honest read is "pool still on the easy side; the
  pass rests on 1–4 discordant pairs". No claim is made that a harder
  pool would give the same result.
- **No superiority claim**: the point estimates (+0.01 / +0.04) are
  small and the bootstrap intervals include 0.0 (primary) or nearly so.
- **No cost-saving claim**: cost is unknown (no gpt-6-luna price);
  relaylint actually used ~7% more tokens than plain_handoff in this
  round, so even a token-count proxy would not support a saving.
  `cost_saving_claim_allowed: false` in the analysis and the gate.

### Analyzer label quirk (known, documented)

`evals/analyze.py` is frozen and hardcodes `preregistration_version:
"1.2.2"` and a `baseline_label_note` mentioning `pilot-v1.2.0.jsonl`.
The statistical procedure it implements is v1.2.2 verbatim, carried
unchanged into preregistration v1.4.0; this run's preregistration is
v1.4.0, and `analysis-v1.4.0.json`'s `recomputable_from` correctly
names `pilot-v1.4.0.jsonl`. The label was not edited (the analyzer is
frozen); the mapping is recorded here and in `R2_GATE.json`.

## Gate state (R4)

`repo/reports/R2_GATE.json` updated to gate R4, three states kept separate:

- **engineering:** `passed_local` (full suite 232 tests OK, skipped=1;
  acceptance 31/31, required_failed=[]).
- **live_evidence:** `complete_hard` (300/300 runs, harness validated).
- **comparative_claims:** `non_inferior_hard` (both comparisons pass
  under the governing conservative rule at n=100).
- **verdict:** `ready_live_non_inferior` — non-inferiority is
  established under the preregistered rule; no superiority or
  cost-saving claim is ready.

Full suite re-run after the analysis: Ran 232 tests, OK (skipped=1)
(`repo/reports/gate-unittest-v1.4.0.txt`). Acceptance runner exit 0, 31/31.

## Delivery

Delivery v1.4.0: `RelayLint_R4_Hard_v1.4.0_Delivery_2026-11-16.zip` (see
`repo/reports/R4_DELIVERY.md` for file count, bytes, sha256, testzip and the
Drive upload result). v1.2.0 pilot and v1.3.0 heldout files stay archived
separately in the package and in their own delivery ZIPs; they were never
merged into this run.

## Still open

- P2-R4-01 (verdict function lacks type/range validation for discordant
  input) is still left for a later round; `analyze.py` was not modified
  in R4. It did not affect this run: `main()` passes computed integer
  discordant counts, and the observed counts (1 and 4) are ordinary.
- Cost remains unknown (no gpt-6-luna price); no cost claim of any kind.
- Claude Code adoption is still blocked_external (not installed on this
  machine; needs Sam's PC); hooks unverified; Windows/macOS and
  competitor runs not done — all recorded as known limitations, never
  claimed as covered.
- The GitHub upload line is separate (v1.2.3 package, not v1.4.0);
  untouched by this run.
