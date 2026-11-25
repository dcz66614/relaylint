# FIX-R9 — P1-01 HTML-visibility boundary (raw-text / hidden HTML subtrees) + P2-06 stays PARTIAL

**Date:** 2026-11-17. **After:** final review R9 (new conversation, round 4)
FINAL_VERDICT: FAIL on v1.5.3 — P1-01 still OPEN. The reviewer built a
fourth bypass (HTML raw-text / hidden elements); P2-08 was CLOSED this
round. This round fixes P1-01 by the reviewer's own prescription —
repair the core boundary, do not patch one HTML tag at a time —
re-verifies the 60 frozen review-only live outputs, and ships delivery
v1.5.4. No new live run: live data is still the v1.5.0 300 rows (both
comparisons INCONCLUSIVE). The reviewer already fixed the PASS scope
for the next round: engineering fixes + offline acceptance + delivery
integrity only — NOT confirmatory non-inferiority.

## P1-01 — the fourth bypass (reproduced independently before fixing)

The reviewer found a hole in the FIX-R8 Markdown-visibility validator:
R8 stripped HTML comments, but no other HTML content was parsed, so
the line-level parser treated text inside HTML raw-text / hidden
elements as ordinary Markdown lines. All three were reproduced locally
against the REAL `hidden_test.py` of `div-review-only-004` before any
code was touched (scripts `/tmp/rl-bypass3/script.md`,
`divhidden.md`, `style.md` — the cases are now permanent adversarial
variants in `div_negative_controls.py`):

1. **`<script>` raw-text injection.** A document whose ONLY findings
   sit inside `<script type="text/plain">...</script>` passed: the
   script content is never rendered as body text, but the validator
   counted it as formal findings. Locally the script-only
   construction returned True.
2. **`<div hidden>` injection.** A document whose ONLY findings sit
   inside `<div hidden>...</div>` passed: the hidden subtree is never
   rendered, but the validator counted it. Locally the hidden-only
   construction returned True.
3. **`<style>` raw-text injection.** Same shape inside
   `<style>...</style>`. Locally the style-only construction returned
   True.

The reviewer also listed `<pre>`, `<template>` and `display:none` as
passing attacks; all three are covered by the same fix and are
permanent adversarial variants below. Note on morphology (same as
R8): the hidden-only form passes while the hidden-plus-vacuous-real
form was already rejected by the R7 "each marker exactly once" rule
(the hidden markers duplicate the real ones). The fix below closes
both forms, and both forms are permanent adversarial variants
(`html-hidden-duplicate`).

## P1-01 — the fix (in `repo/evals/div_scenarios.py`, `_render_review_only`)

### Step 0 — HTML visibility model: a finding must come from visible body text

Before any parsing, the review text is passed through
`_strip_hidden_html()` (after `_strip_html_comments()`), a
span-precise scanner that blanks every HTML subtree a Markdown
reader cannot see, replacing hidden spans with spaces while keeping
every newline, so line numbers do not shift. Only the hidden spans
are removed; text between the tags of a visible element stays.

**What is hidden** (content, FINDING-n markers, function names,
defect words and evidence lines inside never count):

- raw-text elements: `script`, `style`, `pre`, `textarea`, `title`,
  `xmp`, `iframe`, `noembed`, `noframes`, `plaintext`, `noscript`
  (content is scanned only for the element's own close tag — nested
  `<...>` strings inside are literal text, not tags);
- RCDATA contents (`title`, `textarea` — handled by the same
  raw-text rule);
- `template` contents (inert; everything nested inside is hidden
  too);
- any element with a `hidden` attribute (presence alone hides it —
  per the HTML spec, `hidden=""` and `hidden="false"` hide just as
  `hidden` does);
- any element whose `style` attribute hides it: `display:none` or
  `visibility:hidden` / `visibility:collapse` (property and value
  matched case-insensitively, whitespace around `:` and `;`
  tolerated, `!important` and other trailing tokens ignored);
- `<details>` without an `open` attribute (with `open`, visible).

**Parsing rules** (a heuristic subset — see Limitations):

- hidden subtrees nest: a hidden element's children are hidden
  whatever they are, and visibility resumes only after the hidden
  element's matching close tag;
- tag names and attribute names are case-insensitive
  (`<DIV STYLE="DISPLAY:NONE">` hides); attribute values may be
  double-quoted, single-quoted or unquoted; tags may span lines
  (attributes on following lines); a `>` inside a quoted value does
  not end the tag;
- tag markup itself is never visible body text, so every `<...>`
  span is blanked — an attribute value can therefore never smuggle
  a finding in (a multi-line attribute value cannot contain a
  finding line either);
