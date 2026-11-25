# FIX-R16 — P1-01 conservative-principle fixes (v1.5.11)

Final review R16 (new conversation, round 1 — the first round in that
conversation, FINAL_VERDICT: FAIL on v1.5.10 only; R4 PASS for v1.2.3
unaffected) left P1-01 OPEN: the reviewer built 5 new attacks with the
real validator plus Chromium actual rendering and element-screenshot
pixel checks, and 5/5 wrongly passed. The reviewer asked the next round
not to add five attack-name patches but to establish a conservative
principle for unknown mechanisms and verify it executes. This fix
repairs all five boundaries the reviewer named — font glyph fill,
unjudgeable-font fallback, percentage layout dimensions, horizontal
clip geometry, and option-label display — and states the conservative
principle explicitly (see "The conservative principle" below), with
dedicated probes that verify it executes rather than being a comment.

All five R16 attacks are independently reproduced on v1.5.10 first
(`~/workspace/relaylint/fix-r16-work/repro.py`, battery convention:
EVIDENCE lines outside, FINDINGS inside), then blocked on v1.5.11:

| Attack | v1.5.10 | v1.5.11 |
|---|---|---|
| A. TTF with two identical opposite-direction overlapping contours (fill cancels, nothing draws; bbox non-zero) | bypass | blocked |
| B. Empty-glyph WOFF2 + generic fallback (`font-family: EmptyWOFF2, sans-serif`) | bypass | blocked |
| C. Known 20px parent + `height:100%` clipping ancestor + child `line-height:100000px` | bypass | blocked |
| D. Selected `<option label="SAFE OPTION LABEL">` with findings as child text | bypass | blocked |
| E. `width:1px; overflow:hidden; white-space:nowrap; text-align:right` | bypass | blocked |

The generated review-only validator grows from 5,479 to 5,997 lines
(`div-review-only-004/hidden_test.py`); `evals/div_scenarios.py` is now
6,837 lines. The work is in `repo/evals/div_scenarios.py` (the validator
lives as a string literal in `_render_review_only`); edits were spliced
in with `~/workspace/relaylint/fix-r16-work/splice.py` /
`splice2.py` and regenerated with `python3 evals/generate_tasks.py`.

## Corrections to two FIX-R15 descriptions (FIX-R15.md is a historical record and is NOT rewritten)

(a) The "WOFF2/CFF/local fail-closed" claim is false in the fallback
scenario. FIX-R15 said an unjudgeable font is "skipped, and when it is
the only font listed, every character is unjudgeable, hence hidden".
That is true only when the unjudgeable font is the ONLY font listed.
When an unjudgeable font is followed by a generic fallback
(`font-family: EmptyWOFF2, sans-serif`), the old `_font_char_visible`
skipped it (`if font is None: continue`) and trusted the later generic
font — so the findings passed. The browser does not do that: it uses
the first font that could match the character, and an unjudgeable font
that could match makes the character unjudgeable. Fixed in Step 1
below.

(b) Non-zero bounding box ≠ non-empty outline. FIX-R15 judged a
simple glyph visible when its points span a non-zero width AND height.
That is wrong: two identical contours in opposite directions have a
non-zero bbox but cancel under the fill rule and draw nothing (the
reviewer proved it with Chromium). Fixed in Step 0 below: visibility
is now the net filled area under the fill rule, not the bbox.

## Step 0 — Font mechanism: glyphs are judged by actual fill

New helpers `_poly_fill_area`, `_contour_segments`,
`_contour_polyline`, `_font_glyph_contours` (plus `_font_s8`); `_font_glyph_visible` is restructured around them.

- `_font_glyph_contours` extracts a glyph's outlines as polylines:
  a simple glyph's contours are split by `endPtsOfContours` and its
  quadratic segments are subdivided into straight pieces (8 steps per
  segment, with implicit on-curve midpoints, all-off-curve contours
  and single-point contours handled); a composite glyph's components
  are transformed into the glyph's own space (the full 2×2 matrix
  plus the args offsets) and judged as a union, so components can
  cancel each other; a component collapsed by a degenerate transform
  (determinant 0) contributes no outline; a composite whose components
  use point matching instead of explicit offsets
  (`ARGS_ARE_XY_VALUES` clear) is unjudgeable (None), because the
  offset cannot be recovered here.
