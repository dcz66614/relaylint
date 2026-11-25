# R22 Delivery — RelayLint v1.5.17 (FIX-R22)

Validator-fix delivery for final review R22 (fifth conversation, round 2,
FINAL_VERDICT: FAIL on v1.5.16 only; P1-01 still OPEN — a NEW gap: Coverage
parsing, three attacks, each reproduced 20/20 with real HarfBuzz +
FreeType). The R21 GDEF Format 2 fix was confirmed effective by the
reviewer (prev_hi check verified in source, 13 fonts run with
HarfBuzz/FreeType, 300/300 new probes, all batteries pass). No new live
run; live data is still the v1.5.0 300-row div round (native 97/100,
plain 96/100, relaylint 97/100; both comparisons INCONCLUSIVE).

## What changed (v1.5.16 → v1.5.17)

- `repo/evals/div_scenarios.py` — the review-only validator: strict
  Coverage validation. Format 1 glyph arrays must now be strictly
  increasing (a duplicate or out-of-order entry fails the WHOLE Coverage,
  fail-closed). Format 2 ranges must now be ordered by glyph ID and
  non-overlapping (same prev_hi discipline as the FIX-R21 ClassDef fix),
  and the first startCoverageIndex must be 0 with each later one equal to
  the cumulative length of all previous ranges — merely checking
  order/overlap is NOT enough, the index must be validated too. Any
  structural anomaly fails the WHOLE Coverage (return None). No change to
  `_gsub_single`: with a strict coverage its `dict(zip(cov, subs))` can
  never see a duplicate key; the other consumers were audited
  (multiple/alternate/ligature dict loops, contextual format-3 set merge,
  Extension recursion, GDEF MarkGlyphSets). The fail-closed chain was
  already in place (unparseable Coverage → `_parse_gsub_table` returns
  `(None, True)` → `gsub_bad=True` → the visibility check returns False)
  and needed no change; proven by instrumentation (the `gsub_bad` branch
  fires exactly once per attack doc).
- `repo/evals/negative_controls/div_negative_controls.py` — 8 new
  adversarial variants + 2 new positive variants (Format 2 overlapping
  ranges, Format 2 wrong startCoverageIndex, Format 1 duplicate unordered
  array, each with an ffs-liga1 variant; the legal-hidden control; the
  index-jump probe; the legal Format 1 and legal Format 2 visible
  positives); validator_version label FIX-R21 → FIX-R22; output
  `div-negative-controls-v1.5.17.json`.
- `repo/evals/negative_controls/battery_r22.py` — NEW, inside the package
  (242 items: 90 positives + 152 attacks; 7 fonts built by
  `fix-r22-work/build_r22_fonts.py`, pinned to the original build's bytes
  — a rebuild produces different bytes, fontTools timestamps).
- `tools/generate_manifest.py` — delivery_version 1.5.17.
- Reports: `FIX_R22.md` (new; includes the HarfBuzz/FreeType evidence,
  the reconstructed-font design, the index-jump probe analysis, and the
  consumer audit), `R21_DELIVERY.md` (carried in — it was written after
  the v1.5.16 build and was not in that ZIP), `FINAL_REVIEW_R22.md` (the
  R22 verdict, archived), `div-negative-controls-v1.5.17.json` (new),
  `gate-unittest-v1.5.17.txt` (new), `R2_GATE.json` (R22-post-fix, P1-01
  recorded as not closed before this round), `run-state.json` (FIX-R22
  entry; the ZIP holds the pre-upload snapshot with 32 checks, Drive holds
  the final version with the build + upload checks appended — the
  documented post-build state update).
