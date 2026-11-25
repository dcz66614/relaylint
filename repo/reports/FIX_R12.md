# FIX-R12 — P1-01 correct CSS cascade (!important), SVG presentation attributes + inheritance, HTML fallback content, transform matrices, text-fill/mask + Limitations audit; P2-06 stays PARTIAL, P2-08 stays CLOSED

**Date:** 2026-11-17. **After:** final review R12 (new conversation
"RelayLint终审验证", round 2) FINAL_VERDICT: FAIL on v1.5.6 —
P1-01 still OPEN. The reviewer built 12 new attacks on the HTML/CSS
visibility boundary, all accepted by the real validator, and framed
the next round explicitly: do not keep adding one CSS-property regex
per attack name — repair the complete boundary of how visibility is
computed, and the next round will verify whether unknown rendering
mechanisms really fail closed, not whether the known-attack list grew.
P2-12 and P2-13 stay CLOSED (reviewer-confirmed in R12); P2-11 stays
CLOSED; P2-08 stays CLOSED; P2-06 stays PARTIAL. This round fixes
P1-01 by that prescription — a correct CSS cascade with !important,
SVG presentation attributes with inheritance, HTML fallback content,
transform-matrix determinant collapse, text-fill and mask modelling,
and an audit of every Limitations claim against the code — re-verifies
the 60 frozen review-only live outputs, and ships delivery v1.5.7. No
new live run: live data is still the v1.5.0 300 rows (both comparisons
INCONCLUSIVE). The PASS scope stays as the reviewer framed it:
engineering fixes + offline acceptance + delivery integrity only —
NOT confirmatory non-inferiority. The next review round is round 3 of
the same new conversation (3 rounds left, 2 used).

## P1-01 — the seventh bypass (reproduced independently before fixing)

The reviewer built 12 new attacks on the real `hidden_test.py` of
`div-review-only-004` (via the real `generic.validate()`, baseline
PASS first, then the attack), **12/12 wrongly accepted**. The main
agent independently reproduced 4 of them before fixing
(`/tmp/fix_r12/repro.py`, all True on v1.5.6) and this round
reproduced all 12 on the old validator through the new battery
(88/124 on v1.5.6 — every new attack case passes there):

1. **Stylesheet `!important` beats a normal inline declaration
   (css-important-stylesheet).** `.stealth { opacity: 0 !important; }`
   plus inline `style="opacity:1"` — the browser's winning value is
   `opacity:0`, but FIX-R11's `_frame_hides()` let the inline style
   win unconditionally. Locally reproduced: True.
2. **`!important` custom property beats a normal inline custom
   property (css-important-var).** `.x { --h: none !important; }`
   plus inline `--h:block; display:var(--h)` — the variable resolves
   to `none` in a browser, but FIX-R11's `_frame_custom()` let the
   inline definition win unconditionally. Locally reproduced: True
   (same shape as (1), via `var()`).
3. **SVG `visibility="hidden"` (svg-visibility-hidden).**
   `<svg><g visibility="hidden">` — a presentation attribute, not a
   CSS rule or inline style; FIX-R11 never read it. Locally
   reproduced: True.
4. **SVG `opacity="0"` (svg-opacity-0).** Same class as (3).
5. **SVG `fill-opacity="0"` (svg-fill-opacity-0).** Same class as
   (3), on a `<text>` element.
6. **Canvas fallback content (html-canvas-fallback).** Findings
   inside `<canvas>` are fallback text, not rendered when the element
   is supported; FIX-R11 treated `<canvas>` as an ordinary container.
   Locally reproduced: True.
7. **Video fallback content (html-video-fallback).** Same class as
   (6).
8. **Audio fallback content (html-audio-fallback).** Same class as
   (6).
9. **`transform:matrix(0,0,0,0,0,0)` (css-matrix-zero).** A zero
   determinant collapses the element to zero area; FIX-R11's
   `_transform_hides()` had no `matrix`/`matrix3d` branch at all.
   Locally reproduced: True.
10. **`transform:matrix3d(...)` all zero (css-matrix3d-zero).** Same
    class as (9), 16 values.
11. **`-webkit-text-fill-color:transparent`
    (css-webkit-text-fill-transparent).** Transparent glyph fill;
    FIX-R11 had no text-fill property.