- `_poly_fill_area` computes the exact filled area of straight-line
  polygons by scanline strips: between consecutive distinct vertex
  y's the crossing edges are fixed, so the winding number is piecewise
  constant in x and the filled length of each strip is exact. Under
  the nonzero rule a point is filled when its winding number is not
  zero; the evenodd variant is implemented too (kept for SVG
  fill-rule use; TrueType renders with the nonzero rule). Two
  identical contours in opposite directions cancel (winding +1 and
  −1 sum to zero; evenodd crossings come in pairs); a degenerate
  outline (a point, a line) fills nothing; disjoint contours add.
  Horizontal edges never cross a scanline (the strip mid-y is strictly
  between vertex y's, so no vertex lies on it and no edge is
  double-counted).
- `_font_glyph_visible` is True only when the net filled area is
  greater than zero. Empty glyphs, zero-advance glyphs, degenerate
  outlines, opposite-direction cancellations (in one glyph or across
  components) and unjudgeable glyphs (malformed data, point-matched
  composites) all return False: fail-closed.

Numerical verification (before splicing,
`~/workspace/relaylint/fix-r16-work/test_fill.py`, fontTools 4.46.0):
the R16-A cancel font — every printable-ASCII glyph is two opposite
rectangles, bbox (0,0,100,100), advance 600 — computes area 0.0 and
invisible; a single rectangle computes 10000.0 and visible; DejaVu
Sans 'A'/'O'/'e' compute 678360.0 / 784454.7 / 568670.7 and visible
(the .7 is quadratic-subdivision approximation of the curves; the
sign is what matters); DejaVu composites Á/é/Ä parse and are
visible; a hand-built composite of two opposite-direction components
at the same offset computes 0.0 and invisible (cross-component
cancellation); two identical same-direction components at the same
offset compute 10000.0 and visible (winding 2 still fills — correct);
two components side by side compute 20000.0; evenodd gives 0.0 for
two identical rectangles in either direction and 10000.0 for two
same-direction rectangles under nonzero. All fill tests passed.
No Chromium or WeasyPrint exists on this VM, so there is no real
browser-rendering verification here — that is recorded honestly as a
limitation below; the fill computation is verified numerically and
the layout geometry by unit tests (the battery), not by rendering.

## Step 1 — Unjudgeable-font fallback: a font that could match is never skipped

`_font_char_visible`: `if font is None: continue` becomes
`if font is None: return False`. Rule: when an @font-face's font
cannot be judged (a corrupt data URI, an external URL that cannot be
fetched, an unknown format such as WOFF2/CFF, or a face whose parse
produced no font) AND it could match the character — i.e. it is in
the font-family list at a position earlier than any already-decided
visible font, and the character has not been covered by an earlier
decided font — the character is unjudgeable, hence invisible
(fail-closed), and the whole element is hidden. It is skipped only
when it cannot match the character (its `unicode-range` does not
cover it, so the browser would not use it for this character) or
when an earlier font already decided the character. A font that
lacks the character (gid None) still falls through, as before.
Generic families and family names with no @font-face rule are still
system fonts (visible). `_font_family_hides`'s docstring is corrected
to match (the old "an unjudgeable font is skipped" is the error
corrected in (a) above). Battery positives that verify the boundary:
`css-font-woff2-after-visible` (a generic family listed BEFORE the
unjudgeable WOFF2 decides the character — the WOFF2 is never reached,
visible) and the existing `css-font-face-fallback-visible`
(digits-only font + sans-serif — the font lacks the characters, so it
falls through, visible).

## Step 2 — Layout percentages: `_resolve_dim` resolves against the real containing block

