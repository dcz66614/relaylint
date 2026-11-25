# FIX-R17 — P1-01 font-pixel / marker-readability fixes (v1.5.12)

Final review R17 (new conversation, round 2, GPT-6 + Extra High) on v1.5.11:
FINAL_VERDICT: FAIL — v1.5.11 only; the R4 PASS for v1.2.3 is unaffected.
Decisive reason P1-01 still OPEN. This time the reviewer found a Chromium
executable and verified with real Chromium rendering + element screenshots +
font-load state, constructing 3 new false accepts:

- (A) `font-size-adjust: 0` — `.findings{font-family:Arial,sans-serif;
  font-size:16px;font-size-adjust:0;}`. The validator treated
  font-size-adjust as a neutral property (hidden_test.py line 259 listed it
  in `_VIS_NEUTRAL_PROPS`; lines 239–245 described that set as properties
  that do not change text visibility). Chromium reported computed
  font-size 16px, font-size-adjust 0, element height 0px, 0 non-white
  pixels in the screenshot.
- (B) 1 font-unit glyph — a legal TrueType built with FontTools mapping
  every printable ASCII character to one glyph, a 1×1 font-unit rectangle
  (positive outline area). 16px size, loaded via data URI. Chromium font
  load state `loaded`, element height 72px, 0 non-white pixels. The R16
  judgement was "net fill area > 0", which proves nothing about whether
  any pixel is actually rasterised at the target size / units-per-em.
- (C) Horizontal clip leaving only a hyphen — `#finding{width:65px;
  overflow:hidden;white-space:nowrap;text-align:left;text-indent:55px;
  font:16px mo…}`. Chromium shows only a `-`; the 65px window minus the
  55px first-line indent leaves 10px, not enough for the FINDING-1 or
  FINDING-2 marker. hidden_test.py lines 5395–5397 hid only when
  text-indent >= window, so 55px < 65px did not hide. The validator
  checked that the complete text exists in the DOM, not that the finding
  marker is actually readable.

The reviewer also confirmed: all five known R16 attack classes still
REJECT, and the reviewer's own equivalent inputs for the unknown-quantity
fail-closed probes all REJECT. But the delivery evidence had one confirmed
inconsistency (see "Evidence-traceability corrections" below): the three
layout unknown-mechanism probes that FIX_R16.md claimed were in the
battery and the negative controls were in neither deliverable.

Per the reviewer's minimum rework and its explicit instruction — do not
close this round by adding three more attack names; fix the computation
model — this fix repairs calculation boundaries: font-property
classification, font pixel visibility, and finding-marker readability.

## Independent reproduction (v1.5.11, before the fix)

Script `~/workspace/relaylint/fix-r17-work/repro_r17.py` (fontTools 4.46.0),
against the v1.5.11 div-review-only-004 hidden_test.py. All three
reproduced (validator returned True = bypass):

- font-size-adjust:0 → True
- 1 font-unit glyph (self-built TTF: every printable ASCII glyph a 1×1
  font-unit rectangle, area 1, upm 1000; at 16px a glyph covers
  0.000256 px²) → True
- width:65px + text-indent:55px → True
- Two positive controls stayed True: font-size-adjust:none, and
  text-indent 20px on an 800px window.

After the fix, the same script against the new validator: **3/3 bypasses
now FAIL (0/3 bypass), both positive controls still True.**

## Evidence-traceability corrections (FIX_R16.md is a historical record and is NOT rewritten)

The R17 reviewer found, and this round confirms by grep (count 0 in both
files), three errors in FIX_R16.md's evidence claims. Each is corrected
here and in the deliverables themselves:

1. **Three layout unknown-mechanism probes were claimed in the battery
   and the negative controls but were in neither.** The probes
   `css-layout-pct-height-unknown-cb`,
   `css-layout-pct-width-unknown-cb`, `css-layout-unjudgeable-var-width`
   appeared only in the prose of FIX_R16.md. They are now real entries:
   - `repo/evals/negative_controls/div_negative_controls.py` — adversarial
     branches (copied verbatim from `battery_r16.py`), now in
     `ADVERSARIAL_VARIANTS` and in the JSON output.
   - `repo/reports/div-negative-controls-v1.5.12.json` — grep count 22
     each (20 task runs + per-variant entries); each is
     `{'pass': 0, 'fail': 20}`.
   - `repo/evals/negative_controls/battery_r17.py` — attack entries
     (see below).
   The R16 battery itself (154 items) did contain the three probes and
   they all FAILED on v1.5.11 — the claim "the probes execute and
   fail-closed" was true of the battery file, false of the delivered
   negative-controls program and JSON. The distinction is now explicit.
2. **P2-08 execution record used a `--version` flag the build script
   never accepted.** `run-state.json` (FIX-R16 entry) recorded
   `python3 tools/build_delivery.py --version v1.5.11rc1 --out
   /tmp/p208-test-v1.5.11rc1.zip`. `tools/build_delivery.py` accepts
   only `--root` and `--out`; the version check parses the version token
   out of the `--out` filename and compares it with MANIFEST.json's
   `delivery_version`. Corrected in `run-state.json`: the single bogus
   entry is replaced by three real entries
   (`python3 tools/build_delivery.py --out
   /tmp/p208-test-v1.5.11rc1.zip` etc.), each exit 2, no file written.
   The R17 reviewer re-ran the check in the correct form and confirmed
   exit 2; re-verified in this round (2026-11-17, MANIFEST
   delivery_version still 1.5.11 at that point). The function itself
   (P2-08) was and remains CLOSED; only the record was wrong.
3. **battery_r16.py lived outside the delivery package.** The R16
   battery (154 items) existed only in
   `~/workspace/relaylint/fix-r16-work/battery_r16.py`, a work directory
   outside the package, so the battery could not be rebuilt from the
   delivery alone. Fixed: `repo/evals/negative_controls/battery_r17.py`
   now lives inside the package (self-contained, resolves the repo from
   its own path), carries all R13–R16 positives/attacks verbatim plus the
   R17 additions, and is part of the v1.5.12 delivery.

A full audit of the other `run-state.json` command records (129 distinct
commands) was done in this round. Findings: the `--version` record above
was the only one with a flag the target script never accepted. Three
records concatenated two sequential commands into one `command_args`
array (FIX-R2, FIX-R3: `generate_manifest.py` + `build_delivery.py`;
FIX-R5: `generate_tasks.py` + `div_leak_audit.py`); each has been split
into two entries, content unchanged — for the FIX-R2/FIX-R3 builds the
era's `build_delivery.py` still had a default `--out`, so no `--out`
flag is recorded. The remaining non-literal records are prose summaries
(`python3 -c <description>`, one `write <path>` action) or scripts that
lived in /tmp and are gone with VM restarts; they describe real work but
are not re-runnable verbatim, and are left as-is rather than rewritten
into invented literal commands. This audit is recorded here, not by
silently rewriting history: every changed entry carries a
"[FIX-R17 correction: …]" note.

## Step 0 — Font-property classification audit

`_VIS_NEUTRAL_PROPS` in `repo/evals/div_scenarios.py` was re-audited
property by property. The old comment's blanket claim ("properties that
do not change text visibility") is gone: every retained entry now carries
its reason in the code comment, and the two properties that can change
effective glyph size moved to `_HIDE_PROPS`.

