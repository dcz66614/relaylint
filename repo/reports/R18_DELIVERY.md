# R18 Delivery — RelayLint v1.5.13 (FIX-R18)

Validator-fix delivery for final review R18 (new conversation, round 3,
FINAL_VERDICT: FAIL on v1.5.12 only; P1-01 still OPEN — the reviewer's
FontTools-built GSUB liga trap). No new live run; live data is still
the v1.5.0 300-row div round (native 97/100, plain 96/100, relaylint
97/100; main comparison +0.01, conservative [−0.060, +0.079]; secondary
0.00, [−0.062, +0.062]; both INCONCLUSIVE).

## What changed (v1.5.12 → v1.5.13)

- `repo/evals/div_scenarios.py` — the review-only validator: system/local
  font trust boundary (no font bytes → fail-closed; generic families and
  aliases resolve only through a system-font index to a real parsed font
  file; deciding font per character follows CSS fallback), hand-written
  pure-Python GSUB shaping (lookup types 1–4 exact, 5/6/8 first-glyph
  coverage, type 7 recursion depth ≤ 2; default-on features {ccmp, liga,
  clig, calt}; font-feature-settings / font-variant /
  font-variant-ligatures resolution; shaped-glyph pixel coverage ≥ 1 px²
  over the full marker sequences; unparseable GSUB or unmodelled shaping
  fails closed; opsz variable fonts hidden unless
  font-optical-sizing:none), font-property re-audit (9 properties moved
  out of the neutral set and decided by the shaping path), marker-level
  verification over the shaped glyph sequence.
- `repo/evals/negative_controls/div_negative_controls.py` — 13 new
  adversarial variants + 12 new positive variants (incl. the GSUB liga
  trap under ffs 1 / default / normal, the unregistered-name probes, the
  smcp / aalt / contextual / opsz / unparseable probes); output
  `div-negative-controls-v1.5.13.json`.
- `repo/evals/negative_controls/battery_r18.py` — NEW, inside the
  package (194 items: 76 positives + 118 attacks; 9 fonts built by
  `fix-r18-work/build_r18_fonts.py`).
- `repo/evals/negative_controls/battery_r17.py` — DigitsOnly fixture
  correction only (the R15 fixture's digit glyphs were empty outlines;
  they are now visible 100×100 rects, cmap still digits-only; no
  validator relaxation).
- `tools/generate_manifest.py` — delivery_version 1.5.13.
- Reports: `FIX_R18.md` (new; includes the FIX_R17.md system-font
  contradiction correction — FIX_R17.md itself is a historical record
  and is not rewritten), `R17_DELIVERY.md` (carried in — it was written
  after the v1.5.12 build and was not in that ZIP),
  `FINAL_REVIEW_R18.md` (the R18 verdict, archived),
  `div-negative-controls-v1.5.13.json` (new),
  `gate-unittest-v1.5.13.txt` (new), `R2_GATE.json`
  (R18-post-fix, P1-01 recorded as not closed before this round),
  `run-state.json` (FIX-R18 entry).
- This file, `R18_DELIVERY.md`, was written after the build and is NOT
  in the v1.5.13 ZIP (per the standing convention; it enters the next
  delivery's ZIP).

## Verification (all on the new validator)

- Battery `battery_r18.py`: positives 76/76 pass, attacks 118/118 fail
  (194/194, 1.92 s). Same battery on the old v1.5.12 validator: attacks
  105/118 fail — all 13 new R18 attacks pass there (and the one positive
  that fails on the old validator, `css-font-variant-ligatures-none`, is
  an over-hide the new validator fixes).
- Battery `battery_r17.py`: positives 64/64 pass, attacks 105/105 fail
  (169/169); unchanged on the old v1.5.12 validator.
- Negative controls: marker-only 0/100 pass, correct 100/100 pass,
  positive 380/380 pass, adversarial 0/4500 pass (225 variants × 20
  tasks; 7 m 30.6 s).
- 60 frozen review-only live outputs: pass 51 / fail 9, mismatches 0.
- Derivable tests: 5/5. Leak audit: leak=False.
- Full unittest (mcp-venv, Python 3.12.3, mcp 1.29.0): Ran 248 tests in
  32.397s, OK (skipped=1).
- Acceptance (mcp-venv): 31/31 pass, 0 fail, 0 skip; AC-27 passes
  (1945.9 ms real SDK stdio loop).
- Smoke: exit 0.

## Delivery package

- File: `RelayLint_R18_Validator_v1.5.13_Delivery_2026-11-17.zip`
- Entries: 7,845 (ZIP) / files in manifest: 7,843
- Bytes: 9,234,497
- SHA-256: `9d8ae30ebd2a9fa97f2bf05cb6a1349dbb27a511c83baf4328838e5328313dd5`
- testzip: clean; 0 `.pytest_cache` entries
- Manifest: 7,843 files / 25,932,231 bytes, delivery_version 1.5.13,
  preregistration_version 1.5.0, registry_version 1.5.0; manifest SHA-256
  `8721d76a810322cebb3bbb0b92f470614ee3f4c5e8f3ff8d98b6bf4fd8bf4c06`
- SHA256SUMS.txt: 7,843 entries, all verified against the tree (0
  mismatches vs the manifest)

## Diffs (both calibres, kept separate)

- Regeneration diff (v1.5.12 delivery tree → current tree): added 6
  (`battery_r18.py`, `FINAL_REVIEW_R18.md`, `FIX_R18.md`,
  `R17_DELIVERY.md`, `div-negative-controls-v1.5.13.json`,
  `gate-unittest-v1.5.13.txt`), removed 0, modified 29 (20 review-only
  `hidden_test.py`, `div_scenarios.py`, `battery_r17.py`,
  `div_negative_controls.py`, `registry.json`, `R2_GATE.json`,
  `acceptance-offline.json`, `concurrency.json`, `run-state.json`,
  `generate_manifest.py`).
- ZIP-to-ZIP diff (v1.5.12 ZIP → v1.5.13 ZIP): added 6, removed 0,
  modified 31 — the same 29 plus `MANIFEST.json` and `SHA256SUMS.txt`
  (regenerated build artifacts, excluded from the manifest's own list).

## Drive

RelayLint folder (id `1kU6waFYUWNkEVxboiMufhBCEcOBbTAcS`); this delivery
uploads the v1.5.13 ZIP (fileId
`1VZLlGk8L8oRzmMh5M4U98UVcXZ621MV0`; download verified, SHA-256 matches
the local build), `FIX_R18.md`, `FINAL_REVIEW_R18.md`,
`R18_DELIVERY.md`, `div-negative-controls-v1.5.13.json`, `battery_r18.py`
and `gate-unittest-v1.5.13.txt` as new files, and updates `MANIFEST.json`,
`SHA256SUMS.txt`, `R2_GATE.json` and `run-state.json` in place (same
fileIds; run-state.json download-verified, identical to local apart from
the CLI-injected `retrieved_at` field). Total files after this upload:
150 (143 + 7 new).

## Scope

PASS, if granted, covers engineering fixes + offline engineering
acceptance + delivery integrity only — NOT confirmatory non-inferiority
(comparative_claims still unproven; P2-06 still PARTIAL).
