# FIX-R10 — P1-01 HTML5/CSS visibility boundary (strict end tags, entity decoding, stylesheet evaluation, fail-closed allowlist) + P2-11/P2-12 fixed, P2-06 stays PARTIAL

**Date:** 2026-11-17. **After:** final review R10 (new conversation, round 5 —
the LAST round of that conversation) FINAL_VERDICT: FAIL on v1.5.4 —
P1-01 still OPEN. The reviewer built a fifth bypass: ten new attacks on
the HTML/CSS visibility boundary. P2-08 stayed CLOSED; P2-11 and P2-12
were newly OPEN; P2-06 stays PARTIAL. This round fixes P1-01 by the
reviewer's own prescription — stop patching individual tags and repair
the core boundary, using a reliable HTML5-style parser with an explicit
CSS visibility policy, combined with a strict allowlist — re-verifies
the 60 frozen review-only live outputs, and ships delivery v1.5.5. No
new live run: live data is still the v1.5.0 300 rows (both comparisons
INCONCLUSIVE). The PASS scope stays as the reviewer framed it:
engineering fixes + offline acceptance + delivery integrity only — NOT
confirmatory non-inferiority. Per the factory rules the next review
round opens a NEW conversation (round 1 of 5).

## P1-01 — the fifth bypass (reproduced independently before fixing)

The reviewer found ten holes in the FIX-R9 HTML-visibility validator.
Four were reproduced locally against the REAL `hidden_test.py` of
`div-review-only-004` before any code was touched (attack battery
`/tmp/fix_r10/battery.py`, 59 cases — the R10 cases are now permanent
adversarial variants in `div_negative_controls.py`):

1. **Illegal close tag `</ div>` (fake-close-div).** A document whose
   ONLY findings sit inside `<div hidden>...</div>` with the close
   written `</ div>` passed: the R9 `_parse_html_tag()` skipped
   whitespace after `</`, so it popped the hidden div and the findings
   counted as visible. Locally the fake-close construction returned
   True.
2. **Illegal close tag `</ script>` (fake-close-script).** Same shape
   for a `<script>` raw-text element: the R9 raw-text close search
   used `</\s*name\s*>`, so `</ script>` ended the script and the
   findings counted. Locally returned True.
3. **Closed `<dialog>` (closed-dialog).** A document whose ONLY
   findings sit inside `<dialog>...</dialog>` (no `open` attribute)
   passed: a closed dialog is not displayed, but R9 had no rule for
   it. Locally returned True.
4. **Entity-encoded `display:none` (entity-display-none).** A document
   whose ONLY findings sit inside
   `<div style="display&#58;none">...</div>` passed: R9 never decoded
   HTML entities in attribute values, so the style did not read as
   hiding. Locally returned True.

The reviewer also listed six more passing attacks, all covered by the
same fix and now permanent adversarial variants: two CSS-comment
bypasses (`display:/**/none`, `visibility:/**/hidden`), two
`<style>`-stylesheet hides (class and id selectors), and two more
entity-encoded `display:none` forms (`display&colon;none`,
`display:n&#111;ne` — the entity splits the word `none` itself).
Note on morphology (same as R8/R9): the hidden-only form passes while
the hidden-plus-vacuous-real form was already rejected by the R7
"each marker exactly once" rule. The fix below closes both forms.

## P1-01 — the fix (in `repo/evals/div_scenarios.py`, `_render_review_only`)

Choice of strategy, as the reviewer prescribed — (a) **and** (b)
combined, with reasons written down:

- **(a) A reliable HTML5-style parser with an explicit CSS visibility
  policy.** Four rounds of regex patching (R6–R9) each closed the
  demonstrated bypass and each time the reviewer found a new one in
  the same boundary. The parser below models the HTML5 rules that
  matter for visibility (strict tag syntax, raw-text end tags,
  entity decoding, void vs non-void, self-closing) and the CSS rules
  that matter (comment stripping, escape decoding, stylesheet
  selectors). It is still a heuristic subset, not a complete HTML5
  parser — see Limitations — but its failure mode is now explicit:
  anything it cannot parse reliably falls through to (b).
