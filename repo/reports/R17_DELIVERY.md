# R17 Delivery — RelayLint v1.5.12 (FIX-R17)

Validator-fix delivery for final review R17 (new conversation, round 2,
FINAL_VERDICT: FAIL on v1.5.11 only). No new live run; live data is still
the v1.5.0 300-row div round (native 97/100, plain 96/100, relaylint
97/100; main comparison +0.01, conservative [−0.060, +0.079]; secondary
0.00, [−0.062, +0.062]; both INCONCLUSIVE).

## What changed (v1.5.11 → v1.5.12)

- `repo/evals/div_scenarios.py` — the review-only validator: font-property
  audit (font-size-adjust, font-variation-settings out of the neutral
  set), font pixel visibility (coverage ≥ 1 px, formula in FIX_R17.md),
  finding-marker readability (marker-level clipping + line-height marker
  clip).
- `repo/evals/negative_controls/div_negative_controls.py` — 10 new
  adversarial variants + 6 new positive variants (incl. the three
  restored unknown-layout probes); output
  `div-negative-controls-v1.5.12.json`.
- `repo/evals/negative_controls/battery_r17.py` — NEW, inside the
  package (169 items: 64 positives + 105 attacks).
- `tools/delivery_common.py` — `.pytest_cache` added to `EXCLUDE_DIRS`
  (root-cause fix for the R15/R16 packaging leaks).
- `tools/generate_manifest.py` — delivery_version 1.5.12; notes line now
  lists `**/.pytest_cache/`.
- Reports: `FIX_R17.md` (new), `R16_DELIVERY.md` (carried in — it was
  written after the v1.5.11 build and was not in that ZIP),
  `FINAL_REVIEW_R17.md` (the R17 verdict, archived),
  `div-negative-controls-v1.5.12.json` (new),
  `gate-unittest-v1.5.12.txt` (new), `R2_GATE.json`
  (R17-post-fix, P1-01 recorded as not closed before this round),
  `run-state.json` (FIX-R17 entry; P2-08 record corrected; three
  two-command concatenations split).
- This file, `R17_DELIVERY.md`, was written after the build and is NOT
  in the v1.5.12 ZIP (per the standing convention; it enters the next
  delivery's ZIP).

## Verification (all on the new validator)

- Battery `battery_r17.py`: positives 64/64 pass, attacks 105/105 fail
  (169/169). Same battery on the old v1.5.11 validator: attacks 97/105
  fail — the 8 new R17 mechanism attacks all pass there.
- Negative controls: marker-only 0/100 pass, correct 100/100 pass,
  positive 140/140 pass, adversarial 0/4240 pass (211 variants).
- 60 frozen review-only live outputs: pass 51 / fail 9, mismatches 0.
- Derivable tests: 5/5. Leak audit: leak=False.
- Full unittest (mcp-venv, Python 3.12.3, mcp 1.29.0): Ran 248 tests in
  33.351s, OK (skipped=1).
- Acceptance (mcp-venv): 31/31 pass, 0 fail, 0 skip; AC-27 passes
  (1894.3 ms real SDK stdio loop).
- Smoke: exit 0.

## Delivery package

- File: `RelayLint_R17_Validator_v1.5.12_Delivery_2026-11-17.zip`
- Entries: 7,839 (ZIP) / files in manifest: 7,837
- Bytes: 8,899,569
- SHA-256: `68e9ebade69dedd67d9808acab7e947c9219cee8d69a42042b61a832c68aacfd`
- testzip: clean; 0 `__pycache__` / `.pytest_cache` entries
- Manifest: 7,837 files / 23,774,246 bytes, delivery_version 1.5.12,
  preregistration_version 1.5.0, registry_version 1.5.0; manifest SHA-256
  `f391f759487e1e7e2a71c71f0e1ead03908f36ddfc2ab2637527373f7d867f5a`
- SHA256SUMS.txt: 7,837 entries, all verified against the tree

## Diffs (both calibres, kept separate)

- Regeneration diff (v1.5.11 delivery tree → current tree): added 6
  (`battery_r17.py`, `FINAL_REVIEW_R17.md`, `FIX_R17.md`,
  `R16_DELIVERY.md`, `div-negative-controls-v1.5.12.json`,
  `gate-unittest-v1.5.12.txt`), removed 0, modified 29 (20 review-only
  `hidden_test.py`, `div_scenarios.py`, `div_negative_controls.py`,
  `registry.json`, `R2_GATE.json`, `acceptance-offline.json`,
  `concurrency.json`, `run-state.json`, `delivery_common.py`,
  `generate_manifest.py`).
- ZIP-to-ZIP diff (v1.5.11 ZIP → v1.5.12 ZIP): added 6, removed 0,
  modified 31 — the same 29 plus `MANIFEST.json` and `SHA256SUMS.txt`
  (regenerated build artifacts, excluded from the manifest's own list).

## Drive

RelayLint folder (id `1kU6waFYUWNkEVxboiMufhBCEcOBbTAcS`); this delivery
uploads the v1.5.12 ZIP (fileId
`1U3kd5sTVWF8YTYSsUK86aTx_vpv7iUsK`; download verified, SHA-256 matches
the local build), `FIX_R17.md`, `FINAL_REVIEW_R17.md`,
`R17_DELIVERY.md`, `div-negative-controls-v1.5.12.json`, `battery_r17.py`
and `gate-unittest-v1.5.12.txt` as new files, and updates `MANIFEST.json`,
`SHA256SUMS.txt`, `R2_GATE.json` and `run-state.json` in place (same
fileIds; run-state.json download-verified, identical to local apart from
the CLI-injected `retrieved_at` field). Total files after this upload:
143 (136 + 7 new).

## Scope

PASS, if granted, covers engineering fixes + offline engineering
acceptance + delivery integrity only — NOT confirmatory non-inferiority
(comparative_claims still unproven; P2-06 still PARTIAL).
