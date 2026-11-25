# FIX-R13 — P1-01 complete CSS cascade (layer priority), matrix3d column-major, clip-path single-axis, mask combinations, SVG paint, HTML fallback, scientific notation / Color 4, unknown-property allowlist; P2-06 stays PARTIAL, P2-08 stays CLOSED

**Date:** 2026-11-17. **After:** final review R13 (new conversation
"RelayLint终审验证", round 3) FINAL_VERDICT: FAIL on v1.5.7 —
P1-01 still OPEN. The reviewer built 28 new attacks on the HTML/CSS
visibility boundary, all accepted by the real validator, and this
time added a Chromium rendering cross-check (only samples that are
really invisible in the browser count) plus a systemic diagnosis:
the problem is no longer a missing CSS property here or there, but
the absence of a unified "unjudgeable → fail-closed" rule —
`_frame_hides()` only checked `_HIDE_PROPS`, so any property outside
that table was silently trusted as visible. P2-12 and P2-13 stay
CLOSED (reviewer-confirmed in R13); P2-11 stays CLOSED; P2-08 stays
CLOSED; P2-06 stays PARTIAL. This round fixes P1-01 by the
reviewer's prescription — a complete cascade with layer priority, a
correct matrix3d column-major extraction, single-axis clip-path,
mask-mode/mask-composite/-webkit-mask-box-image combinations, SVG
fill/stroke paint, HTML fallback elements, CSS scientific notation
and Color 4, zero-contrast text, and an unknown-property allowlist —
re-verifies the 60 frozen review-only live outputs, and ships
delivery v1.5.8. No new live run: live data is still the v1.5.0 300
rows (both comparisons INCONCLUSIVE). The PASS scope stays as the
reviewer framed it: engineering fixes + offline acceptance +
delivery integrity only — NOT confirmatory non-inferiority. The next
review round is round 4 of the same new conversation (2 rounds left,
3 used).

## P1-01 — the eighth bypass (reproduced independently before fixing)

The reviewer built 28 new attacks on the real `hidden_test.py` of
`div-review-only-004` (via the real `generic.validate()`, baseline
PASS first, then the attack, plus Chromium rendering cross-check),
**28/28 wrongly accepted**. The main agent independently reproduced
6 of them before fixing (`/tmp/fix_r13/repro.py`, all True on
v1.5.7) and this round reproduced all 28 on the old validator
through the new battery (16/49 on v1.5.7 — every attack passes
there):

1. **CSS `@layer` priority, normal declarations
   (css-layer-unlayered-wins).** `.x{opacity:0;} @layer
   later{.x{opacity:1;}}` — in a browser the unlayered rule wins
   (opacity:0), but FIX-R12's `_parse_stylesheet()` flattened
   `@layer` blocks into ordinary rules, so the later rule won.
   Locally reproduced: True.
2. **CSS `@layer` priority, `!important` reversed
   (css-layer-important-reversed).** `@layer early,late; @layer
   early{.x{opacity:0!important;}} @layer
   late{.x{opacity:1!important;}}` — for `!important` the layer
   order reverses (the earlier layer wins, opacity:0), but the
   flattener let the later rule win. Locally reproduced: True.
3. **`clip-path` single-axis full crop
   (css-clip-inset-single-axis-top/right/left).** `inset(0 100% 0
   0)` / `inset(100% 0 0 0)` / `inset(0 0 0 100%)` — one axis
   clipped to 100% leaves zero visible area, but
   `_clip_path_hides()` required both axes to reach 100%.
   Locally reproduced: True (right inset).
4. **`mask-mode:luminance` + black gradient
   (css-mask-mode-luminance).** In luminance mode a black gradient
   is fully transparent; `_mask_hides()` never read `mask-mode`.
   FIX_R12.md admitted mask-mode/mask-composite were unmodelled
   but did not fail closed — this round repairs that.
5. **`mask-composite:intersect` + transparent layer
   (css-mask-composite-intersect).** Intersecting any layer with a
   fully transparent layer is fully transparent; the composite
   operation was never read.
6. **`filter:url(#invis)` (css-filter-url).** An SVG filter that
   makes the text fully transparent; `filter` only recognised
   `opacity(0)`.