- **(b) A strict allowlist: fail-closed on anything unparseable.**
  A document containing a malformed tag, an external stylesheet
  reference, an `@import`, or an unbalanced/uncertain stylesheet
  fails the whole document. This is the deliberate price of (a)'s
  incompleteness: the validator never again silently treats hidden
  text as visible. The false-negative cost is recorded below; the
  60 frozen live outputs and all positive samples still pass, so the
  price is currently zero on real data.

The generated hidden test now imports `html` (for `html.unescape`)
and returns `(clean, ok)` from `_strip_hidden_html`; the caller
asserts `ok` (`'unparseable HTML structure (fail-closed allowlist)'`).
The only other files touched are the negative-controls script, the
smoke script, the re-verification script's docstring, and the
generated hidden tests themselves (see Step 7).

### Step 0 — strict HTML end-tag syntax

- An end tag is `</` immediately followed by the tag name; no
  whitespace is allowed between `</` and the name, and none between
  `<` and the name for a start tag. `</ div>`, `</ script>`,
  `< /div>` are NOT tags: per HTML5 `</` + non-letter is a bogus
  comment (blanked through the next `>`, closes nothing, never pops
  the stack) and `<` + space is literal text.
- The same rule applies to raw-text end tags: `_find_raw_close`
  only accepts a well-formed `</name ...>` parsed by
  `_parse_html_tag`, so a fake close inside a script/style/pre
  leaves the raw text hidden to the real close (or to EOF).
- `</>` (empty end tag) is dropped per HTML5 and closes nothing.
- `<!...>` (doctype / bogus comment / CDATA) and `<?...?>`
  (processing instruction) are blanked through the next `>`.
- A `/` not immediately followed by `>` inside a tag is ignored
  (unexpected-solidus, per HTML5) and parsing continues.
- The self-closing flag on a non-void element is ignored per HTML5:
  `<div/>` stays open (R9 pushed nothing for it — a second
  same-family hole, now closed and covered by `html-selfclose-hidden`).

### Step 1 — HTML attribute entity decoding

- Attribute values are decoded with `html.unescape` **exactly
  once**, at parse time, mirroring browser attribute parsing:
  `display&#58;none`, `display&colon;none`, `display&#x3a;none` and
  `display:n&#111;ne` all decode to `display:none` / `none` and hide.
  Double-encoded `display&amp;#58;none` decodes once to the literal
  `&#58;`, which CSS treats as garbage — the element stays visible,
  exactly as a browser renders it (positive control
  `positive-double-encoded-entity` in the battery).
- No separate "undecodable" flag: after one decode, what remains is
  either literal text or a double encoding, and the browser treats
  both as literal. Entities are NOT decoded in attribute *names*
  (browsers do not decode them there): `<div hid&#100;en>` fails to
  parse as a tag and the document is fail-closed.
- `class` and `id` values are decoded the same way, so
  `class="ste&#97;lth"` matches a `.stealth` stylesheet rule.

### Step 2 — CSS visibility

- **Comments first:** `/* ... */` spans are stripped (multi-line;
  an unclosed comment swallows the rest, per CSS) before any style
  test, in both style attributes and stylesheets — closing
  `display:/**/none` and `visibility:/**/hidden`.
- **Escapes decoded:** CSS escape sequences are decoded (`\XX`
  1–6 hex digits + one optional whitespace, `\<newline>` line
  continuation, `\<char>` literal; invalid code points become
  U+FFFD), so `dis\70lay:none` hides and `.ste\61lth` matches.
