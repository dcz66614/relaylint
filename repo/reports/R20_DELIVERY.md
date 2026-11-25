# R20 Delivery — RelayLint v1.5.15 (FIX-R20)

Validator-fix delivery for final review R20 (fourth conversation, round 5,
FINAL_VERDICT: FAIL on v1.5.14 only; P1-01 still OPEN — a new GSUB gap found
by code audit, which the reviewer honestly noted is **not** a reproduced
HarfBuzz/FreeType font attack). R19's rlig and MarkFilteringSet fixes were
confirmed effective by the reviewer (batteries 204/204, 194/194, 169/169
independently run). No new live run; live data is still the v1.5.0 300-row
div round (native 97/100, plain 96/100, relaylint 97/100; main comparison
+0.01, conservative [−0.060, +0.079]; secondary 0.00, [−0.062, +0.062];
both INCONCLUSIVE).

## What changed (v1.5.14 → v1.5.15)

- `repo/evals/div_scenarios.py` — the review-only validator: GDEF
  GlyphClassDef is now parsed (ClassDef format 1/2) and fed into shaping;
  IgnoreMarks (0x0008) and IgnoreBaseGlyphs (0x0002) no longer skip a whole
  lookup — they skip only glyphs of the matching class during matching, via
  a new per-glyph skip predicate applied in single/multiple/alternate/
  ligature/contextual/extension substitutions; MarkAttachmentType (0xFF00)
  and UseMarkFilteringSet (0x0010) are implemented per glyph; reserved
  LookupFlag bits 0x0020/0x0040/0x0080 and an unparseable GlyphClassDef fail
  closed; RightToLeft (0x0001) documented as a no-op. The empirical skip
  rule is pinned by real HarfBuzz shaping + FreeType rasterization:
  GlyphClassDef absent → every glyph behaves as class 1 (base); present →
  unlisted glyphs are class 0, skipped by no ignore flag.
- `repo/evals/negative_controls/div_negative_controls.py` — 7 new
  adversarial variants + 6 new positive variants (the IgnoreMarks trap
  under no-ffs / ffs-`liga` 1 / ffs-normal, the IgnoreBaseGlyphs trap under
  default / ffs-`liga` 1, the reserved-LookupFlag-bit fail-closed probe,
  the unparseable-GlyphClassDef-offset fail-closed probe, and the visible /
  no-flag / base-class / MarkAttachmentType-filter / mark-filtering-set-filter
  positives); validator_version label FIX-R19 → FIX-R20; output
  `div-negative-controls-v1.5.15.json`; the stale v1.5.13 docstring fixed to
  v1.5.15.
- `repo/evals/negative_controls/battery_r20.py` — NEW, inside the package
  (217 items: 85 positives + 132 attacks; 10 fonts built by
  `fix-r20-work/build_r20_fonts.py` and `build_r20_probes.py`, pinned to the
  original build's bytes — a rebuild produces different bytes, fontTools
  timestamps).
- `tools/generate_manifest.py` — delivery_version 1.5.15.
- Reports: `FIX_R20.md` (new; includes the HarfBuzz/FreeType evidence and
  the pinned skip rule), `R19_DELIVERY.md` (carried in — it was written
  after the v1.5.14 build and was not in that ZIP), `FINAL_REVIEW_R20.md`
  (the R20 verdict, archived), `div-negative-controls-v1.5.15.json` (new),
  `gate-unittest-v1.5.15.txt` (new), `R2_GATE.json` (R20-post-fix, P1-01
  recorded as not closed before this round), `run-state.json` (FIX-R20
  entry; the ZIP holds the pre-upload snapshot with 30 checks, Drive holds
  the final version with the build + upload checks appended — the
  documented post-build state update).
