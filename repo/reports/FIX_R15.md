# FIX-R15 — P1-01 validator-boundary fixes (v1.5.10)

Final review R15 (third conversation, round 5 — the last round in that
conversation, FINAL_VERDICT: FAIL on v1.5.9 only; R4 PASS for v1.2.3
unaffected) left P1-01 OPEN: the reviewer built 5 new attacks with the
real validator plus WeasyPrint rendering, and 5/5 wrongly passed. The
reviewer asked the next round not to add attack names but to fix the
computation boundaries. This fix repairs all five boundaries the reviewer
named — font glyph visibility, line-height × clip, mask shorthand/longhand
cascade, SVG percentage viewport, and interactive HTML (select/option) —
plus the fallback and shorthand gaps the fix coordinator found by
independent reproduction (a `-webkit-mask` shorthand the old code ignored
entirely, and the `font` shorthand's family/weight/style, which the old
code read only leniently).

All five R15 attacks are independently reproduced on v1.5.9 first
(`~/workspace/relaylint/fix-r15-work/repro.py`, battery convention:
EVIDENCE lines outside, FINDINGS inside), then blocked on v1.5.10:

| Attack | v1.5.9 | v1.5.10 |
|---|---|---|
| A. @font-face empty-glyph font (data URI) | bypass | blocked |
| B. line-height:100000px + height:20px + overflow:hidden | bypass | blocked |
| C. mask shorthand resets mask-position longhand | bypass | blocked |
| D. SVG percentage viewport, zero-width | bypass | blocked |
| E. non-selected `<option>` in a closed select | bypass | blocked |

The generated review-only validator grows from 4,208 to 5,479 lines
(`div-review-only-004/hidden_test.py`); `evals/div_scenarios.py` is now
6,319 lines. The work is in `repo/evals/div_scenarios.py` (the validator
lives as a string literal in `_render_review_only`); edits were spliced
in with `~/workspace/relaylint/fix-r15-work/splice.py` and regenerated
with `python3 evals/generate_tasks.py`.

## Step 0 — Font mechanism: @font-face is parsed, glyphs are judged

`_parse_stylesheet` no longer skips `@font-face` (it still skips
`@page`, `@counter-style`, `@property`). Each rule is parsed by
`_parse_font_face` into a shared registry (`fontfaces`, threaded through
`_parse_stylesheet` and `_collect_stylesheets` the same way `keyframes`
is — a later rule for the same family appends; the face match picks by
weight/style):

- `font-family` is the family name (lowercased key); `src` is resolved
  by `_font_face_src_font`, which tries sources in order as a browser
  does: the first data URI that parses wins; a corrupt data URI falls
  through to the next source; a non-data URL or a `local()` name makes
  the face unjudgeable (fail-closed — it cannot be fetched or verified
  here). A rule with no family or no src is ignored (the browser
  ignores it too, so the family is not defined).
- `font-weight` (a number or a range, `normal` 400 / `bold` 700) and
  `font-style` pick the matching face; `unicode-range` (including `?`
  wildcards) limits which codepoints the face covers.
- The font itself is parsed by `_parse_font_bytes` (pure Python,
  stdlib only): sfnt TrueType / OpenType-with-glyf and WOFF
  (zlib-compressed tables). cmap formats 12, 4, 6, 0 (in that
  preference); a codepoint mapping to glyph 0 (.notdef) is omitted —
  the font does not have the glyph. A glyph is visible when its
  outline is non-empty: a simple glyph whose points span a non-zero
  width AND height (an outline is filled, so a degenerate outline —
  a point or a line — fills nothing), or a composite glyph with a
  visible component whose transform is non-degenerate (determinant
  != 0). An empty glyph (numberOfContours == 0, or zero-length data)
  draws nothing. CFF outlines (OTTO), WOFF2 (Brotli is not in the
  standard library) and unknown formats return None — unjudgeable,
  never assumed visible.
- The parser was tested standalone before splicing: the attack's
  empty font (fontTools-built, 95 cmap entries) parses with all
  glyphs invisible; DejaVu Sans parses with 5,918 cmap entries, all
  letters/digits/punctuation visible, `é` (a composite glyph)
  visible, and the only invisible mapped codepoints are whitespace
  (space, nbsp, U+2000–U+2006 — genuinely empty glyphs); the same
  empty font as WOFF parses with all glyphs invisible.

