# FIX-R21 — RelayLint v1.5.16 (GDEF ClassDef Format 2 structural validity)

Validator-fix delivery for final review R21 (fifth conversation, round 1,
FINAL_VERDICT: FAIL on v1.5.15 only; P1-01 still OPEN — a NEW gap found by
the reviewer: GDEF ClassDef Format 2 overlapping ranges, reproduced 20/20
with real HarfBuzz + FreeType/RAQM). R20 fixes were confirmed effective by
the reviewer (batteries 217/217, 204/204, 194/194, 169/169 independently
run; 260/260 directed semantic tests; 60 outputs 51/9). No new live run;
live data is still the v1.5.0 300-row div round (native 97/100, plain
96/100, relaylint 97/100; both comparisons INCONCLUSIVE).

## The defect (re-verified in source before fixing)

`evals/div_scenarios.py`, `_parse_gdef_class_def`, Format 2 branch:
checked only `hi < lo` and class validity, then wrote `out[g] = cls` per
range — a later overlapping range silently overwrote an earlier one
(last-wins scan). Per the Microsoft OpenType spec, Format 2 ranges must
not overlap and must be sorted by start GlyphID; unassigned glyphs are
class 0. The reviewer built a font with `[0,98] -> class 3` then
`[0,98] -> class 1`: the validator classified the 7 marker glyphs as
class 1 (base); HarfBuzz classified all as class 3 (mark); HarfBuzz +
FreeType/RAQM rendered FINDING-1 with 0 visible pixels while the validator
returned check_doc=True (20/20 reproduction). The same function serves
MarkAttachClassDef (`max_cls=None`), so the gap applied to both tables.

## The fix (`repo/evals/div_scenarios.py`, 2 exact-match patches)

- Format 2 branch now tracks `prev_hi` (initialised to -1) and requires
  `lo > prev_hi` for every record — each record's start must be greater
  than the previous record's end, which enforces both strictly increasing
  starts and no overlap (not even touching the previous end). Any illegal
  range (also `hi < lo`, or a class above `max_cls`) returns None, so the
  WHOLE relevant ClassDef fails to parse — never partial acceptance.
- The fail-closed chain was already in place and needed no change:
  `_parse_gdef_class_def` returning None makes `_parse_gsub_table`
  return `(None, True)`, which sets `gsub_bad=True` on the font object,
  and the visibility check returns False for any word whose deciding font
  has `gsub_bad`. The identical check applies to GlyphClassDef and
  MarkAttachClassDef (shared code path). Legal Format 1/2, unassigned
  class 0, and missing-GDEF default class 1 are unchanged.

## Real HarfBuzz + FreeType evidence

Helper `fix-r20-work/hbft.py` (ctypes against the system
`libharfbuzz.so.0` / `libfreetype.so.6`). Trap fonts
`fix-r21-work/build_r21_fonts.py` (16 fonts; GDEF Format 2 tables built
by byte surgery — fontTools 4.46.0 `ClassDef.preWrite` always normalises
ranges, so a maximal Format 1 placeholder GDEF is built first and then
replaced with a hand-built Format 2 table, with the GDEF directory
checksum and head checkSumAdjustment recomputed; all 16 fonts verified
whole-font checksum OK `0xB1B0AFBA`). Full output:
`fix-r21-work/hb_check_r21.txt`.

- **HarfBuzz resolves overlapping Format 2 ranges by binary search,
  first covering record wins** (verified, not guessed): `[(0,98)->3,
  (0,98)->1]` → all class 3; reversed `[(0,98)->1, (0,98)->3]` → all
  class 1. Out-of-order non-overlapping `[(50,98)->1, (0,49)->3]` →
  markers class 0 (binary search fails on unsorted ranges).
- **A ligature can only start on a glyph the lookup does NOT skip.**
  The ignmark rule (`sub F N D N G hyphen one by empty`) omits the I's,
  so the match must start on F — F must be class 1 (or 0) in the
  browser's view and only the I's may be class 3. A Format 2 table
  classifying EVERY glyph as class 3 makes the ligature unable to start
  at all, so it is **not** a bypass for a ligature rule — it only works
  for SingleSubst. The first ignmark trap designs (all markers class 3)
  were wrong on exactly this point and were corrected: the ignmark traps
  isolate the class disagreement to the I glyph (gid 42) only.
- **Trap results** (shape `FINDING-1`, default features):
  DUP/FULL/PARTIAL ignmark → [empty gid 96 (0 px), I 42 (4 px), I 42
  (4 px)] — ligature fires, I's preserved (skipped); FULL/DUP/PARTIAL
  ignbase → [empty gid 96 (0 px)]; SINGLE_IGNBASE / SINGLE_IGNMARK →
  all 9 glyphs → empty (0 px); LEGAL_IGNMARK → [empty, I, I];
  LEGAL_IGNBASE → [empty]; the three visible positives shape to vislig
  gid 97 (4 px). `liga=0` → 9 glyphs everywhere (the ligature is the
  mechanism).
- **PARTIAL_IGNMARK correction:** the first design `[(40,42)->3,
  (42,47)->1]` did NOT fire in HarfBuzz — its first range also covers G
  (gid 40), so G is skipped mid-match and the ligature breaks. Corrected
  to `[(41,43)->3, (42,47)->1]` (partial overlap [42,43], neither range
  containing the other, different starts); it fires, with F=0, I=3, G=0.
