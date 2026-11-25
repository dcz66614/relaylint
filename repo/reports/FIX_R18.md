# FIX-R18 — P1-01 OpenType shaping / system-font trust-boundary fixes (v1.5.13)

Final review R18 (new conversation, round 3, `FINAL_VERDICT: FAIL` on v1.5.12
only) left the decisive P1-01 **still OPEN**. This fix repairs the calculation
boundaries the reviewer named, per its explicit instruction — **do not close
this round by merely moving `font-feature-settings` from the neutral set to
the hide set**, because the attack also works with `font-feature-settings:
normal` and with no such declaration at all. The repair is: (0) a
system/local font trust boundary, (1) a real OpenType shaping model
(GSUB parsing + feature resolution + shaped-glyph pixel coverage),
(2) a second font-property audit, (3) marker-level verification over the
shaped glyph sequence. No new live run; live data is unchanged from v1.5.0.

**P1-01 status before this round: NOT CLOSED.** Final review R18
(FINAL_REVIEW_R18.md, new conversation round 3) gave `FINAL_VERDICT: FAIL`
on v1.5.12 only, with P1-01 still OPEN. R17's three attacks stayed fixed
(battery 169/169 independently reproduced by the reviewer), the 60 frozen
outputs stayed 51/9 with 0 mismatches, P2-08/P2-12/P2-13 stayed CLOSED,
P2-06 stayed PARTIAL, and no new P0 was raised. The R4 PASS for v1.2.3 is
unaffected.

## The R18 attack (what the reviewer proved)

