# FIX-R7 — P1-01 strict finding-structure parsing + postposed negation + P2-08 exact version match

**Date:** 2026-11-17. **After:** final review R7 (new conversation, round 2)
FINAL_VERDICT: FAIL on v1.5.1 — P1-01 still OPEN. The reviewer built a
second bypass; P2-08 was PARTIAL (version substring match). This round
fixes both, re-verifies the 60 frozen review-only live outputs, and
ships delivery v1.5.2. No new live run: live data is still the v1.5.0
300 rows (both comparisons INCONCLUSIVE). The reviewer already fixed
the PASS scope for the next round: engineering fixes + offline
acceptance + delivery integrity only — NOT confirmatory non-inferiority.

## P1-01 — the second bypass (reproduced independently before fixing)

The reviewer found two holes in the FIX-R6 per-finding validator
(`_section()` / `_explains()` in the generated review-only
`hidden_test.py`). Both were reproduced locally against the REAL
`hidden_test.py` of `div-review-only-004` before any code was touched
(script `/tmp/fixr7_repro.py`, since deleted — the cases are now
permanent adversarial variants in `div_negative_controls.py`):

1. **Index-marker injection.** A document whose Index section carries
   real `FINDING-1:` / `FINDING-2:` lines (with the right function
   names and defect keywords) while the real findings are vacuous
   (`nothing to report here`) passed: `_section()` used
   `text.find('FINDING-1')` — first occurrence anywhere, no line-start
   requirement, no exclusion of index/contents/glossary/reference
   sections. The reviewer verified 20/20 on the real generic
   validator; locally the same construction returned True.
2. **Postposed negation.** `"FINDING-1: total_granite is off by one?
   No, it is not off by one and is correct."` passed: `_explains()`
   only checked the clause BEFORE the defect phrase for negation
   words, never anything after it. Locally the same sentence returned
   True.

## P1-01 — the fix (in `repo/evals/div_scenarios.py`, `_render_review_only`)

### Step 0 — strict finding-structure parsing

A `FINDING-n` marker counts as a formal finding ONLY when all of
these hold:

- the marker starts a finding line: optional leading whitespace, an
  optional bullet (`-`, `*`, `+`) or ordered number (`1.` / `1)`),
  then `FINDING-n:` — nothing else before it on the line;
- the line is not inside a fenced code block (`` ``` `` or `~~~`
  fences toggle the fenced state);
- the line is not under an excluded section: the current section
  (tracked from markdown headings `#{1,6} ...` and from bare label
  lines such as `Index:`, `References:`) is not Index, Contents,
  Table of Contents, Glossary, References, Bibliography or Appendix
  (exact label, or a label starting with one of those words — so
  `Index of findings:` is excluded too), and is not a bare line that
  is exactly one of those words.

The formal findings of the document must be exactly `FINDING-1`
then `FINDING-2`, each once, in that order — duplicates or reversed
order fail the structural assertion. Markers in an index section can
never be the formal finding's first occurrence: they are simply not
formal findings. Each formal finding is checked only inside its own
section: from its marker line to the next formal marker line or the
end of its paragraph (first blank line), whichever comes first.
Mid-line mentions of `FINDING-n` (e.g. "see FINDING-2 above") no
longer cut a section short, because only formal markers delimit
sections. A `# FINDING-1: ...` heading line is a heading, not a
finding: headings change the section label and are never counted as
finding lines.

The structural rules were calibrated against the 60 frozen live
outputs before being written: all 60 have exactly one `# Review`
heading, all contain a `Findings:` line, none contains a code fence,
and all 120 markers are already line-start `FINDING-n:` lines in
`[FINDING-1, FINDING-2]` order after `Findings:`. The strict parser
therefore cannot change any frozen verdict on structural grounds —
and the re-verification below confirms it did not.

### Step 1 — postposed negation handling

`_explains()` keeps the FIX-R6 pre-negation check (a defect phrase
whose preceding clause contains a negation word does not count) and
adds a postposed check: a defect occurrence that passes the
pre-negation check is still rejected when it is retracted later in
the same finding section. Retraction is any of, checked in the 300
characters following the defect phrase:

