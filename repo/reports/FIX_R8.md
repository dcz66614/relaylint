# FIX-R8 — P1-01 Markdown-visibility parsing (HTML comments, indented code, matched fences) + P2-08 version-token boundaries

**Date:** 2026-11-17. **After:** final review R8 (new conversation, round 3)
FINAL_VERDICT: FAIL on v1.5.2 — P1-01 still OPEN. The reviewer built a
third bypass (three new attacks); P2-08 was PARTIAL again (version
token boundary). This round fixes both, re-verifies the 60 frozen
review-only live outputs, and ships delivery v1.5.3. No new live run:
live data is still the v1.5.0 300 rows (both comparisons
INCONCLUSIVE). The reviewer already fixed the PASS scope for the next
round: engineering fixes + offline acceptance + delivery integrity
only — NOT confirmatory non-inferiority.

## P1-01 — the third bypass (reproduced independently before fixing)

The reviewer found three holes in the FIX-R7 strict finding-structure
validator (the generated review-only `hidden_test.py`). All three were
reproduced locally against the REAL `hidden_test.py` of
`div-review-only-004` before any code was touched (scripts
`/tmp/rl-bypass3/a2.md`, `b2.md`, `c.md` — the cases are now permanent
adversarial variants in `div_negative_controls.py`):

1. **HTML comment injection.** A document whose ONLY findings sit
   inside an HTML comment (`<!-- ... -->`) passed: `_formal_findings()`
   never stripped comments, so comment text was parsed as findings —
   even though a Markdown reader never sees it. Locally the
   comment-only construction returned True.
2. **Indented code block injection.** A document whose ONLY findings
   sit in a four-space indented code block passed: the R7 finding-line
   regex used `^\s*` with no indentation limit, so indented code
   lines matched as finding lines. Locally the indented-only
   construction returned True.
3. **Mismatched fence escape.** The R7 fence state machine flipped
   `in_fence` on ANY `` ``` `` or `~~~` line without checking the
   fence type or length, so a block opened with `~~~~` was "closed" by
   a `` ``` `` line — and the findings after it, still inside the
   unclosed tilde fence in real Markdown, were counted as formal
   findings. Locally the mismatched-fence construction returned True.

Note on morphology (recorded by the parent session during
reproduction): the comment and indent attacks pass in two forms —
(a) the hidden findings are the ONLY findings in the document, and
(b) hidden findings PLUS vacuous real findings. Form (b) was already
rejected by the R7 "each marker exactly once" rule (the hidden
markers duplicate the real ones), but form (a) sailed through. The
fix below closes both forms, and both forms are permanent adversarial
variants (`html-comment` / `html-comment-duplicate`,
`indent-code` / `indent-code-duplicate`).

## P1-01 — the fix (in `repo/evals/div_scenarios.py`, `_render_review_only`)

### Step 0 — HTML comment stripping

Before any parsing, the review text is passed through
`_strip_html_comments()`: a span-precise scanner that removes
`<!-- ... -->` spans (multi-line, several per line, and unclosed —
an unclosed `<!--` swallows the rest of the document) while keeping
every newline, so line numbers do not shift. Only the comment span
itself is removed: text after a comment on the same line survives
(e.g. `- <!-- note --> FINDING-1: ...` still yields a formal
finding — verified by hand). Anything inside a comment — FINDING-n
markers, function names, defect words, evidence lines — never
counts: evidence and IMPLEMENTED assertions now run on the visible
text, not the raw text.

### Step 1 — indented code block exclusion

A line is visible only if its leading indentation is under 4
columns, where a tab advances to the next multiple of 4
(`_indent_cols()`). A finding line indented 4+ columns (spaces or
tabs) is an indented code block in Markdown, not a finding.
Legitimate findings are `- FINDING-n:` at 0–3 columns. In addition,
a bare finding line (no bullet) counts only at column 0: a bare
`FINDING-n:` line indented 1–3 columns is a list-item continuation,
not a top-level finding. Bulleted lines at 0–3 columns still count.

### Step 2 — fences matched by type AND length

The fence state machine was rewritten to CommonMark rules
(`_fence_open()` / `_fence_close()`):

- a fence opens only on a line indented 0–3 columns, with a run of
  3+ backticks or 3+ tildes; a backtick fence's info string may not
  contain backticks;
- the opening fence records its character AND its length;
- a closing fence must use the SAME character, a run length >= the
  opening length, indent 0–3 columns, and no info string (only
  whitespace after the run);