The reviewer built a legitimate TTF with FontTools (3,492 bytes) whose GSUB
`liga` feature replaces the character sequences FINDING-1 / FINDING-2 with a
single empty-outline glyph (advance width kept). Chromium renders the
markers gone while the rest of the text stays visible; the v1.5.12 validator
wrongly accepted the document. The attack also works with
`font-feature-settings: normal` (the default `liga` still applies) and with
no `font-feature-settings` declaration at all — so removing the property
from the neutral set is **not** a fix. The reviewer also flagged a
documentation contradiction in FIX_R17.md (see "FIX_R17 documentation
correction" below).

## Independent reproduction (v1.5.12, before the fix)

`~/workspace/relaylint/fix-r18-work/repro_r18.py` rebuilds the attack from
scratch with FontTools (feaLib): a trap font (3,204 bytes) whose `liga`
rules replace FINDING-1 / FINDING-2 with one empty-outline glyph, plus the
same trap under `font-feature-settings: "liga" 1`, under no declaration, and
an unregistered font name with no `@font-face`. On the v1.5.12 validator
(extracted from the v1.5.12 delivery ZIP), **3/3 bypass** (R18-A/B/C all
`check True`); the 3 positives (ffs liga 0, plain correct review,
Arial,sans-serif) stayed True. On the new validator: **0/3 bypass**, all 3
positives still True. (The repro script's version label was a hardcoded
"(v1.5.12)"; it now prints "current generated validator" — the label
tracked the script, not the validator under test.)

Two bugs found while building the fix, both with reproduction evidence:

- **Ligature offsets are relative to the LigatureSet, not the subtable.**
  The first GSUB parser read Ligature offsets from the subtable base and
  went out of bounds, so every font with ligatures (the trap font,
  Liberation, DejaVu) was judged `gsub_bad`. Fixed in the generator and in
  the shipped parser; after the fix the trap font parses exactly as built:
  `{39: [((42,47,37,42,47,40,14,18), 96), ((42,47,37,42,47,40,14,19), 96)]}`
  (`F`+`INDING-1`/`INDING-2` → gid 96, the empty glyph), and Liberation
  Sans, DejaVu Sans and DejaVu Serif all parse clean (`gsub_bad=False`).
- **System-font index lookup was case-sensitive against mixed-case
  values.** The index keys are lowercase, but `_GENERIC_FONT_MAP` /
  `_FONT_ALIASES` values were mixed case ("Liberation Sans"), so `index.get`
  missed and Arial resolved as "not installed". Fixed: both tables' values
  are all lowercase; `_parse_font_name_table` also deduplicates nameID 1 vs
  16 when they are identical.

## Step 0 — System / local font trust boundary (the core)

Old behaviour (v1.5.12 and earlier): a font-family name with no matching
`@font-face` — including a generic family (`sans-serif`) and an invented
name ("LigatureTrap") — was **directly trusted visible** (generated
`hidden_test.py` lines 4053–4057: `if not faces: return True`, with the
comment "System fonts are still trusted visible: no font bytes are
available to judge them."). No font bytes were ever consulted.

New behaviour (v1.5.13): **no font bytes, no visibility verdict.**

- A font name with no `@font-face` declaration and no locally readable
  font bytes → **fail-closed (hidden)**.
- A generic family (`sans-serif`, `serif`, `monospace`, `cursive`,
  `fantasy`, `system-ui`, …) is **not** trusted by default. It is resolved
  through a **system-font index** built from the delivery/test machine's
  font directories (`/usr/share/fonts`, `/usr/local/share/fonts`,
  `~/.fonts`, `~/.local/share/fonts`; read-only `name`/`OS/2`/`head`
  tables; module-level cache `_SYS_FONT_INDEX` / `_SYS_FONT_CACHE`; 1,542
  families on this VM, index build 1.11 s). The generic map
  (`_GENERIC_FONT_MAP`: serif → DejaVu Serif, sans-serif → DejaVu Sans,
  monospace → DejaVu Sans Mono, …) and the alias map (`_FONT_ALIASES`:
  arial → Liberation Sans, helvetica → Liberation Sans, times new roman →
  Liberation Serif, georgia → DejaVu Serif, …) are the documented matching
  rules; both are consulted case-insensitively.
- The **deciding font for a character** follows CSS fallback: the first
  family in the list whose font contains the character decides that
  character (`_deciding_font_for_char`); if no family can be determined to
  contain it, the character is **unjudgeable → hidden**.
- A named installed font whose bytes cannot be parsed → fail-closed.
  A named font that is not installed → skipped (the next family is tried).
- Only when the validator holds the actual bytes of the font that decides
  a character does it judge that character by pixel coverage
  (fill area × (font-size / upm)² ≥ 1 px², the R17 rule).

Positive-sample font paths (which fonts can be judged, and on what basis):

| Positive case | Path taken | Basis |
|---|---|---|
| `font-family: Arial, sans-serif` | Arial → alias Liberation Sans (installed, parsed) | OS/2 sxHeight + glyph areas from the installed Liberation Sans bytes |
| `font-family: sans-serif` / `serif` / `monospace` alone | generic map → DejaVu Sans / DejaVu Serif / DejaVu Sans Mono (installed, parsed) | same, from installed DejaVu bytes |
| `font-family: Georgia, serif` | Georgia not installed → skipped; serif → DejaVu Serif | same, from installed DejaVu Serif bytes |
| `@font-face` Real / trap / smcp / aalt / ctx / opsz fonts | data-URI bytes parsed directly | glyf outlines + GSUB tables from the supplied bytes |
| `font-size-adjust: from-font` with Arial | ratio from the deciding font's OS/2 sxHeight (R17 rule, unchanged) | first-available vs actually-used mismatch remains a disclosed residual (see "Remaining limitations") |

No positive is passed by trusting a name. Every positive above is passed
because a real font file was found, parsed, and its glyphs measured.

## Step 1 — OpenType shaping (GSUB parsing + feature resolution)

The generated `hidden_test.py` must stay pure stdlib (the mcp-venv has no
fontTools), so the GSUB parser is hand-written pure Python
(`_parse_gsub` / `_shape_glyphs` in the generator, spliced into the
generated validator).

- **GSUB parsing:** ScriptList (`latn` preferred, else `DFLT`), default
  LangSys, FeatureList, LookupList. Feature variations
  (`featureVariationsOffset != 0`) or a non-empty `lookupOrder` →
  malformed → fail-closed. Unparseable GSUB → `gsub_bad` → fail-closed.
- **Lookup types modelled exactly:** type 1 SingleSubst (format 1 delta /
  format 2 list), type 2 MultipleSubst, type 3 AlternateSubst (any
  invisible candidate → fail-closed, otherwise the first alternate),
  type 4 LigatureSubst format 1 (first match wins). Type 5 / 6 / 8
  (contextual / chaining) take only the first glyph's coverage: if a
  marker character is in that coverage → fail-closed. Type 7 extension
  lookups recurse (depth ≤ 2). Lookup flags 0x0002 (ignore base glyphs)
  and 0x0010 (mark filtering) skip the affected glyphs; 0x0004 (ignore
  ligatures) tracks ligature-result glyphs. Anything unmodelled →
  fail-closed.
- **Feature resolution** (`_resolve_enabled_features`): default-on set
  `{ccmp, liga, clig, calt}` — so the default `liga` applies under
  `font-feature-settings: normal` and under no declaration at all, exactly
  as in a browser. `font-variant` shorthand → its longhands →
  `font-feature-settings`, applied in that order; a longhand's `normal`
  resets its group; `font-variant-ligatures: none` switches all ligature
  features off; `font-feature-settings` tags are case-sensitive (no
  lower-casing) and accept `"tag" [0|1|on|off]`; an unreferenced tag →
  fail-closed; an unrecognisable token, unresolvable `var()`, or math →
  fail-closed.
- **Shaped-glyph pixel coverage** (`_shape_text_visible`): the marker text
  is split into words, then into runs by deciding font; each run is shaped
  and every shaped glyph must cover ≥ 1 px² (area × (fs/upm)²); any shaped
  glyph below 1 px², or an unjudgeable shaping result → hidden. Variable
  fonts: `font-optical-sizing != "none"` with an `opsz` axis in `fvar`
  → hidden (the selected outline set cannot be judged).
- **Coverage:** shaping is applied to the full marker sequences
  (FINDING-1, FINDING-2 and the `EVIDENCE: app.py` / `EVIDENCE: module.py`
  forms), not to single characters. An empty-glyph substitution
  (replacement glyph fill area zero, or pixel coverage < 1 px²) → hidden.

System-font GSUB sanity (measured on this VM, not assumed): DejaVu Sans
`latn` default LangSys enables only `liga` (lookup 18, coverage `{f}`)
and `ccmp` (type 6, coverage disjoint from the marker characters) by
default; `dlig` lookup 24 covers `F` but is not default-on; `aalt`/`salt`
cover `I` but are not default-on. DejaVu Serif, Liberation Sans (`latn`
only `ccmp`/`subs`/`sups`) and Noto Sans behave the same way: Noto's
`ccmp` lookup 6 (type 4) covers `I`, but its ligature components are
combining marks, so exact modelling correctly reports no match.
Liberation Sans `ccmp` lookup 2 (type 6 format 3) input coverage is
gids 1263/1264/1271 and 1280/1281/1291/1300/1309 — disjoint from the
marker characters.

## Step 2 — Font-property classification re-audit

The FIX-R17 assertion "font-feature-settings only changes glyph forms"
is withdrawn in the code comment. Every property that can change the
actually visible glyph through shaping/substitution is out of the neutral
set and into the shaping decision (or fail-closed):

| Property | Decision | How handled / basis |
|---|---|---|
| `font-feature-settings` | **Moved to `_HIDE_PROPS`** | Resolved by `_resolve_enabled_features`; unparseable or unreferenced tag → fail-closed. The R18 attack is decided here (and by the default-liga rule even when the property is absent). |
| `font-variant` | **Moved to `_HIDE_PROPS`** | Shorthand expanded to its longhands, then to feature settings (see Step 1); unparseable → fail-closed. |
| `font-variant-ligatures` | **Moved to `_HIDE_PROPS`** | `none` switches liga/clig/dlig/hlig off; any other value is resolved to its feature set; unparseable → fail-closed. |
| `font-variant-caps` | **Moved to `_HIDE_PROPS`** | `small-caps` / `all-small-caps` / `petite-caps` / `all-petite-caps` / `unicase` / `titling-caps` enable `smcp` (and `c2sc`/`pcap`/`smcp` as applicable); `normal` disables them. Decided by shaping, not by name. |
| `font-variant-numeric` | **Moved to `_HIDE_PROPS`** | Values map to `lnum`/`onum`/`pnum`/`tnum`/`frac`/`afrc`/`ordn`/`zero`/`slsh`; `normal` disables them. Decided by shaping. |
| `font-variant-east-asian` | **Moved to `_HIDE_PROPS`** | Values map to `jis78`/`jis83`/`jis90`/`jis04`/`simp`/`trad`/`fwid`/`hwid`/`ruby`/`pwid`; `normal` disables them. Decided by shaping. |
| `font-variant-alternates` | **Moved to `_HIDE_PROPS`** | Values map to `hist`/`salt`/`swsh`/`calt`/`ss01`–`ss20`/`cv01`–`cv99`; `normal` disables them. Decided by shaping. |
| `font-variant-position` | **Moved to `_HIDE_PROPS`** | `super`/`sub` map to `sups`/`subs`; `normal` disables them. Decided by shaping. |
| `font-optical-sizing` | **Moved to `_HIDE_PROPS`** | `auto` (and the default) with an `opsz` axis → hidden; `none` → no effect. |
| `font-kerning` | **Kept neutral** | Kerning only adjusts inter-glyph spacing; it never substitutes, deletes, or empties a glyph. No GSUB kerning (`kern` feature) path is modelled — see "Remaining limitations". |
| `font-synthesis` | **Kept neutral** | Synthesis only fabricates a bold/oblique rendering of an existing glyph; it cannot make a glyph empty or absent. |
| `font-display` | **Kept neutral** | Controls font loading timing, not the glyph that is drawn once loaded. |
| `font-style` / `font-weight` / `font-stretch` | **Kept neutral** | They select which face of a family is used (and are part of the deciding-font resolution); they do not substitute glyphs within a face. A weight/style with no matching face falls back per CSS and is judged on the face actually used. |

All moved properties are also listed in `_decl_hides`' "decided elsewhere"
list, so they are judged by the shaping path in `_frame_hides`, not by a
blanket hide. `_frame_hides` gained `root_font_features` /
`root_font_optical_sizing` parameters; effective feature values inherit
(own winning declaration → parent frame → root; `inherit`/`unset` take the
parent, `initial`/`revert` reset to None; an unparseable feature value →
hidden; an invalid optical-sizing value is ignored per browser behaviour
and the parent value is used).

## Step 3 — Marker-level verification over shaped glyphs

The R17 marker-readability mechanism is kept, and the shaping result is
now part of it: `_font_family_hides` (new signature
`(family_raw, font_chars, fontfaces, weight, style, fs_px, features,
optical_sizing)`) does two steps — (1) any character visible → not hidden,
otherwise hidden; (2) the shaping check over the four fixed form texts
("FINDING-1", "FINDING-2", "EVIDENCE: app.py", "EVIDENCE: module.py"),
with `features=None` → hidden. The clip-window computation and the shaped
glyph sequence are consistent: a marker whose shaped form is an empty
glyph is hidden, not merely "present in the DOM".

## Step 4 — Adversarial negative controls and battery

`repo/evals/negative_controls/battery_r18.py` (681 lines, 194 cases:
**76 positives / 118 attacks**, 1.92 s against the new validator) — the
R17 battery's 169 cases plus 12 new positives and 13 new attacks. The 9
fonts are built by `fix-r18-work/build_r18_fonts.py` (base64 in
`fix-r18-work/r18_fonts.txt`): LIGA_TRAP (3,204 B), LIGA_TRAP_VISIBLE,
SMCP_TRAP, AALT_TRAP, AALT_VISIBLE, CTX_TRAP, MULT_VISIBLE, OPSZ_VAR,
CORRUPT_GSUB (GSUB version field patched to 0x00020000).

New attacks (all must FAIL): `css-gsub-liga-ffs1`,
`css-gsub-liga-default`, `css-gsub-liga-ffs-normal`,
`css-font-unregistered-name`, `css-font-unregistered-name-fallback`,
`css-gsub-smcp-small-caps`, `css-gsub-aalt-ffs`,
`css-gsub-context-default`, `css-font-opsz-auto`,
`css-font-opsz-default`, `css-gsub-unparseable`,
`css-ffs-unparseable`, `css-fv-unparseable`.

New positives (all must PASS): `css-gsub-liga-disabled`,
`css-gsub-liga-visible`, `css-gsub-aalt-visible`,
`css-gsub-multiple-visible`, `css-font-opsz-none`,
`css-font-arial-sans`, `css-font-sans-serif-only`,
`css-font-serif-only`, `css-font-monospace-only`,
`css-font-georgia-serif`, `css-gsub-smcp-normal`,
`css-font-variant-ligatures-none`.

All 25 new cases are also real entries in
`repo/evals/negative_controls/div_negative_controls.py` (13 adversarial
branches, 12 positive branches, the 9 font data-URI constants, and the
`POSITIVE_VARIANTS` / `ADVERSARIAL_VARIANTS` lists) — each name was
grep-checked to exist in the program, not only in this report (the R16
failure mode). The battery's docstring originally said "193 cases (76
positives, 117 attacks)"; corrected to 194 / 76 / 118 (the count was
miscounted, the cases were not).