12. **`mask-image:linear-gradient(transparent,transparent)`
    (css-mask-image-transparent).** A fully transparent mask hides
    the text; FIX-R11 had no mask property. (The reviewer also named
    a `url()` mask, which cannot be judged at all — fail-closed.)

The reviewer also named, as members of the same classes, SVG
`stroke-opacity="0"`, `<object>` fallback, a singular (zero
determinant, non-zero) matrix, and an unparseable matrix; all are now
permanent adversarial variants. Note on morphology (same as
R8/R9/R10/R11): the hidden-only form passes while the
hidden-plus-vacuous-real form was already rejected by the R7 "each
marker exactly once" rule. The fix below closes both forms.

## P1-01 — the fix (in `repo/evals/div_scenarios.py`, `_render_review_only`)

Choice of strategy, as the reviewer prescribed — repair the complete
boundary of how visibility is computed, not one more property at a
time. The FIX-R11 model ("the winning declaration of each property,
specificity then document order, inline style wins") is replaced by a
model that follows the real CSS cascade and the real rendering rules
for the mechanisms it covers, and fails the whole document closed on
any mechanism it cannot judge. The model is still a heuristic subset,
not a browser engine — see Limitations — but its failure direction is
now documented per mechanism, and every Limitations claim from
FIX_R11.md was re-audited against the code (Step 5).

### Step 0 — correct CSS cascade (!important)

Every candidate declaration now carries a four-part cascade key
`(important, inline, specificity, order)`, compared in that order:
an `!important` declaration beats any normal declaration whatever
its source; among declarations with the same importance, an inline
style beats any stylesheet rule; among stylesheet rules, higher
specificity wins, then later document order. Concretely:

- `_frame_hides()`: stylesheet candidates keyed
  `(is_important, 0, spec, order)`; inline candidates keyed
  `(is_important, 1, (0, 0, 0), j)` with `j` the position inside the
  inline block. A normal inline `opacity:1` still beats a normal
  stylesheet `opacity:0` (positive sample
  `positive-important-inline-normal` PASSes), but a stylesheet
  `opacity:0!important` now beats it (attack
  `attack-important-stylesheet` FAILs); an inline `!important` still
  beats a stylesheet `!important` (positive
  `positive-important-inline-wins` PASSes — the direction was not
  written backwards).
- `_custom_defs()` now returns `{name: (raw value, important)}`,
  winning within one block by (!important, then last); `_doc_custom()`
  and `_frame_custom()` use the same four-part key, so an `!important`
  custom property beats a normal inline custom property
  (`attack-important-var` and `attack-important-var-chain` FAIL).
  Importance is compared only between declarations that apply to the
  same element: an applicable declaration on the element itself still
  beats an inherited value, whatever its importance on the ancestor
  (documented in `_frame_custom()` — this is real CSS, not a
  shortcut).
- `_decls_hide()` (single-block helper, no callers — see below) uses
  the same rule within one block.
- `_clean_val()` still strips a trailing `!important` before the
  value is tested; the flag is a cascade key, not part of the value.
  `_is_important()` is the single place that detects it
  (case-insensitive, whitespace tolerated).

### Step 1 — SVG presentation attributes, with inheritance

- `_PRES_ATTRS` maps the presentation attributes `visibility`,
  `opacity`, `fill-opacity`, `stroke-opacity`, `display`, `color`,
  `fill` to the CSS property they set. They apply only to an `<svg>`
  element or an element inside one (`_is_svg_element()`); the same
  attribute name on a plain HTML element is not a presentation
  attribute and is ignored. They seed the lowest cascade priority
  (key `(0, 0, (-1, -1, -1), -1)`): any author rule — stylesheet or
  inline — beats them.
- `_decl_hides()` gains cases for `fill-opacity` / `stroke-opacity`
  (zero, plain or `%`, hides) and `fill` (`fill="none"` does **not**
  hide, by an explicit task decision — the fill being absent is not,
  by itself, invisibility; a fully transparent fill does hide; a
  paint server `url()` cannot be judged and fails closed).
  `color` now uses the shared `_color_fully_transparent()` helper
  (keyword `transparent`, zero-alpha `rgba()`/`hsla()`, zero-alpha
  hex; `currentcolor` is not provably transparent).
- Visibility-family properties now inherit
  (`_INHERITED_HIDE_PROPS` = `visibility`, `fill-opacity`,
  `stroke-opacity`, `color`, `fill`): the effective value is the
  element's own winning declaration, else the parent's effective
  value, else the document root's. A child may override an inherited
  hidden value with an explicit visible one — `visibility:visible`
  on a child of a `visibility:hidden` parent is visible again
  (positive `positive-svg-inherit-visible` PASSes; attack
  `attack-svg-nested-inherit` FAILs). The inherited values are
  recorded on each frame (`frame["inh"]` / `frame["inh_hidden"]`)
  and consulted by the text-hiding test
  (`_cur_inh_hidden()`); only the non-inherited winning declarations
  decide a frame's own hard hiding. The document-root rules feed
  `root_inh` / `root_hard` separately, so a root `visibility:hidden`
  hides top-level text but is still overridable by a descendant.
- Unsupported SVG structures hide their subtree, not the whole
  document (`_SVG_UNSUPPORTED`: `foreignObject`, `use`, `animate`,
  `animateMotion`, `animateTransform`, `set`, `mpath`, plus the
  definition elements `defs`, `symbol`, `marker`, `pattern`,
  `clipPath`, `mask`, `desc`, `metadata` — their content is never
  plain visible body text). This is a deliberate local fail-closed:
  the construct is localised, and hiding it cannot make a hidden
  finding look visible. The choice and its reason are written in the
  code.

### Step 2 — HTML fallback content

`<canvas>`, `<video>`, `<audio>` and `<object>` fallback content is
hidden: in a modern browser the fallback is not rendered when the
element is supported. `<iframe>`, `<noscript>`, `<template>`,
`<details>`, `<dialog>` keep their existing handling. The frame's
`hidden` flag hides the whole subtree, so nested elements inside a
fallback are hidden too.

### Step 3 — CSS transform matrices

- `_matrix_det(args, n)` computes the determinant of `matrix()` (2x2,
  6 values, `ad - bc`) and of the upper-left 3x3 of `matrix3d()` (16
  values; the determinant is the same transposed, so the CSS
  column-major layout does not matter for the zero test). A zero
  determinant — including a singular non-zero matrix such as
  `matrix(1,1,1,1,0,0)` — collapses the element to zero area and
  hides it. An unparseable matrix (wrong argument count, a
  non-number, a unit-bearing value) returns `None` and fails closed.
- `_transform_hides()` now also handles `skew`/`skewX`/`skewY` (an
  angle near ±90° collapses the element; an unparseable angle fails
  closed) and fails closed on any transform function it does not
  know (`transform:foo(1)` hides — an unknown rendering mechanism
  must not be trusted visible). Explicitly known-harmless functions
  are `rotate`/`rotateZ` (a plain 2D rotation keeps the front face
  towards the viewer), `translateZ`, `scaleZ`, `perspective()` alone.
  `transform: none` / `inherit` / `initial` / `unset` are visible:
  for `inherit`, the parent's transform already gates the parent
  frame, so the child adds nothing beyond it (documented in the
  code).
- `_flip_180()` gains the `matrix3d` 180° cases: a rotation about the
  x axis is `diag(1,-1,-1)`, about the y axis `diag(-1,1,-1)`. A 2D
  `matrix()` can never turn the back face towards the viewer, so it
  is not a flip. (`backface-visibility:hidden` + the x-axis matrix3d
  rotation is a permanent battery case,
  `attack-backface-matrix3d-180`.)

### Step 4 — text fill colour and masks

- `-webkit-text-fill-color` / `text-fill-color`: a fully transparent
  fill hides the glyphs (`_color_fully_transparent()`). A
  `-webkit-text-stroke` does not rescue it — the stroke/colour
  combination cannot be judged here, so a transparent fill is treated
  as hiding (documented in the code).
- `mask` / `mask-image` (`_mask_hides()`): `none` is visible; a
  `url()` image cannot be judged and fails closed; a gradient hides
  only when every stop is fully transparent; any stop that is opaque
  shows content (visible); any stop that cannot be judged
  (`currentcolor`, `color-mix()`, a stop with no recognisable colour)
  fails closed. Gradient parsing is heuristic
  (`_gradient_stops()` / `_is_gradient_direction()` drop a leading
  direction/shape segment such as `to right`, `45deg`, `circle at
  center`); a gradient that cannot be parsed fails closed. Multiple
  mask layers are handled per layer: one opaque layer shows content,
  one undecidable layer fails closed.
- `mask-mode` / `mask-composite` and the other mask longhands are not
  modelled separately: any `mask` value whose image cannot be judged
  fails closed through the same path.

### Step 5 — Limitations audit (FIX_R11.md vs the code, item by item)

Every FIX_R11.md Limitations claim was re-checked against the new
code. Three claims were **false** and are corrected here (the R12
reviewer had already caught two of them as the decisive defect):

- "`no mask/mask-image` ... (undecidable → fail-closed)" — **FALSE
  now.** Mask/mask-image are modelled (Step 4): a fully transparent
  gradient hides; a `url()` mask fails closed. Blend modes are still
  unmodelled (a blend mode alone does not hide text by itself in the
  model — disclosed, not claimed).
- "`3D perspective` ... (undecidable → fail-closed)" — **FALSE as
  stated.** `matrix()`/`matrix3d()` are now evaluated (determinant
  zero → hide; unparseable → fail-closed); `perspective()` alone
  correctly does not hide; `rotate3d` 90°/180° about an x/y axis is
  modelled; other 3D combinations are not modelled and fail closed
  only through the unknown-function path.
- "`!important` is stripped before testing" — **FALSE as a cascade
  claim now.** `!important` is still stripped from the *value* before
  testing, but it now participates in the cascade (Step 0). A
  declaration whose value is only `!important` garbage is still
  treated by its remaining value.

Claims verified **true** and unchanged: no animations/transitions;
`clip-path: path()/url()` undecidable → fail-closed; no
`contain-intrinsic-size` / `content-visibility:auto` subtleties
(`auto` treated as visible); off-screen positioning uses the
±1000px / ±100vw threshold, not a viewport model; percentage
`translate()` treated as visible; specificity counting drops
pseudo-class arguments for matching and counts `:not()`/`:is()`/
`:has()` at maximum specificity, with an unparseable pseudo-class
argument making the document uncertain; combinators all treated as
descendant; `<style>` inside a fenced/indented code block (or inside
an attribute value) is still collected as a stylesheet (fail-closed
over-hiding); attribute selectors with `]` inside a quoted value are
unparseable; unsupported attribute operators are dropped (the rule
then matches more broadly — fail-closed); `var()` inside a
custom-property name is rejected as malformed; negation handling is
clause-level, not semantic.

New limitations disclosed by this round:

- `font-size` is treated as hard per-element hiding although it also
  inherits in CSS — an over-approximation: a child with an explicit
  font-size inside a `font-size:0` parent is hidden by this model.
  (Only the five visibility-family properties in
  `_INHERITED_HIDE_PROPS` inherit.)
- `_frame_hides()` is now always called for every frame (not
  short-circuited by the earlier hidden conditions), because it
  records `frame["custom"]` / `["inh"]` / `["inh_hidden"]`, which
  descendants need even when the frame is already hidden. The frame
  dict also initialises `"inh": {}` and `"inh_hidden": False` as a
  safety net.
- `_decls_hide()` / `_style_hidden()` still have no callers in the
  generated tests or validators; they are kept consistent with the
  new cascade (importance-aware within one block) rather than
  removed, so a future caller does not inherit the old rule.
- Mask gradient parsing is heuristic (see Step 4); a direction
  segment misread as a stop fails closed (hide), never the reverse.
- The matrix3d backface-flip detection covers only the two exact
  diagonal patterns (`diag(1,-1,-1)`, `diag(-1,1,-1)`); a general
  3D rotation composed from other matrices is not recognised as a
  flip (it is still caught when its determinant is zero, and by the
  unknown-function path only if it uses an unmodelled function).

### Evidence

- **Reproduction (old validator, real hidden test
  `div-review-only-004`):** all 12 R12 attacks returned True on
  v1.5.6 (4 reproduced by the main agent before dispatch —
  stylesheet `!important`, SVG `visibility:hidden`, `matrix(0,...)`,
  `<canvas>` fallback — and all 12 through the battery baseline
  below). On the new validator all 12 return False
  (`/tmp/fix_r12/repro.py` re-run after regeneration).
- **Attack battery (`/tmp/fix_r12/battery.py`): 124/124 as expected**
  (35 positives PASS — including the 12 new FIX-R12 positives:
  inline `!important` beating stylesheet `!important`, normal inline
  beating normal stylesheet, SVG visible-override inheritance,
  `fill="none"`, visible SVG, `mask-image:none`, opaque and partial
  masks, identity/non-zero-determinant matrices, `rotate(45deg)`,
  `fill-opacity="1"` — and 89 attacks FAIL: the 19 R12 attacks, 20
  further R12 attacks, and all 50 R6/R7/R8/R9/R10/R11 attacks).
  Baseline on the v1.5.6 hidden test: **88/124** (every new attack
  case passes there; the 3 extras already caught by v1.5.6 are
  stylesheet visibility/opacity rules and the `var()` chain).
- **Negative controls
  (`repo/reports/div-negative-controls-v1.5.7.json`, validator_version
  FIX-R12): marker-only 0/100 pass, correct 100/100 pass,
  adversarial 0/2280 pass** (112 review-only variants × 20 + 2
  parallel-collab × 20; 19 new FIX-R12 variants, each 0/20; all 93
  old review-only variants still 0/20). Review-only semantic proof:
  all 20 marker-only workdirs fail on the hidden test only.
- **Smoke (`smoke_div_validator.py`):** correct 5/5, markers-only
  5/5 fail, R6/R8/R9/R10/R11 bypass groups all fail, and the new R12
  group (all 19 variants) all fail.
- **Frozen live outputs (`reverify_review_only_live.py`): 51
  pass / 9 fail, mismatches=0** — the new validator changes nothing
  on the 60 frozen review-only outputs. The 009/094 legal
  paraphrases are still rejected by the strict alternatives list
  (disclosed false negative, frozen verdict unchanged — the
  alternatives were NOT loosened for a prettier number).
- **Regeneration diff** (vs the v1.5.6 delivery ZIP): exactly 20
  files changed — the 20 review-only `hidden_test.py` files;
  1,467 task files byte-identical (308 tasks); 0 `task.json` /
  `acceptance.json` hash changes (616 files checked); registry diff
  is exactly 20 `hidden_test_sha256` values (registry version still
  1.5.0, 308 tasks).
- **Derivable tests:** `tests/test_div_derivable.py` **5/5**.
  **Leak audit:** `div_leak_audit.py` **PASS** (`leak=False`, 100
  unique root causes / template ids, 20/20 distinct normalised
  bodies per stratum, 0 shared repo/root-cause pairs, 0 marker
  leaks).
- **Full suite** (isolated MCP venv): **248 tests, OK (skipped=1)**
  — same count as v1.5.3/v1.5.4/v1.5.5/v1.5.6 (no new unit tests this
  round; the new coverage is the 19 adversarial variants in the
  negative controls, the 19-variant smoke group, and the 124-case
  battery). Acceptance runner exit 0, **31/31** (under the isolated
  venv interpreter; under the system interpreter AC-27 skips as
  blocked_external — MCP SDK unavailable there — 30 pass / 1 skip /
  0 fail, same shape as the R12 reviewer's environment). Report
  `repo/reports/gate-unittest-v1.5.7.txt`.

### Limitations, stated honestly (do not over-claim)

- The CSS visibility model is a heuristic subset, not a browser
  engine: no animations / transitions (an element that is visible
  now but animates to hidden is treated as visible); no blend modes;
  no `clip-path: path()/url()` evaluation (undecidable →
  fail-closed, i.e. over-blocking); `perspective()` alone does not
  hide (correct per CSS); no `contain-intrinsic-size` /
  `content-visibility: auto` subtleties (auto is treated as
  visible); off-screen positioning uses a ±1000px / ±100vw
  threshold, not a viewport model; percentage `translate()` is
  treated as visible. Mask/mask-image and matrix()/matrix3d() are
  now modelled (Step 4 / Step 3); unknown transform functions,
  unparseable matrices, `url()` masks and `currentcolor` mask stops
  fail closed.
- `font-size` is treated as hard per-element hiding although it also
  inherits in CSS (see Step 5). SVG presentation attributes apply
  only inside `<svg>`; `fill="none"` deliberately does not hide.
  Unsupported SVG structures hide their subtree (local fail-closed),
  not the whole document.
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
- `!important` now participates in the cascade (Step 0); it is still
  stripped from the *value* before testing. CSS `var()` inside a
  custom-property *name* is not a thing (and is rejected as
  malformed).
- Negation handling is clause-level, not semantic (see FIX_R7.md
  Limitations): paraphrased retractions are missed; scope
  clarifications and "the fix is correct" phrasings can be false
  negatives.

### False-negative risk (updated, disclosed)

- The fail-closed direction means genuinely visible content can be
  rejected when the validator cannot prove it visible: `calc()` /
  `min()` / `max()` / `clamp()` in any visibility-relevant value;
  `polygon()` / `path()` / `url()` clip-paths; mixed-unit
  `clip:rect()`; `<style>` inside a code block; an unknown at-rule
  anywhere in any stylesheet (even one that hides nothing); an
  unknown transform function; an unparseable `matrix()` /
  `matrix3d()`; a `url()` or otherwise undecidable mask image; a
  `currentcolor` mask stop; `font-size:0` on an ancestor (see above).
  None of these appears in the 60 frozen live outputs (51/9
  unchanged) or in any positive sample (124/124 battery, 100/100
  correct). The 009/094 legal paraphrases remain rejected by the
  strict alternatives (disclosed since FIX-R5; not loosened).

## P2-06 — preregistration external timestamp (stays PARTIAL)

Unchanged: no new live run, so no independent third-party
pre-run timestamp exists for preregistration v1.5.0 (or for the
v1.5.7 validator fix, which needs none — it is not a live run).
The Drive-first process rule stands: before any future live run,
the preregistration is uploaded to Drive first and its Drive
creation time is recorded. Nothing is fabricated here.

## P2-08 — regression kept (CLOSED in R8, stays CLOSED)

`build_delivery.py --out` is still required (no default that could
overwrite an older delivery); the bounded version-token check still
rejects `v1.5.10`-style substrings and the `v1.5.6rc1` / `v1.5.6.1` /
`xv1.5.6x` boundary names (test_build_delivery 8/8, unchanged).

## Gate and state

- `R2_GATE.json`: gate `R12-post-fix`, decision
  `fix_r12_complete_awaiting_new_review`, verdict `inconclusive`,
  `comparative_claims: unproven`,
  `live_evidence: complete_div_inconclusive`; P1-01 moved from
  "still open (seventh bypass)" to "fixed, awaiting re-review".
  P2-12 and P2-13 stay CLOSED; P2-11 stays CLOSED; P2-06 stays
  PARTIAL. R2/R3/R4/R5/R6/R7/R8/R9/R10/R11/R12 history intact. PASS
  scope, if granted by the next review round, is engineering fixes +
  offline acceptance + delivery integrity only — NOT confirmatory
  non-inferiority.
- `run-state.json`: new `FIX-R12` entry (passed_local),
  `current_task_id: FIX-R12`; top-level `next_action` synchronised
  (P2-13 discipline: updated in the same edit that records the
  task).
- Full suite (isolated MCP venv): **248 tests, OK (skipped=1)**.
  Acceptance runner exit 0, **31/31**. Report
  `repo/reports/gate-unittest-v1.5.7.txt`.

## Delivery v1.5.7

Validator-fix delivery, no new live run. Manifest regenerated
(`delivery_version` 1.5.7, preregistration/registry 1.5.0). ZIP built
with explicit `--out` (required since FIX-R6 P2-08; bounded
version-token check now in force). ZIP identity, file count and
Drive upload result: see `repo/reports/R12_DELIVERY.md` (Drive-side
record, written after the build). The ZIP contains
`FINAL_REVIEW_R12.md`, this file, the new negative-controls report
`div-negative-controls-v1.5.7.json`, the re-verification script,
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
  parser (see Limitations): no animations, blend modes unmodelled,
  `clip-path: path()/url()` undecidable (fail-closed), combinator
  precision collapsed to descendant, pseudo-class semantics dropped
  for matching, `<style>`-looking text inside code blocks or
  attribute values may be collected, attribute selectors with `]`
  inside quoted values are unparseable, `calc()`/min/max/clamp are
  fail-closed, unknown transform functions and unparseable matrices
  fail closed, `font-size` inheritance is over-approximated as hard
  hiding.
- Negation handling is clause-level, not semantic (see FIX_R7.md
  Limitations): paraphrased retractions are missed; scope
  clarifications and "the fix is correct" phrasings can be false
  negatives.
- Cost unknown (no gpt-6-luna price); no cost claim of any kind.
- CI Windows/macOS failures are Sam's call (separate FIX-CI
  workstream; the cross-platform path fix is ready, awaiting Sam at
  the screen to tap the push-approval card).