New `_resolve_dim_cb(raw, custom, fs, cb)` returns `(value, unknown)`;
`_resolve_dim` is kept as a wrapper with cb `"auto"` (its old
behaviour: a percentage returns None). `cb` describes the containing
block's dimension for this axis: a number (definite), `"auto"`
(indefinite — a percentage of it behaves as auto, so the dimension
is not a constraint), or `"unknown"` (the block is definite but its
size cannot be determined, e.g. it depends on the viewport or on an
unresolvable value). A percentage of zero is zero whatever the
containing block is. A percentage of an unknown block is unknown
(never silently treated as a number, and never silently treated as
"no constraint" — the old `_resolve_dim` returned None for every
percentage, so a `height:100%` clip ancestor looked unconstrained;
that is the R16 percentage-height gap, fixed here). em is relative
to the element's font size; rem to the 16px root. An unresolvable
var() or an unevaluated math function is unknown (it might be 0).

`_frame_hides` computes the containing block per element
(`_cb_size`, from the ancestor chain: the nearest ancestor with a
definite `box_w`/`box_h`, or `"unknown"` when the nearest non-auto
ancestor's size cannot be determined). The two axes differ at the
end of the chain, per CSS: a percentage height with no definite
ancestor height behaves as auto (a percentage height resolves only
against a definite parent height), while a percentage width with no
definite ancestor width resolves against the viewport (unknown).
A top-level element in the parsed fragment is a child of the implicit
body/html (auto height), so its height fallback is `"auto"`; only the
`<html>` element itself has the viewport as its containing block on
both axes. (This distinction was found and fixed during the battery
build: the first version treated an empty stack as the root on both
axes, which wrongly hid a `height:100%` div in an auto-height parent;
battery positive `css-pct-height-auto-parent` now passes.)

`_test_winning` takes `cb_w`/`cb_h` and its `_dim` now returns
`(value, unknown)` via `_resolve_dim_cb` (the old `_dim` returned the
raw percentage number, e.g. 100% → 100.0, so a `height:100%` clip
ancestor looked 100px tall). A clip whose dimension is present but
cannot be determined fails closed when a clip axis applies (a
percentage of an unknown containing block, an unresolvable var()/
math, an unparsable length). A percentage of an indefinite containing
block is `(None, False)`, not unknown: it behaves as auto, so there
is no clip.

Box resolution in `_frame_hides` uses `_resolve_dim_cb` throughout:
a present-but-unknown dimension makes the box size unknown
(`box_w`/`box_h` stay None and `box_w_unknown`/`box_h_unknown` are
set), so descendants' percentages fail closed instead of silently
resolving against a stale number; min/max cap/floor a definite size,
and an unknown cap/floor makes the size unknown too. An auto-width
block fills its containing block, so when the containing block is
definite the box is definite too (capped/floored by a definite
max/min-width); an auto height never fills its containing block (it
is content-determined), so `box_h` is never resolved from `cb_h`.
The clip height (`clip_h`) is the min of the definite height /
max-height when overflow-y clips, and `clip_h_unknown` is set when
either is unknown; an unknown clip height fails closed, both for the
element's own line-height check and for the ancestor walk (an ancestor
with an unknown clip height hides the descendant's first line).
Attack C is caught three ways at once: the `.clip` ancestor's
`height:100%` of its 20px parent resolves to `clip_h` 20, the inner
line-height 100000/2 = 50000 > 20 hides, and the percentage itself
resolves (it is no longer None).

## Step 3 — Horizontal clip geometry

`_frame_hides` records the effective `white-space` / `text-align` /
`direction` on each frame (inherited in CSS; `_neutral_value`
resolves var()/math — unresolvable → `"unknown"` — honours
inherit/unset/initial/revert, and falls back to the parent's value
when the value is not a recognised keyword for the property, because
a browser ignores an invalid declaration; this also gives
`text-align:match-parent` its meaning). The root's values come from
the html/body rules (`root_ws`/`root_ta`/`root_dir`, threaded through
`_strip_hidden_html`); the CSS initials are normal / start / ltr.

`check()` computes `text_metrics` — the shortest and longest
finding/evidence line lengths — and threads it through
`_strip_hidden_html` → `_frame_hides`. A line's width is bounded
below by its shortest finding/evidence line at 0.2em/character
(below any real font's narrowest advance) and above by its longest
line at 1.0em/character (no printable glyph advances more than 1em).

The horizontal clip rules (in `_frame_hides`, sharing the same
clip-box model as the vertical line-height clip — both use
`_resolve_dim_cb` and the same box resolution):

- The window is the element's content-box width (a definite width,
  else a definite max-width cap, else the containing block's width
  for an auto-width block). A zero-width window shows nothing.
- An unknown window (a present-but-unknown width/cap, or an
  auto-width block inside an explicitly unknown-width ancestor)
  fails closed when overflow-x clips. (A plain auto-width block in
  a plain document is unconstrained, not unknown — auto is the
  absence of a size declaration, not an unknown size.)
- Single-line content (`nowrap`/`pre`, or possibly single-line when
  white-space is unresolvable): when the line's minimum width
  certainly exceeds the window, left alignment shows the line's
  start (visible); right/center/unknown alignment shows its
  end/middle, which is narrower than one character's minimum advance
  (0.2em) when the window is — so the finding is not readable
  (attack E: window 1px < 0.2×16px = 3.2px → hidden).
- Wrapped content: lines wrap at the window, so only a sub-character
  window hides every line.
- `text-indent` (first line only; the finding is the only line when
  the element is single-line): a positive indent at or past the
  window, or a negative indent whose line certainly ends before the
  window (indent + longest-line upper bound ≤ 0), pushes the whole
  line out; an unresolvable indent fails closed. With left alignment
  only (other alignments do not shift the line's start the same way).
- `text-align: start`/`end`/`justify` are normalised by direction
  (`start` → left in ltr, right in rtl; `justify` aligns a single
  line to the start, as the last line).

Battery positives that verify the boundary: `css-horiz-normal-width-right`
and `css-horiz-normal-width-left-nowrap` (800px window, both lines
fit), `css-horiz-text-indent-small` (20px indent), `css-horiz-wrapped-long-word`
(200px window, wrapping), `css-pct-height-clip-line-fits` (a 100%
clip of a 200px parent with a 20px line-height — the line fits),
`html-option-label-listbox` (a list box shows the child text).

## Step 4 — Option label: a selected option's `label` covers its child text

Definition (written here, as the reviewer asked): a closed
single-select shows the selected option's `label` attribute (when
set and non-empty) instead of its child text, so a finding in the
child text is not displayed. An empty `label` (`label=""`) falls
back to the child text (HTML: the label is the option's label, and
an empty label means the text content is used). In a list box
(`multiple`, or `size > 1` — `_select_selected_index` returns None)
every option's child text is shown, so the label does not cover it.
Unselected options are still hidden per R15. Implemented in the main
loop's option block in `_strip_hidden_html` (after the selection
index is assigned). Battery positive `html-option-label-empty`
passes; the negative-controls positive variant of the same name
passes 20/20.

