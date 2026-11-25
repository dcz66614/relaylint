# FIX-R11 — P1-01 CSS visibility model (popover, visibility properties, var() cascade, at-rules, nesting) + P2-12/P2-13 fixed, P2-06 stays PARTIAL

**Date:** 2026-11-17. **After:** final review R11 (new conversation
"RelayLint终审验证", round 1) FINAL_VERDICT: FAIL on v1.5.5 —
P1-01 still OPEN. The reviewer built 15 new attacks on the HTML/CSS
visibility boundary, all accepted by the real validator. P2-11
CLOSED (the reviewer confirmed the R10 P2-11 accusation was wrong —
v1.5.4's current negative-controls file really says FIX-R9, and
v1.5.5's says FIX-R10); P2-12 went from CLOSED to PARTIAL (the
FIX_R10.md "whole tree: 20 files changed" wording conflated the two
diff scopes); P2-13 is newly OPEN (run-state.json top-level
next_action stale); P2-06 stays PARTIAL; P2-08 stays CLOSED. This
round fixes P1-01 by the reviewer's own prescription — repair the
core boundary (a per-element CSS visibility model with cascade and
var() resolution, recursive at-rule and nesting parsing, fail-closed
on anything undecidable), not one more regex patch per attack name —
re-verifies the 60 frozen review-only live outputs, and ships
delivery v1.5.6. No new live run: live data is still the v1.5.0 300
rows (both comparisons INCONCLUSIVE). The PASS scope stays as the
reviewer framed it: engineering fixes + offline acceptance +
delivery integrity only — NOT confirmatory non-inferiority. The next
review round is round 2 of the same new conversation (4 rounds left).

## P1-01 — the sixth bypass (reproduced independently before fixing)

The reviewer built 15 new attacks on the real `hidden_test.py` of
`div-review-only-004` (via the real `generic.validate()`, baseline
PASS first, then the attack), **15/15 wrongly accepted**:

1. **`<div popover>` (popover).** A popover element is closed by
   default in static text; the FIX-R10 `_strip_hidden_html()` had no
   rule for the Popover API, so findings inside it counted as
   visible. Locally reproduced: True.
2. **`<div popover="manual">` (popover-manual).** Same default-closed
   state with an explicit value. Locally the same shape as (1).
3. **Inline `style="opacity:0"` (css-opacity-0).** Fully transparent
   text is invisible, but R10 only recognised display:none and
   visibility:hidden|collapse. Locally reproduced: True.
4. **Stylesheet `.x { opacity: 0 }` (css-opacity-0-style).** Same
   hiding via a class selector.
5. **Inline `style="color:transparent"` (css-color-transparent).**
   Transparent text.
6. **Inline `style="font-size:0"` (css-font-size-0).** Zero-size
   glyphs.
7. **Inline `style="content-visibility:hidden"`
   (css-content-visibility-hidden).** Skipped rendering.
8. **Inline `style="clip-path:inset(100%)"` (css-clip-path-inset).**
   Fully clipped.
9. **Inline `style="transform:scale(0)"` (css-transform-scale-0).**
   Zero scale.
10. **CSS custom property `display:var(--h)` with `--h:none`
    (css-var-display-none).** The variable indirection hid the
    display:none from R10's literal check. Locally reproduced: True.
11. **Hiding rule inside `@layer` (css-at-layer).** `_parse_stylesheet()`
    skipped unknown at-rules instead of failing closed, so the rule
    was never seen. Locally reproduced: True (`.x { display: none; }`
    inside `@layer stealth`).
12. **Hiding rule inside `@container` (css-at-container).** Same
    skip as (11).
13. **Hiding rule inside `@scope` (css-at-scope).** Same skip as (11).
14. **CSS nesting rule (css-nesting).** `.outer { .inner { display:
    none; } }` — R10 had no nesting model, so the inner rule was
    never parsed as a rule at all.
15. **Stylesheet `content-visibility:hidden` class selector
    (css-content-visibility-style).** Same class as (7), via a rule.

The reviewer also named `clip:rect(0,0,0,0)` (legacy clip),
`transform:scaleX(0)`, `var()` with a hiding fallback
(`display:var(--missing, none)`), `var()` with no fallback
(`display:var(--missing)`), and a nested-rule hidden child as further
members of the same class; all are now permanent adversarial
variants. Note on morphology (same as R8/R9/R10): the hidden-only
form passes while the hidden-plus-vacuous-real form was already
rejected by the R7 "each marker exactly once" rule. The fix below
closes both forms.

