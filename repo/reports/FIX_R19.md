# FIX-R19 — GSUB Required Feature + UseMarkFilteringSet (v1.5.14)

Final review R19 (fourth conversation, round 4) returned FINAL_VERDICT: FAIL
for v1.5.13 only. Decisive blocker P1-01 stayed open on two new GSUB
bypasses, both verified by the reviewer with real HarfBuzz shaping and
FreeType rasterization. This fix addresses both, with no new live runs;
live data still comes from the v1.5.0 300-run set. R4 PASS for v1.2.3 is
unaffected.

## 1. The two R19 defects

### 1a. Required Ligatures (rlig) never executed

`_parse_gsub_table()` read the default LangSys `ReqFeatureIndex` and put
the feature into the feature dictionary, but `_apply_gsub()` only executed
lookups whose tag was in the default `enabled` set
`{ccmp, liga, clig, calt}` — `rlig` was not in it, so a font whose Required
Feature replaces FINDING-1/FINDING-2 with an empty glyph passed the
validator. The same hole applied to the system-font path: a locally
installed trap font (`~/.fonts/RligTrapLocal.ttf`) was trusted visible.

Fix: the default enabled set now includes `rlig`
(`abvm, blwm, ccmp, locl, rlig, liga, clig, calt, ...`), and
`_apply_gsub()` additionally executes every lookup in `gsub["required"]`
regardless of the enabled set. A bad `ReqFeatureIndex` (out of range)
fails closed instead of silently dropping the required lookups.

### 1b. UseMarkFilteringSet (LookupFlag 0x0010) treated as skip-whole-lookup

`_parse_gsub_table()` computed
`skip = bool(flag & 0x0002) or bool(flag & 0x0010)`, so a lookup carrying
0x0010 was skipped entirely. Per the OpenType spec, 0x0010 only filters
mark glyphs; base-glyph substitution still runs.

Fix: 0x0010 no longer skips a lookup. The GDEF `MarkGlyphSetsDef` is
parsed; the lookup's mark filtering set index must resolve to a real
coverage, otherwise the font fails closed. Mark filtering itself is
applied only to mark glyphs (shaped text is base glyphs only).

## 2. Bugs found while fixing (all fixed, all with real evidence)

1. **GDEF MarkGlyphSetsDef offset.** `_parse_gdef_mark_sets` read the
   offset at byte 10, which is `markAttachClassDef` (usually 0). The GDEF
   1.2 header is major(0) minor(2) glyphClass(4) attach(6) ligCaret(8)
   markAttachClass(10) markGlyphSets(12) — the correct offset is byte 12.
   Verified on the MFS trap font (`00010002…000e…`: byte 10 = 0,
   byte 12 = 14).
2. **MarkGlyphSetsDef coverage offsets are relative.** The coverage offset
   inside MarkGlyphSetsDef is relative to that table, not to the GDEF
   base; the code passed it as an absolute GDEF offset and read header
   bytes as a Coverage table, failing closed. Now returns the absolute
   offset (table offset + stored offset). Verified: stored 8, table at 14,
   absolute 22, Coverage format 1, count 1, glyph 0x62.
3. **A Required Feature cannot be disabled — the `disabled` carve-out was
   wrong and introduced a regression.** The first FIX-R19 attempt added a
   `disabled` parameter to `_apply_gsub` and changed
   `_resolve_enabled_features` to return `((enabled, disabled), False)`.
   The call site unpacked a 2-tuple, so `enabled` became
   `(enabled, disabled)` and `gsub["features"].get(frozenset, [])` was
   always empty — **no enabled lookup executed at all**. Repro R18 on the
   regressed validator: 2/3 bypasses (0/3 on v1.5.13). The carve-out is
   removed; `_apply_gsub` has no `disabled` parameter and
   `_resolve_enabled_features` returns `(frozenset(enabled), False)` again.
   Real HarfBuzz shaping (ctypes, this machine) proves the premise:
   rlig trap, no features → [96] (empty ligature); `"rlig" 0` → still
   [96]; `"rlig" 1` → [96]; control MFS trap `"liga" 0` → 9 separate
   glyphs (a non-required feature really is disableable). The
   repro's original P1 expectation (rlig trap + `"rlig" 0` = visible) was
   therefore wrong and is now a blocked control; the replacement positive
   is MFS trap + `"liga" 0`.

## 3. Evidence (all run this round, mcp-venv, Python 3.12.3)

- **Repro R19** (`fix-r19-work/repro_r19.py`, 7 cases: rlig no-ffs /
  ffs-normal / ffs-rlig-0 / bad-ReqFeatureIndex / MFS no-ffs / MFS
  ffs-liga-1 / MFS no-GDEF, plus positives MFS liga-0, rlig visible,
  MFS visible, and system-font-index cases F/G): **0/7 bypasses** on the
  new validator; **7/7 bypasses** on the v1.5.13 validator extracted from
  its ZIP (attacks real). Regression: repro R18 **0/3**, repro R17 **0/3**.
- **Batteries**: R19 **204/204** (79 positives, 125 attacks); R18
  **194/194**; R17 **169/169**. On v1.5.13, the R19 battery attacks score
  119/125 — 6 of the 7 new attacks pass there (the bad-ReqFeatureIndex
  probe already failed closed on v1.5.13).