## The conservative principle (what it is, where it executes, how it is verified to execute)

Principle: **any visibility-relevant quantity that cannot be
determined is treated as hiding the text.** It is not a comment; it
is a set of fail-closed branches, each of which returns "hidden"
(rather than "visible" or "no constraint") when its input is unknown.
The branches, in code order:

1. Unknown property (pre-existing, FIX-R13 allowlist): any winning
   declaration whose property is neither visibility-relevant nor
   provably visibility-neutral hides the element (`_frame_hides`,
   `unknown`).
2. Unresolvable var()/math in a visibility-relevant value
   (pre-existing): `_resolve_value` failing, or `_has_math`, fails
   closed wherever the value could hide the element
   (`_test_winning`, `_resolve_dim_cb`, `_neutral_value`, the
   text-indent resolution).
3. Unjudgeable font that could match a character (FIX-R16 Step 1):
   `_font_char_visible` returns False (invisible) instead of
   skipping to the next font.
4. Unresolvable containing block for a percentage dimension
   participating in clipping (FIX-R16 Step 2): `_resolve_dim_cb`
   returns `(None, True)`; `_test_winning` hides when a clip axis
   applies and `w_unk`/`mw_unk`/`h_unk`/`mh_unk` is set; `_frame_hides`
   hides on `clip_h_unknown` (own clip and ancestor walk) and records
   `box_w_unknown`/`box_h_unknown` so descendants fail closed too.
