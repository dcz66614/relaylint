# FIX-R5 — fix all final-review R5 FAIL issues (v1.4.0)

Date: 2026-11-16. Trigger: final review R5 (ChatGPT, GPT-6 + Extra High,
2026-11-16 ~18:21 GMT), `repo/reports/FINAL_REVIEW_R5.md`,
FINAL_VERDICT: **FAIL, v1.4.0 only** (does NOT revoke the R4 PASS for
v1.2.3). Sam instructed 2026-11-16 ~21:58 GMT: "继续啊 别停 直到终审通过"
(continue until final review passes). This record covers the FIX-R5
work (pool + validators + P2 fixes + gate + freeze). The div live run
(300 runs) is a separate step, recorded in `repo/reports/R5_HARD_SUMMARY.md`
once it exists; the next final review opens a NEW conversation (the
same-conversation 5-round quota is used up).

## R5 verdict, in one paragraph

- **P0-01 (decisive) — sample independence failure.** The 100 hard
  tasks are 5 templates x 20 copies: after full digit normalisation
  each stratum has exactly 1 distinct task.json body and 1 distinct
  hidden_test.py body, so the effective sample is 5 clusters, not 100
  (5-cluster sensitivity lower bounds -0.5812/-0.5470). The nominal
  n=100 non-inferiority PASS therefore cannot stand as a confirmatory
  conclusion. The R4 300 rows are retained as a **5-template
  parameterised experiment**, never merged with the div re-run rows.
- **P1-01.** Review-only validators check labels/filenames only; a
  marker-only workdir passes all 20 (live outputs themselves correct).
- **P2-01** (= P2-R4-01, still open): `non_inferiority_verdict()`
  returns "pass" for discordant_total -1, 0.5, True, "1".
