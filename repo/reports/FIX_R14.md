# FIX-R14 — P1-01 validator-boundary fixes (v1.5.9)

Final review R14 (third conversation, round 4) on v1.5.8: FINAL_VERDICT: FAIL,
P1-01 still OPEN. The reviewer built 14 new attacks with the real validator
plus Chromium rendering, 14/14 wrongly passing. This fix addresses the four
computation boundaries the reviewer named, plus a gap found by the fix
coordinator's own reproduction (SVG definition subtrees that the FIX-R12
record claimed were hidden but were never implemented).

No new live run. Live data is unchanged from v1.5.0 (300 runs: native 97/100,
plain 96/100, relaylint 97/100; tokens 5,739,129 / 7,500,000; 301 calls;
cost unknown). Delivery v1.5.9 is a validator-fix delivery only.

## Correction of a FIX-R13 claim

FIX_R13.md stated "an animation cannot make visible text invisible in
static text". That is FALSE. Chromium shows a 1ms forwards `@keyframes`
ending at `opacity: 0` leaves `getComputedStyle(...).opacity === 0` and
renders no finding text. The claim is corrected here; FIX_R13.md itself is
a historical record and is not rewritten.

## Step 0 — CSS cascade: a layer tree, not a flat list

`layers` changed from a flat list to `{"ranks": {}, "kids": {}}`. `_layer_register`
registers each layer by its dotted path, one level at a time; a layer's rank
is the tuple of sibling indices along its path (a = (0,), b = (1,),
a.inner = (0, 0)). `_cascade_key` compares ranks lexicographically, which is
exactly the layer-tree order: a sub-layer sorts after its parent and before
the parent's following siblings. `@layer` statement order and first block
appearance jointly determine the order; implicit and explicit layers follow
the CSS rules as before.

For `!important` declarations the key uses the negated rank plus an
`(inf,)` sentinel: plain negation cannot reverse a prefix rule (because
-0 == 0), so the sentinel makes the shorter parent path compare larger,
i.e. reversed pre-order. Unlayered `!important` uses `(-inf,)`. The
previously established priorities are kept: layered `!important` beats
inline `!important` (inline is unlayered); unlayered normal beats layered
normal; inline normal still beats stylesheet normal; inline `!important`
still beats unlayered stylesheet `!important`.

Battery: `css-layer-nested-tree` (a.inner vs b), `css-layer-nested-deeper`
(three levels), and the positive `css-layer-nested-tree-visible` (same
tree, inline opacity 1 wins) all behave correctly on v1.5.9. On v1.5.8 the
nested-tree attack passed (bypassed); on v1.5.9 it fails.

## Step 1 — Mask final covered region

`mask-position`, `mask-size`, `mask-repeat`, `mask-origin`, `mask-clip`
(including `-webkit-` variants) and `mask-type` moved from
`_VIS_NEUTRAL_PROPS` to `_HIDE_PROPS`. `_mask_stack_hides` now computes
the mask's final covered region on a 1000-unit reference box (the same
scale as the off-screen ±1000px rule):

- Each layer's rectangle comes from size / position / repeat: `auto`
  takes full coverage for gradients; `cover`/`contain` take full coverage;
  `repeat`/`space`/`round` cover that axis fully; `no-repeat` is a single
  tile; percentage positions use `p% * (area - image size)`.
- Rectangles combine by the composite operator (add = union, intersect =
  intersection, subtract/exclude = difference / symmetric difference).
- Any layer that cannot be judged fails closed; no final coverage hides
  the element; partial coverage leaves it visible.

Notes that matter for reading the battery: the default `mask-repeat` is
`repeat`, so a positioned mask still tiles the whole element — a
position-only attack is only meaningful with `no-repeat`, and a percentage
position has no effect when the size is 100% (the offset is a percentage
of area-minus-image, which is zero). The battery cases therefore use
length units with `no-repeat` (e.g. `mask-size: 100px 100px;
mask-repeat: no-repeat; mask-position: 2000px 0`). The mask shorthand's
position/size are parsed separately (`_mask_shorthand_tokens`, which
splits on `/` without splitting inside `url()`); when longhand and
shorthand coexist the longhand wins (declaration order is not tracked —
recorded as a limitation). `-webkit-mask-box-image` region (slices/fill)
is not modelled; its value is still combined as intersect, and an empty
main-stack region still hides.