- This file, `R22_DELIVERY.md`, was written after the build and is NOT in
  the v1.5.17 ZIP (per the standing convention; it enters the next
  delivery's ZIP).

## Verification (all on the new validator)

- Repro `fix-r22-work/repro_r22.py`: **0/6 bypasses** on the new validator
  (all 5 positives pass; both probes blocked, including the index-jump
  fail-closed probe and the legal-hidden control; all 3 system-font-index
  cases blocked). **6/6 bypasses** on the v1.5.16 validator extracted from
  its ZIP — the attacks were real there. The reviewer's reproduction
  package was NOT uploaded to Drive, so the three attack fonts were
  reconstructed from the structural descriptions in FINAL_REVIEW_R22.md
  and verified with real HarfBuzz + FreeType (all nine marker glyphs
  empty, 0 pixels; whole-font checksums 0xB1B0AFBA, matching the
  reviewer's fonts). Regression: repro R20 **0/7**, repro R18 **0/3**,
  repro R17 **0/3**.
- Battery `battery_r22.py`: positives 90/90 pass, attacks 152/152 fail
  (**242/242**, 2.1 s). Same battery on the old v1.5.16 validator:
  positives 90/90, attacks 146/152 fail — exactly the 6 new R22 attacks
  pass there (the two probes are rejected by both). Battery R21 **232/232**,
  R20 **217/217**, R19 **204/204**, R18 **194/194**, R17 **169/169** on the
  new validator.
- Negative controls: marker-only pass=0 fail=100 | correct pass=100 fail=0 |
  positive pass=**660** fail=0 (33 positive variants × 20 tasks) |
  adversarial pass=0 fail=**5180** (259 adversarial variants × 20 tasks;
  review-only semantic proof=True, failures=[]). All 10 new probe names
  verified present in BOTH the program and the JSON (each adversarial
  variant 0/20 pass, each positive variant 20/20 pass). Run in mcp-venv
  (Python 3.12.3), 6m26s; an earlier run was killed by a VM service
  restart at 233 s and was re-run from scratch (no partial JSON kept).
- 60 frozen review-only live outputs re-verified: pass=**51** fail=**9**,
  mismatches=**0**. 009/094 stay rejected (disclosed false negative).
- Full unittest in mcp-venv (Python 3.12.3, MCP SDK 1.29.0): **Ran 248 tests
  in 33.314s, OK (skipped=1)**. Acceptance: **31/31 pass, 0 fail, 0 skip**;
  AC-27 passes (real SDK stdio loop, 3434.9 ms). Derivability **5/5**; leak
  audit **leak=False**; smoke test exit 0.
- Regeneration: exactly **20** changed files, all review-only
  `hidden_test.py`; task.json/acceptance.json hash changes **0**; registry
  only `hidden_test_sha256` changes (20 entries).
- Delivery build: entries=**7869**, bytes=**9,655,084**,
  sha256 `ec3822160412c8e6e0a222de5b114bef48339efe344fd7e953e5d7743197e097`,
  testzip clean; 0 `.pytest_cache` entries, 0 `__pycache__` entries;
  manifest total verified by summing `MANIFEST.json` size_bytes
  (**31,009,994**; 7,867 files; manifest sha
  `c3e09bc427d51b480c8c2211ba8c4ac0d1df0cfc9a26e793e4eea6aee85510ae`).
- Diff stats, counted correctly in BOTH calibers (the manifest caliber
  counts only files actually in the delivery — the FIX-R20 report's
  "regeneration +27" was wrong because it counted 22 builder-excluded
  `repo/build/` + `demo-output/` tree files that are not in the delivery):
  manifest caliber **+6/−0/改29**, ZIP-to-ZIP caliber **+6/−0/改31** — the
  +2 is exactly `MANIFEST.json` + `SHA256SUMS.txt`, which are in the ZIP
  but excluded from the manifest's own file list. Added (6):
  `battery_r22.py`, `FINAL_REVIEW_R22.md`, `FIX_R22.md`,
  `R21_DELIVERY.md`, `div-negative-controls-v1.5.17.json`,
  `gate-unittest-v1.5.17.txt`. Changed (29): `div_scenarios.py`,
  `div_negative_controls.py`, `registry.json`, the 20 review-only
  `hidden_test.py`, `FIX_R21.md`, `R2_GATE.json`,
  `acceptance-offline.json`, `concurrency.json`, `run-state.json`,
  `tools/generate_manifest.py`. Note: 28 of the 29 changed files are
  FIX-R22 work; the 29th, `FIX_R21.md`, is R21's post-build delivery
  section fill (the main session completed the TBD delivery numbers
  after the v1.5.16 ZIP was built — the ZIP holds the TBD version, the
  repo now holds the filled version). `concurrency.json` changes only in
  its embedded /tmp paths (a regenerating test artifact, also present in
  R21's changed list).
- P2-08 re-verified: `v1.5.17rc1`, `v1.5.17.1`, `xv1.5.17x` each exit 2
  with no file written; the same-name test build exits 0.

## Drive

RelayLint folder (id `1kU6waFYUWNkEVxboiMufhBCEcOBbTAcS`); this delivery
uploads the v1.5.17 ZIP (fileId `1-Z8gF5vIgr9WDHwRilIkUeni4N4j64Cf`; download verified,
SHA-256 matches the local build), `FIX_R22.md` (`1v_tApJwNXF_cDepXYEVrngEj2IYF1ReY`),
`FINAL_REVIEW_R22.md` (`1dzOjETx2K51v6SdELpsXKFxfQfVHY3q_`),
`R22_DELIVERY.md` (`18bORJcNQXFgOKyrQwobEbPIm3rJe9Z25`),
`div-negative-controls-v1.5.17.json` (`11fEIM2qpwRvgaeVB5dJPgAG_A16Zrmcw`),
`battery_r22.py` (`1EH-_CVDxuPyRW7EgO_s9GGVqq12Q8rB8`)
and `gate-unittest-v1.5.17.txt` (`1IFUb4GfXBt4scFbDZZ88DsVotLvsbNyz`) as new files, and updates `MANIFEST.json`,
`SHA256SUMS.txt`, `R2_GATE.json` and `run-state.json` in place (same
fileIds). Total files after this upload: 178 (171 + 7 new).
`gate-unittest-v1.5.17.txt` was copied to `repo/reports/` before the build,
so it IS in the v1.5.17 ZIP.

## Scope

PASS, if granted, covers engineering fixes + offline engineering
acceptance + delivery integrity only — NOT confirmatory non-inferiority
(comparative_claims still unproven; P2-06 still PARTIAL).

## Main-session independent verification (added by the main session after the build)

All numbers above were re-checked from the delivered artifacts, not copied
from the coordinator report:

- ZIP: 7,869 entries, 9,655,084 B, SHA-256 `ec382216…` (matches); testzip
  clean; 0 `.pytest_cache` / `__pycache__` entries. Manifest: 7,867 files /
  31,009,994 B summed from MANIFEST.json; SHA-256 `c3e09bc427d5…`; ZIP
  MANIFEST.json byte-identical to the local one.
- Diffs counted from the two ZIPs (namelist + content SHA): ZIP-to-ZIP
  +6/−0/改31; Manifest caliber +6/−0/改29 (20 of the 29 are review-only
  hidden_test.py). The 6 added files are exactly the ones listed above.
- Repro rebuilt in /tmp by the main session from the ZIP-extracted
  validators: all 3 attacks bypass v1.5.16 (check True) and are blocked
  by v1.5.17; both legal-visible positives pass on both validators.
- 60 frozen outputs re-verified: 51/9, mismatches=0. Full unittest
  (mcp-venv, Python 3.12.3): Ran 248 tests in 31.448 s, OK (skipped=1).
  Acceptance (mcp-venv): 31/31 pass, 0 fail, 0 skip; AC-27 pass (1,842.3 ms
  real SDK stdio loop). New probe names verified present in both
  div_negative_controls.py (16 occurrences) and
  div-negative-controls-v1.5.17.json (175 occurrences).
- Drive: 178 files; v1.5.17 ZIP fileId `1-Z8gF5vIgr9WDHwRilIkUeni4N4j64Cf`,
  download-verified SHA-256 identical to local.
- Correction: run-state.json next_action said "2 rounds left after R22" —
  wrong (R21+R22 used 2 of 5, so 3 remain: R23, R24, R25). Fixed to "3
  rounds left" by the main session and re-uploaded to Drive (same fileId
  `1LnVNcP55KBTcrS5omQYz28gEoqLpoJ24`); Drive copy verified identical to
  local apart from the CLI-injected `retrieved_at` field. ZIP run-state
  snapshot (32 checks) matches the first 32 of Drive's 37 checks, per the
  P2-13 pattern.

## Next

Round 3 (R23) in the SAME fifth conversation reviews v1.5.17. Fifth
conversation: 2/5 rounds used, 3 remain.
