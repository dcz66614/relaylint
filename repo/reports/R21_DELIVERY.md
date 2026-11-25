# R21 Delivery — RelayLint v1.5.16 (FIX-R21)

Validator-fix delivery for final review R21 (fifth conversation, round 1,
FINAL_VERDICT: FAIL on v1.5.15 only; P1-01 still OPEN — a NEW gap: GDEF
ClassDef Format 2 overlapping ranges, reproduced 20/20 with real HarfBuzz
+ FreeType/RAQM). R20 fixes were confirmed effective by the reviewer
(batteries 217/217, 204/204, 194/194, 169/169 independently run; 260/260
directed semantic tests; 60 outputs 51/9). No new live run; live data is
still the v1.5.0 300-row div round (native 97/100, plain 96/100,
relaylint 97/100; both comparisons INCONCLUSIVE).

## What changed (v1.5.15 → v1.5.16)

- `repo/evals/div_scenarios.py` — the review-only validator: GDEF ClassDef
  Format 2 ranges must now be sorted by start GlyphID and strictly
  non-overlapping (each record's start must be greater than the previous
  record's end); any illegal range makes the WHOLE relevant ClassDef
  unparseable (fail-closed), never partial acceptance. The identical check
  applies to GlyphClassDef and MarkAttachClassDef (shared code path).
  The fail-closed chain was already in place (unparseable ClassDef →
  `_parse_gsub_table` returns `(None, True)` → `gsub_bad=True` → the
  visibility check returns False) and needed no change. Legal Format 1/2,
  unassigned class 0, and missing-GDEF default class 1 are unchanged.
  Real HarfBuzz shaping + FreeType rasterization pin the rules the fix
  models: overlapping Format 2 ranges resolve by binary search, first
  covering record wins; a ligature can only start on a glyph the lookup
  does NOT skip, so the ignmark traps isolate the class disagreement to
  the I glyph (gid 42) only.
- `repo/evals/negative_controls/div_negative_controls.py` — 12 new
  adversarial variants + 3 new positive variants (duplicate-start,
  fully overlapping, partially overlapping and out-of-order Format 2
  ranges; Format 2 + IgnoreMarks / IgnoreBaseGlyphs; SingleSubst +
  IgnoreMarks / IgnoreBaseGlyphs; the legal-Format-2 control; the
  ignmark/ignbase/single visible positives); validator_version label
  FIX-R20 → FIX-R21; output `div-negative-controls-v1.5.16.json`; the
  stale v1.5.15 docstring fixed to v1.5.16. The adversarial branches were
  anchored directly on the review-only else, avoiding the R19/R20 anchor
  error that misplaced branches into the parallel-collab chain.
- `repo/evals/negative_controls/battery_r21.py` — NEW, inside the package
  (232 items: 88 positives + 144 attacks; 13 fonts built by
  `fix-r21-work/build_r21_fonts.py`, pinned to the original build's bytes
  — a rebuild produces different bytes, fontTools timestamps).
- `tools/generate_manifest.py` — delivery_version 1.5.16.
- Reports: `FIX_R21.md` (new; includes the HarfBuzz/FreeType evidence,
  the corrected PARTIAL_IGNMARK design, and the out-of-order probe
  analysis), `R20_DELIVERY.md` (carried in — it was written after the
  v1.5.15 build and was not in that ZIP), `FINAL_REVIEW_R21.md` (the R21
  verdict, archived), `div-negative-controls-v1.5.16.json` (new),
  `gate-unittest-v1.5.16.txt` (new), `R2_GATE.json` (R21-post-fix, P1-01
  recorded as not closed before this round), `run-state.json` (FIX-R21
  entry; the ZIP holds the pre-upload snapshot with 29 checks, Drive holds
  the final version with the build + upload checks appended — the
  documented post-build state update).
- This file, `R21_DELIVERY.md`, was written after the build and is NOT in
  the v1.5.16 ZIP (per the standing convention; it enters the next
  delivery's ZIP).

## Verification (all on the new validator)

- Repro `fix-r21-work/repro_r21.py`: **0/10 bypasses** on the new validator
  (all 5 positives pass; all 3 probes blocked, including the out-of-order
  fail-closed probe and both legal controls; both system-font-index cases
  blocked). **10/10 bypasses** on the v1.5.15 validator extracted from its
  ZIP — the attacks were real there. Regression: repro R20 **0/7**, repro
  R18 **0/3**, repro R17 **0/3**.
- Battery `battery_r21.py`: positives 88/88 pass, attacks 144/144 fail
  (**232/232**). Same battery on the old v1.5.15 validator: positives
  88/88, attacks 133/144 fail — exactly the 11 new R21 attacks pass there
  (the legal-ignmark control is rejected by both). Battery R20 **217/217**,
  R19 **204/204**, R18 **194/194**, R17 **169/169** on the new validator.
  (Count correction: the FIX-R21 plan said "11 attacks / 231 total" but
  enumerated 12 attack items; the true counts are 12 attacks + 3 positives
  = 15 new, 232 total.)
- Negative controls: marker-only pass=0 fail=100 | correct pass=100 fail=0 |
  positive pass=**620** fail=0 (31 positive variants × 20 tasks) |
  adversarial pass=0 fail=**5020** (251 adversarial variants × 20 tasks;
  review-only semantic proof=True, failures=[]). All 15 new probe names
  verified present in BOTH the program and the JSON (each adversarial
  variant 0/20 pass, each positive variant 20/20 pass).
- 60 frozen review-only live outputs re-verified: pass=**51** fail=**9**,
  mismatches=**0**. 009/094 stay rejected (disclosed false negative).
- Full unittest in mcp-venv (Python 3.12.3, MCP SDK 1.29.0): **Ran 248 tests
  in 34.206s, OK (skipped=1)**. Acceptance: **31/31 pass, 0 fail, 0 skip**;
  AC-27 passes (real SDK stdio loop, 3544.2 ms). Derivability **5/5**; leak
  audit **leak=False**; smoke test exit 0.
- Regeneration: exactly **20** changed files, all review-only
  `hidden_test.py`; task.json/acceptance.json hash changes **0**; registry
  only `hidden_test_sha256` changes (20 entries).
- Delivery build: entries=**7863**, bytes=**9,553,439**,
  sha256 `aa64955b941e7072ad6d5e4a91c0e490811698856fea383093cb48c90fcc425c`,
  testzip clean; 0 `.pytest_cache` entries, 0 `__pycache__` entries;
  manifest total verified by summing `MANIFEST.json` size_bytes
  (**29,668,009**; 7,861 files; manifest sha
  `cf04051621290869f5813f2efe8ccbd247188a75176acf0ad2a71ac16c3cdd3f`).
- Diff stats, counted correctly in BOTH calibers (the manifest caliber
  counts only files actually in the delivery — the FIX-R20 report's
  "regeneration +27" was wrong because it counted 22 builder-excluded
  `repo/build/` + `demo-output/` tree files that are not in the delivery):
  manifest caliber **+6/−0/改28**, ZIP-to-ZIP caliber **+6/−0/改30** — the
  +2 is exactly `MANIFEST.json` + `SHA256SUMS.txt`, which are in the ZIP
  but excluded from the manifest's own file list. Added (6):
  `battery_r21.py`, `FINAL_REVIEW_R21.md`, `FIX_R21.md`,
  `R20_DELIVERY.md`, `div-negative-controls-v1.5.16.json`,
  `gate-unittest-v1.5.16.txt`. Changed (28): `div_scenarios.py`,
  `div_negative_controls.py`, `registry.json`, the 20 review-only
  `hidden_test.py`, `R2_GATE.json`, `acceptance-offline.json`,
  `concurrency.json`, `run-state.json`, `tools/generate_manifest.py`.

## Drive

RelayLint folder (id `1kU6waFYUWNkEVxboiMufhBCEcOBbTAcS`); this delivery
uploads the v1.5.16 ZIP (fileId `14R6MSmzytI0GhTmbyuAReNHVGE2cjnaA`; download verified,
SHA-256 matches the local build), `FIX_R21.md`, `FINAL_REVIEW_R21.md`,
`R21_DELIVERY.md`, `div-negative-controls-v1.5.16.json`, `battery_r21.py`
and `gate-unittest-v1.5.16.txt` as new files, and updates `MANIFEST.json`,
`SHA256SUMS.txt`, `R2_GATE.json` and `run-state.json` in place (same
fileIds). Total files after this upload: 171 (164 + 7 new).
`gate-unittest-v1.5.16.txt` was copied to `repo/reports/` before the build,
so it IS in the v1.5.16 ZIP.

## Scope

PASS, if granted, covers engineering fixes + offline engineering
acceptance + delivery integrity only — NOT confirmatory non-inferiority
(comparative_claims still unproven; P2-06 still PARTIAL).