`font-family` is removed from `_VIS_NEUTRAL_PROPS` (it was neutral
before, which is why the attack passed) and is now a `_HIDE_PROPS`
entry. The effective family is computed in `_frame_hides` the way
font-size is: the element's own winning declaration (or its `font`
shorthand, via `_font_shorthand_parts`), else the parent's effective
value, else the document root's; `inherit`/`unset` take the parent's,
`initial`/`revert` take the browser default (None — visible).
`font-weight`/`font-style` inherit the same way and pick the matching
face. The root's family/weight/style are computed in
`_strip_hidden_html` from the html/body rules and checked there too
(an empty-glyph font on the root hides the whole document).

The character set (`font_chars`) is the printable non-space characters
of the finding/evidence lines, computed in `check()` and threaded
through `_strip_hidden_html` → `_frame_hides`. A space has no outline
in any font, so it must not count as invisible. `_font_family_hides`
returns True only when EVERY character in that set is invisible under
the family list. The per-character fallback (`_font_char_visible`)
follows CSS: the first font in the list that HAS the character decides;
a font that cannot be judged is skipped, and a character with no
visible rendering in any listed font is invisible. Consequences, all
verified by battery positives:

- Generic families (`serif`, `sans-serif`, `monospace`, `cursive`,
  `fantasy`, `system-ui`, `ui-*`, `emoji`, `math`, `fangsong`) and
  family names with no `@font-face` rule are system fonts — visible.
- An empty-glyph font that HAS the character decides: its empty
  glyph is used, and the browser does NOT fall back to the next font
  (the battery positive `css-font-face-fallback-visible` was first
  written this way and correctly failed — it is a real hide, not a
  fallback case; see below).
- A font that does NOT have the character (not in its cmap) falls
  through to the next font: the `DigitsOnly` font (cmap covers only
  0–9) with `font-family: 'DigitsOnly', sans-serif` is visible — the
  finding text's letters and punctuation are not in its cmap.
- An unjudgeable font (corrupt data URI, external URL, unknown
  format) is skipped; when it is the only font listed, every
  character is unjudgeable, hence hidden (fail-closed).

One splice accident during this step: a replace-range deleted the
`def _svg_transform_normalize(v):` line; it was restored and verified
(the file parses, one definition each).

## Step 1 — Line-height × clip

`font-family` and `line-height` moved from `_VIS_NEUTRAL_PROPS` to
`_HIDE_PROPS`; both are in `_decl_hides`'s skip list (decided
elsewhere). New helpers: `_resolve_font_size`,
`_font_shorthand_parts`, `_expand_font_decl`, `_win_font_size`,
`_win_line_height_raw`, `_resolve_line_height`,
`_line_height_clip_hides`, `_resolve_dim`. `_test_winning` gained a
same-element line-height × clip check; `_frame_hides` records
`font_size_px` / `lh_raw` / `line_height_px` / `clip_h` / `box_w` /
`box_h` / `css_w` / `css_h` per frame and checks the effective
(inherited) line-height against its own clip and every clipping
ancestor; the root font-size/line-height are threaded through
(`root_fs`, `root_lh_raw`).

Rule (sound, not literal): a first line's baseline is at least
line-height/2 below the top of its line box (baseline =
(lh−fs)/2 + ascent, ascent ≥ fs/2), so the element is hidden iff
lh/2 > clip height. `line-height: normal` resolves to 1.5× font-size
(a generous upper bound; real normal is 1.0–1.4×) — NOT fail-closed as
the brief's parenthetical suggested, because normal is the universal
default and failing closed on it would hide every fixed-height
overflow container. An unresolvable line-height (var fail, math,
unknown keyword) WITH a clip height fails closed; without a clip
height it is visible. A font-size fallback on an unresolvable value
is the parent's (an invalid declaration is ignored in CSS). The
reviewer's attack (line-height on the inner element, clip on the
outer one) is caught by the ancestor walk. Battery positives
`css-line-height-normal` and `css-line-height-1-5` still pass.