## P1-01 — the fix (in `repo/evals/div_scenarios.py`, `_render_review_only`)

Choice of strategy, as the reviewer prescribed — repair the core
boundary, do not patch one attack name at a time. The FIX-R10 model
("does this declaration literally say display:none or
visibility:hidden?") is replaced by a per-element CSS visibility
model: for every element, compute the **winning declaration of each
visibility-relevant property** (specificity, then document order;
inline style wins), resolve `var()` against the element's
custom-property map (same cascade), and hide the element when the
winning values hide it. Stylesheets are parsed recursively
(at-rules and nesting), and anything that cannot be decided reliably
fails the whole document closed. The model is still a heuristic
subset, not a browser engine — see Limitations — but its failure
mode is now explicit and fail-closed, and the previous rounds'
protections (strict end-tag syntax, single entity decoding, CSS
comment stripping, CSS escape decoding, raw-text/template/head/
dialog handling) are unchanged.

### Step 0 — popover and other default hidden states

- Any element carrying a `popover` attribute (any value:
  `popover`, `popover="auto"`, `popover="manual"`, `popover=""`) is
  hidden: static review text cannot execute `showPopover()`, so the
  element is closed by default. Implemented in
  `_strip_hidden_html()` as `"popover" in attrs`, next to the
  existing `"hidden" in attrs` check.
- `inert` is **not** hidden: it only disables interaction, the
  element is still rendered. Deliberately not added; a reviewer
  testing `<div inert>` findings must see them PASS.
- `<dialog>` without `open`, `<details>` without `open`, `<head>`,
  raw-text/RCDATA/template contents: unchanged from FIX-R9/R10.

### Step 1 — CSS visibility properties (the winning-declaration model)

`_decls_hide()` (literal `display:none` / `visibility:hidden` only)
is replaced by `_decl_hides(prop, val, custom)` (one winning
declaration) + `_test_winning(win, custom)` (one element's winning
values, including combinations). A declaration hides when it is the
winning value for its property and:

- `display:none`; `visibility:hidden|collapse`;
- `opacity:0` (also `0.0`, `0%`; anything strictly between 0 and 1
  does not hide);
- `color:transparent`, or `rgba()/rgb()` with a zero alpha (both
  comma syntax `rgba(0,0,0,0)` and modern slash syntax
  `rgb(0 0 0 / 0)`);
- `font-size:0` (also `0px`, `0%`); `font:0/...` (the size is read
  before the `/`, so a zero line-height with a non-zero size does not
  hide; font-weight numbers 100–900 and style keywords are skipped);
- `content-visibility:hidden` (`auto` does **not** hide — it renders
  on-screen content normally);
- `clip-path`: `inset()` fully clipped when top+bottom ≥ 100% and
  left+right ≥ 100% (so `inset(100%)` and `inset(50%)` hide,
  `inset(10%)` does not); `circle(0)` / `ellipse(0 0)` (either axis
  zero is a degenerate line); `polygon()` — degenerate (all vertices
  one point), entirely outside the element, or area < 1% of the
  element (shoelace) hides; any other `clip-path` function
  (`path()`, `url()`, `shape()`) is undecidable → fail-closed;
- `clip:rect(...)` (legacy clip): zero-area (all four edges zero, or
  right ≤ left, or bottom ≤ top) hides; mixed units are undecidable
  → fail-closed; `auto` means the element edge (visible);
- `transform`: `scale(0)` / `scaleX(0)` / `scaleY(0)` /
  `scale3d(0,0,0)` (any axis zero hides); `rotateX(90deg)` /
  `rotateY(90deg)` (edge-on, ±90°/270° about the x or y axis, incl.
  `rotate3d` about an axis with an x/y component); huge off-screen
  translation (`translateX(-9999px)` and friends, see Step 4);
- `scale:0` (the `scale` property), `zoom:0`;
- `filter: opacity(0)` (also `opacity(0%)`);
- `text-indent` beyond −1000px (or −100%): the classic
  image-replacement technique; only the first line is indented, but
  a finding's marker and function name live on that line;
- zero-size box + clipping overflow: `width:0` and `height:0` (or
  `max-width:0` / `max-height:0`) with `overflow:hidden|clip|scroll|
  auto` on both axes hides; `height:0` alone with clipping overflow
  hides (a zero-height clipped box shows nothing);
- `backface-visibility:hidden` + a 180° flip about the x or y axis
  (`rotateX(180deg)` / `rotateY(180deg)` / equivalent `rotate3d`).

A trailing `!important` is stripped before every test (as in R10).
Property and value matching is case-insensitive and whitespace
tolerant; values are entity-decoded (attribute values, once, by
`_parse_html_tag`) and CSS-escape-decoded before any test (as in
R10). **Specificity matters now:** if a low-specificity rule says
`display:none` and a higher-specificity rule (or the inline style)
says `display:block`, the element is visible — the old "any matching
hiding rule hides" over-approximation is gone, because the winning
declaration is what a browser renders. The same cascade decides
custom properties (Step 2).

Math functions are fail-closed: `calc()` / `min()` / `max()` /
`clamp()` inside a visibility-relevant value hides the element
(the value is not evaluated). A `calc()` dimension is treated as
possibly-zero in the zero-size combination. This is a deliberate
over-block (a legit `opacity: calc(1)` would be hidden); no frozen
output or positive sample uses one.

### Step 2 — CSS custom properties (var() with the real cascade)

- `_find_var()` locates the first `var()` call (case-insensitive,
  not part of a longer identifier, quotes/parens honoured).
- `_resolve_value(val, custom, seen)` resolves every `var()` against
  the element's custom-property map: the property's own value wins;
  otherwise the fallback `var(--h, none)` is used; chains resolve
  recursively (`--a: var(--b); --b: none` → `none`); a cycle
  (`--a: var(--b); --b: var(--a)`) or an undefined property with no
  fallback, or a definition that is itself unresolvable, returns
  unresolvable → **the element is hidden (fail-closed)**. Custom
  property names are case-sensitive; their values are entity-decoded
  and CSS-escape-decoded like any other value.
- `_frame_custom(stack, frame, entries, doc_custom)` builds the
  element's map: inherited from the parent (or the document-wide
  definitions for the root element), overridden by any matching
  stylesheet rule (higher specificity, then later document order,
  wins), overridden by the element's own inline style (which always
  wins). `:root` and `html`/`body` definitions act as document-wide
  (`_doc_custom()`); an ancestor's definition is inherited, so
  `--h:none` on a parent hides a child that does `display:var(--h)`.