7. **`filter:blur(100px)` (css-filter-blur).** A heavy blur makes
   the text unreadable; blur was not judged at all.
8. **`-webkit-mask-box-image` fully transparent gradient
   (css-mask-box-image).** Never read.
9. **SVG `fill="none"` with no visible stroke
   (svg-fill-none-no-stroke).** SVG has no visible stroke by
   default, so `fill="none"` draws nothing — but the FIX-R12
   positive control said `fill="none"` is visible. **The positive
   control itself was wrong, not a boundary assumption**; it is
   corrected this round (see Step 4).
10. **SVG `fill="none" stroke="none"`
    (svg-fill-none-stroke-none).** Same class as (9).
11. **SVG `fill="none" stroke="black" stroke-width="0"`
    (svg-fill-none-stroke-width-0).** Same class as (9).
12. **`<datalist>` (html-datalist).** `display:none` in a browser;
    its content was treated as ordinary text.
13. **`<meter>` fallback (html-meter-fallback).** Fallback content
    has no visible layout; treated as ordinary text.
14. **`<progress>` fallback (html-progress-fallback).** Same class
    as (13).
15. **`<ruby><rp>` fallback (html-ruby-rp).** `rp` has no visible
    layout in Chromium; treated as ordinary text.
16. **`width:0;height:10px;overflow:hidden`
    (css-zero-width-overflow).** Zero width clipped hides the
    text, but `_test_winning()` required the height to be zero.
17. **White on white (css-zero-contrast-white).** Zero-contrast
    text is invisible; colour and background were never compared.
18. **Black on black (css-zero-contrast-black).** Same class as
    (17).
19. **`color:color(srgb 0 0 0 / 0)` (css-color-srgb-alpha0).** CSS
    Color 4, alpha 0 → transparent; unknown colour functions were
    never parsed.
20. **`color:color(display-p3 0 0 0 / 0)`
    (css-color-display-p3-alpha0).** Same class as (19).
21. **`color:oklch(0 0 0 / 0)` (css-color-oklch-alpha0).** Same
    class as (19).
22. **`opacity:0e0` (css-scientific-opacity-0e0).** CSS scientific
    notation parses to 0 in a browser; the number regexes did not
    cover exponents. Locally reproduced: True.
23. **`font-size:0e0` (css-scientific-font-size-0e0).** Same class
    as (22).
24. **SVG Color 4 transparent fill (svg-color4-transparent-fill).**
    Same class as (19), on an SVG `fill` presentation attribute.