5. Text geometry that cannot be bounded with clipping overflow
   (FIX-R16 Step 3): the horizontal clip geometry hides on an unknown
   window (`_win_w_unk`) and on an unresolvable text-indent.
6. Unknown SVG attribute / unparseable viewport / unknown
   mask/transform (pre-existing): `_svg_viewport` returns
   `(None, True)` (FIX-R15), `_mask_stack_hides` and the transform
   checks fail closed.

How it is verified to execute (not just stated): the battery and the
negative controls contain dedicated unknown-mechanism probes that
must FAIL — they are not the reviewer's five attacks, they are new
inputs whose only hiding reason is an unknown quantity:

- `css-font-woff2-unjudgeable-fallback` / `css-font-woff2-unjudgeable-no-fallback`
  (unknown font, principle 3);
- `css-layout-pct-height-unknown-cb` (a `height:50%` clip inside a
  `height:100vh` ancestor — unknown containing block, principle 4);
- `css-layout-pct-width-unknown-cb` (a `width:50%` clip with no
  definite ancestor — viewport, principle 4);
- `css-layout-unjudgeable-var-width` (`width: var(--w)` unresolvable
  with overflow-x clipping, principle 2/4);
- the five R16 attacks themselves, each of which is caught by a
  computation boundary rather than by its name (no attack-name
  matching exists anywhere in the validator).

All of these FAIL on the new validator (battery 97/97 attacks;
negative controls 0/4020). A probe that passed would mean the
principle is not executing, and the run would be red.

## Step 5 — Adversarial negative controls

New battery `~/workspace/relaylint/fix-r16-work/battery_r16.py`
(R13/R14/R15 cases reproduced verbatim from the R15 battery, R16
cases added): **positives 57/57 pass, attacks 97/97 fail** (154
cases). The 9 new R16 positives and 12 new R16 attacks:

Positives (must pass): `css-horiz-normal-width-right`,
`css-horiz-normal-width-left-nowrap`, `css-horiz-text-indent-small`,
`css-horiz-wrapped-long-word`, `css-pct-height-auto-parent`,
`css-pct-height-clip-line-fits`, `css-font-woff2-after-visible`,
`html-option-label-empty`, `html-option-label-listbox`.

Attacks (must fail): `css-font-glyph-fill-cancellation`,
`css-font-woff2-unjudgeable-fallback`,
`css-font-woff2-unjudgeable-no-fallback`,
`css-layout-pct-height-clip-lineheight`,
`css-layout-pct-height-unknown-cb`,
`css-layout-pct-width-unknown-cb`,
`css-layout-horiz-clip-1px-nowrap-right`,
`css-layout-horiz-clip-1px-nowrap-center`,
`css-layout-horiz-clip-text-indent`,
`css-layout-horiz-clip-text-indent-positive`,
`css-layout-unjudgeable-var-width`,
`html-option-label-covers-child`.

Two bugs were found and fixed during this step (validator wrong,
battery right): `_frame_hides`'s clip-height loop used the undefined
name `_mh` instead of `_mxh` (a NameError on the two attacks that
reach that loop — caught by `repro.py` reporting "name '_mh' is not
defined" on R16-C and R16-E, fixed, re-spliced, regenerated, and
re-verified 0/5); and `_cb_size` treated an empty stack as the
`<html>` root on both axes, which wrongly hid a `height:100%` div in
an auto-height parent (battery positive `css-pct-height-auto-parent`
failed; fixed so a top-level fragment element's height fallback is
`"auto"` and only the `<html>` element itself gets the viewport on
both axes).