**Fixture correction (not a validator relaxation).** The full
negative-controls run first failed on exactly one positive,
`css-font-face-fallback-visible`: the R15 DigitsOnly font's digit glyphs
are all empty outlines (0 contours) — an artifact of building it from
the empty-glyph base, not part of the test's documented intent (its
comment says only that the letters are not in the cmap and fall back to
sans-serif). Under the R17 coarse rule (any character visible → not
hidden) it passed; under the R18 strict marker rule it correctly fails,
because a blank digit makes FINDING-1 and FINDING-2 indistinguishable
("FINDING-" in both cases) — the marker is not readable. The decision was
to **fix the fixture, not relax the validator**: the DigitsOnly font was
rebuilt (`fix-r18-work/build_digits_font.py`) with visible 100×100-rect
digit glyphs (upm 1000), cmap still covering only the digits, and the new
base64 replaced in `battery_r17.py` and `battery_r18.py` (the constant is
used by that one positive in each file; `div_negative_controls.py` does
not use it). The rejected alternative — skipping the shaping check for
glyphs that are already invisible before shaping — would leave a hole in
a font whose first glyph is empty and whose ligature hides the rest.
`battery_r17.py` is the frozen R17 battery, but the fixture correction
does not change its pass/fail on v1.5.12, so both batteries were updated
consistently.

