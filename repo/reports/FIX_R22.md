# FIX-R22: strict Coverage validation (P1-01, final review R22)

Final review R22 (fifth conversation, round 2) FINAL_VERDICT: FAIL on
v1.5.16 only. P1-01 still OPEN on a NEW gap: Coverage parsing. The R21
GDEF ClassDef Format 2 fix was confirmed effective (prev_hi check
verified in source, 13 fonts run with HarfBuzz/FreeType, 300/300 new
probes, all batteries pass). This fix closes the Coverage gap. No new
live run; live data stays v1.5.0's 300 rows.

## 1. The defect (verified in source before fixing)

`_gsub_coverage` (generated `hidden_test.py`, from
`evals/div_scenarios.py`) had three holes, all confirmed in the
v1.5.16 validator extracted from its delivery ZIP:

- Format 1 returned the glyph array as-is — no sort/duplicate check.
- Format 2 read lo (+4) and hi (+6) per record and NEVER read
  startCoverageIndex (+8); it checked only `hi < lo` and the expansion
  limit, and `out.extend(range(lo, hi + 1))` let overlapping ranges
  produce duplicate glyph IDs.
- `_gsub_single` format 2 built `dict(zip(cov, subs))` — duplicate
  glyph IDs resolve last-wins, while HarfBuzz binary-searches and finds
  the FIRST range.

The reviewer's three attack fonts (HarfBuzz + FreeType verified,
FINDING-1 nine glyphs all 0 pixels, each 20/20 on v1.5.16):

1. Format 2 overlapping ranges 1–7 with startCoverageIndex 0 and 7;
   14 substitutes, first 7 empty glyphs, last 7 mapping back to visible
   glyphs. HarfBuzz picks the FIRST range (binary search), marker →
   empty glyph; the validator's dict lets the later range overwrite.
2. Format 2 wrong startCoverageIndex: ranges legal, non-overlapping, in
   order — group 1 (7 non-marker glyphs) 1–7, startCoverageIndex 0;
   group 2 (7 marker glyphs) 8–14, startCoverageIndex 0 (correct would
   be 7). Substitutes: first 7 empty, last 7 visible markers. The
   validator ignores startCoverageIndex and maps by expansion order;
   HarfBuzz uses the actual index 0 and maps markers to the first 7
   empty glyphs. Merely adding ordering/overlap checks is NOT enough —
   the index must be validated too.
3. Format 1 duplicate unordered GlyphArray [1,2,3,4,5,6,7,1,2,3,4,5,6,7];
   substitutes first half empty, second half visible. The validator's
   dict(zip) lets the second half overwrite; HarfBuzz binary-searches
   and finds the first half's empty glyphs.

The reviewer's reproduction package
(RelayLint_R22_Coverage_Attack_Repro.zip) was NOT uploaded to Google
Drive, so all three attack fonts were RECONSTRUCTED from the structural
descriptions in FINAL_REVIEW_R22.md (see §3).

## 2. The fix

One function, `_gsub_coverage` in `evals/div_scenarios.py` (3 exact-match
patches, `fix-r22-work/patch_scenarios_r22.py`):

- Format 1: the array must be STRICTLY increasing —
  `any(b <= a for a, b in zip(out, out[1:]))` fails the WHOLE Coverage
  (0/1-element arrays pass; the check is vacuous there).
- Format 2: `prev_hi = -1` and `expected = 0` tracked across records;
  each record must satisfy `hi >= lo`, `lo > prev_hi` (ordered,
  non-overlapping — same discipline as the FIX-R21 ClassDef fix), and
  `sci == expected` (first startCoverageIndex 0, each later one equal
  to the cumulative length of all previous ranges). Any anomaly fails
  the WHOLE Coverage (return None → fail-closed).
- Table boundaries and glyph-ID legality are unchanged (u16 reads are
  inherently 0..65535; out-of-range IDs never match a real glyph on
  either side, so no extra check was added).