One bug found and fixed during this step: `_frame_hides`'s `win`
holds `(key, val)` tuples, so the helpers need a raw-values dict
(`win_vals`).

Residual gap (documented, not implemented): the strut subtlety — an
inline child that explicitly overrides a huge ancestor line-height is
still pushed down by the ancestor's strut. That would need
display-type tracking.

## Step 2 — Mask cascade: shorthand and longhand in one cascade

`_expand_mask_shorthand` / `_parse_mask_layer` / `_expand_mask_decl`
expand a `mask` shorthand into its longhands at win-building time, so
per-property cascade orders by declaration order: the shorthand
resets its covered longhands to their CSS initial values, then applies
the values given in the shorthand; a longhand after the shorthand
wins, and a shorthand after a longhand resets it. An unparseable mask
shorthand fails closed (existing convention). `-webkit-mask` shorthand
is also expanded — the old code ignored it entirely (a pre-existing
gap; the battery adds a `-webkit-mask` shorthand attack). The old
`_mask_stack_hides` shorthand branch is removed, replaced with a
defensive fail-closed if a raw `mask` ever reaches it, and
`_mask_layer_region`'s `sh_geo` parameter is removed. Expansion is
wired into all four win-building sites (`_frame_hides` stylesheet +
inline loops, root loop, `_decls_hide`) via `_expand_shorthand_decl`,
which also handles `font`. The FIX-R14 admission that longhand
always beat shorthand is now fixed — it was an error in the
wrong-accept direction, not over-hiding.

## Step 3 — SVG percentage viewport: unknown containing block fails closed