- **Negative controls** (`div_negative_controls.py`,
  `reports/div-negative-controls-v1.5.14.json`): marker-only **0/100**,
  correct **100/100**, positives **440/440**, adversarial **0/4640**
  (232 variants × 20; 7 new R19 adversarial variants and 3 new positives,
  each 0/20 and 20/20 respectively, verified present by name in both the
  program and the JSON). `validator_version` now reads FIX-R19.
  Note: the first R19 branch insertion landed in the parallel-collab
  chain by an anchor error; the program's own `ValueError` caught it and
  the branches were moved into the review-only chain before the passing
  run.
- **60 frozen review-only live outputs**: **51 pass / 9 fail,
  mismatches=0**. 009/094 stay rejected (disclosed false negative;
  alternatives not relaxed).
- **Full unittest**: **248 tests OK (skipped=1), 50.140 s**,
  `~/workspace/relaylint/mcp-venv/bin/python -m unittest discover -s
  tests` (Python 3.12.3), log `fix-r19-work/gate-unittest-v1.5.14.txt`.
- **Acceptance**: **31/31 pass, 0 fail, 0 skip**
  (`tools/run_acceptance.py`, mcp-venv; AC-27 passes via the real MCP SDK
  stdio loop in mcp-venv).
- **Derivability**: **5/5** (`tests.test_div_derivable`).
- **Leak audit**: **PASS** (`evals/div_leak_audit.py`: leak=False, 100
  unique root causes / template ids, 0 marker leaks).
- **Smoke**: **exit 0** (`evals/negative_controls/smoke_div_validator.py`;
  all R8–R14 bypasses fail as required).
- **Regeneration**: `generate_tasks.py` re-run; exactly **20**
  review-only `hidden_test.py` files changed; `task.json` /
  `acceptance.json` hash changes **0**; registry only
  `hidden_test_sha256` changes. One `__pycache__/*.pyc` by-product
  cleaned before the build.
- **Generated validator verified directly** (not just the source):
  `hidden_test.py:4369` enabled set contains `"rlig"`;
  `_apply_gsub` (4249) executes `gsub["required"]` unconditionally;
  0x0010 validated against GDEF mark sets (4134), never a whole-lookup
  skip. Source `evals/div_scenarios.py` 8,444 lines; generated validator
  7,604 lines.

## 4. Evidence corrections (this round)

- **Manifest bytes.** The round-4 review message said the v1.5.13
  Manifest totalled 23,774,246 bytes; the correct figure, verified by
  summing `size_bytes` over the 7,843 files in `MANIFEST.json`, is
  **25,932,231**. 23,774,246 was the v1.5.12 figure carried over without
  re-checking. Lesson, now in the standing record: every number in each
  round's message must be re-checked against that round's delivery
  artifacts, never carried from the previous round.
- **P2-13 (run-state snapshot wording).** The Drive run-state being newer
  than the ZIP-internal snapshot is expected post-build state, not a
  divergence to fix: the ZIP keeps its build-time snapshot; run-state is
  updated after the build with the delivery and upload steps. The
  run-state P2-13 entry now says so and no longer claims byte-sync.
- **validator_version label.** The negative-controls JSON still said
  FIX-R17 (hardcoded label at `div_negative_controls.py:3916`); now
  FIX-R19, verified in the generated JSON.

## 5. Remaining limitations (unchanged in kind, narrowed in scope)

- GSUB parsing covers lookup types 1–4 exactly plus Required Feature and
  mark-filtering resolution; more complex contextual/chaining lookups
  that cannot be parsed fail closed rather than being modelled.
- System-font matching is index-based (1,542 families from the real
  system index); a local font absent from the index fails closed.
- The CSS/HTML visibility model is still a heuristic subset, not a full
  HTML5/CSS engine; negation is still clause-level, not full semantic
  parsing.
- No local Chromium/WeasyPrint rendering on this machine: font fill is
  verified numerically (scanline area) and shaping with real HarfBuzz via
  ctypes; layout geometry by unit tests. The reviewer has Chromium; its
  R19 checks (HarfBuzz + FreeType) are the rendering authority for this
  round.
- Review-only alternatives are deliberately not relaxed: 009/094 legal
  paraphrases still fail (frozen 51/9).
- The R19 trap fonts are pinned to the original build's bytes
  (`fix-r19-work/r19_fonts.txt`): re-running `build_r19_fonts.py`
  produces different font bytes (fontTools timestamps), so the delivery
  embeds the original data URIs, verified byte-identical in
  `div_negative_controls.py` and `battery_r19.py`. A rebuild of the
  fonts is not byte-reproducible; the delivery does not depend on
  rebuilding them.

## 6. What changed in the tree

- `evals/div_scenarios.py`: default feature set + `rlig`; Required
  Feature execution; UseMarkFilteringSet handling; GDEF mark-set parsing
  (both offset fixes).
- `evals/tasks/div/div-review-only-*/hidden_test.py`: 20 regenerated.
- `evals/negative_controls/battery_r19.py`: new (R18 battery + 10 R19
  cases; 204 total).
- `evals/negative_controls/div_negative_controls.py`: 6 R19 font data
  URIs, 7 adversarial + 3 positive variants, FIX-R19 label, v1.5.14
  output path.
- `reports/div-negative-controls-v1.5.14.json`: new.
- `reports/FIX_R19.md`: this file. `reports/R19_DELIVERY.md` is written
  after the build and stays out of the v1.5.14 ZIP; `R18_DELIVERY.md`
  goes into it.
