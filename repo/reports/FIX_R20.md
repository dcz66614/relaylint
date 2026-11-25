# FIX-R20 — RelayLint v1.5.15 (GSUB GlyphClassDef / LookupFlag)

Validator-fix delivery for final review R20 (fourth conversation, round 5,
FINAL_VERDICT: FAIL on v1.5.14 only; P1-01 still OPEN — a new GSUB gap found
by code audit, which the reviewer honestly noted is **not** a reproduced
HarfBuzz/FreeType font attack). R19's rlig and MarkFilteringSet fixes were
confirmed effective by the reviewer (batteries 204/204, 194/194, 169/169
independently run). No new live run; live data is still the v1.5.0 300-row
div round (native 97/100, plain 96/100, relaylint 97/100; both comparisons
INCONCLUSIVE).

## The defects (all re-verified in source before fixing)

- Generated `hidden_test.py:4149`: `skip = bool(flag & 0x0002)` —
  IgnoreBaseGlyphs skipped the WHOLE lookup. Wrong: OpenType
  IgnoreBaseGlyphs ignores base glyphs during matching, not mark glyphs.
  A malicious font that classifies marker characters' glyphs as marks
  still applies the substitution in the browser while the validator
  skipped the lookup.
- Generated `hidden_test.py:4170`: only 0x0004 IgnoreLigatures handled in
  `_apply_gsub_sub`; NO 0x0008 IgnoreMarks handling anywhere in the GSUB
  path. A browser may skip a mark-classified character in ligature
  matching while the validator matched the original consecutive glyph
  sequence.
- 0 occurrences of GlyphClassDef / glyph_class in `evals/div_scenarios.py`
  and the generated `hidden_test.py` — GDEF GlyphClassDef was not parsed
  at all, so the validator could not prove marker glyphs are base glyphs.

## The fix (`repo/evals/div_scenarios.py`, 14 exact-match patches)

- `_parse_gdef_class_def` (new): parses ClassDef format 1/2 into
  {gid: class} (nonzero only); a class value > max_cls (4 for
  GlyphClassDef, unbounded for MarkAttachClassDef) is malformed.
- `_parse_gsub_table` now parses the GDEF table before the lookup loop
  (`classes`, `classes_present`, `ma_classes`; a GDEF present but < 12
  bytes is malformed). Per lookup: reserved bits 0x0020/0x0040/0x0080 set
  → malformed; 0x0010 validates the mark filtering set AND stores it;
  `mark_attach = (flag >> 8) & 0xFF` is stored; the whole-lookup `"skip"`
  key is gone. The return dict gains `classes`, `classes_present`,
  `ma_classes`.
- `_gsub_glyph_skipped` (new): `cls = classes.get(g, 0 if
  classes_present else 1)`; 0x0002 skips cls == 1; 0x0004 skips cls == 2
  or a ligature-result glyph; 0x0008 skips cls == 3; 0x0010 skips cls == 3
  outside `mark_filter`; a nonzero `mark_attach` skips cls == 3 whose
  `ma_classes` entry differs.
- `_apply_gsub_sub` now takes the classes through and applies the skip
  predicate per glyph: single/multiple/alternate leave skipped glyphs
  unchanged; ligature matches components across skipped glyphs,
  preserving the skipped glyphs in the output right after the ligature
  glyph (between-glyphs can never be match starts for the same lookup,
  since skipping is a fixed predicate); the contextual present-set
  excludes skipped glyphs; extension recursion passes the lookup.
- `_apply_gsub`: the whole-lookup skip is removed.
- 0x0001 RightToLeft is documented as a no-op (it only affects
  contextual processing order; contextual rules already fail closed on
  any first-glyph match).

## LookupFlag audit (all bits)

| Bit | Meaning | Handling |
|---|---|---|
| 0x0001 | RightToLeft | No-op (see above) |
| 0x0002 | IgnoreBaseGlyphs | Per-glyph skip of class-1 glyphs during matching |
| 0x0004 | IgnoreLigatures | Per-glyph skip of class-2 / ligature-result glyphs (pre-existing, kept) |
| 0x0008 | IgnoreMarks | Per-glyph skip of class-3 glyphs during matching (new) |
| 0x0010 | UseMarkFilteringSet | Per-glyph skip of class-3 glyphs outside the set (R19, kept; set validated) |
| 0x0020/0x0040/0x0080 | Reserved | Malformed → fail-closed |
| 0xFF00 | MarkAttachmentType | Per-glyph skip of class-3 glyphs whose attach class differs (new) |

## Real HarfBuzz + FreeType evidence

Helper `fix-r20-work/hbft.py` (ctypes against the system
`libharfbuzz.so.0` / `libfreetype.so.6`; two helper bugs found and fixed:
HarfBuzz uses a 20-byte `hb_glyph_info_t`, and FreeType `FT_Fixed` is an
8-byte `long`, so the bitmap sits at glyph-slot +152). Trap fonts
`fix-r20-work/build_r20_fonts.py` (12 fonts; GDEF GlyphClassDef attached
via fontTools; base: R19's `_fea_font` — 100×100-rect printable ASCII +
`acutecomb`). Full output: `fix-r20-work/hb_check.txt`.

- **IgnoreMarks trap** (3,296 B; `I` = class 3, rest class 1; liga lookup
  flag 0x0008, rule `sub F N D N G hyphen one by empty` with the I's
  omitted): HarfBuzz shapes `FINDING-1` → [empty gid 96 (0 px), I 42
  (4 px), I 42 (4 px)]; `liga=0` → 9 glyphs. The trap works — the
  browser skips the I's and the ligature fires.