- (a) **question-negation:** the phrase is immediately followed by
  `? No` (`is off by one? No`);
- (b) **negated restatement:** the same defect phrase occurs again
  later in the window and that occurrence is itself pre-negated
  (`No, it is not off by one`);
- (c) **standalone denial:** a clause starting with `No` followed by
  `it is not` / `it's not` / `it isn't` / `that is not` (`No, it is
  not.`);
- (d) **correctness retraction:** `is/was/are/were (actually)
  correct|fine|ok|okay|right`, or `actually fine|correct|ok|okay|right`
  (`the function is correct`, `actually fine`).

### Limitations, stated honestly (do not over-claim)

Negation handling is clause-level keyword matching, not full semantic
parsing — the FIX-R6 report already said this, and FIX-R7 does not
change it. Concretely:

- A retraction is recognised only when it re-uses the defect phrase
  or one of the listed denial/correctness patterns. A paraphrased
  retraction (`it adds the wrong amount after all` without the defect
  words) is not detected.
- The check cannot distinguish a genuine retraction from a scope
  clarification that re-uses the same words in the 300-character
  window (e.g. `it is off by one here, but it is not off by one in
  the other module`). Such a clarification would be rejected. The
  300-character window is a heuristic, chosen because the reviewer's
  retractions sit within ~50 characters of the defect phrase.
- The correctness check cannot distinguish `the function is correct`
  (a retraction of the defect claim) from `the fix is correct`
  (a legitimate statement about the remedy). A finding phrased the
  second way would be rejected. No frozen output uses either
  phrasing (surveyed: 0 of 60 contain `is correct`, `actually fine`,
  `? No`, or a standalone `No,` denial), so this did not change any
  frozen verdict — but it is a real false-negative risk for future
  live outputs, and it stays in the project limitations.

### False-negative risk (unchanged, disclosed)

The 60 frozen outputs still re-verify 51 pass / 9 fail. The 9
failures include the already-disclosed paraphrase false negatives
(`div-review-only-009` / `-094`: legitimate rewordings such as
`multiplies every input by 3` rejected because the strict
alternatives list has only `multiplies by 3`). The alternatives
were NOT widened to make the numbers look better — the frozen
judgement is unchanged, as the reviewer required.

### Evidence

- Both R7 bypasses, run against the NEW generated
  `hidden_test.py` (`div-review-only-004`): index injection FAILs
  (`finding 1 must name the buggy function total_granite in its own
  section`); postposed negation FAILs (`finding 1 must explain the
  off-by-one sum in its own section`); the correct reference still
  passes.
- Negative controls (`repo/evals/negative_controls/div_negative_controls.py`,
  report `repo/reports/div-negative-controls-v1.5.2.json`): marker-only
  **0 pass / 100 fail**; correct **100 pass / 0 fail**; adversarial
  **0 pass / 340 fail** — per variant: bypass 0/20, swapped 0/40
  (review-only 20 + parallel-collab 20), stuffed 0/20, negated 0/20,
  index-injection 0/20, toc-injection 0/20, references-injection 0/20,
  codeblock 0/20, repeated 0/20, reversed 0/20, fake-heading 0/20,
  postposed 0/20, question-negation 0/20, correctness 0/20, denial
  0/20, wrong-order 0/20. All R6 adversarial variants still fail.
  Review-only semantic proof: all 20 marker-only workdirs fail on
  the hidden test only.
- 60 frozen review-only live outputs re-verified with the new
  validator (`evals/negative_controls/reverify_review_only_live.py`):
  **pass=51 fail=9, mismatches=0** — identical to the frozen
  `pilot-v1.5.0.jsonl` verdicts. Any single mismatch would have
  stopped the round; there was none.
- Regeneration (`python3 evals/generate_tasks.py`): 308 tasks,
  registry still v1.5.0; exactly **20 files changed, all review-only
  `hidden_test.py`**; `task.json` and `acceptance.json` hashes
  unchanged (0); registry entries changed: 20, field changed only
  `hidden_test_sha256`.