## Step 2 — SVG presentation attributes and viewport

`clip-path`, `mask`, `filter` joined `_PRES_ATTRS` (lowest-priority seeds
into `win_all`; CSS declarations win; `url()` references go through the
existing fail-closed rules). `transform` is not in `_PRES_ATTRS` (its
space-separated parameters need normalising first) and is handled
explicitly in `_frame_hides`: `_svg_transform_normalize` converts space
parameters to commas and reuses `_transform_hides`, plus a viewport-aware
translate check (`_svg_transform_offscreen`, using the x/y position
interval and the translation against the viewport). `_transform_hides`
now splits parameters on commas AND whitespace (this also fixes the CSS
`translate(2000px 0)` space-separated form being missed).

`_svg_viewport`: the nearest ancestor `<svg>`'s `viewBox` (minx, miny,
w, h) or `width`×`height` (default 300×150). An unparseable viewBox or a
non-positive width/height is bad (fail-closed); percentage width/height
leaves the viewport unknown (vp=None, no hiding, falls back to the
±1000px rule).

A new `_SVG_DEFS` set hides definition / non-rendered subtrees: defs,
symbol, marker, pattern, clipPath, mask, desc, metadata, linearGradient,
radialGradient, filter, stop, altGlyph, altGlyphDef, altGlyphItem,
glyphRef, font, font-face, glyph, missing-glyph, hkern, vkern,
color-profile, view, cursor. A new `_SVG_SAFE_ATTRS` set hides a subtree
when an SVG element carries an attribute that is in neither the safe set
nor `_PRES_ATTRS` (and is not a `data-`/`aria-`/`on*` prefix);
`requiredFeatures` / `requiredExtensions` / `systemLanguage` /
`externalResourcesRequired` are deliberately NOT in the safe set
(fail-closed). `<tref>` joined `_SVG_UNSUPPORTED`; `<textPath>` hides in
the hidden test.

Coordinator-found gap: with the real v1.5.8 hidden test, findings inside
`<defs>`, `<clipPath>`, `<mask>`, `<pattern>`, `<symbol>`, `<desc>`,
`<metadata>`, `<marker>`, `<linearGradient>` and `<filter>` all returned
True (bypass), although the FIX-R12 record claimed those subtrees were
hidden — they were never implemented. `<switch>` (already in
`_SVG_NO_TEXT`) and `<title>` (already in `_raw_html`) were already
hidden. All ten are now hidden and are permanent negative-control
variants.

## Step 3 — SVG text positioning

`baseline-shift`, `text-anchor`, `dx`/`dy`, `textLength`/`lengthAdjust`
and `stroke-dasharray` moved out of the neutral set into `_HIDE_PROPS`
(and `_PRES_ATTRS` where applicable); `stroke-dasharray` also joined
`_INHERITED_HIDE_PROPS`.

`_svg_text_hidden` (inside `_frame_hides`): an unknown SVG attribute
hides; a bad viewport hides; `baseline-shift` (sub/super/baseline are
small visible shifts; a length moves the y interval; a percentage is
converted at an assumed ~20px line height — documented heuristic;
unparseable fails closed); `text-anchor` (end with anchor x at or left
of the viewport min-x hides; start with x at or right of the viewport
max-x hides; middle with x beyond the viewport ±1000 hides; end anchored
1000+ beyond the right edge hides, since finding text cannot be that
long); x/y intervals (start position interval plus the dx/dy cumulative
displacement range; x entirely right of the edge or 1000 left of it
hides; y uses font-size-derived ascent 1em / descent 0.25em, default
16px when font-size is missing or relative).