- **Stylesheets evaluated:** every `<style>` element is collected
  in a pre-pass (`_collect_stylesheets`) and parsed
  (`_parse_stylesheet`): class (`.name`), id (`#name`), type and
  `*` selectors, attribute selectors (`[attr]`, `[attr=value]`,
  `[attr~=value]`), and descendant chains. Any element matched by a
  `display:none` / `visibility:hidden|collapse` rule is hidden,
  document-wide (a stylesheet's position does not matter).
- **Combinators:** all combinators (space, `>`, `+`, `~`) are
  treated as descendant — an over-approximation that can only hide
  more, never less.
- **Pseudo-classes dropped** (`:hover`, `:not(...)`, ...): the rule
  then applies always — also fail-closed. **Pseudo-elements**
  (`::before`, ...) are skipped: the rule hides the pseudo-element,
  not the element itself.
- **At-rules:** `@media` / `@supports` bodies are parsed as
  stylesheets (conditions ignored — rules inside apply);
  `@font-face` / `@keyframes` / `@page` bodies are not element
  rules and are skipped. An `@import` (statement or block) or
  unbalanced braces makes the stylesheet uncertain → the whole
  document is treated as hidden.
- **`@charset` fix:** a `;`-terminated at-rule statement must not
  swallow the rule after it. `_css_rules` now only treats `;` as a
  statement terminator when the text starts with `@`; in a
  qualified-rule prelude a `;` is part of the (invalid) prelude and
  the selector fails to parse (fail-closed). This was a real bug
  found by the battery during FIX-R10: `.ste&#97;lth{display:none}`
  was split on the entity's `;` and read as a `lth` type selector,
  so the attack PASSED (battery 58/59). Fixed, battery 59/59.

### Step 3 — other default hidden states

- `<dialog>` without `open` hides its subtree (the R10 attack);
  `<dialog open>` stays visible (positive control).
- `<head>` hides its subtree (findings inside `<head>` are not body
  text); `<template>` and `<noscript>` stay hidden as before.
- Raw-text elements, `hidden` attribute, `display:none` /
  `visibility:hidden|collapse` subtrees, `<details>` without `open`
  all unchanged from R9.

### Step 4 — strict allowlist (fail-closed)

Any of these fails the whole document (`ok=False`, or everything
hidden when the stylesheet is uncertain):

- a malformed tag: `_tag_like` says "looks like a tag" but
  `_parse_html_tag` cannot parse it (unclosed quote, `=` as the
  first attribute character, unterminated tag at EOF);
- `<link rel="stylesheet">`: visibility would depend on an external
  resource;
- an `@import`, unbalanced stylesheet braces, or an unparseable
  hiding selector (including an attribute selector with `]` inside
  a quoted value);
- an uncertain stylesheet: every element is treated as hidden, so
  no finding can be extracted.

Recorded false-negative cost: a document with a genuinely visible
finding plus one of the structures above is rejected. On the data
that exists this costs nothing — all 60 frozen outputs, all 100
correct controls, and all positive battery cases still pass. The
risk is confined to future pathological inputs, and it is the
cheaper side of the trade: the last four rounds proved the cost of
the other side (silent false positives) is a failed review round.

### Evidence

- **Attack battery (new, `/tmp/fix_r10/battery.py`): 59/59 as
  expected** — 12 positives PASS (correct reference, visible div,
  dialog open, details open, inline comment, inline code,
  `Hello <name>`, double-encoded entity, CSS pseudo-element,
  non-hiding rule, class/id no-match) and 47 attacks FAIL,
  including all 10 R10 attacks, the 6 extra stylesheet attacks
  (descendant, `@media`, attribute selector, entity selector,
  `@import`, `@charset`, unclosed brace), the self-closing /
  unclosed-tag / external-stylesheet / `<head>` cases, and spot
  regressions for R6/R7/R8/R9. One real bug found and fixed by the
  battery (the `_css_rules` `;` split above); the battery was
  re-run to 59/59 after the fix.
- **Negative controls
  (`repo/reports/div-negative-controls-v1.5.5.json`): marker-only
  0/100 pass, correct 100/100 pass, adversarial 0/1460 pass** —
  71 review-only variants × 20 tasks + 2 parallel-collab variants
  × 20 tasks. The 29 new FIX-R10 variants are each 0/20; all 42
  old review-only variants still 0/20; review-only semantic proof
  True (all 20 marker-only fail on the hidden test only).
- **Smoke script** (`smoke_div_validator.py`): correct 5/5,
  markers-only 5/5 fail, R6/R8/R9/R10 bypass groups all fail.
- **60 frozen review-only live outputs re-verified
  (`reverify_review_only_live.py`): pass=51 fail=9, mismatches=0**
  — identical to the frozen `pilot-v1.5.0.jsonl` verdicts. The one
  frozen output containing a `<` literal (div-review-only-044
  relaylint arm, `Hello <name>`) is unchanged.
- **Regeneration:** `generate_tasks.py` regenerated 308 tasks;
  exactly 20 files changed, all review-only `hidden_test.py`;
  `task.json` / `acceptance.json` hashes unchanged (verified
  against a pre-regeneration snapshot); registry entries changed:
  20, field changed only `hidden_test_sha256`.
- **Leak audit:** `leak=False`, 100 unique root causes / 100 unique
  template IDs, 20/20 distinct digit-normalised task.json and
  hidden_test.py bodies per stratum.
- **Derivability:** `tests.test_div_derivable` 5/5 OK.
- **Full suite (isolated MCP venv): 248 tests, OK (skipped=1)** —
  same count as v1.5.3/v1.5.4 (no new unit tests this round; the new
  coverage is the 29 adversarial variants). Acceptance runner exit
  0, **31/31** (`counts: pass=31 fail=0 skip=0`).
  Report `repo/reports/gate-unittest-v1.5.5.txt`.

### Limitations, stated honestly (do not over-claim)

- HTML handling is a heuristic subset, not a complete HTML5
  parser: it models strict end-tag syntax, single entity decoding
  of attribute values, CSS comment stripping, CSS escape decoding,
  and simple class/id/type/descendant selectors from `<style>`
  blocks. It does not model animations or `@keyframes` (an
  animation that ends `visibility:hidden` is not evaluated);
  sibling/child combinator precision is collapsed to descendant
  (over-hiding); pseudo-class semantics are dropped (over-hiding);
  a literal `<style ...>` inside an attribute value may be
  collected as a stylesheet (over-hiding); attribute selectors
  with `]` inside a quoted value are unparseable (fail-closed).
- Markdown handling is a heuristic subset, not a complete
  CommonMark parser (unchanged from R9): no setext headings,
  reference-style links, or list-item content indents beyond the
  4-column rule.
- Negation handling is clause-level keyword matching, not full
  semantic parsing (unchanged from R7): it cannot tell a
  retraction of the defect claim from a scope clarification that
  re-uses the same words.
- The allowlist may reject a structurally odd but genuinely
  visible finding (see Step 4 cost). No such case exists in the
  frozen data or the controls.

### False-negative risk (unchanged, disclosed)

- The 009/094 legitimate paraphrases are still rejected by the
  strict alternatives list — a disclosed false negative, frozen
 judgement unchanged; the alternatives were NOT widened to make the
  numbers look better.
- The new allowlist adds a second, small false-negative surface
  (Step 4). Both are the price of a validator that fails closed
  instead of passing hidden text.

## P2-11 — negative-controls version metadata (FIXED, with a correction)

The R10 verdict said the v1.5.4 negative-controls JSON still marked
`validator_version` as FIX-R8. That claim is **wrong on the JSON**:
the on-disk `reports/div-negative-controls-v1.5.4.json` and the copy
inside the v1.5.4 ZIP both read
`"FIX-R9 HTML-visibility review-only validator"` (verified item by
item with zipfile; the FIX-R8 string belongs to the v1.5.3 file:
v1.5.1→FIX-R6, v1.5.2→FIX-R7, v1.5.3→FIX-R8, v1.5.4→FIX-R9). The
real lag was the **script docstring header**, which still read
"v1.5.3 negative controls ... (FIX-R8, P1-01 + P2-05)". Both are
fixed in this round: the JSON now reads
`"FIX-R10 HTML5-visibility review-only validator"`, the script
header reads "v1.5.5 negative controls ... (FIX-R10, P1-01 +
P2-11)", the output file is `div-negative-controls-v1.5.5.json`,
and the re-verification script's docstring now says FIX-R10
(it said FIX-R6). The correction is recorded here rather than
silently agreeing with the verdict's wording.