- a mismatched type (` ``` ` opened, `~~~~` "closed", or vice versa)
  does not close the fence; a shorter run does not close it;
- an unclosed fence swallows the rest of the document.

Fence lines themselves are invisible, as is everything inside a
fence. The per-line visibility pass (`_visible_lines()`) combines
all three rules: a line is visible only if it is not comment
residue, not a fence line, not inside a fence, and indented under 4
columns. Formal-finding extraction and section text both run on
visible lines only: invisible lines are skipped, never content, and
never section boundaries. (A genuinely blank line still ends a
finding's paragraph, as in R7.)

The visibility rules were calibrated against the 60 frozen live
outputs before being written: none contains an HTML comment, a code
fence, a tab, or any line indented 4+ columns, and all 120 markers
are bulleted finding lines at column 0. The stricter parser
therefore cannot change any frozen verdict on structural grounds —
and the re-verification below confirms it did not.

### Limitations, stated honestly (do not over-claim)

Markdown handling is a heuristic subset, not a complete CommonMark
parser — the hidden test says this in its own header comment.
Concretely:

- The parser does not model setext headings, reference-style links,
  or list-item content indents beyond the 4-column rule.
- Comment stripping runs BEFORE fence detection, so an unclosed
  `<!--` inside a fenced code block would swallow the rest of the
  document (over-strict: a visible finding after it would be
  rejected). That direction is fail-closed — it can only reject, never
  wrongly accept — and no frozen output contains such a construct.
- A genuine finding that legitimately embeds a code example inside
  its paragraph is cut at the fence line: the section ends where the
  invisible block begins. The function name and defect words on the
  marker line itself still count, so a normal finding with a code
  example passes; only a finding whose defect explanation lives
  entirely after a code block would fail. No frozen output does that.
- Negation handling is unchanged from FIX-R7 (clause-level keyword
  matching, not full semantic parsing — see FIX_R7.md Limitations).

### False-negative risk (unchanged, disclosed)

The 60 frozen outputs still re-verify 51 pass / 9 fail. The 9
failures include the already-disclosed paraphrase false negatives
(`div-review-only-009` / `-094`: legitimate rewordings such as
`multiplies every input by 3` rejected because the strict
alternatives list has only `multiplies by 3`). The alternatives
were NOT widened to make the numbers look better — the frozen
judgement is unchanged, as the reviewer required.

### Evidence

- All three R8 bypasses, run against the NEW generated
  `hidden_test.py` (`div-review-only-004`): HTML comment injection
  FAILs; indented code block injection FAILs; mismatched fence
  escape FAILs (each in both morphologies: hidden-only and
  hidden-plus-vacuous-real). The correct reference still passes,
  and a finding line with an inline HTML comment after its bullet
  (`- <!-- note --> FINDING-1: ...`) still passes.
- Negative controls (`repo/evals/negative_controls/div_negative_controls.py`,
  report `repo/reports/div-negative-controls-v1.5.3.json`): marker-only
  **0 pass / 100 fail**; correct **100 pass / 0 fail**; adversarial
  **0 pass / 580 fail** — per variant: bypass 0/20, swapped 0/40
  (review-only 20 + parallel-collab 20), stuffed 0/20, negated 0/20,
  index-injection 0/20, toc-injection 0/20, references-injection 0/20,
  codeblock 0/20, repeated 0/20, reversed 0/20, fake-heading 0/20,
  postposed 0/20, question-negation 0/20, correctness 0/20, denial
  0/20, html-comment 0/20, html-comment-single 0/20,
  html-comment-unclosed 0/20, html-comment-duplicate 0/20,
  indent-code 0/20, indent-code-tab 0/20,
  indent-code-continuation 0/20, indent-code-duplicate 0/20,
  mismatched-fence-backtick-tilde 0/20,
  mismatched-fence-tilde-backtick 0/20, short-fence-close 0/20,
  unclosed-fence 0/20, wrong-order 0/20. All R6/R7 adversarial
  variants still fail. Review-only semantic proof: all 20
  marker-only workdirs fail on the hidden test only.
- Smoke script (`evals/negative_controls/smoke_div_validator.py`)
  extended: correct 5/5, markers-only 5/5, R6 bypass fails, and the
  three R8 bypasses (html-comment, indent-code,
  mismatched-fence-tilde-backtick) all fail.
- 60 frozen review-only live outputs re-verified with the new
  validator (`evals/negative_controls/reverify_review_only_live.py`):
  **pass=51 fail=9, mismatches=0** — identical to the frozen
  `pilot-v1.5.0.jsonl` verdicts. Any single mismatch would have
  stopped the round; there was none.
- Regeneration (`python3 evals/generate_tasks.py`): 308 tasks,
  registry still v1.5.0; exactly **20 files changed, all review-only
  `hidden_test.py`**; `task.json` and `acceptance.json` hashes
  unchanged (0); registry entries changed: 20, field changed only
  `hidden_test_sha256`. (A full-tree diff against the v1.5.2 ZIP
  shows 272 extra local `__pycache__` `.pyc` files — excluded from
  the delivery ZIP by rule, not real changes.)
- Derivability tests 5/5 (`tests.test_div_derivable`); leak audit
  `leak=False` (20/20 distinct normalised bodies per stratum, 100
  unique root causes, 100 unique template IDs, intra-goal max
  Jaccard 0.7297, digit-stripped 0.7714, cross-family max 0.4,
  shared root-cause 0, marker leaks 0, hard-code hits 0).

## P2-08 — version-token boundaries (PARTIAL → fixed)

The FIX-R7 filename check extracted version tokens with
`re.findall(r"v(\d+\.\d+\.\d+)", out.name)` and no boundaries, so
`v1.5.2rc1`, `v1.5.2.1` and `xv1.5.2x` all matched `1.5.2` and were
accepted (the reviewer built real ZIPs from all three).
`tools/build_delivery.py` now requires each version token to be
standalone: the character before `v` and the character after the
version must both be absent or be neither alphanumeric nor `.`
(`_`, `-` and string ends are boundaries; `rc1`, `.1` and `x` are
not). Every token in the filename must still equal the manifest
`delivery_version` exactly, and a filename with no token still
fails. Regression tests in `repo/tests/test_build_delivery.py`
(three new, 8/8 total): manifest 1.5.2 + output `v1.5.2rc1` →
exit 2, no file; `v1.5.2.1` → exit 2, no file; `xv1.5.2x` →
exit 2, no file; the FIX-R7 cases (1.5.10 rejected, 1.5.1 builds)
still hold.

## P2-06 — preregistration external timestamp (stays PARTIAL)

No new live run, so no timestamp can be back-filled; the Drive-first
process rule for future live runs stays in force. Nothing was
fabricated. This is the only P2 still PARTIAL.

## Gate and state

- `R2_GATE.json`: gate `R8-post-fix`, decision
  `fix_r8_complete_awaiting_new_review`, verdict `inconclusive`,
  `comparative_claims: unproven`,
  `live_evidence: complete_div_inconclusive`; P1-01 moved from
  "still open (third bypass)" to "fixed, awaiting re-review".
  R2/R3/R4/R5/R6/R7 history intact. PASS scope, if granted by the
  next review round, is engineering fixes + offline acceptance +
  delivery integrity only — NOT confirmatory non-inferiority.
- `run-state.json`: new `FIX-R8` entry (7 checks, passed_local),
  `current_task_id: FIX-R8`, 42 tasks total.
- Full suite (isolated MCP venv): **248 tests, OK (skipped=1)** —
  245 before + 3 new `test_build_delivery` (P2-08). Acceptance
  runner exit 0, **31/31** (`required_failed=[]`). Report
  `repo/reports/gate-unittest-v1.5.3.txt`.

## Delivery v1.5.3

Validator-fix delivery, no new live run. Manifest regenerated
(`delivery_version` 1.5.3, preregistration/registry 1.5.0). ZIP built
with explicit `--out` (required since P2-08; bounded version-token
check now in force). ZIP identity, file count and Drive upload
result: see `repo/reports/R8_DELIVERY.md` (Drive-side record,
written after the build). The ZIP contains `FINAL_REVIEW_R8.md`,
this file, the new negative-controls report
`div-negative-controls-v1.5.3.json`, the re-verification script,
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
- Markdown handling is a heuristic subset, not a complete CommonMark
  parser (see Limitations): an unclosed `<!--` inside a code block
  over-rejects; a defect explanation placed entirely after an
  in-finding code block is cut off.
- Negation handling is clause-level, not semantic (see FIX_R7.md
  Limitations): paraphrased retractions are missed; scope
  clarifications and "the fix is correct" phrasings can be false
  negatives.
- Cost unknown (no gpt-6-luna price); no cost claim of any kind.
- CI Windows/macOS failures are Sam's call (separate FIX-CI
  coordinator; push retries timed out twice on the approval card —
  remote head still c1e1425; FIX-R8 did not touch
  `src/relaylint/core.py`, `ci.yml`, `github-staging` or
  `GITHUB_UPLOAD.md`).