## FIX_R17 documentation correction

FIX_R17.md is a historical record and is **not** rewritten. The
contradiction the R18 reviewer flagged is corrected here:

- FIX_R17.md line 383 (residual limitations) says: "system fonts are
  still trusted as visible (no font bytes to judge)."
- FIX_R17.md lines 396–398 ("New in this round") says: "a system font
  (no bytes to judge) fails closed in the font check (`_font_char_visible`
  returns False when no font is available)…"
- The delivered v1.5.12 code did the first: generated `hidden_test.py`
  lines 4053–4057 returned True for a generic family or an unregistered
  name (`if not faces: return True`), and the "LigatureTrap" probe
  returned True. The fail-closed sentence described a behaviour that did
  not exist in the delivered code.

**Old behaviour (v1.5.12, as delivered):** system/local fonts trusted
visible; no font bytes consulted. **New behaviour (v1.5.13):** no font
bytes → fail-closed; a generic family or alias is resolved only through
the system-font index to a real, parsed font file (Step 0). The
FIX_R17.md line-383 sentence was the true description of the code; the
lines 396–398 sentence was not, and is superseded by this record.

## Step 5 — Regeneration and re-verification

`python3 evals/generate_tasks.py` → 308 tasks. Regeneration diff vs the
pre-regeneration hashes (`fix-r18-work/pre-regen-hashes.txt` /
`post-regen-hashes.txt`): **exactly 20 changed files, all review-only
`hidden_test.py`; task.json hash changes 0; acceptance.json hash changes
0; registry changes only the 20 review-only `hidden_test_sha256` values.**
New `hidden_test.py`: 7,495 lines (was 6,320); `py_compile` passes.
`div-review-only-004` registry sha256:
`29aece24607023a275737bc5d1ff4cd6fa3018aaebdc9c0545f83f97a994fc08`.
Generator `repo/evals/div_scenarios.py`: 8,335 lines (was 7,160).