## P2-12 — diff-counting scope (FIXED)

All diff statistics now state both scopes wherever they appear.
Regeneration in this round: **whole tree — 20 files changed, all
`evals/tasks/div/div-review-only-*/hidden_test.py`; div task tree —
20 changed (the same 20 files, no other div file touched)**.
`task.json` / `acceptance.json` hashes: 0 changed in either scope;
registry: 20 entries changed, field `hidden_test_sha256` only.
This file and `R10_DELIVERY.md` both carry the two-scope numbers.

## P2-08 — regression kept (CLOSED in R8, stays CLOSED)

`test_build_delivery` 8/8 still passes (inside the 248-test suite);
the bounded version-token check was not touched. `v1.5.2rc1`,
`v1.5.2.1` and `xv1.5.2x` still exit 2 with no file written.

## P2-06 — preregistration external timestamp (stays PARTIAL)

No new live run, so no timestamp can be back-filled; the Drive-first
process rule for future live runs stays in force. Nothing was
fabricated. This is the only P2 still PARTIAL.

## Gate and state

- `R2_GATE.json`: gate `R10-post-fix`, decision
  `fix_r10_complete_awaiting_new_review`, verdict `inconclusive`,
  `comparative_claims: unproven`,
  `live_evidence: complete_div_inconclusive`; P1-01 moved from
  "still open (fifth bypass)" to "fixed, awaiting re-review".
  P2-11 and P2-12 moved from OPEN to fixed (with the P2-11
  correction above); P2-06 stays PARTIAL. R2/R3/R4/R5/R6/R7/R8/R9
  history intact. PASS scope, if granted by the next review round,
  is engineering fixes + offline acceptance + delivery integrity
  only — NOT confirmatory non-inferiority.