No change to `_gsub_single`: with a strict coverage its
`dict(zip(cov, subs))` can never see a duplicate key. The other
consumers were audited and need no change:

- `_gsub_multiple` / `_gsub_alternate` / `_gsub_ligature` build dicts
  by the same `out[g] = ...` loop — safe once the coverage has no
  duplicates.
- `_gsub_context_coverage` format 3 merges several coverages into a
  `set` (first-glyph set only, no index mapping) — cross-coverage
  duplicates are harmless.
- Extension type 7 recurses through `_gsub_subtable`, which uses the
  same strict `_gsub_coverage`.
- The GDEF MarkGlyphSets path returns `(None, True)` on a None
  coverage.

Fail-closed chain (already in place, verified): `_gsub_coverage`
returns None → the subtable parser returns None → `_parse_gsub_table`
returns `(None, True)` → `gsub_bad=True` on the font → the visibility
check returns False for any word whose deciding font has `gsub_bad`.
Proven by instrumentation: an instrumented copy of the new
`hidden_test.py` records the `gsub_bad` branch firing exactly once per
attack doc (`fix-r22-work/v1517-instrumented.py`, marker file
`gsub_bad_fired.txt`).

A standalone unit test of the patched `_gsub_coverage` (extracted from
`div_scenarios.py`, `fix-r22-work/test_coverage_unit.py`) passes 20/20
cases: legal Format 1/2, empty, single-glyph, touching ranges, gaps,
and the three R22 attacks plus duplicate/unordered/out-of-order/
first-index-nonzero/index-jump/hi<lo/truncated/unknown-format cases —
all returning None.

## 3. Reconstructed attack fonts (HarfBuzz + FreeType evidence)

fontTools' Coverage writer always normalises ranges (it merges adjacent
glyphs into Format 2 runs with correct startCoverageIndex values), so a
Coverage with overlapping ranges, a wrong startCoverageIndex, or a
duplicate/unordered Format 1 array cannot be built through fontTools at
all. The fonts are built the normal way (feaLib SingleSubst in the
`liga` feature, no lookup flag) and then the GSUB Coverage table bytes
are replaced by hand (`fix-r22-work/build_r22_fonts.py`): the GSUB
table is truncated at the Coverage start and the new Coverage table
appended — the Coverage is the last item in the subtable, the last item
in the single lookup, and GSUB is the last table in the file, so nothing
else moves. The GSUB directory checksum and the head checkSumAdjustment
are recomputed. One bug was found and fixed while building: the new
GSUB length was first written into the directory entry's offset field
(+8) instead of the length field (+12), which made fontTools fail to
read the font.

Base font (98 glyphs): `.notdef`, ASCII 32..126, `empty` (gid 96, zero
outline), `vislig` (gid 97, 100×100 rectangle). Marker glyph IDs:
hyphen 14, one 18, two 19, D 37, F 39, G 40, I 42, N 47. All 10 fonts
have whole-font checksum 0xB1B0AFBA — the same value the reviewer's
fonts had.

- COV2_OVERLAP (3,296 B): SingleSubst glyphs 14..47 → empty, 48..81 →
  vislig (68 substitutes); Coverage Format 2 [(14,47,0), (14,47,34)].
- COV2_BAD_INDEX (3,240 B): SingleSubst glyphs 1..13 → empty, 8 marker
  glyphs → vislig (21 substitutes); Coverage Format 2 [(1,13,0),
  (14,14,0), (18,19,0), (37,37,0), (39,40,0), (42,42,0), (47,47,0)].
- COV1_DUP (3,188 B): SingleSubst 8 marker glyphs → empty, glyphs
  48..55 → vislig (16 substitutes); Coverage Format 1
  [14,18,19,37,39,40,42,47, 14,18,19,37,39,40,42,47].