| Property | Decision | Basis |
|---|---|---|
| `font-size-adjust` | **Moved to `_HIDE_PROPS`** | Scales the effective font size. `0` → effective size 0 → hidden; `N > 0` → effective size = font-size × N / x-height ratio (see Step 1), ratio unknown (system font, or a face without OS/2 sxHeight) → fail-closed; `none` / `from-font` / absent → no effect (from-font is the identity rescale for the font used — the first-available vs actually-used font mismatch is a disclosed residual). Handled in `_frame_hides` with inheritance (see below). |
| `font-variation-settings` | **Moved to `_HIDE_PROPS`** | `normal` → no effect; any other value (e.g. `'wght' 100`) → fail-closed, because the axis ranges of the matched variable font are unknown. Handled in `_decl_hides` (`return v != "normal"`). |
| `font-style`, `font-weight`, `font-variant`, `font-stretch` | Stay neutral | Only select which face of a family is used; face selection is already handled by `_font_face_match`. |
| `font-kerning` | Stay neutral | Only changes inter-glyph spacing. |
| `font-feature-settings` | Stay neutral | Only changes glyph forms (ligatures, small caps); never removes a glyph. |
| `font-optical-sizing` | Stay neutral | Only changes outline detail along the opsz axis. |
| `font-synthesis` | Stay neutral | Only adds synthetic bold/oblique/small-caps rendering; never removes a glyph. |
| `font-display` | Stay neutral | Only valid inside `@font-face`; ignored as an element declaration. |
| `font-language-override` | **Neither set → fail-closed** | Not in `_HIDE_PROPS`, not neutral: a winning declaration of it hides the element under the FIX-R13 unknown-property rule. |

`font-size-adjust` needs the font's x-height ratio, so it is resolved in
`_frame_hides`, not in `_decl_hides` (which has no font context): the
winning value is inherited down the frame tree (`frame["font_size_adjust"]`,
root value passed as `root_font_size_adjust` from `_strip_hidden_html`),
then `_resolve_font_size_adjust(fs_px, fsa_raw, ratio)` computes the
effective size. `!important` is stripped by `_clean_val` (with a second
regex strip at the inheritance-keyword check). The root check in
`_strip_hidden_html` applies the same resolution. `from-font` is treated
as the identity rescale (no ratio lookup); the residual is that the
identity holds for the font actually used, which may differ from the
first available parsed font (see "Remaining limitations").

## Step 1 — Font pixel visibility

`_font_glyph_visible` (R16) returned "net fill area > 0". That is
necessary but not sufficient: a glyph with positive area can still cover
zero rasterised pixels. The new rule converts outline area to pixel
coverage at the effective font size:

> **pixel coverage = fill area (sq font units) × (font-size / units-per-em)²**
> **visible iff coverage ≥ 1 pixel; < 1 → hidden;**
> **units-per-em or font size unknowable → fail-closed.**

Changes in `repo/evals/div_scenarios.py`:

- `_parse_sfnt_tables` now also returns `"upm"` (head table, offset 18,
  uint16) and `"x_height"` (OS/2 table, version ≥ 2 and length ≥ 88,
  offset 86, int16 sxHeight, stored only if > 0), plus an `"area"`
  dict of glyph index → net fill area.
- New `_font_glyph_area` returns the net fill area or None
  (unjudgeable); `_font_glyph_visible` is now its bool wrapper for the
  remaining callers.
- `_font_char_visible` and `_font_family_hides` take a new `fs_px`
  parameter and apply the coverage formula with the ≥ 1 px threshold.
- New `_first_font_x_ratio` (first parsed font's sxHeight/upm) and
  `_resolve_font_size_adjust(fs_px, fsa_raw, ratio)`: `none` /
  `from-font` / absent → unchanged; `0` → 0.0; `N > 0` → fs × N /
  ratio, ratio unknown → fail-closed; two-value metric syntax, `var()`,
  or unparseable value → fail-closed.
- `_frame_hides` computes the effective size `eff_fs` from the inherited
  font-size-adjust and passes it to `_font_family_hides`; unknown
  effective size → hidden, `eff_fs <= 0` → hidden.

Calibration (16px, the R17 attack size):

- TINY test font (built by `~/workspace/relaylint/fix-r17-work/build_r17_fonts.py`,
  2,868 B, upm 1000, no OS/2, glyph area 1): coverage
  1 × (16/1000)² = **0.000256 px² → hidden**. This is the R17-B font
  (the reviewer's 1-unit rectangle at 2048 upm would be 0.0078 px² —
  also hidden).
- REAL test font (3,172 B, upm 1000, OS/2 v2, sxHeight 500, ratio 0.5,
  glyph area 250000): coverage 250000 × (16/1000)² = **64 px² →
  visible**; with font-size-adjust 0.05 the effective size is 1.6px and
  coverage is 250000 × (1.6/1000)² = **0.64 px² → hidden**.
- Sanity: DejaVu 'A' (area 678360, upm 2048) at 16px covers
  678360 × (16/2048)² ≈ **41.4 px² → visible**. Normal fonts are not
  misjudged.

## Step 2 — Finding-marker readability

Clipping is now judged at the marker level, not at "is the whole text
still in the window". `text_metrics` in `check()` grew from
`(min_len, max_len)` to a 5-tuple
`(min_len, max_len, marker_len, marker_off_lo, marker_off_hi)`:
`marker_len` is the length of the finding-marker token (`FINDING-N`,
9 characters), `marker_off_lo/hi` the smallest/largest offset of a
marker inside a finding line (default 2, from the `## FINDING-1: `
prefix).

- New `_marker_span_bounds(ta, ti, off_lo, off_hi, mlen, fs_px, win_w,
  l_min, l_max)` returns the marker span's maximum start and minimum
  end for the frame's alignment (left/right/centre; unknown alignment
  takes the most favourable bound over alignments).