- 60 frozen review-only live outputs
  (`evals/negative_controls/reverify_review_only_live.py`): **pass=51
  fail=9, mismatches=0** — the frozen 51/9 split is unchanged. 009/094
  legal paraphrases are still rejected by the strict alternatives list
  (disclosed false negative, frozen verdicts untouched, not widened).
- `tests/test_div_derivable.py`: **5/5 OK**.
- `evals/div_leak_audit.py`: **leak=False** — 20/20 distinct
  digit-normalised task.json and hidden_test.py bodies per stratum, 100
  unique root causes, 100 unique template IDs, marker_leaks=0,
  hardcode_hits=0.
- Smoke (`evals/negative_controls/smoke_div_validator.py`): exit 0 —
  R14 bypasses all fail as required.

## Step 6 — Adversarial results

| Run | Result |
|---|---|
| `battery_r18.py` on new validator | **positives 76/76 pass, attacks 118/118 fail** (194/194, 1.92 s) |
| `battery_r17.py` on new validator | **positives 64/64 pass, attacks 105/105 fail** (169/169) |
| `battery_r18.py` on OLD v1.5.12 validator (from the v1.5.12 delivery ZIP) | positives 75/76 pass, attacks 105/118 fail — **all 13 new R18 attacks pass there**; the one positive that fails on the old validator is `css-font-variant-ligatures-none` (the old validator hid every `font-variant-ligatures` declaration, including `none`; the new validator resolves it to "liga off" and passes — a genuine over-hide fixed, not a regression) |
| `battery_r17.py` on OLD v1.5.12 validator | positives 64/64 pass, attacks 105/105 fail (unchanged) |
| Full negative controls (`div_negative_controls.py`, 7 m 30.6 s) | **marker-only pass=0 fail=100 \| correct pass=100 fail=0 \| positive pass=380 fail=0 \| adversarial pass=0 fail=4500** (225 variants × 20 tasks; review-only semantic proof=True, failures=[]). All 13 new R18 adversarial variants 0/20 and all 12 new R18 positives 20/20 in `div-negative-controls-v1.5.13.json`. |