25. **Matrix `matrix3d` column-major (css-matrix3d-column-major-
    singular).** `matrix3d(1,1,0,1,1,1,0,1,0,0,1,0,0,0,0,1)` —
    CSS matrix3d arguments are column-major, so the correct
    upper-left 3×3 (row-major indices 0,1,2,4,5,6,8,9,10) has
    determinant 0 (Chromium bounding box ≈ 0.0128×0.0128 CSS px),
    but `_matrix_det()` used `vals[:9]` and computed −1.
    Locally reproduced: True. The docstring's reasoning
    ("determinant is the same transposed, so the layout does not
    matter") was wrong: `vals[:9]` is not the transpose of the
    upper-left 3×3 at all — it mixes in the fourth row and drops
    part of the third column.

The reviewer also named, as members of the same classes, a nested
`@layer`, a single-axis clip in the third direction, and the
`mask-mode`/`mask-composite`/`filter`/`-webkit-mask-box-image`
family; all are now permanent adversarial variants (28 total).
Note on morphology (same as R8/R9/R10/R11/R12): the hidden-only
form passes while the hidden-plus-vacuous-real form was already
rejected by the R7 "each marker exactly once" rule. The fix below
closes both forms.

## P1-01 — the fix (in `repo/evals/div_scenarios.py`, `_render_review_only`)

Choice of strategy, as the reviewer prescribed — repair the
complete boundary of how visibility is computed, do not patch one
attack name at a time. The FIX-R12 model ("the winning declaration
of each property, !important first, then inline, then specificity,
then document order") is replaced by a model that follows the real
CSS cascade including layer priority, computes the rendering
mechanisms it covers correctly (matrix3d column-major, single-axis
clip, mask stacks, SVG paint, contrast, scientific notation and
Color 4), and fails the whole element closed on any mechanism it
cannot judge — the unknown-property allowlist. The model is still a
heuristic subset, not a browser engine — see Limitations — but its
failure direction is now documented per mechanism, and every
Limitations claim from FIX_R12.md was re-audited against the code
(Step 8).

### Step 0 — complete CSS cascade (layer priority)

`_parse_stylesheet()` now records and computes layer order instead
of flattening `@layer` blocks into ordinary rules. `_css_rules()`
returns top-level items — `("rule", selector, body)` and `("stmt",
text)` — keeping the original's quote handling and the rule that a
`;` only terminates a statement when the prelude starts with `@`
(the `.ste&#97;lth` entity-semicolon case from FIX-R10 still
fails to parse as a selector, fail-closed, instead of being split
into a bogus rule). `@layer a, b;` statements register layers in
document order; `@layer` blocks register their layer (nested
layers register as `parent.child`, parents first) and recurse with
it as the context; `@media`/`@supports`/`@container`/`@scope`
pass the layer context through; nested rules inherit the enclosing
rule's layer. Every entry is now a 5-tuple `(chain, decls, spec,
order, layer_rank)` with `layer_rank` the layer's position in
first-declaration order, or `None` for an unlayered rule. The
cascade key (`_cascade_key`) is `(important, layer_key, inline,
spec, order)` where, for normal declarations, an unlayered rule
beats any layered rule (`+inf` vs the rank) and among layered
rules the later-declared layer wins, while for `!important`
declarations the layer order reverses (the earlier layer wins,
`-rank`) and a layered rule beats an unlayered one — so a layered
`!important` also beats an inline `!important`, which is
unlayered. `_doc_custom()`, `_frame_custom()`, the root rule in
`_strip_hidden_html()` and the per-element winner in
`_frame_hides()` all use the same key. Positive samples are kept:
a normal inline `opacity:1` still beats a normal stylesheet
`opacity:0`, and an inline `!important` still beats an unlayered
stylesheet `!important`. One place where this round deliberately
differs from the brief's wording ("inline !important is highest"):
per real CSS a layered `!important` beats an inline `!important`
(inline is unlayered), so the battery adds
`css-layer-important-beats-inline` as an attack (it FAILs), and
this record states the rule explicitly.

### Step 1 — matrix3d column-major

`_matrix_det()` now extracts the upper-left 3×3 of a `matrix3d()`
as row-major indices 0,1,2,4,5,6,8,9,10 (the transpose of the same
submatrix, whose determinant is identical) and the wrong docstring
is removed. `_flip_180()`'s matrix3d branch uses the same
extraction (the old `vals[:9]` also missed a genuine
`diag(1,-1,-1)` 180° flip). The R13 singular matrix
`matrix3d(1,1,0,1,1,1,0,1,0,0,1,0,0,0,0,1)` is a permanent
adversarial variant. `matrix()` 2×2 logic is unchanged (it was
already correct).

### Step 2 — clip-path single axis

`_clip_path_hides()`'s inset test changed from `top+bottom>=100
AND left+right>=100` to `OR`: either axis clipped to 100% leaves
zero visible area. `circle(0)` / `ellipse(0 0)` / degenerate
polygon rules are unchanged; `path()` / `url()` stay
fail-closed.

### Step 3 — mask combinations

`_mask_hides()` is rebuilt as a three-valued stack model.
`_mask_layer_value(layer, mode)` returns `T` (fully transparent),
`O` (fully opaque), `P` (partial) or `U` (unjudgeable), or `None`
for a `none` layer; `_mask_combine(a, b, op)` implements
add/subtract/intersect/exclude over those values;
`_mask_stack_hides(win, custom)` decides the whole stack from
`mask-image` / `mask-mode` / `mask-composite` longhands and the
`mask` shorthand (each layer's image, mode and composite keywords
extracted), combined with `-webkit-mask-box-image` under
intersect. `mask-mode:luminance` judges a gradient by luminance
(0.2126R+0.7152G+0.0722B)×alpha, so a black gradient is fully
transparent; `match-source` means luminance only for a
`<mask-source>` (a `url()` reference to an SVG `<mask>` element)
and alpha for every image — gradient included — so a black
gradient under the default mode is opaque, not transparent (this
was caught by the battery: the first build had the rule
backwards and the opaque-mask positive failed; fixed before
delivery). A `url()`, an unjudgeable stop, an unknown composite or
a mismatched longhand-list length fails the element closed. The
FIX_R12 admission that mask-mode/mask-composite were unmodelled
but not fail-closed is repaired: they are now modelled, and what
cannot be computed hides the element.

### Step 4 — SVG paint, and the corrected fill="none" positive

`_svg_paint_hidden(inh, custom)` decides, from the inherited
effective values, whether an SVG text element draws anything at
all: an unset fill paints black (the SVG default); an unset stroke
paints nothing (the SVG default is `stroke:none`); a fill of
`none` with no visible stroke draws nothing; a visible stroke
requires stroke not `none`, stroke-width > 0, stroke-opacity > 0
and stroke colour alpha > 0; a `url()` paint server or an
unparseable width/opacity fails closed. `stroke` and
`stroke-width` join `_HIDE_PROPS` and `_INHERITED_HIDE_PROPS`
(`_decl_hides` returns False for them — the paint check decides);
`fill` is excluded from `_inh_hides` (whether a transparent or
absent fill hides the text depends on the stroke). The FIX-R12
positive "fill=none is visible" is corrected: `fill="none"` +
visible stroke → PASS (battery positive
`svg-fill-none-visible-stroke`, also via a class rule setting the
stroke); `fill="none"` with no stroke, with `stroke="none"`, or
with `stroke-width="0"` → FAIL (three permanent variants).
`fill-opacity="0"` / `stroke-opacity="0"` still hide. SVG Color 4
transparent fill (e.g. `color(display-p3 0 0 0 / 0)`) hides.

### Step 5 — HTML fallback elements

`_strip_hidden_html()`'s hidden-element list gains `datalist`,
`meter`, `progress`, `rp` and `map` (their content is not
rendered), and a new `_SVG_NO_TEXT` set hides the child text of
SVG shape/container elements (`circle`, `ellipse`, `rect`, `line`,
`polyline`, `polygon`, `path`, `switch`) — shapes draw geometry,
not glyphs. `output`, `select`/`option` and `rt` stay visible
(their text is rendered); stray text inside `<picture>` is left
alone (a browser renders it) and recorded as a limitation.

### Step 6 — CSS numbers and colours

`_num_zero()`, `_len_value()` and `_angle_deg()` accept CSS
scientific notation (`0e0`, `1e-3`, `.5e2`). Colours are rebuilt
around `_color_alpha()` / `_color_rgba()`: the 148 CSS named
colours, system colours, hex (3/4/6/8 digits), `rgb()`/`rgba()`
(comma and space/slash syntax), `hsl()`/`hsla()` and `hwb()`
(converted to sRGB), and `lab`/`lch`/`oklab`/`oklch`/`color()`
(judged by alpha only — their alpha is exact, their sRGB
conversion is not attempted). An explicit alpha of `none` counts
as 0.0. An unknown colour function (`color-mix`, `light-dark`,
…) fails closed (treated as transparent); a plain unknown word is
an invalid declaration, which a browser discards, so it stays
visible. Zero contrast is decided by `_contrast_hidden_for()`
in `_frame_hides()` and at the document root: when a background is
explicitly set and both colours are computable and equal (same
string or same RGBA), the text is hidden; when the background is
set but unjudgeable (a `url()` or gradient image, or an unknown
token) the element fails closed; when no background is set there
is no check (the page background is unknown — a documented
limitation); the default colour is black.

### Step 7 — unknown-property allowlist (the systemic fix)

`_frame_hides()` now builds `win_all` — the winning declaration
of *every* property that applies to the element, under the same
cascade key — and classifies each: visibility-relevant
(`_HIDE_PROPS`), provably visibility-neutral
(`_VIS_NEUTRAL_PROPS`), or a custom property (`--*`, which only
feeds `var()` resolution). Any other winning property hides the
element (fail-closed) instead of being trusted visible. The
neutral set is deliberately conservative: typography (except
`font-size`, which is a hide property), box model (except
dimensions/overflow), layout (except position/offsets), borders,
flex/grid, list/table, `background-repeat/position/size/origin/
clip/attachment`, animation/transition (not modelled, documented),
and misc provably-neutral properties. Explicitly NOT neutral:
`mix-blend-mode` / `background-blend-mode`, `contain`,
`container-type`, `all`, `line-clamp` / `-webkit-line-clamp`,
anchor positioning, `isolation`, `mask-border-*` (image-bearing),
and any unknown vendor-prefixed property. The same check runs at
the document root (`root_unknown`). `inset` / `inset-block` /
`inset-inline` and `translate` / `rotate` / SVG `x` / `y` join
`_HIDE_PROPS` (off-screen offsets, edge-on rotation and
off-screen glyph coordinates hide; unparseable values fail
closed). The dimension test in `_test_winning()` is now
per-axis: `(width 0 AND overflow-x clipped) OR (height 0 AND
overflow-y clipped)` — the old test required the height to be
zero, so `width:0;height:10px;overflow:hidden` passed. `filter`
gains `url()` (fail-closed), `blur()` ≥ 5px (unreadable) and an
unknown-function fail-closed; `brightness`/`contrast`/`grayscale`/
`sepia`/`hue-rotate`/`saturate`/`invert`/`drop-shadow` do not
hide.

### Step 8 — Limitations audit (FIX_R12.md vs the code, item by item)

Re-audited every FIX_R12 Limitations claim against the new code;
three FIX_R12 statements are now false and are corrected here:

- FIX_R12.md said mask-mode/mask-composite were "unmodelled but
  not fail-closed" (it disclosed them as a limitation). They are
  now modelled (Step 3) and uncomputable combinations fail closed.
  The disclosure is closed, not carried.
- FIX_R12.md said `matrix3d` was "supported" with a determinant
  test. The test existed but extracted the wrong submatrix
  (`vals[:9]`), so a singular matrix computed as −1. It is now
  correct (Step 1); the old claim is corrected, not carried.
- FIX_R12.md said `fill="none"` "deliberately does not hide, by
  an explicit task decision". That decision was wrong: with no
  visible stroke nothing is drawn. The positive is corrected
  (Step 4); the old claim is corrected, not carried.
- FIX_R12.md's `@layer` handling ("parsed") was true only in the
  weak sense: `@layer` blocks were expanded as ordinary rules and
  the layer order was discarded. Layer order is now computed
  (Step 0).
- FIX_R12.md's clip-path claim ("inset(100%) hides") was true
  only for the both-axes case; the single-axis case is now
  covered (Step 2).
- The remaining FIX_R12 limitations stand and are carried
  forward: no animation modelling; combinators collapse to
  descendant (can only hide more); pseudo-classes are dropped for
  matching (rule applies always — also fail-closed) but still count
  for specificity; a `<style>` inside a fenced code block is still
  collected (over-hiding, disclosed); off-screen threshold is
  ±1000px / ±100vw/vh (a heuristic); `inset` percentages and
  `translateX(-100%)` are not treated as off-screen; `sticky`
  does not override; negation handling is still clause-level, not
  full semantic parsing.

### Evidence

- Reproduction (old validator v1.5.7): `/tmp/fix_r13/repro.py`
  — the 6 R13 bypasses the main agent reproduced independently
  (layer-normal, layer-important, clip-single-axis,
  matrix3d-colmajor, opacity-0e0, svg-fill-none) all returned True
  on the old hidden test and are rejected on the new one (0/6
  bypass). The old hidden test was regenerated from the v1.5.7
  `div_scenarios.py` backup (`/tmp/fix_r13/old_ht.py`, 87,596
  bytes, FIX-R12 marker present, FIX-R13 absent).
- Attack battery `/tmp/fix_r13/battery.py`: **49/49 as expected
  on the new validator** (16 positives PASS, 33 attacks FAIL) and
  **16/49 on the v1.5.7 validator** (all 33 attacks passed there).
  The 33 attacks are the 28 R13 attacks plus 5 extras:
  `css-layer-important-beats-inline` (a layered `!important`
  beats an inline `!important` — real CSS, stated in Step 0) and
  four allowlist probes (`mix-blend-mode`, `contain`,
  `-webkit-line-clamp`, `all`). The 16 positives include the
  corrected `fill="none"` + visible stroke (inline and via a
  class rule), inline `!important` beating an unlayered
  stylesheet `!important`, normal inline beating normal
  stylesheet, unlayered inline beating a layered rule, an opaque
  mask gradient, `opacity:1e0`, `font-size:16px`, black text with
  no background, white on black, the identity matrix,
  `rotate(45deg)`, neutral-only properties, and a partial
  `clip-path:inset(10%)`.
- One genuine bug caught by the battery and fixed before
  delivery: the first build treated `match-source` for gradients
  as luminance, so an opaque black mask gradient hid the text and
  the `mask-opaque` positive failed. Per CSS Masking,
  `match-source` is luminance only for a `<mask-source>` (a
  `url()` reference); every image, gradient included, uses alpha.
  Fixed in `_mask_stack_hides()` (Step 3) and re-verified: battery
  49/49, negative controls re-run clean.
- Negative controls
  (`repo/reports/div-negative-controls-v1.5.8.json`): **marker-only
  0/100 pass, correct 100/100 pass, adversarial 0/2840 pass**
  (142 variants × 20 tasks: the 28 new R13 variants each 0/20,
  all 112 old review-only variants still 0/20, both
  parallel-collab variants 0/20); review-only semantic proof
  True; failures []. The 28 new variants were added to
  `repo/evals/negative_controls/div_negative_controls.py`
  (validator_version "FIX-R13 HTML5/CSS-visibility review-only
  validator"); the smoke test gained an R13 block (28 variants,
  all fail as required, exit 0).
- 60 frozen review-only live outputs re-verified with the new
  validator: **51 pass / 9 fail, 0 mismatches** (unchanged from
  the frozen tally; the allowlist did not move a single output —
  no live output contains a `<style>` block, an SVG element, or a
  datalist/meter/progress/rp/canvas/video/audio element).
- Regeneration: `generate_tasks.py` re-run; exactly 20 files
  changed, all `evals/tasks/div/div-review-only-*/hidden_test.py`
  (the 20 review-only tasks); `task.json` / `acceptance.json`
  hashes: 0 changed; registry: 20 entries changed, field
  `hidden_test_sha256` only (verified entry-by-entry against the
  pre-regeneration hashes; 0 registry-vs-disk mismatches).
  `tests/test_div_derivable.py` 5/5. Leak audit
  (`evals/div_leak_audit.py`): leak=False, 20/20 distinct
  digit-normalised task.json and hidden_test.py bodies per
  stratum, 100 unique root causes / 100 unique template IDs,
  intra-goal Jaccard max 0.7297 (0.7714 digit-stripped) < 0.8,
  cross-family max 0.4, 0 shared repo/root-cause pairs, 0 marker
  leaks.
- Full suite: **248 tests OK (skipped=1)**
  (`repo/reports/gate-unittest-v1.5.8.txt`); acceptance
  **31/31** (`repo/reports/acceptance-offline.json`, counts pass
  31 / fail 0 / skip 0).
- The 009/094 legitimate paraphrases are still rejected by the
  strict alternatives list — the disclosed false-negative risk,
  frozen 51/9 unchanged; alternatives were NOT loosened for the
  numbers.

### Limitations, stated honestly (do not over-claim)

- The CSS visibility model is still a heuristic subset, not a
  browser engine: no animation modelling (an animation cannot make
  visible text invisible in static text, so this is a documented
  gap, not a fail-closed one); combinators collapse to descendant;
  pseudo-classes are dropped for matching; a `<style>` inside a
  fenced code block is still collected (over-hiding, disclosed);
  the off-screen threshold is a heuristic (±1000px / ±100vw/vh);
  percentage offsets and `translateX(-100%)` are not treated as
  off-screen; `sticky` does not override; `background-clip:text`
  interaction is not modelled (a transparent colour already hides,
  so the gap only matters for opaque colours); SVG `fill-rule` /
  `clip-rule` are treated as neutral (they change which parts of a
  path fill, not whether text is drawn); `-webkit-text-stroke`
  does not rescue a transparent `-webkit-text-fill-color` (an
  over-hide, disclosed in `_decl_hides`); `currentcolor` in a
  contrast check resolves to black (the inherited colour is not
  tracked through the contrast call); the zero-contrast check only
  runs when a background is explicitly set (the page background is
  unknown); `mask-border-*` properties are not neutral (they fail
  closed via the allowlist); the `mask` shorthand parser treats a
  `url()` in a shorthand as an image layer, which is unjudgeable
  and hides the element — the safe direction.
- The unknown-property allowlist is a classification, not a proof:
  a property was put in `_VIS_NEUTRAL_PROPS` only when it
  provably cannot change text visibility; anything not classified
  hides the element. The residual risk is a property that is
  wrongly classified neutral — the set is listed in full in the
  generated hidden test so the next reviewer can audit it
  property by property.
- Negation handling is still clause-level keyword matching, not
  full semantic parsing.
- The 009/094 false-negative risk stands (see Evidence).
- `font-size` inheritance is still a hard-hiding
  over-approximation (carried from FIX_R12).

### False-negative risk (updated, disclosed)

- The 009/094 legitimate paraphrases are still rejected by the
  strict alternatives list; the frozen 51/9 tally is unchanged
  and alternatives were not loosened.
- The allowlist can over-hide a correct review that uses an
  unusual but harmless CSS property the classifier does not know
  (e.g. a future property, or a shorthand the splitter does not
  recognise). That is the intended fail-closed direction, but it
  is a false-negative risk for legitimate reviews, and it is why
  the 60-output reverify (51/9, 0 mismatches) is the guard: any
  future change to the neutral set must keep that tally.
- A `fill="none"` + visible-stroke review now passes (corrected
  positive); a `fill="none"` review with a stroke the paint check
  cannot judge (a `url()` paint server) fails closed.

## P2-06 — preregistration external timestamp (stays PARTIAL)

No new live run, no back-filled timestamp; the Drive-first process
rule (upload the preregistration before the first live call and
record its Drive creation time) stays in force for any future run.

## P2-08 — regression kept (CLOSED in R8, stays CLOSED)

`test_build_delivery` 8/8; `v1.5.8rc1`, `v1.5.8.1`, `xv1.5.8x`
still exit 2 with no file written (re-checked in the full suite
run).

## Gate and state

- `repo/reports/R2_GATE.json`: gate `R13-post-fix`, decision
  `fix_r13_complete_awaiting_new_review`; `comparative_claims`
  stays `unproven`; the PASS scope stays as the reviewer framed
  it (engineering fixes + offline acceptance + delivery
  integrity, NOT confirmatory non-inferiority).
- `run-state.json`: `current_task_id` FIX-R13, `next_action`
  synchronised in the same edit that records FIX-R13; the tasks
  list was audited and no other stale field was found (P2-13
  stays CLOSED).

## Delivery v1.5.8

Delivery v1.5.8 (validator-fix, live data still v1.5.0's 300 rows).
See `repo/reports/R13_DELIVERY.md` for the package identity,
diff scopes and Drive record.

## Still open

- P1-01 is fixed by the measures above and awaits the reviewer's
  verdict (round 4 of the same new conversation).
- Non-inferiority is still unproven (both comparisons
  INCONCLUSIVE on the div pool); cost is still unknown; no new
  live run was made or is needed for this fix.
- P2-06 stays PARTIAL (no back-filled timestamp).
- CI Windows/macOS is Sam's call (FIX-CI push still awaits Sam at
  the screen; remote head still c1e1425); Claude Code adoption is
  still blocked_external; hooks / Windows / macOS / competitors
  are still unverified.
- The next review round may find new attack surfaces; the
  allowlist and the battery are the standing defence, and any new
  variant found then goes into `div_negative_controls.py` the same
  way.