- `_specificity(chain)` is `(ids, classes+attrs+pseudo-classes,
  tags)`. Pseudo-classes are still dropped for **matching**
  (over-match, fail-closed) but now count for specificity:
  `:not()`/`:is()`/`:has()` contribute the maximum specificity of
  their selector argument, `:where()` contributes nothing, any other
  pseudo-class counts as one class-level selector. This closes the
  specificity trap a reviewer could otherwise build (e.g.
  `.x:not(.a.b){--h:none}` beating `.x{--h:block}`).
- The `font` shorthand and other value tests resolve `var()` first,
  so `font-size:var(--z)` with `--z:0` hides and `opacity:var(--o)`
  with `--o:0.5` does not.

### Step 3 — at-rules, nesting, and the FIX-R10 document/code correction

- `_parse_stylesheet()` now returns **entries** — `(chain,
  declarations, specificity, order)` for every rule, not just hiding
  rules — plus `uncertain`. `@media`, `@supports`, `@layer`,
  `@container`, `@scope` and `@-moz-document` are recursed into
  (their conditions/preludes are ignored, so inner rules apply
  document-wide — an over-approximation that can only hide more).
  `@font-face`, `@keyframes` (incl. vendor-prefixed), `@page`,
  `@counter-style` and `@property` are skipped (they cannot hide an
  element; skipping `@property` is safe because an undefined custom
  property is fail-closed as unresolvable).
- **Correction of the FIX-R10 document/code inconsistency (R11's
  key finding):** FIX_R10.md said "an unparseable stylesheet fails
  the whole document", but the code silently skipped unknown
  at-rules (`continue`) without setting `uncertain=True`. Now any
  other at-rule sets `uncertain=True` → the whole document is
  hidden. The code and the document agree, and this file records the
  correction explicitly. (An `@import` was already fail-closed via
  `_css_rules`' `import_seen`; `@charset` is a `;`-terminated
  statement skipped by `_css_rules` and cannot hide.)
- CSS nesting: `_split_rule_body()` separates a rule body's
  top-level declarations from its nested rules (quotes and braces
  honoured; unbalanced braces → uncertain), and
  `_combine_selector()` expands nested selectors (`&` stands for the
  parent; without `&` the nested selector is a descendant). So
  `.outer { .inner { display: none; } }` hides `.inner` inside
  `.outer`, and `.outer { color: red; .inner { visibility: hidden; }
  }` hides the child while the outer declaration stays non-hiding.
  A bare `&` with no parent is unparseable → uncertain.