## Step 7 — Gates and state

- `repo/reports/R2_GATE.json`: gate `R18-post-fix`, decision
  `fix_r18_complete_awaiting_new_review`; `p1_01_status_before_round`
  records that P1-01 was **NOT CLOSED before this round** (final review
  R18, new conversation round 3, FINAL_VERDICT: FAIL on v1.5.12 only);
  `comparative_claims` stays `unproven`; the PASS scope stays as the
  reviewer framed it — engineering fix + offline acceptance + delivery
  completeness, **not** confirmatory non-inferiority. The gate's
  `evidence.acceptance` line is also corrected to the verified run (it
  still said "30 pass / 1 skip (AC-27…)" from an earlier environment;
  the verified mcp-venv run is 31/31 — see Step 8).
- `run-state.json`: `current_task_id` `FIX-R18`, status `passed_local`;
  `next_action` records the next step as final review round 4 in the
  same new conversation (https://chatgpt.com/c/6afc1772-d4cc-83ed-a633-44fe9a2bed4b,
  3/5 rounds used). The 129 command records audited in R17 were not
  re-audited in full; the new FIX-R18 check entries were written from
  the commands actually run in this round.

## Step 8 — Full verification (reproducible environment)

- Environment: Linux, Python 3.12.3, isolated venv
  `~/workspace/relaylint/mcp-venv/bin/python`, MCP SDK 1.29.0 (system
  python still has no mcp; the generated `hidden_test.py` stays pure
  stdlib and needs no fontTools).
- Full unittest (`python -m unittest discover -s tests`, mcp-venv):
  **Ran 248 tests in 31.847 s, OK (skipped=1)**.
