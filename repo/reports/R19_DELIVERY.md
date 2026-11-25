# R19 Delivery — RelayLint v1.5.14 (FIX-R19)

Validator-fix delivery for final review R19 (new conversation, round 4,
FINAL_VERDICT: FAIL on v1.5.13 only; P1-01 still OPEN — two new GSUB
bypasses verified by the reviewer with real HarfBuzz shaping and FreeType
rasterization). No new live run; live data is still the v1.5.0 300-row div
round (native 97/100, plain 96/100, relaylint 97/100; main comparison
+0.01, conservative [−0.060, +0.079]; secondary 0.00, [−0.062, +0.062];
both INCONCLUSIVE).

## What changed (v1.5.13 → v1.5.14)

- `repo/evals/div_scenarios.py` — the review-only validator: Required
  Feature `rlig` joins the default enabled set and Required Feature
  lookups always execute (a bad `ReqFeatureIndex` fails closed);
  `UseMarkFilteringSet` (LookupFlag 0x0010) no longer skips a whole
  lookup — the GDEF `MarkGlyphSetsDef` is parsed and the lookup's mark
  filtering set index must resolve to a real coverage, else fail-closed;
  two GDEF bugs fixed (the `MarkGlyphSetsDef` offset is byte 12, not 10;
  its coverage offsets are relative to that table); the `disabled`
  carve-out for Required Features is removed (real HarfBuzz shaping
  proves a Required Feature cannot be disabled — and the carve-out had
  regressed the enabled set so no enabled lookup executed at all).
- `repo/evals/negative_controls/div_negative_controls.py` — 7 new
  adversarial variants + 3 new positive variants (the rlig Required
  Feature trap under no-ffs / ffs-normal / ffs-`rlig` 0, the bad
  `ReqFeatureIndex` probe, the MarkFilteringSet trap under default /
  ffs-`liga` 1 / no-GDEF, and the visible / ffs-`liga` 0 positives);
  validator_version label FIX-R17 → FIX-R19; output
  `div-negative-controls-v1.5.14.json`.
- `repo/evals/negative_controls/battery_r19.py` — NEW, inside the
  package (204 items: 79 positives + 125 attacks; 8 fonts built by
  `fix-r19-work/build_r19_fonts.py`, pinned to the original build's
  bytes — a rebuild produces different bytes, fontTools timestamps).
- `tools/generate_manifest.py` — delivery_version 1.5.14.
- Reports: `FIX_R19.md` (new; includes the evidence corrections —
  validator_version label, round-4 Manifest total 23,774,246 →
  25,932,231, P2-13 wording now post-build state update),
  `R18_DELIVERY.md` (carried in — it was written after the v1.5.13
  build and was not in that ZIP), `FINAL_REVIEW_R19.md` (the R19
  verdict, archived), `div-negative-controls-v1.5.14.json` (new),
  `gate-unittest-v1.5.14.txt` (new), `R2_GATE.json` (R19-post-fix,
  P1-01 recorded as not closed before this round), `run-state.json`
  (FIX-R19 entry; the ZIP holds the pre-upload snapshot with 22 checks,
  Drive holds the final version with the build + upload checks appended
  — the documented post-build state update).