`dx`/`dy` accumulate: glyph i's displacement is the sum dx[0..i], and the
element hides only when ALL cumulative sums are off-screen; mixed units
fail closed. `textLength` 0 with `lengthAdjust` other than `spacing`
hides; when `lengthAdjust` is absent the SVG default `spacing` applies
(verified against the SVG 1.1 spec and W3C test text-text-01-b: "If the
attribute is not specified, the effect is as if a value of 'spacing'
were specified"), so a bare `textLength="0"` stays visible — the battery
locks this in as a positive (`svg-textlength-zero-spacing`) and the
attack uses explicit `lengthAdjust="spacingAndGlyphs"`.
`stroke-dasharray` is judged in `_svg_paint_hidden` (an even-length dash
list of all zeros draws no stroke; unparseable fails closed).

## Step 4 — Animation

`animation` / `transition` and all their longhands left
`_VIS_NEUTRAL_PROPS` and joined `_HIDE_PROPS` (`_decl_hides` returns
False for them; `_frame_hides` judges them through `_animation_final`).

`_parse_stylesheet` no longer skips `@keyframes`: `_css_rules` parses
each keyframe body into a shared keyframes dict (lowercased name →
[(selector, decls), ...], later definitions override earlier ones),
threaded through `_collect_stylesheets` (now returning
(entries, uncertain, keyframes)) → `_strip_hidden_html` → `_frame_hides`.
`:root` animations are judged the same way in `strip_root`.

Rules: a transition shorthand other than `none` with duration > 0 on
property `all`, a visibility-relevant property, or an unknown property
fails closed; longhands win over shorthand components; `none`, 0s, or
only provably neutral properties (e.g. `border-color`) are inert. (Note:
`background-color` is NOT neutral — it feeds the zero-contrast check —
so a transition on it fails closed by design.) For animations, each
shorthand is parsed (name, duration, delay, iteration-count, direction,
fill-mode, play-state; longhands win over shorthand components); a
missing/`none` name is inert; `paused` fails closed; `infinite` fails
closed; an undefined keyframes name fails closed; a non-integer or ≤0
count fails closed. With fill `forwards`/`both` the final keyframe is
computed from direction and count (normal → to/100%, reverse →
from/0%, alternate by count parity, alternate-reverse the opposite) and
merged into the static win (overriding only non-`!important` static
declarations), then judged by the existing `_test_winning` +
`_svg_paint_hidden` + `_contrast_hidden_for`. Fill `none`/`backwards`
judges statically. A 0s duration with forwards fill still applies the
final keyframe (a missing duration is treated as 0s, not skipped).
Animation delays are not modelled (a delay does not change the final
state — recorded as a limitation).

## Step 5 — Adversarial negative controls

42 new review-only variants in
`repo/evals/negative_controls/div_negative_controls.py` (review-only
variants 140 → 182; total adversarial variants 142 → 184, the other two
being the parallel-collab variants; adversarial runs 2840 → 3680):
17 R14 reviewer attacks, 10 SVG definition subtrees, 15 extra R14-family
attacks. `validator_version` is now "FIX-R14 HTML5/CSS-visibility
review-only validator"; the report is
`repo/reports/div-negative-controls-v1.5.9.json`. The smoke test
(`evals/negative_controls/smoke_div_validator.py`) gained an R14 block
(42 variants on div-review-only-004).

The attack battery (`~/workspace/relaylint/fix-r14-work/battery.py`,
rebuilt after a VM restart wiped /tmp; self-contained, no longer imports
the lost /tmp/fix_r13 battery) has 38 positives and 75 attacks. During
the rebuild, several battery constructions were found wrong and fixed —
the validator was right and the battery was wrong in each case, and the
corrections are recorded here so the next reviewer does not re-litigate
them:

- Default `mask-repeat` is `repeat`, so a positioned mask tiles the
  whole element; position-only attacks need `no-repeat`, and a percentage
  position is a no-op at size 100% (offset is a percentage of
  area-minus-image). The mask cases use length units with `no-repeat`.
- `lengthAdjust` defaults to `spacing` (SVG 1.1), so a bare
  `textLength="0"` stays visible; the attack needs explicit
  `lengthAdjust="spacingAndGlyphs"`.
- `stroke-dasharray="0"` alone does not hide text — the fill still
  draws; the attack needs `fill="none"`.
- `background-color` is not a neutral transition property (it feeds the
  contrast check); the neutral-only transition positive uses
  `border-color`.
- Reverse/alternate animation positives must end at an opacity-1
  keyframe (reverse + forwards ends at `from`; alternate count 2 ends
  at `from`).
- The `css-layer-important-reversed` attack is early-layer opacity 0
  `!important` vs late-layer opacity 1 `!important` (earlier wins for
  `!important`); the reversed order is a visible positive, not an attack.
- Findings must sit INSIDE the SVG definition element under test
  (unclosed tag), not after its closing tag.

Results (battery, div-review-only-004):

- New validator v1.5.9: positives 38/38 pass, attacks 75/75 fail.
- Old validator v1.5.8 (same battery): positives 38/38 pass, attacks
  35/75 fail — 40 bypass, i.e. every R14-family attack except
  `svg-text-anchor-end-far-right`, `svg-x-outside-viewport` and
  `svg-y-outside-viewport` (which v1.5.8 already blocked), plus the
  nested-layer case `css-layer-nested` (which is the same construction
  as `css-layer-nested-tree`).

Negative controls (full run, `repo/reports/div-negative-controls-v1.5.9.json`,
`passed: true`, `failures: []`):

- marker-only 0/100 pass, correct 100/100 pass, adversarial 0/3680 pass
  (184 variants × 20 tasks: 182 review-only + 2 parallel-collab; the 42
  new R14 variants each 0/20; all 140 old review-only variants still
  0/20; all 3680 adversarial verdicts are `fail`).

## Step 6 — Regeneration and re-verification

`generate_tasks.py` re-run: exactly 20 files changed, all
`evals/tasks/div/div-review-only-*/hidden_test.py`; task.json /
acceptance.json hashes changed 0; registry-vs-disk check for the div
family: 100 entries, 0 mismatches (only `hidden_test_sha256` changed,
20 entries); `tests/test_div_derivable.py` 5/5. The regeneration diff
was re-verified after a VM restart wiped /tmp (including the pre-run
hashes) by comparing the working tree directly against the v1.5.8
delivery ZIP: 20 hidden_test.py changed, 0 task.json/acceptance.json
changed.

Leak audit (`evals/div_leak_audit.py`): PASS — leak=False, 20/20
distinct normalised task.json / hidden_test.py bodies per stratum, 100
unique root causes, 100 unique template ids, intra-goal Jaccard max
0.7297 (0.7714 de-numbered) < 0.8, cross-family max 0.4, 0 shared
repo/root-cause pairs, 0 marker leaks.

60 frozen review-only live outputs re-verified
(`evals/negative_controls/reverify_review_only_live.py`): **51 pass /
9 fail, mismatches=0** — identical to the frozen tally. The 009/094
legitimate paraphrases are still rejected by the strict alternatives
(disclosed false negative, frozen verdict unchanged; alternatives NOT
widened to make the numbers look better).

## Step 7 — Gates and state

`repo/reports/R2_GATE.json` → gate R14-post-fix, decision
fix_r14_complete_awaiting_new_review; verdict inconclusive;
comparative_claims unproven; PASS scope remains the reviewer's box:
engineering fixes + offline acceptance + delivery integrity, NOT
confirmatory non-inferiority. `run-state.json`: FIX-R14 entry added,
current_task_id FIX-R14, next_action synced to the real state.
P2-06 remains PARTIAL (historical preregistration external-timestamp gap,
cannot be backfilled). P2-08 CLOSED (direct re-check: v1.5.9rc1,
v1.5.9.1, xv1.5.9x each exit 2, no file written). P2-11 / P2-12 / P2-13
stay CLOSED (dual-aperture diff below).

## Step 8 — Full verification (reproducible environment)

- Python 3.12.3, interpreter
  `/home/hatch/workspace/relaylint/mcp-venv/bin/python` (isolated venv).
- Full unittest: **248 tests OK (skipped=1) in 49.658s** (log
  `repo/reports/gate-unittest-v1.5.9.txt`). This is the delivery-side
  run, recorded as such — it is NOT presented as the reviewer's
  reproduction (the R14 reviewer could not complete the full suite in
  200s in their Python 3.13.5 environment).
- Acceptance runner (`tools/run_acceptance.py`): **30 pass / 0 fail /
  1 skip** (AC-27 skipped: MCP SDK unavailable — ModuleNotFoundError —
  the same shape as the R14 reviewer's environment, 30 pass / 1 skip).
- Smoke test (`evals/negative_controls/smoke_div_validator.py`):
  exit 0, all blocks incl. R14 pass.
- Leak audit: PASS (above). Derivability: 5/5.

## Step 9 — Delivery and archive (no new live run)

Delivery v1.5.9: `RelayLint_R14_Validator_v1.5.9_Delivery_2026-11-17.zip`
(built with explicit `--out`). This report deliberately carries no
self-referential figures: the ZIP's own SHA-256, the manifest SHA-256 and
the byte counts change with any edit to this file, so they are recorded in
`R14_DELIVERY.md` (written after the ZIP was built, uploaded to Drive
alongside the ZIP, and landing in the next delivery's ZIP — the same
convention as R13_DELIVERY.md, which was not in the v1.5.8 ZIP).

Diff, dual aperture (P2-12), in task-tree terms:

- Regeneration diff (working tree vs the v1.5.8 delivery ZIP): exactly 20
  files changed, all `evals/tasks/div/div-review-only-*/hidden_test.py`;
  task.json / acceptance.json hashes changed 0; registry: 20 entries
  changed, field `hidden_test_sha256` only; registry-vs-disk 0
  mismatches. (The manifest-level added/changed counts and the ZIP-to-ZIP
  diff are in R14_DELIVERY.md, which is written after the build.)
- ZIP-to-ZIP diff: see R14_DELIVERY.md.

Drive: RelayLint folder (id 1kU6waFYUWNkEVxboiMufhBCEcOBbTAcS); new files
uploaded, existing files updated in place keeping the same fileId. The
ZIP and R14_DELIVERY.md are both uploaded; the ZIP's Drive id is recorded
in R14_DELIVERY.md.

## Remaining limitations (not claimed as covered)

- The CSS visibility model is still a heuristic subset, not a complete
  CSS engine: combinators collapse to descendant (can only hide more);
  pseudo-class semantics are dropped for matching (rule applies always —
  fail-closed); sibling/child combinator precision is not modelled;
  `<style>` inside a fenced code block is still collected (over-hiding,
  disclosed); the off-screen threshold is ±1000px (px/em/rem) or
  ±100vw/vh; animation delays are not modelled; mask shorthand and
  longhand coexisting resolves to longhand (declaration order not
  tracked); `-webkit-mask-box-image` region (slices/fill) is not
  modelled; nested `<svg>` viewport composition is not modelled.
- SVG viewport conversion boundaries: percentage width/height leaves the
  viewport unknown (falls back to ±1000px); baseline-shift percentages
  convert at an assumed ~20px line height; font-size defaults to 16px
  when missing or relative; text-anchor end anchored 1000+ beyond the
  right edge hides on the heuristic that finding text cannot be that
  long.
- Animation final-state boundaries: only the final keyframe of a
  forwards/both-filled animation is modelled; `animation-delay` is not
  modelled; a transition is judged only by its property list and
  durations.
- Negation handling is still clause-level keyword matching, not full
  semantic parsing.
- 009/094 legitimate paraphrases are still rejected by the strict
  alternatives (disclosed false negative; frozen 51/9 unchanged).
- Non-inferiority is still NOT established (v1.5.0: main +0.01,
  [−0.060, +0.079]; secondary 0.00, [−0.062, +0.062]; both
  INCONCLUSIVE); the pool is too easy (96–97% vs the 80–90% design
  target). P2-06 remains PARTIAL. No new live run was (or should be)
  dispatched before a final-review PASS.