- Horizontal clipping (single line, nowrap/pre, overflow-x clipped):
  after the existing text-indent rule, a marker-level rule hides when
  the visible character count (lower bound: 0.2em per character) is
  smaller than the marker length — a lone hyphen or a marker fragment
  does not count as readable. Wrapped text: if every line is longer
  than the window, use the left bound; if the text fits, use the
  alignment bound; in between, hide only when both bounds agree the
  marker is unreadable. Undecidable text-indent → fail-closed.
- New `_line_height_marker_clip_hides(lh_px, fs_px, clip_h)`: the clip
  hides when `clip_h < (lh_px + fs_px) / 2` — the marker's em-box band
  is cut — and is wired in parallel with the old `lh/2` rule in
  `_test_winning`, in `_frame_hides`' own clip, and in the ancestor
  clip. Undecidable lh/fs with a clip → fail-closed.
- Positive controls: a normal-width, normal-indent complete marker
  still passes (battery positives `css-horiz-text-indent-marker-fits`,
  `css-line-height-marker-clip-fits`).

Worked example (R17-C): 65px window, 55px text-indent, 16px monospace.
Remaining window 10px; at the 0.2em lower bound a character is ≥ 3.2px,
so at most 3 characters are visible — fewer than the 9-character
`FINDING-1` marker → hidden.

## Step 3 — Adversarial negative controls and battery

`repo/evals/negative_controls/div_negative_controls.py` (module docstring
now v1.5.12 / FIX-R17; `validator_version` is
"FIX-R17 font-pixel/marker-readability review-only validator"; output
`div-negative-controls-v1.5.12.json`):

- 10 new adversarial variants: `css-font-size-adjust-zero` (R17-A),
  `css-font-tiny-glyph-1unit` (R17-B, TINY font data URI),
  `css-horiz-text-indent-partial` (R17-C),
  `css-font-size-adjust-tiny-known-ratio`,
  `css-font-size-adjust-unknown-ratio`,
  `css-font-size-adjust-var-unknown`,
  `css-font-variation-settings-wght`,
  `css-line-height-marker-clip-partial` (height 14px / lh 24px / fs
  16px — the old lh/2 rule does not hide, the new marker rule does),
  plus the three restored unknown-layout probes
  `css-layout-pct-height-unknown-cb`, `css-layout-pct-width-unknown-cb`,
  `css-layout-unjudgeable-var-width` (verbatim from `battery_r16.py`).
- 6 new positive variants: `css-font-size-adjust-none`,
  `css-font-size-adjust-known-ratio-visible` (0.5 / ratio 0.5 →
  effective 16px → 64 px²), `css-font-real-glyph-visible`,
  `css-horiz-text-indent-marker-fits` (800px / 20px),
  `css-line-height-marker-clip-fits` (height 20px / lh 24px / fs 16px —
  em-box bottom exactly 20px), `css-font-variation-settings-normal`,
  plus `css-font-size-adjust-from-font` (positive: from-font with no
  parsed font falls back to the unchanged size).