- This file, `R19_DELIVERY.md`, was written after the build and is NOT
  in the v1.5.14 ZIP (per the standing convention; it enters the next
  delivery's ZIP).

## Verification (all on the new validator)

- Repro `fix-r19-work/repro_r19.py`: **0/7 bypasses** on the new
  validator; **7/7 bypasses** on the v1.5.13 validator extracted from
  its ZIP (the attacks were real there). Regression: repro R18 **0/3**,
  repro R17 **0/3**.
- Battery `battery_r19.py`: positives 79/79 pass, attacks 125/125 fail
  (204/204). Same battery on the old v1.5.13 validator: attacks 119/125
  fail — 6 of the 7 new R19 attacks pass there (the bad-ReqFeatureIndex
  probe already failed closed on v1.5.13).
- Battery `battery_r18.py`: positives 76/76 pass, attacks 118/118 fail
  (194/194); `battery_r17.py`: 64/64 + 105/105 (169/169).
- Negative controls: marker-only 0/100 pass, correct 100/100 pass,
  positive 440/440 pass, adversarial 0/4640 pass (232 variants × 20
  tasks; review-only semantic proof=True, failures=[]).
- 60 frozen review-only live outputs: pass 51 / fail 9, mismatches 0.
- Derivable tests: 5/5. Leak audit: leak=False.
- Full unittest (mcp-venv, Python 3.12.3, mcp 1.29.0): Ran 248 tests in
  50.140s, OK (skipped=1).
- Acceptance (mcp-venv): 31/31 pass, 0 fail, 0 skip; AC-27 passes
  (3021.1 ms real SDK stdio loop).
- Smoke: exit 0.
- P2-08: three illegal version filenames (v1.5.14rc1, v1.5.14.1,
  xv1.5.14x) each exit 2, no file written; same-name build succeeds.

## Delivery package

- File: `RelayLint_R19_Validator_v1.5.14_Delivery_2026-11-17.zip`
- Entries: 7,850 (ZIP) / files in manifest: 7,848
- Bytes: 9,355,067
- SHA-256: `d83f3c9cde86d07ce45dd7e62acf2816468ecd47d7a055facedf962f4e17aa51`
- testzip: clean; 0 `.pytest_cache` entries, 0 `__pycache__` entries
- Manifest: 7,848 files / 27,110,559 bytes (summed from MANIFEST.json
  `size_bytes`, not carried from any earlier round),
  delivery_version 1.5.14, preregistration_version 1.5.0,
  registry_version 1.5.0; manifest SHA-256
  `bf894d4f7e58931390938944532e048f708af239df5e04dd42188dde89be406e`
- SHA256SUMS.txt: 7,848 entries, all verified against the tree (0
  mismatches vs the manifest)

## Diffs (both calibres, kept separate)

- Regeneration diff (v1.5.13 delivery tree → current tree): added 5
  (`battery_r19.py`, `FINAL_REVIEW_R19.md`, `FIX_R19.md`,
  `R18_DELIVERY.md`, `div-negative-controls-v1.5.14.json`), removed 0,
  modified 28 (20 review-only `hidden_test.py`, `div_scenarios.py`,
  `div_negative_controls.py`, `registry.json`, `R2_GATE.json`,
  `acceptance-offline.json`, `concurrency.json`, `run-state.json`,
  `generate_manifest.py`).
- ZIP-to-ZIP diff (v1.5.13 ZIP → v1.5.14 ZIP): added 5, removed 0,
  modified 30 — the same 28 plus `MANIFEST.json` and `SHA256SUMS.txt`
  (regenerated build artifacts, excluded from the manifest's own list).

## Drive

RelayLint folder (id `1kU6waFYUWNkEVxboiMufhBCEcOBbTAcS`); this delivery
uploads the v1.5.14 ZIP (fileId
`1hMuvwTw4I8zSAxwNdGllMWOOOR6hzTB4`; download verified, SHA-256 matches
the local build), `FIX_R19.md`, `FINAL_REVIEW_R19.md`,
`R19_DELIVERY.md`, `div-negative-controls-v1.5.14.json`, `battery_r19.py`
and `gate-unittest-v1.5.14.txt` as new files, and updates `MANIFEST.json`,
`SHA256SUMS.txt`, `R2_GATE.json` and `run-state.json` in place (same
fileIds). Total files after this upload: 157 (150 + 7 new).
`gate-unittest-v1.5.14.txt` was written to `repo/reports/` after the
build (the unittest log first lived in `fix-r19-work/`), so it is NOT in
the v1.5.14 ZIP; it enters the next delivery's ZIP, like a delivery doc.

## Scope

PASS, if granted, covers engineering fixes + offline engineering
acceptance + delivery integrity only — NOT confirmatory non-inferiority
(comparative_claims still unproven; P2-06 still PARTIAL).