- This file, `R20_DELIVERY.md`, was written after the build and is NOT in
  the v1.5.15 ZIP (per the standing convention; it enters the next
  delivery's ZIP).

## Verification (all on the new validator)

- Repro `fix-r20-work/repro_r20.py`: **0/7 bypasses** on the new validator
  (all 8 positives pass; both fail-closed probes blocked; both
  system-font-index cases blocked). **7/7 bypasses** on the v1.5.14
  validator extracted from its ZIP (the attacks were real there; the old
  validator also over-hides the two new filter positives and fails both
  fail-closed probes open). Regression: repro R18 **0/3**, repro R17 **0/3**.
- Battery `battery_r20.py`: positives 85/85 pass, attacks 132/132 fail
  (217/217). Same battery on the old v1.5.14 validator: attacks 125/132
  fail — exactly the 7 new R20 entries pass there. Battery R19 **204/204**,
  R18 **194/194**, R17 **169/169** on the new validator.
- Negative controls: marker-only pass=0 fail=100 | correct pass=100 fail=0 |
  positive pass=**560** fail=0 | adversarial pass=0 fail=**4780** (239
  variants × 20 tasks; review-only semantic proof=True, failures=[]).
  All 13 new probe names verified present in BOTH the program and the JSON.
- 60 frozen review-only live outputs re-verified: pass=**51** fail=**9**,
  mismatches=**0**. 009/094 stay rejected (disclosed false negative).
- Full unittest in mcp-venv (Python 3.12.3, MCP SDK 1.29.0): **Ran 248 tests
  in 50.107s, OK (skipped=1)**. Acceptance: **31/31 pass, 0 fail, 0 skip**;
  AC-27 passes (real SDK stdio loop, 2800.2 ms). Derivability **5/5**; leak
  audit **leak=False**; smoke test exit 0.
- Regeneration: exactly **20** changed files, all review-only
  `hidden_test.py`; task.json/acceptance.json hash changes **0**; registry
  only `hidden_test_sha256` changes.
- Delivery build: entries=**7857**, bytes=**9,465,337**,
  sha256 `56c14605ed6c4855713fb63e3a209089fdf1195338cfc89fc37d405df45aaca3`,
  testzip clean; 0 `.pytest_cache` entries, 0 `__pycache__` entries;
  manifest total verified by summing `MANIFEST.json` size_bytes
  (**28,396,602**; 7,855 files; manifest sha
  `9e0258541e3ab64ca1733108d2c683d693312985d6460d9333b58a85156d8dea`).
- Diff stats: regeneration diff (v1.5.14 ZIP → current package): added 27,
  removed 0, modified 28 — of the 27 added, 22 are pre-existing
  builder-excluded byproducts (`repo/build/`, `repo/demo-output/`, dated
  2026-11-14/15, never in any ZIP); the 7 delivered additions are
  `battery_r20.py`, `FINAL_REVIEW_R20.md`, `FIX_R20.md`, `R19_DELIVERY.md`,
  `div-negative-controls-v1.5.15.json`, `gate-unittest-v1.5.14.txt`,
  `gate-unittest-v1.5.15.txt`. ZIP-to-ZIP diff (v1.5.14 ZIP → v1.5.15 ZIP): added 7, removed 0, modified 30 —
  the same 28 plus `MANIFEST.json` and `SHA256SUMS.txt` (regenerated build
  artifacts, excluded from the manifest's own list).

## Drive

RelayLint folder (id `1kU6waFYUWNkEVxboiMufhBCEcOBbTAcS`); this delivery
uploads the v1.5.15 ZIP (fileId
`1g65pVKgDPsEMLrSuJTq_iDUcPo3nwnkl`; download verified, SHA-256 matches
the local build), `FIX_R20.md`, `FINAL_REVIEW_R20.md`,
`R20_DELIVERY.md`, `div-negative-controls-v1.5.15.json`, `battery_r20.py`
and `gate-unittest-v1.5.15.txt` as new files, and updates `MANIFEST.json`,
`SHA256SUMS.txt`, `R2_GATE.json` and `run-state.json` in place (same
fileIds). Total files after this upload: 164 (157 + 7 new).
`gate-unittest-v1.5.15.txt` was copied to `repo/reports/` before the build
(unlike R19, where it arrived after), so it IS in the v1.5.15 ZIP.

## Scope

PASS, if granted, covers engineering fixes + offline engineering
acceptance + delivery integrity only — NOT confirmatory non-inferiority
(comparative_claims still unproven; P2-06 still PARTIAL).