- `ADVERSARIAL_VARIANTS` and `POSITIVE_VARIANTS` tuples updated; the
  TINY/REAL font data URIs are shared constants with the battery.

`repo/evals/negative_controls/battery_r17.py` (NEW, inside the package;
see the traceability correction above): all R13–R16 positives/attacks
verbatim, plus the 7 R17 positives and 11 R17 attacks. Total **169
items: 64 positives + 105 attacks**.

## Step 4 — Regeneration and re-verification

`python3 evals/generate_tasks.py` (308 tasks) after the fix, compared
with the v1.5.11 delivery ZIP (`/tmp/r17-v1511` extract):

- Task tree: exactly **20 changed files**, all review-only
  `hidden_test.py` (004/009/…/099). No other task file changed.
- Registry: only **20 `hidden_test_sha256` values changed**; nothing
  else.
- `task.json` / `acceptance.json` hash changes: **0**.
- `tests/test_div_derivable.py`: **5/5 OK**.
- Leak audit (`evals/div_leak_audit.py`): **leak=False**; 20/20
  distinct digit-normalised task.json and hidden_test.py bodies per
  stratum; 100 unique root causes; 100 unique template_ids.

60 frozen review-only live outputs (`reverify_review_only_live.py`):
**pass=51 fail=9, mismatches=0** — the frozen 51/9 split is unchanged.
The 009/094 legal paraphrases are still rejected by the strict
alternatives list (disclosed false negative); the frozen verdicts were
not touched and the alternatives were not widened to make the numbers
look better.

## Step 5 — Adversarial results

Battery (`battery_r17.py`, new validator): **positives 64/64 pass,
attacks 105/105 fail — 169/169.** Same battery against the OLD v1.5.11
validator: positives 64/64 pass, attacks **97/105 fail** — the 8 new
R17 mechanism attacks all pass on the old validator (the 3
unknown-layout probes already failed there, as in R16).

Negative controls (`div_negative_controls.py`, new validator):
**marker_only pass=0 fail=100 | correct pass=100 fail=0 | positive
pass=140 fail=0 | adversarial pass=0 fail=4240** (211 variants; `swapped`
counts 40 because it applies to two strata: 210×20 + 40 = 4240).
Every new variant is 0/20 in the JSON, including the three restored
probes. `review_only_semantic_proof=True`, `failures=[]`.

Smoke (`smoke_div_validator.py`): **exit 0** — R14 bypasses all fail
as required.

## Step 6 — Gates and state