- **IgnoreBaseGlyphs trap** (3,356 B; marker glyphs = class 3; liga
  lookup flag 0x0002, full rule `sub F I N D I N G hyphen one by
  empty`): shapes → [empty gid 96 (0 px)]; `liga=0` → 9 glyphs.
- Visible variants shape to [vislig gid 97 (4 px)] with the I's
  preserved (IgnoreMarks) or alone (IgnoreBaseGlyphs).
- Positives render normally (9 glyphs, all 4 px): no-flag rule,
  base-class markers, MarkAttachmentType, UseMarkFilteringSet filter.
- **Empirical skip rule pinned** (`fix-r20-work/hb_probes.py`, probes
  A–J, verified not guessed): GlyphClassDef **absent** (no GDEF, or GDEF
  without GlyphClassDef) → every glyph behaves as class 1 (base):
  no-GDEF + IgnoreBaseGlyphs → 9 glyphs (no fire), no-GDEF +
  IgnoreMarks → [empty]. GlyphClassDef **present** → listed glyphs get
  their listed class; **unlisted glyphs are class 0, skipped by no
  ignore flag** (explicit class-0 + IgnoreBaseGlyphs → [empty];
  partial-GDEF markers unlisted → [empty]). Note
  `hb_ot_layout_get_glyph_class` returns 0 for no-GDEF glyphs, but
  shaping treats them as base — the observable shaping rule above is
  what the validator models (`0 if classes_present else 1`).

## Verification (all on the new validator)

- Repro `fix-r20-work/repro_r20.py`: **0/7 bypasses** on the new
  validator (all 8 positives pass; both fail-closed probes blocked;
  both system-font-index cases blocked). **7/7 bypasses** on the v1.5.14
  validator extracted from its ZIP — the attacks were real there; the
  old validator also over-hides the two new filter positives (P5/P6)
  and fails both fail-closed probes open. Regression: repro R18 **0/3**,
  repro R17 **0/3**.
- Battery `battery_r20.py`: positives **85/85** pass, attacks **132/132**
  fail (**217/217**). Same battery on the v1.5.14 validator: positives
  83/85, attacks 125/132 fail — exactly the 7 new R20 entries pass
  there. Battery R19 **204/204**, R18 **194/194**, R17 **169/169** on the
  new validator.
- Negative controls `div_negative_controls.py` → `reports/div-negative-controls-v1.5.15.json`:
  marker-only pass=0 fail=100 | correct pass=100 fail=0 | positive
  pass=**560** fail=0 | adversarial pass=0 fail=**4780** (239 variants ×
  20 tasks; review-only semantic proof=True, failures=[]);
  validator_version label FIX-R20. All 13 new probe names verified
  present in BOTH the program and the JSON. **First run failed with
  `ValueError: css-gsub-ignmark-default` — the patch script's adversarial
  anchor matched the parallel-collab chain's else (the same anchor error
  R19 hit); the 7 branches were moved into the review-only chain
  (`fix-r20-work/fix_nc_branches.py`) and the run then passed.**
- 60 frozen review-only live outputs re-verified: pass=**51** fail=**9**,
  mismatches=**0**. 009/094 stay rejected (disclosed false negative).
- Full unittest in mcp-venv (Python 3.12.3, MCP SDK 1.29.0): **Ran 248
  tests in 50.107s, OK (skipped=1)** (`reports/gate-unittest-v1.5.15.txt`).
- Acceptance in mcp-venv: **31/31 pass, 0 fail, 0 skip**; AC-27 passes
  (real SDK stdio loop, 2800.2 ms).
- Derivability **5/5**; leak audit **leak=False** (20/20 distinct
  digit-normalised bodies per stratum; 100 unique root causes; 0 marker
  leaks); smoke test exit 0.
- Regeneration: exactly **20** changed files, all review-only
  `hidden_test.py`; task.json/acceptance.json hash changes **0**;
  registry only `hidden_test_sha256` changes (plus its `generated_at`).

## Delivery

Delivery v1.5.15 (validator fix; live data unchanged from v1.5.0). No new
live run. P2-06 remains PARTIAL; P2-08/P2-12/P2-13 remain CLOSED.
`R19_DELIVERY.md` goes INTO the v1.5.15 ZIP; `R20_DELIVERY.md` is written
after the build and stays OUT. `gate-unittest-v1.5.15.txt` was copied to
`repo/reports/` before the build (unlike R19, where it arrived after),
so it IS in the v1.5.15 ZIP.

## Remaining limitations (carried)

GSUB lookup types 5/6/8 first-glyph coverage only, type 7 recursion ≤ 2;
system-font matching via a fixed DejaVu/Liberation map; CSS/HTML
visibility model is a heuristic subset; negation is clause-level;
kern/GPOS positioning unmodeled; font-size-adjust from-font treated as
identity; the 1 px² threshold is a conservative judgment, not exact
rasterization; the vertical marker em-box lower bound may over-hide;
009/094 legal paraphrases still rejected. The R20 trap fonts are pinned
to the original build's bytes (`fix-r20-work/r20_fonts.txt`,
`r20_probes.txt`); a rebuild produces different bytes (fontTools
timestamps), so font rebuilding is not byte-reproducible.