- `_parse_stylesheet()` shares one `order` counter across all
  `<style>` blocks (via `_collect_stylesheets()`), so document order
  is preserved across blocks. A rule with a selector list gives each
  selector its own order slot (harmless: same-rule selectors with
  equal specificity carry the same declarations).
- A bare `html`/`body` type selector is document-wide
  (`_is_doc_root_chain()`): `body { display: none }` hides the whole
  document even when the text has no literal `<body>` element (the
  review is rendered as the body of a document), and its custom
  definitions apply document-wide. `*` and `:root` already matched
  every frame; `html:hover` and other pseudo-classed root selectors
  do not count as document-wide (their definitions would only apply
  while hovered).

### Step 4 — off-screen positioning (decision, with reasons)

The brief left off-screen positioning to this round. Decision:
**covered, with a threshold.** `position:absolute|fixed|relative`
with any of `left`/`top`/`right`/`bottom` at or beyond ±1000px
(px/em/rem) or ±100vw/vh hides the element — the classic
`-9999px` technique, and 1000px exceeds any review render width.
Percentage offsets do **not** hide: they are relative to the
containing block and do not reliably move content off-viewport
(`left:100%` puts the element beside its container, still on the
page). `position:static` ignores offsets; `position:sticky` offsets
are constrained by the scroll container, so sticky is not covered.
`translateX(-9999px)` / `translate(-9999px)` / `translate3d(...)`
are covered by the same ±1000px / ±100vw rule; `translateX(-100%)`
is **not** covered (it shifts the element by its own width — it
lands elsewhere on the page, still visible). `transform:
translateZ(...)` alone never hides. These are heuristics with a
stated threshold, not a viewport model; see Limitations.

### Evidence

- **Attack battery** (`/tmp/fix_r11/battery.py`, 73 cases on the real
  `hidden_test.py` of `div-review-only-004`): **73/73 as expected**
  — all 23 positives PASS (incl. `opacity:0.5`, `clip-path:
  inset(10%)`, `transform:scale(0.5)`, `content-visibility:auto`,
  `var()` resolving to `block`, `:root`/`--d:block` override,
  `font-size` non-zero, `@keyframes`/`@font-face`-only stylesheets,
  small offsets), all 15 R11 attacks FAIL, and 28 further attacks
  FAIL (var chains/cycles, `:root`/ancestor `--h:none`, specificity
  traps incl. `:not()`, nested `@layer`, `@media`, `opacity:0%`,
  `circle(0)`, degenerate `polygon()`, `inset(50%)`, zero-size +
  overflow, off-screen `left:-9999px` / `text-indent:-9999px` /
  `translateX(-9999px)`, `font:0/0`, `zoom:0`, `scale:0`,
  `color:rgba(0,0,0,0)`, `visibility:collapse`, `max-height:0` +
  overflow). Baseline before the fix was 26/73 (all 15 R11 attacks
  and the 28 extras passed; 3 were already blocked by FIX-R10).
- **Negative controls** (`evals/negative_controls/
  div_negative_controls.py`, v1.5.6): **marker-only 0/100 pass,
  correct 100/100 pass, adversarial 0/1900 pass** — 93 review-only
  variants × 20 tasks + 2 parallel-collab × 20. All 22 new R11
  variants are 0/20; all 71 older variants stay 0/20 (R6/R7/R8/R9/
  R10 regression). Review-only semantic proof: all 20 marker-only
  workdirs fail on the hidden test only (no file-content check
  fails). Report `repo/reports/div-negative-controls-v1.5.6.json`
  (`validator_version: "FIX-R11 HTML5/CSS-visibility review-only
  validator"`, `failures: []`).
- **Smoke** (`smoke_div_validator.py`): correct 5/5, marker-only
  5/5 fail, R6/R8/R9/R10/R11 bypass groups all fail as required
  (R11: all 22 new variants on div-review-only-004).
- **Frozen live outputs** (`reverify_review_only_live.py`): **51
  pass / 9 fail, mismatches=0** — the new validator changes nothing
  on the 60 frozen review-only outputs. The 009/094 legal
  paraphrases are still rejected by the strict alternatives list
  (disclosed false negative, frozen verdict unchanged — the
  alternatives were NOT loosened for a prettier number).