`repo/reports/R2_GATE.json` updated to the R17 post-fix state: P1-01
recorded as **fixed, awaiting re-review, and explicitly recorded as NOT
CLOSED before this review round** (per the reviewer's requirement);
`comparative_claims` still **unproven**; the PASS scope remains as the
reviewer framed it — engineering fixes + offline engineering acceptance
+ delivery integrity, **not** confirmatory non-inferiority.
`run-state.json`: `current_task_id` FIX-R17, `next_action` synchronised
to the true state (next round is round 3 in the SAME new conversation),
and the P2-08 record corrected (see above). P2-06 remains PARTIAL
(external timestamp limitation, cannot be backfilled); P2-08, P2-11,
P2-12, P2-13 remain CLOSED.

## Step 7 — Full verification (reproducible environment)

- Python 3.12.3, `~/workspace/relaylint/mcp-venv/bin/python`
  (mcp 1.29.0 installed in the venv; system python still has no mcp).
- Full unittest: `~/workspace/relaylint/mcp-venv/bin/python -m unittest
  discover -s tests` → **Ran 248 tests in 33.351s, OK (skipped=1)**.
  Log: `~/workspace/relaylint/fix-r17-work/gate-unittest-v1.5.12.txt`.
- Acceptance (run **in mcp-venv**, unlike the R16 run that used
  /usr/bin/python3 and skipped AC-27):
  `~/workspace/relaylint/mcp-venv/bin/python tools/run_acceptance.py`
  → **31/31 pass, 0 fail, 0 skip**; AC-27 passes (1894.3 ms, real SDK
  stdio loop, compiled context_bytes=953). Log:
  `~/workspace/relaylint/fix-r17-work/gate-acceptance-v1.5.12.txt`.
  (`reports/acceptance-offline.json` counts: pass 31, fail 0, skip 0,
  not_implemented 0; required_failed=[]).
- No new live run. Live data still the v1.5.0 300 rows
  (native 97/100, plain 96/100, relaylint 97/100; main comparison
  +0.01, [−0.060, +0.079]; secondary 0.00, [−0.062, +0.062];
  INCONCLUSIVE; 5,739,129 / 7,500,000 tokens).

## Step 8 — Delivery and archive (no new live run)

Delivery v1.5.12 (validator fix; live data unchanged). Build with an
explicit `--out`; `R16_DELIVERY.md` is included in this package (it was
written after the v1.5.11 build and was not in that ZIP);
`R17_DELIVERY.md` is written after this build and is not in this ZIP.
File counts, byte size, SHA-256 and testzip are in `R17_DELIVERY.md`.
Upload to the Drive RelayLint folder (id
`1kU6waFYUWNkEVxboiMufhBCEcOBbTAcS`); new files uploaded, existing
files replaced with `files update` keeping the same fileId. Diff is
always reported in both calibres (regeneration diff vs ZIP-to-ZIP
diff); P2-12 stays CLOSED.

`.pytest_cache` process fix (third-time prevention): R15 and R16 both
had `.pytest_cache/` swept into the delivery ZIP because
`tools/delivery_common.py`'s `EXCLUDE_DIRS` was only
`{"__pycache__", ".git"}`. Fixed at the root cause in this round:
`".pytest_cache"` added to `EXCLUDE_DIRS` (with a FIX-R17 comment),
and `tools/generate_manifest.py`'s notes line now lists
`**/.pytest_cache/`. `repo/tests/test_build_delivery.py` has no
exclusion assertion and is unaffected. No `.pytest_cache` exists on
disk now; `__pycache__` under `evals/tasks/` (112 directories, created
by the battery/negative-controls imports) is already excluded by the
build script but must still be cleaned before building, and the built
ZIP must be checked for 0 such entries.

## Remaining limitations (not claimed as covered)

Carried from earlier rounds (unchanged): the CSS visibility model is
still a heuristic subset, not a complete CommonMark/HTML5/CSS engine;
negation handling is clause-level, not full semantic parsing; the
review-only alternatives list is deliberately strict (009/094 legal
paraphrases still fail — disclosed false negative, frozen verdicts
untouched); off-screen ±1000px threshold; percentage offsets and
translateX(-100%) are not treated as off-screen; background-clip:text
not modelled; currentcolor contrast checked as black; zero-contrast
only checked when background is explicitly set; font-size hard-hide is
an over-approximation; system fonts are still trusted as visible (no
font bytes to judge).

New in this round:

- `font-size-adjust: from-font` is treated as the identity rescale for
  the font actually used; if the matched font differs from the first
  available parsed font, the rescale is not exactly the identity —
  disclosed residual.
- The vertical marker rule uses the em-box bottom `(lh+fs)/2` as its
  bound: a clip falling between the baseline and the em-box bottom may
  over-hide.
- The pixel-visibility check applies to parsed `@font-face` fonts; a
  system font (no bytes to judge) fails closed in the font check
  (`_font_char_visible` returns False when no font is available), and a
  positive `font-size-adjust` number with an unknown ratio (system font,
  or a face without OS/2 sxHeight) fails closed rather than being
  trusted.
- The wrapped-text marker rule depends on the line-width bounds
  (0.2em/character lower bound); unusually narrow glyphs could make the
  bound loose in either direction.
- The 1 px² threshold is conservative: a glyph thinner than a pixel
  could in principle still hit a pixel centre; the rule treats
  sub-pixel coverage as hidden, which is the fail-closed direction.
- The pixel-visibility check applies to parsed `@font-face` fonts; the
  `font-size-adjust` ratio for a system font is unknown and fails
  closed rather than being trusted.