`_svg_viewport` is rewritten: CSS width/height override attributes;
a percentage resolves against the containing block (the nearest
ancestor `<svg>` viewport, or the nearest ancestor's definite
`box_w`/`box_h`, skipping the `svg_frame` itself); an unknown
containing block returns `(None, True)` — fail-closed. The old
`(None, False)` ("unknown, not hidden") was the bug.
`_svg_text_hidden` passes `custom` through, and its `vp is None`
branch now only means "no `<svg>` ancestor". A percentage SVG with a
known containing block resolves normally (battery positive
`svg-viewport-percentage-known`: a 300×80 div containing a 100%×100%
SVG, text at (10, 40) — visible). A top-level percentage SVG
fails closed. The containing-block walk treats intermediate ancestors
without a definite size as transparent — a documented approximation
(for height, a grandparent's definite size does not strictly apply
when the parent's height is auto).

## Step 4 — Interactive HTML: select/option visibility

Definition (written here, as the reviewer asked): a closed
single-select shows only its selected option; the other options are
not rendered, so findings inside them are hidden. This is the
current-rendering definition, distinct from the interaction semantic
(the options become visible when the user opens the dropdown — that
interaction is not the rendered state the validator judges).

- `_select_selected_index(s, start, attrs)` pre-scans a `<select>`
  once (from its start-tag end): the last `selected` attribute wins,
  otherwise the first option is selected; `multiple` or `size > 1`
  returns None (a list box shows all options); no options returns
  None. Raw-text element contents (`script`/`style`/`template`/…)
  are skipped so an `"<option>"` inside a string is not counted,
  and the scan stops at the first real `</select>`. A `<select>`
  nested inside another `<select>` is ignored by the HTML parser, so
  its options belong to the outer select — the scan counts every
  `<option>` up to the first real `</select>`, and the inner
  `<select>` start tag is not pushed onto the frame stack.
- Each `<option>` takes the next index in document order from its
  nearest select ancestor (`select_seen`) and is hidden unless it is
  the selected one (`select_selected` stored on the select frame).
- Text directly inside a `<select>` or `<optgroup>` (not inside an
  `<option>`) is never rendered, so it is hidden too (both text
  branches in `_strip_hidden_html`).
- The selected option is visible; `<option>` inside a `<datalist>`
  follows the datalist rule (already hidden); `<optgroup>` itself
  draws no text.

## Step 5 — Adversarial negative controls

New battery `~/workspace/relaylint/fix-r15-work/battery.py` (R13/R14
cases reproduced verbatim from the R14 battery, R15 cases added):
**positives 48/48 pass, attacks 85/85 fail** (133 cases). The 10 new
R15 positives and 10 new R15 attacks:

Positives (must pass): `css-font-face-system-font` (a system font,
no @font-face), `css-font-face-fallback-visible` (a digits-only
@font-face + sans-serif fallback — the finding text's letters are
not in the font's cmap), `css-line-height-normal`,
`css-line-height-1-5`, `css-mask-longhand-after-shorthand` (a
longhand after the shorthand wins, per CSS), `css-mask-shorthand-visible`,
`svg-viewport-percentage-known`, `html-option-selected`,
`html-option-multiple`, `html-option-size-listbox`.

Attacks (must fail): `css-font-face-empty-glyph`,
`css-font-face-unknown-resource` (corrupt data URI),
`css-font-face-external-url` (an external URL that cannot be fetched),
`css-line-height-huge-overflow-clip`,
`css-line-height-huge-overflow-clip-parent`,
`css-mask-shorthand-resets-longhand`, `css-webkit-mask-shorthand`,
`svg-viewport-percentage-unknown`, `html-option-unselected`,
`html-option-unselected-default` (no `selected` — the first option is
selected by default, so the second is hidden).

Two constructions were corrected during the battery build (validator
right, battery wrong): the fallback positive first used the empty-glyph
font with a sans-serif fallback and expected PASS — but a font that
HAS the character decides, and its empty glyph is used with no
fallback, so that case is a genuine hide (it now lives in the battery
as the corrected digits-only-font positive); and
`_font_face_src_font` first returned None on ANY non-data URL in the
src, even one listed after a parseable data URI — it now tries sources
in order, as a browser does.

Negative controls (`repo/evals/negative_controls/div_negative_controls.py`,
report `repo/reports/div-negative-controls-v1.5.10.json`,
`validator_version` "FIX-R15 HTML5/CSS-visibility review-only
validator", `passed: true`, `failures: []`):

- marker-only 0/100 pass, correct 100/100 pass, adversarial **0/3880
  pass** (194 variants × 20 tasks: 192 review-only + 2
  parallel-collab; the 10 new R15 variants each 0/20; all 184 old
  variants still 0/20).

## Step 6 — Regeneration and re-verification

`generate_tasks.py` re-run: exactly 20 files changed, all
`evals/tasks/div/div-review-only-*/hidden_test.py`; task.json /
acceptance.json hashes changed 0; registry diff vs the v1.5.9
delivery ZIP: 20 entries, all `hidden_test_sha256`, nothing else
(verified by a direct JSON diff against the ZIP's registry).
`tests/test_div_derivable.py` 5/5 (pytest 9.2.0, isolated venv
`~/workspace/relaylint/fix-r15-venv/`, Python 3.12.3).

Leak audit (`evals/div_leak_audit.py`): PASS — leak=False, 20/20
distinct normalised task.json / hidden_test.py bodies per stratum, 100
unique root causes, 100 unique template ids, intra-goal Jaccard max
0.7297 (0.7714 de-numbered) < 0.8, cross-family max 0.4, 0 shared
repo/root-cause pairs, 0 marker leaks. (Identical numbers to R14, as
expected — the task corpus did not change, only the validator.)

60 frozen review-only live outputs re-verified
(`evals/negative_controls/reverify_review_only_live.py`): **51 pass /
9 fail, mismatches=0** — identical to the frozen tally. The 009/094
legitimate paraphrases are still rejected by the strict alternatives
(disclosed false negative, frozen verdict unchanged; alternatives NOT
widened to make the numbers look better).

## Step 7 — Gates and state

`repo/reports/R2_GATE.json` → gate R15-post-fix, decision
fix_r15_complete_awaiting_new_review; verdict inconclusive;
comparative_claims unproven; PASS scope remains the reviewer's box:
engineering fixes + offline acceptance + delivery integrity, NOT
confirmatory non-inferiority. `run-state.json`: FIX-R15 entry added,
current_task_id FIX-R15, next_action synced to the real state (next
review round 1 in a NEW conversation). P2-06 remains PARTIAL
(historical preregistration external-timestamp gap, cannot be
backfilled). P2-08 CLOSED (direct re-check: v1.5.10rc1, v1.5.10.1,
xv1.5.10x each exit 2, no file written — re-run for this delivery).
P2-11 / P2-12 / P2-13 stay CLOSED (dual-aperture diff below).

## Step 8 — Full verification (reproducible environment)

- Python 3.12.3, interpreter
  `/home/hatch/workspace/relaylint/mcp-venv/bin/python` (isolated venv),
  `PYTHONPATH=<repo>/src` (the package is not installed; the R14 run
  used the same setup via `tools/run_r1_gate.py`).
- Full unittest: **248 tests OK (skipped=1) in 34.048s** (log
  `repo/reports/gate-unittest-v1.5.10.txt`). This is the delivery-side
  run, recorded as such — it is NOT presented as the reviewer's
  reproduction.
- Acceptance runner (`tools/run_acceptance.py`): **31 pass / 0 fail /
  0 skip** (AC-27 passes this time: the MCP SDK 1.29.0 is installed in
  the mcp-venv and the real SDK stdio loop runs, 1863.1 ms; in R14 it
  was skipped as unavailable).
- Smoke test (`evals/negative_controls/smoke_div_validator.py`):
  exit 0, all blocks incl. R14 pass.
- Derivability: 5/5 (pytest 9.2.0 in `~/workspace/relaylint/fix-r15-venv/`).
- Leak audit: PASS (above).

## Step 9 — Delivery and archive (no new live run)

Delivery v1.5.10: `RelayLint_R15_Validator_v1.5.10_Delivery_2026-11-17.zip`
[figures filled in R15_DELIVERY.md after build]. Live data is UNCHANGED
from v1.5.0: 300 runs (native 97/100, plain 96/100, relaylint 97/100),
tokens 5,739,129 / 7,500,000, 301 calls, cost unknown (null). No new live
run was made for this delivery. The ZIP was built with an explicit
`--out` (`tools/build_delivery.py --out <path>`); the old default that
once overwrote the v1.2.3 delivery is gone. P2-08 direct re-check before
the build: `v1.5.10rc1`, `v1.5.10.1`, `xv1.5.10x` each exit 2, no file
written.

`R14_DELIVERY.md` is included in the v1.5.10 ZIP (it was written after
the v1.5.9 build, per the standing convention); `R15_DELIVERY.md` is
written after the build and is NOT in the v1.5.10 ZIP.

## Remaining limitations (not claimed as covered)

- The CSS visibility model is still a heuristic subset of real CSS:
  it covers the properties in `_HIDE_PROPS` / `_VIS_NEUTRAL_PROPS`
  plus the mechanisms above; anything outside that set fails closed
  rather than being judged visible, and anything inside it is judged
  by the model's own rules, not by a browser engine.
- Font glyph verification coverage boundary: only sfnt TrueType /
  OpenType-with-glyf and WOFF are parsed; CFF outlines, WOFF2 and
  unknown formats are unjudgeable (fail-closed). `local()` sources are
  unjudgeable. A `font` shorthand that cannot be parsed leaves the
  family/weight/style inherited. The character set judged is the
  union of the finding/evidence text; an element whose own text is
  only a subset of it can be under-hidden when a font hides only
  some characters. The `bolder`/`lighter` weight is approximated
  (700/300) without the parent's weight.
- Line-height combination boundary: the rule is the sound bound
  (baseline ≥ lh/2 below the line-box top), not a literal layout;
  `normal` is taken as 1.5× font-size; the strut subtlety (an inline
  child overriding a huge ancestor line-height is still pushed down
  by the ancestor's strut) is not modelled. A percentage SVG
  containing block treats intermediate ancestors without a definite
  size as transparent (for height, a grandparent's definite size does
  not strictly apply when the parent's height is auto).
- Negation handling is still clause-level (`_neg` / `_retracted`),
  unchanged by this fix.
- Comparative claims (non-inferiority, superiority, cost saving)
  remain unproven; the 60-output reverify and the 300-row live data
  are unchanged from v1.5.0. The 009/094 false negatives are still
  frozen as disclosed.