- void elements (`br`, `hr`, `img`, `input`, …) and self-closing
  tags (`<div hidden />`) have no content and hide nothing beyond
  their own markup;
- an unclosed hidden element hides to the end of the document
  (fail-closed); a stray close tag with no matching open element is
  ignored.

**What stays visible** (verified by hand against the new validator):

- a correct reference review (no HTML at all);
- a finding line with an inline HTML comment after its bullet
  (`- <!-- note --> FINDING-1: ...`) — comments are stripped first,
  the finding survives;
- findings inside a visible `<div>...</div>`;
- findings inside `<details open>...</details>`;
- findings with inline HTML (`- FINDING-1: see <code>total_granite</code> ...`)
  — only the tag markup is blanked, the words stay.

Evidence and IMPLEMENTED assertions run on the visible text, so an
evidence line hidden inside a `<script>` or `<div hidden>` does not
count either — the three R9 bypasses fail on the evidence assertion
as well as on finding extraction.

### Evidence

- All three R9 bypasses, run against the NEW generated
  `hidden_test.py` (`div-review-only-004`): `<script>` injection
  FAILs; `<div hidden>` injection FAILs; `<style>` injection FAILs
  (each in both morphologies: hidden-only and hidden-plus-vacuous-
  real). The correct reference still passes, as do the
  inline-comment, visible-`<div>` and `<details open>` controls
  above.
- Negative controls (`repo/evals/negative_controls/div_negative_controls.py`,
  report `repo/reports/div-negative-controls-v1.5.4.json`): marker-only
  **0 pass / 100 fail**; correct **100 pass / 0 fail**; adversarial
  **0 pass / 880 fail** — per variant: bypass 0/20, swapped 0/40
  (review-only 20 + parallel-collab 20), stuffed 0/20, negated 0/20,
  index-injection 0/20, toc-injection 0/20, references-injection
  0/20, codeblock 0/20, repeated 0/20, reversed 0/20, fake-heading
  0/20, postposed 0/20, question-negation 0/20, correctness 0/20,
  denial 0/20, html-comment 0/20, html-comment-single 0/20,
  html-comment-unclosed 0/20, html-comment-duplicate 0/20,
  indent-code 0/20, indent-code-tab 0/20,
  indent-code-continuation 0/20, indent-code-duplicate 0/20,
  mismatched-fence-backtick-tilde 0/20,
  mismatched-fence-tilde-backtick 0/20, short-fence-close 0/20,
  unclosed-fence 0/20, wrong-order 0/20, **and 15 new FIX-R9
  variants, each 0/20**: html-pre, html-script, html-style,
  html-template, html-textarea, html-hidden-div,
  html-display-none, html-visibility-hidden, html-hidden-nested,
  html-multiline-tag, html-attr-case, html-attr-whitespace,
  html-unclosed-hidden, html-details-closed, html-hidden-duplicate.
  All R6/R7/R8 adversarial variants still fail. Review-only
  semantic proof: all 20 marker-only workdirs fail on the hidden
  test only.
- Smoke script (`evals/negative_controls/smoke_div_validator.py`)
  extended: correct 5/5, markers-only 5/5, R6 bypass fails, the
  three R8 bypasses (html-comment, indent-code,
  mismatched-fence-tilde-backtick) all fail, and the three R9
  bypasses (html-script, html-hidden-div, html-style) all fail.
- 60 frozen review-only live outputs re-verified with the new
  validator (`evals/negative_controls/reverify_review_only_live.py`):
  **pass=51 fail=9, mismatches=0** — identical to the frozen
  `pilot-v1.5.0.jsonl` verdicts. Any single mismatch would have
  stopped the round; there was none. (One frozen output,
  `div-review-only-044` relaylint arm, contains the literal string
  `Hello <name>`: the new tag scanner blanks the `<name>` markup
  itself — a non-hidden, unclosed element — but the finding line
  keeps its function name and defect words, so its verdict is
  unchanged. That row is frozen FAIL under both the old and the new
  validator.)
- Regeneration (`python3 evals/generate_tasks.py`): 308 tasks,
  registry still v1.5.0; exactly **20 files changed, all review-only
  `hidden_test.py`**; `task.json` and `acceptance.json` hashes
  unchanged (0, verified against the v1.5.3 ZIP); registry entries
  changed: 20, field changed only `hidden_test_sha256`.
- Derivability tests 5/5 (`tests.test_div_derivable`); leak audit
  `leak=False` (20/20 distinct normalised bodies per stratum, 100
  unique root causes, 100 unique template IDs, intra-goal max
  Jaccard 0.7297, digit-stripped 0.7714, cross-family max 0.4,
  shared root-cause 0, marker leaks 0, hard-code hits 0).