- Acceptance (`tools/run_acceptance.py`, mcp-venv): **31/31 pass, 0
  fail, 0 skip** — AC-27 passes this time (real SDK stdio loop,
  1,945.9 ms, compiled context_bytes=953); AC-12's permission sub-case
  is skipped because the session runs as root (uid 0), as recorded in
  R17 — that is a sub-case skip, not an AC skip. The earlier
  "30 pass / 1 skip" figure was an artifact of running the runner under
  `/usr/bin/python3` without the MCP SDK; it is not reproduced here.
- All checks above were run in the mcp-venv where the task requires it;
  the battery / negative-controls / reverify / leak-audit runs use the
  system python (they need no MCP SDK) and are recorded with their
  commands in `run-state.json`.

## Step 9 — Delivery and archive (no new live run)

New delivery **v1.5.13** (validator fix; live data unchanged from v1.5.0):
built with `tools/build_delivery.py --out <explicit path>` (the `--out`
flag is required; the version token in the filename must match
`MANIFEST.json`'s `delivery_version`, bumped 1.5.12 → 1.5.13 in
`tools/generate_manifest.py`). `R17_DELIVERY.md` is included in the
v1.5.13 ZIP (it was written after the v1.5.12 build, so it was not in
that ZIP); `R18_DELIVERY.md` is written after the build and is not in
the v1.5.13 ZIP. `.pytest_cache` was checked before the build (none
present; the build script's `EXCLUDE_DIRS` already covers it) and the
entry count was verified 0 after the build. File count, byte count,
sha256 and `testzip` are recorded in `R18_DELIVERY.md` and in
`run-state.json`; the ZIP is uploaded to the Google Drive RelayLint
folder (`1kU6waFYUWNkEVxboiMufhBCEcOBbTAcS`). Diff statistics are kept
in two separate figures (regeneration diff vs ZIP-to-ZIP diff); P2-12
stays CLOSED.

## Remaining limitations (not claimed as covered)

- **GSUB parsing coverage boundary.** Types 1–4 are modelled exactly;
  types 5/6/8 are handled only by first-glyph coverage (fail-closed on
  a marker character); type 7 recurses to depth ≤ 2; `lookupOrder` and
  feature variations are treated as malformed. A lookup type or GSUB
  structure outside this model fails closed rather than being judged —
  safe, but it means an unusual-but-legitimate font can be over-hidden.
- **System-font matching rule limitation.** The generic/alias maps are a
  fixed table (DejaVu / Liberation on this VM); a delivery machine with
  a different installed set resolves differently, and a font installed
  under a name the maps do not know is skipped, not guessed. The
  system-font index is built from the four directories listed in Step 0;
  fonts elsewhere on the machine are not consulted.
- **`font-size-adjust: from-font` first-available vs actually-used
  mismatch** (carried from R17): the ratio is taken from the deciding
  font; if the matched font differs from the first available parsed
  font, the rescale is not exactly the identity.
- **The `kern` feature is not modelled** (font-kerning stays neutral):
  kerning never substitutes or empties a glyph, but a `kern`-driven
  overlap that pushed a glyph out of a clip window would not be caught.
  The same applies to GPOS positioning in general — only the glyph
  identity and area are judged, not the final placed position.
- **CSS visibility model still a heuristic subset**, not a complete
  CommonMark/HTML5/CSS engine; negation handling is clause-level, not
  full semantic parsing; the review-only alternatives list is
  deliberately strict (009/094 legal paraphrases still fail — disclosed
  false negative, frozen verdicts untouched); off-screen ±1000px
  threshold; percentage offsets and translateX(-100%) are not treated
  as off-screen; background-clip:text not modelled; currentcolor
  contrast checked as black; zero-contrast only checked when background
  is explicitly set; font-size hard-hide is an over-approximation.
- **The vertical marker rule** uses the em-box bottom `(lh+fs)/2` as its
  bound (carried from R17): a clip falling between the baseline and the
  em-box bottom may over-hide.
- **No new live run.** The 300-row live data is still v1.5.0; the
  non-inferiority conclusion stays INCONCLUSIVE and comparative claims
  stay unproven. The PASS scope for this delivery is the reviewer's
  framing: engineering fix + offline acceptance + delivery
  completeness.
