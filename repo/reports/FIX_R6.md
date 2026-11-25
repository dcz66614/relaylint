# FIX-R6 — P1-01 per-finding validator + P2-02/P2-03/P2-06/P2-07/P2-08/P2-09/P2-10

- Date: 2026-11-17. After final review R6 FINAL_VERDICT: FAIL (v1.5.0 only;
  new conversation, round 1). R4 PASS for v1.2.3 unaffected.
- Decisive issue: P1-01 still OPEN — the reviewer demonstrated a real bypass
  on div-review-only-004 (vacuous findings + keywords stuffed in an unrelated
  index pass the FIX-R5 validator, which checked the whole document).
  P0-01 CLOSED; P2-01/P2-04/P2-05 CLOSED; P2-02/P2-03 PARTIAL;
  new P2-06..P2-10 OPEN. This round fixes P1-01 and all seven P2s.
- No new live run in this round: the reviewer stated the key work is the
  validator fix, not another 300 runs. Live data is still the v1.5.0
  300 rows (native 97/100, plain 96/100, relaylint 97/100; both
  comparisons INCONCLUSIVE). Delivery v1.5.1 is the validator-fix
  delivery; live data, preregistration (v1.5.0) and registry (v1.5.0)
  versions are unchanged. Final ZIP identity is in the Drive-side
  `repo/reports/R6_DELIVERY.md` (written after the build, as in R5);
  `R5_DELIVERY.md`, previously Drive-side only, IS inside this ZIP.

## P1-01 — per-finding review-only validator (core fix)

### The bug (reproduced independently before fixing)

`repo/evals/div_scenarios.py::_render_review_only` checked four semantic
assertions against the whole `review.md` (`lowered`): f1 function name,
one f1 defect alternative, f2 function name, one legacy word. The main
agent reproduced the reviewer's bypass against the real
`div-review-only-004/hidden_test.py` before any fix: FINDING-1
"something is wrong", FINDING-2 "something needs attention", correct
evidence lines, all keywords dumped in an unrelated index paragraph at
the end — `check()` returned True. P1-01 was genuinely still open.

### The fix

Each finding is now checked only inside its own section: from its
`FINDING-n` marker to the next `FINDING` marker or the end of its
paragraph (first blank line), whichever comes first. Evidence lines
(`EVIDENCE: app.py` / `EVIDENCE: module.py`) and the `IMPLEMENTED`
ban are still checked document-wide, as before. A defect phrase that
only appears negated ("is not off by one") does not count: for each
occurrence, the clause since the last sentence/clause delimiter
(`. ; ! ? : ,` newline, em/en dash) is scanned for a negation token
(`not`, `never`, `isn't`, `doesn't`, `don't`, `didn't`, `won't`,
`can't`, `cannot`, standalone `no`); at least one unnegated occurrence
is required. Limitation, recorded honestly: negation is handled at
clause scope, not by parsing — a phrase like "no longer matches ...
legacy" can be misread as negated, and a correction sentence such as
"return the sum without subtracting 1" counts as describing the defect
(which is the intended reading: it names the buggy behaviour). No
finding in the frozen live data depends on the ambiguous cases (see
re-verification below).

### Parallel-collab checked, no code change needed

`_render_parallel_collab` already validates per line: the ROLE-A line
must itself name `func_a` and the ROLE-B line must itself name
`func_b`, with the A line before the B line. Adversarial coverage was
still added for it (swapped roles, wrong order — both fail, see below).

### Evidence

- Direct check on the new `div-review-only-004/hidden_test.py`:
  reviewer's bypass FAILs ("finding 1 must name the buggy function
  total_granite in its own section"); correct reference PASSes;
  negated-only FAILs; swapped findings FAIL; keywords stuffed in a
  paragraph between the findings FAIL.
- Regeneration: `python3 evals/generate_tasks.py` — 308 tasks, registry
  still v1.5.0; exactly 20 files changed, all review-only
  `hidden_test.py`; `task.json` and `acceptance.json` hashes unchanged
  (0); non-div registry entries unchanged (0). Task text is unchanged:
  only the validator changed.
- Re-verification of the 60 frozen review-only live outputs
  (`evals/negative_controls/reverify_review_only_live.py`, new script,
  in the delivery): new validator pass=51 fail=9, **mismatches=0**
  against the frozen `pilot-v1.5.0.jsonl` verdicts. The 9 failures are
  the same 9 (validator-strictness paraphrase misses, e.g.
  div-review-only-009 "multiplies every input by 3" vs the alt
  "multiplies by 3"); the alt lists were deliberately NOT broadened,
  so the frozen 51/9 split is preserved exactly.