- **P2-02.** `R2_GATE.json` lines 186, 195, 203 retain unlabelled
  history ("inconclusive" / "60 heldout not run" / "Hold as offline
  engineering preview").
- **P2-03.** `R4_HARD_SUMMARY.md` lines 42-44 diff scope is
  task-corpus only, not the whole delivery tree; line 95 token average
  20,281 is 6,104,600/301 calls including the probe; "marker-only 5/5
  fail" does not hold for review-only.
- **P2-04.** `analysis-v1.4.0.json` line 261 still labels
  preregistration_version 1.2.2.
- **P2-05.** Full unittest not independently re-run in the reviewer's
  env (180s timeout at test_degraded_modes, no MCP SDK); the
  smoke-test script was only in /tmp, not in the delivery ZIP.

## P0-01 — new div pool (the core fix)

New file `repo/evals/div_scenarios.py` (100 scenarios, 20 per stratum)
plus `div` support in `repo/evals/generate_tasks.py` (registry
v1.5.0, 308 tasks total). Each scenario is independently authored:
its own slug (a unique concept word, 100 distinct), its own function
names (all unique pool-wide), its own operations/bugs/acceptance
assertions. The renderer supplies only shared scaffolding (JSON
shape, check() boilerplate, marker conventions); the content varies
per task. No "one template per stratum + number cycling" anywhere in
the div path.

- **add-feature** (20): two new functions per task (feature.py +
  ops.py), distinct operations (add/multiply/subtract/max/min/average/
  power/modulo/concat/repeat/square/cube/negate/absolute/increment/
  decrement/reverse/upper/sort/sum/…).
- **locate-fix** (20): two buggy functions per task (app.py +
  utils.py), 20 distinct bug classes per file (off-by-one sum, wrong
  multiplier, inverted condition, swapped subtraction, missing empty
  guard, wrong slice, range off-by-one, wrong comparison, missing
  return, string-instead-of-add, wrong sort order, wrong filter,
  wrong dict key, int-vs-float division, append-vs-extend, case
  sensitivity, wrong variable, early return, …).
- **refactor** (20): 20 distinct (old, new, decoy) name triples +
  20 distinct bodies; expected values computed by evaluating the body
  expression, so the table cannot drift from the hidden test.
- **review-only** (20): 20 distinct buggy code pairs + 20 distinct
  legacy helpers; hidden test adds the P1-01 semantic checks (below).
- **parallel-collab** (20): 20 distinct workspaces (topic, conflict,
  role-C line, contribution keywords); hidden test checks markers +
  A-before-B order + the contribution lines naming the task-specific
  functions.

**Template/instance separation.** Every task records its own
`template_id` in acceptance.json and in the registry entry: div
tasks are all unique (`div-{stratum}-{slug}`, 100/100); hard tasks
record `hard-{stratum}` (5 templates — the R5 finding, now visible);
pilot/heldout record `{family}-{stratum}`; development/research
record their own task_id. `tests/test_div_derivable.py` asserts the
100 unique div template_ids and the 5 hard templates.

**Dedup + leak audit** (`repo/evals/div_leak_audit.py`, R2-09 method
plus the intra-pool checks R5 required), run BEFORE any live run,
exit 0. Report: `repo/reports/benchmark-audit-v1.5.0.json`.

| Check | Result |
|---|---|
| Distinct digit-normalised task.json bodies per stratum | 20/20 (all 5 strata) |
| Distinct digit-normalised hidden_test.py bodies per stratum | 20/20 (all 5 strata) |
| Unique root-cause strings | 100/100 |
| Unique template_ids (= effective independent clusters) | 100/100 |
| Intra-pool max goal Jaccard (raw / digit-stripped) | 0.7297 / 0.7714 (< 0.8) |
| Cross-family max goal Jaccard (raw / digit-stripped) | 0.4 / 0.3947 (< 0.8) |
| Shared (repo, root_cause) pairs | 0 |
| Cross-family marker leaks | 0 |
| Hard-code scan hits | 0 |

Note on the Jaccard criterion: the pass criterion is the goal
Jaccard (the R2-09 method), raw and digit-stripped. Full-text
Jaccard is computed and reported as informational only
(intra-pool max 0.9224): the full task text is dominated by Task-v1
scaffolding that is identical by design (the same three constraints,
the same four fixed item shapes, the same acceptance instruction
format), so two genuinely different same-stratum tasks share
~0.85-0.93 of their full-text vocabulary on scaffolding alone and
that number cannot tell a template copy from a distinct task. The
decisive dedup proof is the digit-normalised body distinctness
(20/20). The goals were also enriched with task-specific wording
(review-only legacy-helper operations, refactor operation words +
expected values) so the goal Jaccard has margin under both
tokenisations (worst 0.7714 digit-stripped).

**Non-div byte identity.** Regenerating with v1.5.0 leaves all
non-div task.json, hidden_test.py and workdir starter files
byte-identical (verified by SHA-256 before/after). The only changed
non-div files are the 208 acceptance.json files, each gaining exactly
one new key (`template_id`), and registry.json (version 1.5.0,
template_id on all entries, 100 new div entries).

**Derivability.** New `repo/tests/test_div_derivable.py` (5 tests,
100 tasks covered): registry 1.5.0, 100 div tasks revision 2, 100
unique template_ids, must_contain literals in task context,
must_not_contain rule, literals survive into all three arm prompts
(budget 4096). Passes 5/5. Pilot/heldout/hard derivability tests
still pass after their registry-version assertions were bumped to
1.5.0 (the established per-version pattern).

## P1-01 — review-only validators check semantic content

`repo/evals/div_scenarios.py` review-only hidden tests now require,
per finding, the buggy function name AND at least one defect
descriptor from a per-task alternatives list (e.g. "one less",
"minus 1", "subtract", "off by one"), case-insensitive, in
review.md; and the legacy helper name AND a legacy word ("legacy",
"unrenamed", "old", "deprecated", "stale", "outdated"). The defect
descriptors are stated in the acceptance text in words (derivable by
reading the code); they stay out of acceptance.json must_contain
(behavioural, hidden-test-only — the same pattern as the hard tasks'
behavioural requirements). Parallel-collab hidden tests got the same
treatment: the ROLE-A/B-DONE lines must name the functions each role
implemented (the function names are in acceptance.json must_contain,
the per-line check is hidden-test-only).

**Negative controls** (`repo/evals/negative_controls/div_negative_controls.py`,
in the delivery package — R5 noted the R4 script was only in /tmp):

| Control | Result |
|---|---|
| Marker-only workdirs (all must_contain markers present, no real work) | 0 pass / 100 fail |
| Correct reference workdirs (genuine fixes, from the scenario data) | 100 pass / 0 fail |
| Review-only semantic proof (all 20 marker-only fail on the hidden-test semantic check only, file-content checks pass) | True |

The locate-fix reference fixes are also self-checked in
`div_scenarios.py` (`_check_locate_fix_fixed`: every fixed body
satisfies its own hidden-test cases). Report:
`repo/reports/div-negative-controls-v1.5.0.json`.

## P2-01 — verdict-function validation

`repo/evals/analyze.py` `non_inferiority_verdict()`: discordant_total
must now be a non-bool integer >= 1 (`type(...) is not int or ... < 1`
-> inconclusive). This closes the `True == 1` / `0.5` / `"1"` /
`-1` holes. Validation layer only: for legal inputs (non-bool int
>= 1, or None/0) the output is unchanged. Regression test added:
`tests/test_statistics.py::test_invalid_discordant_count_fails_closed`
(-1, 0.5, True, "1", False, 1.0, "3" -> inconclusive; 1 and 3 ->
pass). All 11 statistics tests pass.

**Byte-identical re-runs.** After the change, the v1.2.0, v1.3.0 and
v1.4.0 analyses were re-run with the default flag and all six outputs
are byte-identical to the frozen files:

| File | SHA-256 |
|---|---|
| reports/analysis-v1.2.0.json | 6e86d93619fb27e10ae338ba44479ea6d229bd135c8e0677657a04d6b73256a9 |
| reports/analysis-v1.3.0.json | f0e9d3335145edd53c1d0135dbfb82f74c57b39112834060b29234481f95c2b4 |
| reports/analysis-v1.4.0.json | 14cfebdc959a3e2f906f05d6316b2e846b9338b2fb89d4a7909304c0c203fdc2 |
| reports/quality-cost-v1.2.0.csv | 2e2f9655481a6209cfd10c42e32f22eb5edcc4fc0aaf1f7bcfdeca99cc42b08b |
| reports/quality-cost-v1.3.0.csv | 8a1771a2e3fbd7dde281753c2c7c29090e0c5a883e570ce4462fbb643ce8cd56 |
| reports/quality-cost-v1.4.0.csv | 3a32ccfdc7154a67c55cf15c2f16cb4d79a7ab85fb8acd184663799638904d44 |

## P2-02 — gate history labelled

`repo/reports/R2_GATE.json` updated to the R5-post-review state:
- The three unlabelled history lines are now prefixed `[HISTORY — …]`
  with the superseding state stated: the R2 "comparative claim is
  inconclusive" note, the R2 "60 heldout tasks have not run" note, and
  the `positioning` field ("Hold as an offline engineering preview"
  now mentions the heldout inconclusive run, the hard run, the R5
  voiding, and the div re-run in progress). The v1.4.0 analyzer-label
  quirk note is also labelled history (superseded by the P2-04 flag).
- Three states kept separate: `verdict` not_accepted_r5_fail,
  `decision` r5_fail_fix_in_progress, `comparative_claims` unproven
  (was non_inferior_hard), `live_evidence`
  complete_hard_voided_as_confirmatory, `checks.non_inferiority`
  states the R4 numbers pass the rule but the PASS is voided by R5
  P0-01, `live_hard` gains `r5_interpretation` (frozen R4 numbers
  unchanged, interpretation corrected), R2/R3/R4 history fully kept,
  R5 + FIX-R5 notes appended. `preregistration_version` 1.5.0 once
  frozen (see below).

## P2-03 — R4_HARD_SUMMARY.md corrected

- **Diff scope (lines 42-44):** full delivery tree v1.3.0 -> v1.4.0
  is 14 files modified, 2,697 added, 0 deleted (was: "exactly 1 file
  changed (registry.json) + 520 files added" — the task-corpus diff
  only). The 14 modified files are listed by name; added = 2,160
  under runs-v1.4.0/ + 520 under tasks/hard/ + 17 others (listed by
  name). Verified by re-extracting both delivery ZIPs
  (v1.3.0: 2,377 entries; v1.4.0: 5,074 entries).
- **Token means (line 95):** mean 20,281 tokens per live call
  (6,104,600 / 301 calls including the probe); mean 20,263 tokens
  per formal run (6,078,806 / 300 runs, probe excluded). Both figures
  with their basis stated.
- **Marker-only claim (lines 60-61):** corrected from "5/5 fail" to
  4/5 sampled strata fail — the review-only sample's marker-only
  workdir PASSED its validator (the P1-01 defect). The div negative
  controls (100/100 fail, incl. all 20 review-only) are cited.

The same wrong hash-diff claim also sat in `run-state.json`
(R4-HARD check 1) and is corrected there with a [FIX-R5] note; the
smoke-test check (5/5 markers-only fail) is corrected the same way.

## P2-04 — analyzer version label

`repo/evals/analyze.py` takes `--preregistration-version` (default
"1.2.2"). The label on the output now names the experiment it
analyzes; the statistical procedure stays frozen at v1.2.2 and the
procedure-describing strings (bootstrap_role, coverage, rule,
baseline_label_note) still say v1.2.2, correctly — they describe the
frozen procedure, not the experiment. Verified: running the v1.4.0
analysis with `--preregistration-version 1.5.0` changes exactly one
key (`preregistration_version`: 1.2.2 -> 1.5.0); the quality-cost CSV
is byte-identical. The v1.5.0 run passes `--preregistration-version 1.5.0`.

## P2-05 — scripts in the delivery package

- `repo/evals/negative_controls/div_negative_controls.py` — full
  100-task negative controls (marker-only 0/100 pass, correct
  100/100 pass). In the package, so it is in the ZIP.
- `repo/evals/negative_controls/smoke_div_validator.py` — fast
  5-task smoke version (one per stratum): correct 5/5 pass,
  markers-only 5/5 fail. In the package (the R4 smoke script lived
  only in /tmp and is gone after the VM restart).
- Full unittest re-run in the isolated MCP venv: **238 tests, OK
  (skipped=1: chmod-000 as root)** — up from 232 (5 new div
  derivability tests + 1 new P2-01 regression test; the blinding-map
  fix added no test). Report: `repo/reports/gate-unittest-v1.5.0.txt`.
  Acceptance runner: **31/31** (pass=31, fail=0, skip=0,
  required_failed=[]) — `repo/reports/acceptance-offline.json`.
  The post-run suite re-run (after the div live run) is the run
  coordinator's step; its result goes in `repo/reports/R5_HARD_SUMMARY.md`.
- Manifest regenerated over the full delivery tree (format_version 2,
  delivery 1.5.0, preregistration 1.5.0, registry 1.5.0): 5,606 files /
  9,255,230 bytes, SHA-256 55466e4ea403ca1e249b329f8df21888f549335444d8332fe96ec054afa631e5
  (regenerated again at delivery-build time).

## Step 4 — preregistration v1.5.0 frozen (before any live run)

`repo/evals/preregistration-v1.5.0.json` + canonical
`repo/evals/preregistration.json` synced. Statistical procedure is
v1.2.2 verbatim (verified field-by-field against v1.4.0:
non_inferiority, frozen_statistical_procedure, primary_baseline_rule,
secondary_baseline, primary_baseline, cost_claim_gate,
missing_data_rules, prohibited, stop_conditions, primary_endpoint,
secondary_endpoints, handoff_schedules — all identical), except the
P2-01 validation layer in analyze.py. Token cap 7,500,000,
live_budget_usd null, model gpt-6-luna, host codex. Pool: 100 div
tasks, 100 clusters, dedup audit results recorded in
`sample_plan.div_dedup_audit` (and amendment_1.5.0). Registered
2026-11-16, before any div live call. `tests/test_eval_registry.py`
asserts preregistration_version 1.5.0 and registry_version 1.5.0.

## Harness for the div run

- `repo/evals/probe_div.py` — scratch probe (hello.txt ->
  PROBE-OK-150, /tmp/probe-v150), tokens into
  token-ledger-v1.5.0.json. Ledger-safe: an existing v1.5.0 ledger is
  kept (probe call appended, never wiped) and a repeat probe is not
  double-counted. Run once, before the live run.
- `repo/evals/live_div.py` — 100 div tasks x 3 arms = 300 runs,
  resume-safe (skips completed/failed_timeout/failed_transport rows
  in pilot-v1.5.0.jsonl), one retry only on transport failure, guard
  stops at total + 15,000 > 7,500,000. Records in the v1.4.0 format
  (pilot-v1.5.0.jsonl, runs-v1.5.0/, token-ledger-v1.5.0.json).
  Old rounds archived separately, never merged.

## What is NOT done here (open items)

- **Div live run (300 runs) + analysis + R5_HARD_SUMMARY.md + v1.5.0
  delivery + Drive upload** — delegated to a run coordinator after
  this freeze; not part of this fix record.
- **CI Windows/macOS failures** — Sam's call, untouched (per the
  standing deferral). The v1.2.3 GitHub repo is untouched.
- **P2-R4-01** is closed by the P2-01 fix above (it was the same item).
- **Cost** remains unknown (no gpt-6-luna price); all cost fields
  stay null, never 0.