- COV1_LEGAL_VISIBLE (3,208 B): markers → vislig, Coverage Format 1
  [14,18,19,37,39,40,42,47] (sorted, no duplicates) — positive.
- COV2_LEGAL_VISIBLE (3,264 B): glyphs 1..13 → empty, markers →
  vislig, Coverage Format 2 with CORRECT indices [(1,13,0), (14,14,13),
  (18,19,14), (37,37,16), (39,40,17), (42,42,19), (47,47,20)] —
  positive.
- COV2_LEGAL_HIDDEN (3,260 B): glyphs 1..13 → empty, markers → empty,
  same correct Format 2 indices — control, rejected by both views.
- COV2_INDEX_JUMP (3,248 B): glyphs 1..13 → vislig, markers → empty,
  Coverage Format 2 [(1,13,0), (14,14,5), (18,19,5), (37,37,5),
  (39,40,5), (42,42,5), (47,47,5)] — probe: the index jumps from 0 to
  5 instead of the cumulative 13. HarfBuzz uses index 5 and maps every
  marker to a VISIBLE substitute, so the browser would SHOW the
  finding; the validator must still fail closed on the illegal index.
  A fix that merely trusted startCoverageIndex instead of validating it
  would pass this doc (fail-open).
- COV2_OVERLAP_LOCAL / COV2_BAD_INDEX_LOCAL / COV1_DUP_LOCAL: same
  bytes as the three traps with different family names (system-font
  index path).

Reconstruction difference from the reviewer's attack 2 (disclosed):
the reviewer's font had two groups of 7 glyphs each (first group 7
non-marker glyphs 1–7, second group 7 marker glyphs 8–14). In this
base font the marker glyphs are not contiguous (hyphen 14, one 18,
two 19, D 37, F 39, G 40, I 42, N 47), so the marker group is split
into six ranges instead of one — the vulnerability semantics are
identical (a wrong startCoverageIndex on every range after the first),
and HarfBuzz + FreeType confirm the same observable outcome (all nine
marker glyphs empty, 0 pixels).

HarfBuzz + FreeType verification (`fix-r22-work/hb_check_r22.py`,
20 checks: 10 fonts × FINDING-1/FINDING-2): all three attacks (+LOCAL)
shape both markers entirely to gid 96 (empty) with 0 nonzero pixels at
16px — matching the reviewer's "FINDING-1 nine glyphs all 0 pixels".
The two legal visibles shape to gid 97 (vislig), 36 pixels each. The
legal hidden control shapes to gid 96, 0 pixels. The index-jump probe
shapes to gid 97 (visible in the browser), as designed.

Repro (`fix-r22-work/repro_r22.py`): on the v1.5.16 validator extracted
from its delivery ZIP — 6/6 bypasses (3 @font-face + 3 system-font
index), all 5 positives OK, both probes blocked. On the NEW validator —
0/6 bypasses, all 5 positives OK, both probes blocked. The repro was
run against the OLD validator BEFORE patching and against the NEW
validator AFTER regenerating, in that order.

## 4. Battery and negative controls

- Battery (`repo/evals/negative_controls/battery_r22.py`, from
  battery_r21.py + 10 R22 cases: 2 positives, 8 attacks incl. the
  ffs-liga1 variants, the legal-hidden control and the index-jump
  probe): new validator 242/242 (90 positives pass, 152 attacks fail,
  2.1 s). Old v1.5.16 validator: 90/90 positives pass, 146/152 attacks
  fail — exactly the 6 new R22 attack cases pass there (the two probes
  are rejected by both, as designed).
- Regression batteries on the new validator: R21 232/232 (88+144), R20
  217/217 (85+132), R19 204/204 (79+125), R18 194/194 (76+118), R17
  169/169 (64+105). Repro R20 0/7, R18 0/3, R17 0/3.