- Derivability: `tests/test_div_derivable.py` 5/5. Leak audit
  (`evals/div_leak_audit.py`): leak=False, 20/20 distinct normalised
  bodies per stratum for both `task.json` and `hidden_test.py`,
  100 unique root causes / template IDs, intra-pool goal Jaccard max
  0.7297 (< 0.8). Audit report `benchmark-audit-v1.5.0.json` regenerated.
- Negative controls (`evals/negative_controls/div_negative_controls.py`,
  report `div-negative-controls-v1.5.1.json`): marker-only 0/100 pass,
  correct 100/100 pass, **adversarial 0/120 pass** — bypass 0/20,
  swapped 0/40 (20 review-only + 20 parallel-collab), stuffed 0/20,
  negated 0/20, wrong-order 0/20. Review-only semantic proof True.
  Smoke (`smoke_div_validator.py`): correct 5/5, marker-only 5/5 fail,
  R6 bypass on div-review-only-004 fails as required.

## P2-02 — live_hard marked historical (PARTIAL → fixed)

`repo/reports/R2_GATE.json` `live_hard` now carries, at the top of the
block: `"status": "historical_voided"`, `"historical_voided": true,
and a `"voided_by"` note stating that R5 voided the R4 PASS as a
confirmatory conclusion and that no field in the block (including
`non_inferiority: pass` and `key_finding`) is a current claim. The
frozen R4 numbers are unchanged; the block is a retained historical
record. The existing `r5_interpretation` text is kept alongside.

## P2-03 — R4 diff count 14 → 16 (PARTIAL → fixed)

Direct comparison of the v1.3.0 and v1.4.0 delivery ZIPs (full tree):
added 2,697, deleted 0, modified **16** (not 14). The two missed files
are `repo/reports/concurrency.json` (temporary-path changes) and
`repo/tests/test_eval_oracles.py` (task count 108 → 208).
`repo/reports/R4_HARD_SUMMARY.md` corrected to 16 with both files named
and a [FIX-R6 P2-03] note. Added count (2,160 runs-v1.4.0/ + 520
tasks/hard/ + 17 others = 2,697) was already correct.

## P2-06 — preregistration external timestamp (OPEN → limitation recorded)

No new live run happened in this round, so no timestamp can be (or
was) retrofitted: the local file times (preregistration v1.5.0 in the
ZIP dated 22:20:02Z, probe first call 22:27:54Z, first formal record
22:27:58Z) plus the call-ledger ordering are the evidence, and they
are NOT presented as tamper-proof external proof — the Drive copy of
the preregistration was created at 23:49:16Z, after the run, and
neither the gate nor run-state history has a pre-run v1.5.0
preregistration version. PROCESS RULE going forward (binding on every
future live run, recorded in `R2_GATE.json` notes and here): the
preregistration file must be uploaded to the Drive RelayLint folder
BEFORE the first live call, and the Drive file creation time recorded
in the gate before the run starts; a run whose preregistration was
not Drive-stamped before the first call must be reported as such.

## P2-07 — R5 summary placeholder + R5_DELIVERY.md in the ZIP (OPEN → fixed)

- `repo/reports/R5_HARD_SUMMARY.md` Delivery section now carries the
  real numbers (7,776 entries, 6,949,652 bytes, SHA-256 1254046c…,
  testzip clean, manifest 7,774 files / 12,186,991 bytes; Drive ZIP
  fileId 1aYmqGhPReZVZ30zzypFPjjhy6bTydorT; 13 new files, 3 replaced
  in place) with a [FIX-R6 P2-07] note.
- `repo/reports/R5_DELIVERY.md` existed before this build (written
  23:50:21, after the v1.5.0 ZIP was built at 23:48:07 — that is why it
  was missing from the v1.5.0 ZIP, not an exclusion rule: the only
  other reports/ files absent from the v1.5.0 ZIP were the
  by-design-excluded `repo/build/` and `repo/demo-output/` trees and
  `FINAL_REVIEW_R6.md`, created after that build). It is included in
  the v1.5.1 ZIP. No other reports/ files were missing.

## P2-08 — build_delivery default --out trap (OPEN → fixed)

- `tools/build_delivery.py`: `--out` is now REQUIRED (no default —
  the old default named the v1.2.3 delivery ZIP). After building, the
  output filename is checked against the `delivery_version` stamped
  in `MANIFEST.json`; a mismatch fails loudly (argparse error, exit 2)
  before anything is written.
- Verified: no `--out` → exit 2; wrong-version filename → exit 2, no
  file written.
- New regression tests `repo/tests/test_build_delivery.py` (3 tests):
  `--out` required; wrong-version rejected without writing;
  matching-version builds and testzips clean.
- `tools/generate_manifest.py`: `delivery_version` bumped 1.5.0 →
  1.5.1 (delivery only; `preregistration_version` and
  `registry_version` stay 1.5.0 — no v1.5.1 preregistration or task
  corpus exists, FIX-R3 rule: never stamp a version that does not
  exist).

## P2-09 — analyze.py silent no_evidence on a missing path (OPEN → fixed)

`repo/evals/analyze.py::main` now checks that the `--live` file exists
before reading it: a missing file prints `error: live results file
not found: <path>` to stderr and exits 2, writing nothing. The
`no_evidence` report is only for a file that exists but holds no live
rows (AC-34 test, unchanged — that test writes an empty file, so it
still passes). Verified via CLI (exit 2) and a new unit test in
`repo/tests/test_statistics.py`.

## P2-10 — analysis-v1.5.0.json baseline_label_note (OPEN → fixed)

The note is now built from the actual data: the live filename, the
collection preregistration parsed from it (e.g. v1.5.0 for
`pilot-v1.5.0.jsonl` — NOT the `--preregistration-version` flag,
which the v1.3.0/v1.4.0 re-runs left at its 1.2.2 default), and
whether any row carries the legacy `native` arm label. New v1.5.0
note: "Raw live rows (pilot-v1.5.0.jsonl) already carry the
'native_full_context' arm label (collected under preregistration
v1.5.0); no legacy 'native' label mapping applies." Verified by
re-running all four analyses into /tmp and diffing against the frozen
files (CSVs byte-identical throughout):
- v1.2.0 re-run: **byte-identical** (the old text was exactly right
  for v1.2.0 rows).
- v1.3.0 / v1.4.0 re-runs: only `baseline_label_note` differs — the
  new note correctly names their own file and version instead of
  pilot-v1.2.0.jsonl; the frozen v1.3.0/v1.4.0 files were NOT
  regenerated (historical records), and all numbers are unchanged.
- v1.5.0 re-run: only `baseline_label_note` differs; the corrected
  `analysis-v1.5.0.json` is installed (numbers unchanged:
  preregistration_version 1.5.0, inconclusive, diff +0.01).
New unit test in `repo/tests/test_statistics.py` pins both the v1.2.0
verbatim note and the v1.5.0 corrected note.

## Gate and state

- `R2_GATE.json`: decision `fix_r6_complete_awaiting_new_review`,
  verdict `inconclusive`, `comparative_claims: unproven`,
  `live_evidence: complete_div_inconclusive`; P2-06 process rule added
  to notes; `live_hard` marked `historical_voided` (P2-02). R2/R3/R4/R5
  history intact. PASS scope, if granted by the next review round, is
  engineering fixes + offline acceptance + delivery integrity only —
  NOT confirmatory non-inferiority.
- `run-state.json`: new `FIX-R6` entry (5 checks, passed_local),
  `current_task_id: FIX-R6`, 40 tasks total.
- Full suite (isolated MCP venv): **243 tests, OK (skipped=1)** —
  238 before + 3 new `test_build_delivery` + 2 new `test_statistics`
  (P2-09/P2-10). Acceptance runner exit 0, **31/31**
  (`required_failed=[]`). Report `repo/reports/gate-unittest-v1.5.1.txt`.

## Delivery v1.5.1

Validator-fix delivery, no new live run. Manifest regenerated
(`delivery_version` 1.5.1, preregistration/registry 1.5.0). ZIP built
with explicit `--out` (required since P2-08). ZIP identity, file
count and Drive upload result: see `repo/reports/R6_DELIVERY.md`
(Drive-side record, written after the build). The ZIP contains
`R5_DELIVERY.md` (P2-07), `FINAL_REVIEW_R6.md`, this file, the new
negative-controls report `div-negative-controls-v1.5.1.json`, the
re-verification script, and the corrected `analysis-v1.5.0.json`.

## Still open

- Non-inferiority NOT established on the div pool (both comparisons
  inconclusive, lower bounds −0.060/−0.062 vs −0.05). The reviewer
  already narrowed the PASS scope to engineering fixes + offline
  acceptance + delivery integrity; a harder pool / larger n is only
  needed if Sam decides to pursue confirmatory non-inferiority.
- P2-06: no independent third-party pre-run timestamp for
  preregistration v1.5.0 (see above); the Drive-first process rule
  applies to every future live run.
- Cost unknown (no gpt-6-luna price); no cost claim of any kind.
- CI Windows/macOS failures are Sam's call (separate FIX-CI
  coordinator, in progress in parallel; FIX-R6 did not touch
  `src/relaylint/core.py`, `ci.yml`, `github-staging` or
  `GITHUB_UPLOAD.md`). Claude Code adoption blocked_external;
  hooks/Windows/macOS/competitors unverified.
- Negation handling is clause-scoped, not parsed (see P1-01
  limitation above); review-only alt lists were deliberately not
  broadened, so legitimate paraphrases (e.g. div-review-only-009
  "multiplies every input by 3") still fail validation — the frozen
  51/9 split is preserved exactly, and the 9 failures are
  validator-strictness artifacts, not model errors.