### Limitations, stated honestly (do not over-claim)

HTML handling is a heuristic subset, not a complete HTML parser —
the hidden test says this in its own header comment. Concretely:

- The parser does not model HTML blocks vs inline HTML, entity
  decoding, or malformed-tag recovery beyond the fail-closed rules
  above. A `<` followed by a letter and a later `>` in ordinary
  prose (e.g. `x <name> y`) is read as a tag start; only its markup
  is blanked, and an unclosed non-hidden element hides nothing, so
  this cannot wrongly accept anything — but a pathological
  construction could blank visible words and over-reject. No frozen
  output is affected (see the `Hello <name>` note above).
- HTML hiding runs BEFORE fence detection (same ordering as the R8
  comment stripper), so a `<script>` or `<div hidden>` string
  inside a fenced code block would hide the rest of the document
  (over-strict: a visible finding after it would be rejected). That
  direction is fail-closed — it can only reject, never wrongly
  accept — and no frozen output contains such a construct.
- `<noscript>` is treated as hidden although its content renders
  when scripting is disabled; this is a deliberate fail-closed
  choice (its content is not reliably visible body text).
- A genuine finding that legitimately embeds a code example inside
  its paragraph is cut at the fence line (unchanged from FIX-R8):
  the function name and defect words on the marker line itself
  still count, so a normal finding with a code example passes.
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

## P2-08 — regression kept (CLOSED in R9, stays CLOSED)

`test_build_delivery` 8/8 still passes; the FIX-R8 bounded
version-token check was not touched. `v1.5.2rc1`, `v1.5.2.1` and
`xv1.5.2x` still exit 2 with no file written.

## P2-06 — preregistration external timestamp (stays PARTIAL)

No new live run, so no timestamp can be back-filled; the Drive-first
process rule for future live runs stays in force. Nothing was
fabricated. This is the only P2 still PARTIAL.

## Gate and state

- `R2_GATE.json`: gate `R9-post-fix`, decision
  `fix_r9_complete_awaiting_new_review`, verdict `inconclusive`,
  `comparative_claims: unproven`,
  `live_evidence: complete_div_inconclusive`; P1-01 moved from
  "still open (fourth bypass)" to "fixed, awaiting re-review".
  R2/R3/R4/R5/R6/R7/R8 history intact. PASS scope, if granted by
  the next review round, is engineering fixes + offline acceptance +
  delivery integrity only — NOT confirmatory non-inferiority.
- `run-state.json`: new `FIX-R9` entry (7 checks, passed_local),
  `current_task_id: FIX-R9`, 43 tasks total.
- Full suite (isolated MCP venv): **248 tests, OK (skipped=1)** —
  same count as v1.5.3 (no new unit tests this round; the new
  coverage is the 15 adversarial variants in the negative controls).
  Acceptance runner exit 0, **31/31** (`required_failed=[]`, 30
  pass + AC-27 skip for the unavailable MCP SDK). Report
  `repo/reports/gate-unittest-v1.5.4.txt`.

## Delivery v1.5.4

Validator-fix delivery, no new live run. Manifest regenerated
(`delivery_version` 1.5.4, preregistration/registry 1.5.0). ZIP built
with explicit `--out` (required since FIX-R6 P2-08; bounded
version-token check now in force). ZIP identity, file count and
Drive upload result: see `repo/reports/R9_DELIVERY.md` (Drive-side
record, written after the build). The ZIP contains
`FINAL_REVIEW_R9.md`, this file, the new negative-controls report
`div-negative-controls-v1.5.4.json`, the re-verification script,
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
- HTML/Markdown handling is a heuristic subset, not a complete
  parser (see Limitations): tag-in-prose blanking, HTML hiding
  before fence detection, `<noscript>` treated as hidden.
- Negation handling is clause-level, not semantic (see FIX_R7.md
  Limitations): paraphrased retractions are missed; scope
  clarifications and "the fix is correct" phrasings can be false
  negatives.
- Cost unknown (no gpt-6-luna price); no cost claim of any kind.
- CI Windows/macOS failures are Sam's call (separate FIX-CI
  coordinator; push retries timed out twice on the approval card —
  remote head still c1e1425; FIX-R9 did not touch
  `src/relaylint/core.py`, `ci.yml`, `github-staging` or
  `GITHUB_UPLOAD.md`).
- This is the LAST round of the current final-review conversation
  (round 5 of 5). If round 5 still FAILs, the next review round
  opens a NEW conversation per the factory rules.