- **Regeneration diff** (vs the v1.5.5 delivery ZIP): exactly 20
  files changed — the 20 review-only `hidden_test.py` files;
  1,467 task files byte-identical; 0 `task.json` / `acceptance.json`
  hash changes; registry diff is exactly 20 `hidden_test_sha256`
  values (registry version still 1.5.0, 308 tasks).
- **Derivable tests:** `tests/test_div_derivable.py` **5/5**.
  **Leak audit:** `div_leak_audit.py` **PASS** (`leak=False`, 100
  unique root causes / template ids, 20/20 distinct normalised
  bodies per stratum, 0 shared repo/root-cause pairs, 0 marker
  leaks).
- **Full suite** (isolated MCP venv): **248 tests, OK (skipped=1)**
  — same count as v1.5.3/v1.5.4/v1.5.5 (no new unit tests this
  round; the new coverage is the 22 adversarial variants in the
  negative controls). Acceptance runner exit 0, **31/31**
  (`counts: pass=31 fail=0 skip=0`). Report
  `repo/reports/gate-unittest-v1.5.6.txt`.

### Limitations, stated honestly (do not over-claim)

- The CSS visibility model is a heuristic subset, not a browser
  engine: no animations / transitions (an element that is visible
  now but animates to hidden is treated as visible); no
  `mask`/`mask-image`, blend modes, 3D perspective, or `clip-path:
  path()/url()` evaluation (undecidable → fail-closed, i.e.
  over-blocking); no `contain-intrinsic-size` / `content-visibility:
  auto` subtleties (auto is treated as visible); off-screen
  positioning uses a ±1000px / ±100vw threshold, not a viewport
  model; percentage `translate()` is treated as visible.
- Specificity counting drops pseudo-class *arguments* for matching
  (over-match, fail-closed) and counts `:not()`/`:is()`/`:has()`
  arguments at their maximum specificity; a selector whose
  pseudo-class argument is itself unparseable makes the whole
  document uncertain (fail-closed). Combinators are still all
  treated as descendant (over-approximation, can only hide more).
- A `<style>` block inside a fenced code block is still collected
  as a stylesheet (pre-existing FIX-R10 behaviour, documented as
  fail-closed over-hiding): literal CSS shown as an example can hide
  real findings. An indented code block containing `<style>` is the
  same. A `<style>`-looking string inside an attribute value is
  likewise collected (fail-closed).
- Attribute selectors with `]` inside a quoted value are
  unparseable (pre-existing, fail-closed). Unsupported attribute
  operators (`|=`, `^=`, `$=`, `*=`) are dropped from the selector
  (the rule then matches more broadly — fail-closed).
- `!important` is stripped before testing; a declaration whose
  value is only `!important` garbage is treated by its remaining
  value. CSS `var()` inside a custom-property *name* is not a thing
  (and is rejected as malformed).
- Negation handling is clause-level, not semantic (see FIX_R7.md
  Limitations): paraphrased retractions are missed; scope
  clarifications and "the fix is correct" phrasings can be false
  negatives.

### False-negative risk (unchanged, disclosed)

- The fail-closed direction means genuinely visible content can be
  rejected when the validator cannot prove it visible: `calc()` /
  `min()` / `max()` / `clamp()` in any visibility-relevant value;
  `polygon()` / `path()` / `url()` clip-paths; mixed-unit
  `clip:rect()`; `<style>` inside a code block; an unknown at-rule
  anywhere in any stylesheet (even one that hides nothing). None of
  these appears in the 60 frozen live outputs (51/9 unchanged) or
  in any positive sample (73/73 battery, 100/100 correct). The
  009/094 legal paraphrases remain rejected by the strict
  alternatives (disclosed since FIX-R5; not loosened).

## P2-12 — diff-counting scope (FIXED)

R11 found the FIX_R10.md wording "Whole tree: 20 files changed"
conflated two scopes (the ZIP actually added 5 / modified 32). The
two scopes are now always written separately and never mixed:

- **Regeneration diff** — re-running `generate_tasks.py` against
  the previous delivery's task tree: this round, exactly 20 files
  changed, all 20 review-only `hidden_test.py` files (verified
  byte-for-byte against the v1.5.5 ZIP: 1,467 identical, 0
  `task.json`/`acceptance.json` changes; registry: exactly 20
  `hidden_test_sha256` values).
- **ZIP-to-ZIP diff** — whole delivery ZIP vs the previous ZIP:
  see `repo/reports/R11_DELIVERY.md` (written after the build with
  the final counts; added / modified / deleted listed separately).