- Negative controls (`repo/evals/negative_controls/div_negative_controls.py`,
  10 new variant names, each verified present in both the program and
  `div-negative-controls-v1.5.17.json`): marker-only 0/100, correct
  100/100, positive 660/660 (33 variants × 20 tasks), adversarial
  0/5180 (259 variants × 20 tasks; review-only semantic proof=True,
  failures=[]). All 8 new R22 adversarial variants 0/20; both new
  positives 20/20. validator_version is now "FIX-R22 Coverage
  strict-validation review-only validator". Run in mcp-venv (Python
  3.12.3), 6m26s; an earlier run was killed by a VM service restart at
  233 s and was re-run from scratch (no partial JSON was kept).

## 5. Regeneration and frozen-output re-verify

`generate_tasks.py`: exactly 20 changed files, all review-only
`hidden_test.py`; task.json/acceptance.json hash changes 0; registry
only 20 `hidden_test_sha256` changes (verified by diffing against the
v1.5.16 ZIP's registry). Reverify of the 60 frozen review-only live
outputs: 51 pass / 9 fail, mismatches=0 (009/094 still rejected —
disclosed false negative, not relaxed).

## 6. Full validation (mcp-venv, Python 3.12.3, MCP SDK 1.29.0)

- Full unittest: Ran 248 tests in 33.314 s, OK (skipped=1)
  (`repo/reports/gate-unittest-v1.5.17.txt`).
- Acceptance: 31/31 pass, 0 fail, 0 skip (`tools/run_acceptance.py`;
  AC-27 passes, real SDK stdio loop, 3434.9 ms; AC-12 permission
  sub-case skipped — session runs as root, uid 0).
- Derivability: 5/5 OK (`tests.test_div_derivable`).
- Leak audit: leak=False; 20/20 distinct digit-normalised task.json and
  hidden_test.py bodies per stratum; 100 unique root causes / template
  IDs; 0 marker leaks.
- Smoke: exit 0 (`smoke_div_validator.py`).

## 7. Delivery v1.5.17

(Entry/byte/sha256/testzip counts, manifest totals, and both diff
calibers are in R22_DELIVERY.md.) Delivery v1.5.17, no new live run;
live data unchanged from v1.5.0. R21_DELIVERY.md is inside the v1.5.17 ZIP; R22_DELIVERY.md is
written after the build and stays out of this ZIP. FINAL_REVIEW_R22.md
(written by the main session) is included in the delivery and was not
rewritten.

## 8. Remaining limitations

- The strict Coverage rules are the OpenType spec's structural rules;
  the validator still does not model `kern`/GPOS positioning, and the
  GSUB coverage-boundary notes from FIX-R18 still apply (lookup types
  5/6/8 take only the first glyph's coverage; type 7 recursion depth
  ≤ 2; featureVariations/lookupOrder treated as malformed).
- The index-jump probe is a deliberate over-rejection: a font whose
  Coverage index is illegal is rejected even when HarfBuzz would render
  the finding visibly. That is the fail-closed direction and is
  intended.
- A Coverage whose glyph IDs exceed the font's numGlyphs is not
  separately rejected: u16 IDs above numGlyphs never match a real glyph
  on either side, so the two readings cannot disagree there. If a
  reviewer shows otherwise, this needs a check.
- The R22 attack 2 reconstruction splits the marker group into six
  ranges (see §3); the reviewer's original two-group font was not
  available (its repro ZIP was never uploaded to Drive).
- No Chromium/WeasyPrint on this machine: browser rendering is
  established by HarfBuzz shaping + FreeType rasterization, not by a
  real browser render. The reviewer's R22 attacks were Chromium-verified
  on their side; the reconstructed fonts reproduce the same HarfBuzz +
  FreeType observables (all nine marker glyphs empty, 0 pixels).
- P2-06 remains PARTIAL (pre-registration external timestamp).
  P2-08/P2-12/P2-13 remain CLOSED (see R22_DELIVERY.md for the
  per-round re-verification).