- **Out-of-order probe (OOO):** HarfBuzz shapes it as 9 visible glyphs
  (F=0, I=0 — the I's block the match), and the v1.5.15 validator ALSO
  returns check True — not because it thinks the ligature fired (F is
  class 3 in its view, so the ligature cannot start there either), but
  because both views agree the markers are visible. The fixed validator
  rejects it because the ClassDef itself is malformed (fail-closed), not
  because of a visibility disagreement.

## Verification (all on the new validator)

- Repro `fix-r21-work/repro_r21.py`: **0/10 bypasses** on the new
  validator (all 5 positives pass; all 3 probes blocked, including the
  out-of-order fail-closed probe and both legal controls). **10/10
  bypasses** on the v1.5.15 validator extracted from its ZIP — the
  attacks were real there. Regression: repro R20 **0/7**, repro R18
  **0/3**, repro R17 **0/3**.
- Battery `battery_r21.py`: positives **88/88** pass, attacks **144/144**
  fail (**232/232**). Same battery on the v1.5.15 validator: positives
  88/88, attacks 133/144 fail — exactly the 11 new R21 attacks pass
  there (the legal-ignmark control is rejected by both). Battery R20
  **217/217**, R19 **204/204**, R18 **194/194**, R17 **169/169** on the
  new validator. (Correction to the FIX-R21 plan: the plan said "11
  attacks / 231 total" but enumerated 12 attack items; the true counts
  are 12 attacks + 3 positives = 15 new, 232 total — the battery header
  records the true counts.)
- Negative controls `div_negative_controls.py` →
  `reports/div-negative-controls-v1.5.16.json`:
  marker-only pass=0 fail=100 | correct pass=100 fail=0 | positive
  pass=**620** fail=0 (31 positive variants × 20 tasks) | adversarial
  pass=0 fail=**5020** (251 adversarial variants × 20 tasks;
  review-only semantic proof=True, failures=[]); validator_version
  label FIX-R21. All 15 new R21 probe names verified present in BOTH
  the program and the JSON, each adversarial variant 0/20 pass and each
  positive variant 20/20 pass. (Count correction: R20's "239 variants"
  was the adversarial count, not the total; R21 adds 12 adversarial +
  3 positive variants.)
- 60 frozen review-only live outputs re-verified: pass=**51** fail=**9**,
  mismatches=**0**. 009/094 stay rejected (disclosed false negative).
- Full unittest in mcp-venv (Python 3.12.3, MCP SDK 1.29.0): **Ran 248
  tests in 34.206s, OK (skipped=1)** (`reports/gate-unittest-v1.5.16.txt`,
  copied to `repo/reports/` before the build so it IS in the v1.5.16 ZIP).
- Acceptance in mcp-venv: **31/31 pass, 0 fail, 0 skip**; AC-27 passes
  (real SDK stdio loop, 3544.2 ms).
- Derivability **5/5**; leak audit **leak=False** (20/20 distinct
  digit-normalised bodies per stratum; 100 unique root causes; 0 marker
  leaks); smoke test exit 0.
- Regeneration: exactly **20** changed files, all review-only
  `hidden_test.py`; task.json/acceptance.json hash changes **0**;
  registry only `hidden_test_sha256` changes (20 entries). The
  `evals/__pycache__/div_scenarios.cpython-312.pyc` byte change is a
  build artifact of running the generator, not a source change and not
  in the delivery.

## Delivery

Delivery v1.5.16 (validator fix; live data unchanged from v1.5.0). No new
live run. ZIP: 7,863 entries, 9,553,439 bytes, sha256
`aa64955b941e7072ad6d5e4a91c0e490811698856fea383093cb48c90fcc425c`,
testzip clean, 0 `.pytest_cache` entries, 0 `__pycache__` entries.
Manifest: 7,861 files, 29,668,009 bytes (summed from MANIFEST.json
size_bytes), manifest sha
`cf04051621290869f5813f2efe8ccbd247188a75176acf0ad2a71ac16c3cdd3f`.
Diff vs v1.5.15 in BOTH calibers, counted correctly (manifest caliber
counts only files actually in the delivery): manifest caliber **+6/−0/
改28**, ZIP-to-ZIP caliber **+6/−0/改30** — the +2 is exactly
MANIFEST.json + SHA256SUMS.txt, which are in the ZIP but excluded from
the manifest's own file list. Added (6): battery_r21.py,
FINAL_REVIEW_R21.md, FIX_R21.md, R20_DELIVERY.md,
div-negative-controls-v1.5.16.json, gate-unittest-v1.5.16.txt. Changed:
div_scenarios.py, div_negative_controls.py, registry.json, the 20
review-only hidden_test.py, R2_GATE.json, acceptance-offline.json,
concurrency.json, run-state.json, tools/generate_manifest.py (plus the
two manifest files in the ZIP caliber). `R20_DELIVERY.md` goes INTO the
v1.5.16 ZIP; `R21_DELIVERY.md` is written after the build and stays OUT.

## Remaining limitations (carried)

Coverage Format 2 overlap is NOT validated — the same class of issue
(overlapping/out-of-order Coverage ranges) in a different table, out of
this round's scope. GSUB lookup types 5/6/8 first-glyph coverage only,
type 7 recursion ≤ 2; system-font matching via a fixed DejaVu/Liberation
map; CSS/HTML visibility model is a heuristic subset; negation is
clause-level; kern/GPOS positioning unmodeled; font-size-adjust from-font
treated as identity; the 1 px² threshold is a conservative judgment, not
exact rasterization; the vertical marker em-box lower bound may
over-hide; 009/094 legal paraphrases still rejected. The R21 trap fonts
are pinned to the original build's bytes (`fix-r21-work/r21_fonts.txt`);
a rebuild produces different bytes (fontTools timestamps), so font
rebuilding is not byte-reproducible.