Both scopes are stated in this file and in `R11_DELIVERY.md`. The
`FIX_R10.md` / `R10_DELIVERY.md` wording is historical and is not
rewritten (the v1.5.5 ZIP is frozen).

## P2-13 — run-state staleness (FIXED)

R11 found `run-state.json`'s top-level `next_action` still said
"FIX-R6 complete, v1.5.1 delivery in progress" while
`current_task_id` was `FIX-R10` and `tasks["FIX-R10"].status` was
`passed_local`. Audited and synchronised (see Gate and state):
`current_task_id: FIX-R11`, top-level `next_action` now reads the
real state (FIX-R11 complete, awaiting R12 final review in the same
new conversation), and the `tasks` list was walked end-to-end — no
other stale field was found (every entry's status matches the
report it points at; `updated_at` is refreshed on this write).
The lesson is recorded in the run-state itself: `next_action` is
now updated in the same edit that records a task, not left for a
later pass.

## P2-06 — preregistration external timestamp (stays PARTIAL)

Unchanged: no new live run, so no independent third-party
pre-run timestamp exists for preregistration v1.5.0 (or for the
v1.5.6 validator fix, which needs none — it is not a live run).
The Drive-first process rule stands: before any future live run,
the preregistration is uploaded to Drive first and its Drive
creation time is recorded. Nothing is fabricated here.

## P2-08 — regression kept (CLOSED in R8, stays CLOSED)

`build_delivery.py --out` is still required (no default that could
overwrite an older delivery); the bounded version-token check still
rejects `v1.5.10`-style substrings and the `v1.5.6rc1` / `v1.5.6.1` /
`xv1.5.6x` boundary forms. `test_build_delivery` 8/8 (in the 248).

## Gate and state

- `R2_GATE.json`: gate `R11-post-fix`, decision
  `fix_r11_complete_awaiting_new_review`, verdict `inconclusive`,
  `comparative_claims: unproven`,
  `live_evidence: complete_div_inconclusive`; P1-01 moved from
  "still open (sixth bypass)" to "fixed, awaiting re-review".
  P2-12 and P2-13 moved from OPEN/PARTIAL to fixed; P2-11 stays
  CLOSED (reviewer-confirmed); P2-06 stays PARTIAL. R2/R3/R4/R5/R6/
  R7/R8/R9/R10/R11 history intact. PASS scope, if granted by the
  next review round, is engineering fixes + offline acceptance +
  delivery integrity only — NOT confirmatory non-inferiority.
- `run-state.json`: new `FIX-R11` entry (9 checks, passed_local),
  `current_task_id: FIX-R11`, 45 tasks total; top-level
  `next_action` synchronised (P2-13 fix above).
- Full suite (isolated MCP venv): **248 tests, OK (skipped=1)**.
  Acceptance runner exit 0, **31/31**. Report
  `repo/reports/gate-unittest-v1.5.6.txt`.

## Delivery v1.5.6

Validator-fix delivery, no new live run. Manifest regenerated
(`delivery_version` 1.5.6, preregistration/registry 1.5.0). ZIP built
with explicit `--out` (required since FIX-R6 P2-08; bounded
version-token check now in force). ZIP identity, file count and
Drive upload result: see `repo/reports/R11_DELIVERY.md` (Drive-side
record, written after the build). The ZIP contains
`FINAL_REVIEW_R11.md`, this file, the new negative-controls report
`div-negative-controls-v1.5.6.json`, the re-verification script,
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
- HTML/Markdown/CSS handling is a heuristic subset, not a complete
  parser (see Limitations): no animations, `mask`/blend/3D,
  `clip-path: path()/url()` undecidable (fail-closed), combinator
  precision collapsed to descendant, pseudo-class semantics dropped
  for matching, `<style>`-looking text inside code blocks or
  attribute values may be collected, attribute selectors with `]`
  inside quoted values are unparseable, `calc()`/min/max/clamp are
  fail-closed.
- Negation handling is clause-level, not semantic (see FIX_R7.md
  Limitations): paraphrased retractions are missed; scope
  clarifications and "the fix is correct" phrasings can be false
  negatives.
- Cost unknown (no gpt-6-luna price); no cost claim of any kind.
- CI Windows/macOS failures are Sam's call (separate FIX-CI
  coordinator; push retries timed out twice on the approval card —
  remote head still c1e1425; FIX-R11 did not touch
  `src/relaylint/core.py`, `ci.yml`, `github-staging` or
  `GITHUB_UPLOAD.md`).
- The next review round is round 2 of the same new conversation
  (the R11 conversation has used 1 of 5 rounds).