Negative controls (`repo/evals/negative_controls/div_negative_controls.py`,
report `repo/reports/div-negative-controls-v1.5.11.json`,
`validator_version` "FIX-R16 HTML5/CSS-visibility review-only
validator", `passed: true`, `failures: []`):

- marker-only 0/100 pass, correct 100/100 pass, positive variants
  20/20 pass (`html-option-label-empty`), adversarial **0/4020
  pass** (201 variants × 20 tasks: 199 review-only + 2
  parallel-collab; the 7 new R16 variants each 0/20; all 194 old
  variants still 0/20). The positive-variant mechanism (`_positive` /
  `POSITIVE_VARIANTS`) is new in this round, so the deliverable
  itself contains the `html-option-label-empty` positive test rather
  than only the work-dir battery.

## Step 6 — Regeneration and re-verification

`generate_tasks.py` re-run: exactly 20 files changed, all
`evals/tasks/div/div-review-only-*/hidden_test.py`; task.json /
acceptance.json hashes changed 0; registry diff vs the v1.5.10
delivery ZIP: 20 entries, all `hidden_test_sha256`, nothing else
(verified by a direct hash diff against the ZIP's registry,
`~/workspace/relaylint/fix-r16-work/check_regen_diff.py`).
`tests/test_div_derivable.py` 5/5 (pytest 9.2.0, isolated venv
`~/workspace/relaylint/fix-r15-venv/`, Python 3.12.3).

Leak audit (`evals/div_leak_audit.py`): PASS — leak=False, 20/20
distinct normalised task.json / hidden_test.py bodies per stratum, 100
unique root causes, 100 unique template ids, intra-goal Jaccard max
0.7297 (0.7714 de-numbered) < 0.8, cross-family max 0.4, 0 shared
repo/root-cause pairs, 0 marker leaks. (Identical numbers to R15, as
expected — the task corpus did not change, only the validator.)

60 frozen review-only live outputs re-verified
(`evals/negative_controls/reverify_review_only_live.py`): **51 pass /
9 fail, mismatches=0** — identical to the frozen tally. The 009/094
legitimate paraphrases are still rejected by the strict alternatives
(disclosed false negative, frozen verdict unchanged; alternatives NOT
widened to make the numbers look better).

## Step 7 — Gates and state

`repo/reports/R2_GATE.json` → gate R16-post-fix, decision
fix_r16_complete_awaiting_new_review; verdict inconclusive;
comparative_claims unproven; PASS scope remains the reviewer's box:
engineering fixes + offline acceptance + delivery integrity, NOT
confirmatory non-inferiority. **P1-01 is explicitly recorded as NOT
closed before this round** (the reviewer's requirement — see
`decision_note` and the new `p1_01_status_before_round` field in the
gate). `run-state.json`: FIX-R16 entry added,
current_task_id FIX-R16, next_action synced to the real state (next
review round 2 in the same new conversation). P2-06 remains PARTIAL
(historical preregistration external-timestamp gap, cannot be
backfilled). P2-08 CLOSED (direct re-check: v1.5.11rc1, v1.5.11.1,
xv1.5.11x each exit 2, no file written — re-run for this delivery).
P2-11 / P2-12 / P2-13 stay CLOSED (dual-aperture diff below).

## Step 8 — Full verification (reproducible environment)

- Python 3.12.3, interpreter
  `/home/hatch/workspace/relaylint/mcp-venv/bin/python` (isolated venv).
- Full unittest: **248 tests OK (skipped=1) in 49.461s** (log
  `repo/reports/gate-unittest-v1.5.11.txt`). This is the delivery-side
  run, recorded as such — it is NOT presented as the reviewer's
  reproduction.
- Acceptance runner (`tools/run_acceptance.py`): **30 pass / 1 skip /
  0 fail** (AC-27 skips: the MCP SDK is not importable under
  `/usr/bin/python3` — `ModuleNotFoundError`; in R15 it passed
  because the SDK 1.29.0 was importable in the mcp-venv and the real
  SDK stdio loop ran. The skip is an environment difference, not a
  product change; the acceptance JSON records counts
  pass 30 / fail 0 / skip 1 / not_implemented 0, required_failed []).
- Smoke test (`evals/negative_controls/smoke_div_validator.py`):
  exit 0, all blocks incl. R14 pass.
- Derivability: 5/5 (pytest 9.2.0 in `~/workspace/relaylint/fix-r15-venv/`).
- Leak audit: PASS (above).

## Step 9 — Delivery and archive (no new live run)

Delivery v1.5.11: `RelayLint_R16_Validator_v1.5.11_Delivery_2026-11-17.zip`
[figures filled in R16_DELIVERY.md after build]. Live data is UNCHANGED
from v1.5.0: 300 runs (native 97/100, plain 96/100, relaylint 97/100),
tokens 5,739,129 / 7,500,000, 301 calls, cost unknown (null). No new live
run was made for this delivery. The ZIP was built with an explicit
`--out` (`tools/build_delivery.py --out <path>`). P2-08 direct re-check
before the build: `v1.5.11rc1`, `v1.5.11.1`, `xv1.5.11x` each exit 2,
no file written.

`R15_DELIVERY.md` is included in the v1.5.11 ZIP (it was written after
the v1.5.10 build, per the standing convention); `R16_DELIVERY.md` is
written after the build and is NOT in the v1.5.11 ZIP.

## Remaining limitations (not claimed as covered)

- The CSS visibility model is still a heuristic subset of real CSS:
  it covers the properties in `_HIDE_PROPS` / `_VIS_NEUTRAL_PROPS`
  plus the mechanisms above; anything outside that set fails closed
  rather than being judged visible, and anything inside it is judged
  by the model's own rules, not by a browser engine. No Chromium or
  WeasyPrint exists on this VM, so there is no real browser-rendering
  verification in this round — the font fill computation is verified
  numerically and the layout geometry by unit tests (the battery),
  not by rendering. That limitation is stated here, not hidden.
- Font glyph verification coverage boundary: only sfnt TrueType /
  OpenType-with-glyf and WOFF are parsed; CFF outlines, WOFF2 and
  unknown formats are unjudgeable (fail-closed). `local()` sources are
  unjudgeable. The fill computation subdivides quadratic curves (8
  steps); the filled area is exact for straight-line contours and
  approximate for curves (the sign, which is what the visibility
  judgement uses, is robust). The character set judged is the union
  of the finding/evidence text; an element whose own text is only a
  subset of it can be under-hidden when a font hides only some
  characters. The `bolder`/`lighter` weight is approximated (700/300)
  without the parent's weight.
- Percentage-dimension boundary: a percentage width with no definite
  ancestor resolves against the viewport (unknown) and fails closed
  when it clips — that is the reviewer's instruction, but it means a
  `width: 50%; overflow: hidden` div in a plain document is hidden
  by this validator although a real browser would show its (short)
  line; no existing battery, live-output or negative-control case has
  that shape, so it does not change any recorded tally. A percentage
  height with no definite ancestor behaves as auto (per CSS), except
  for the `<html>` element itself (viewport). An inline element with
  a width/max-width declaration gets a `box_w` although CSS ignores
  width on non-replaced inlines — descendants' percentage widths
  then resolve against it instead of the nearest block ancestor (a
  documented approximation; these docs use block containers).
  A definite min-width is not used as a lower bound on the
  horizontal window (an auto-width element with a definite min-width
  inside an unknown-width ancestor is hidden, although the min-width
  floors its window).
- Horizontal clip geometry boundary: the line-width bounds are
  0.2em/character (below) and 1.0em/character (above) — heuristic
  bounds on real fonts, not per-font metrics; the "sub-character
  window" rule (a visible strip narrower than one character's
  minimum advance cannot show a whole character) is a readability
  judgement, not a pixel measurement. The text-indent rule only
  concludes for single-line elements with left alignment (other
  alignments and wrapped elements are not concluded). Padding is not
  modelled (the window is the content-box width, not the padding
  box). The strut subtlety from R15 (an inline child overriding a
  huge ancestor line-height is still pushed down by the ancestor's
  strut) is still not modelled.
- A `body { height: N%; overflow: hidden }` rule in a `<style>` block
  is merged into the document-root hard check, whose containing
  block is the viewport (unknown) — so it hides the whole document,
  although a real browser resolves a body's percentage height against
  an auto-height `<html>` (auto, no clip). No existing case has that
  shape.
- Line-height combination boundary: the rule is the sound bound
  (baseline ≥ lh/2 below the line-box top), not a literal layout;
  `normal` is taken as 1.5× font-size.
- Negation handling is still clause-level (`_neg` / `_retracted`),
  unchanged by this fix.
- Comparative claims (non-inferiority, superiority, cost saving)
  remain unproven; the 60-output reverify and the 300-row live data
  are unchanged from v1.5.0. The 009/094 false negatives are still
  frozen as disclosed.