- Derivability tests 5/5 (`tests.test_div_derivable`); leak audit
  `leak=False` (20/20 distinct normalised bodies per stratum, 100
  unique root causes, 100 unique template IDs, intra-goal max
  Jaccard 0.7297, digit-stripped 0.7714, cross-family max 0.4,
  shared root-cause 0, marker leaks 0, hard-code hits 0).

## P2-08 — build_delivery exact version-token match (PARTIAL → fixed)

The FIX-R6 filename check was a substring test
(`f"v{delivery_version}" in out.name`), so an output named
`RelayLint_R6_v1.5.10_Delivery.zip` passed a manifest stamped 1.5.1
(the reviewer demonstrated it: exit 0, ZIP created). `tools/build_delivery.py`
now extracts every version token from the filename
(`v(\d+\.\d+\.\d+)`) and requires every one to equal the manifest
`delivery_version` exactly; a filename with no version token also
fails. Regression tests in `repo/tests/test_build_delivery.py`:
manifest 1.5.1 + output `v1.5.10` → exit 2, no file written;
manifest 1.5.1 + output `v1.5.1` → exit 0, ZIP built and testzip
clean. Full `test_build_delivery`: 5/5.

## P2-06 — preregistration external timestamp (stays PARTIAL)

No new live run, so no timestamp can be back-filled; the Drive-first
process rule for future live runs stays in force. Nothing was
fabricated. This is the only P2 still PARTIAL.

## Gate and state

- `R2_GATE.json`: gate `R7-post-fix`, decision
  `fix_r7_complete_awaiting_new_review`, verdict `inconclusive`,
  `comparative_claims: unproven`,
  `live_evidence: complete_div_inconclusive`; P1-01 moved from
  "still open (second bypass)" to "fixed, awaiting re-review".
  R2/R3/R4/R5/R6 history intact. PASS scope, if granted by the next
  review round, is engineering fixes + offline acceptance + delivery
  integrity only — NOT confirmatory non-inferiority.
- `run-state.json`: new `FIX-R7` entry (7 checks, passed_local),
  `current_task_id: FIX-R7`, 41 tasks total.
- Full suite (isolated MCP venv): **245 tests, OK (skipped=1)** —
  243 before + 2 new `test_build_delivery` (P2-08). Acceptance
  runner exit 0, **31/31** (`required_failed=[]`). Report
  `repo/reports/gate-unittest-v1.5.2.txt`.

## Delivery v1.5.2

Validator-fix delivery, no new live run. Manifest regenerated
(`delivery_version` 1.5.2, preregistration/registry 1.5.0). ZIP built
with explicit `--out` (required since P2-08; exact version-token
check now in force). ZIP identity, file count and Drive upload
result: see `repo/reports/R7_DELIVERY.md` (Drive-side record,
written after the build). The ZIP contains `FINAL_REVIEW_R7.md`,
this file, the new negative-controls report
`div-negative-controls-v1.5.2.json`, the re-verification script,
and the regenerated review-only hidden tests.

## Still open

- Non-inferiority NOT established on the div pool (both comparisons
  inconclusive, lower bounds −0.060/−0.062 vs −0.05). The reviewer
  already narrowed the PASS scope to engineering fixes + offline
  acceptance + delivery integrity; a harder pool / larger n is only
  needed if Sam decides to pursue confirmatory non-inferiority.
- P2-06: no independent third-party pre-run timestamp for
  preregistration v1.5.0 (see above); the Drive-first process rule
  applies to every future live run.
- Negation handling is clause-level, not semantic (see Limitations):
  paraphrased retractions are missed; scope clarifications and
  "the fix is correct" phrasings can be false negatives.
- Cost unknown (no gpt-6-luna price); no cost claim of any kind.
- CI Windows/macOS failures are Sam's call (separate FIX-CI
  coordinator, running in parallel; FIX-R7 did not touch
  `src/relaylint/core.py`, `ci.yml`, `github-staging` or
  `GITHUB_UPLOAD.md`).