- `run-state.json`: new `FIX-R10` entry (9 checks, passed_local),
  `current_task_id: FIX-R10`, 44 tasks total.
- Full suite (isolated MCP venv): **248 tests, OK (skipped=1)** —
  same count as v1.5.3/v1.5.4 (no new unit tests this round; the new
  coverage is the 29 adversarial variants in the negative controls).
  Acceptance runner exit 0, **31/31** (`counts: pass=31 fail=0
  skip=0`). Report `repo/reports/gate-unittest-v1.5.5.txt`.

## Delivery v1.5.5

Validator-fix delivery, no new live run. Manifest regenerated
(`delivery_version` 1.5.5, preregistration/registry 1.5.0). ZIP built
with explicit `--out` (required since FIX-R6 P2-08; bounded
version-token check now in force). ZIP identity, file count and
Drive upload result: see `repo/reports/R10_DELIVERY.md` (Drive-side
record, written after the build). The ZIP contains
`FINAL_REVIEW_R10.md`, this file, the new negative-controls report
`div-negative-controls-v1.5.5.json`, the re-verification script,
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
  parser (see Limitations): no animations / `@keyframes`, combinator
  precision collapsed to descendant, pseudo-class semantics dropped,
  `<style>`-looking text inside attribute values may be collected,
  attribute selectors with `]` inside quoted values are
  unparseable.
- Negation handling is clause-level, not semantic (see FIX_R7.md
  Limitations): paraphrased retractions are missed; scope
  clarifications and "the fix is correct" phrasings can be false
  negatives.
- Cost unknown (no gpt-6-luna price); no cost claim of any kind.
- CI Windows/macOS failures are Sam's call (separate FIX-CI
  coordinator; push retries timed out twice on the approval card —
  remote head still c1e1425; FIX-R10 did not touch
  `src/relaylint/core.py`, `ci.yml`, `github-staging` or
  `GITHUB_UPLOAD.md`).
- The next review round opens a NEW conversation per the factory
  rules (the R10 conversation used all 5 rounds).
