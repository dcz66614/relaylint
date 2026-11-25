# R8 Delivery — Markdown-Visibility Validator-Fix Delivery v1.5.3

**Date:** 2026-11-17. **Delivery file:**
`RelayLint_R8_Validator_v1.5.3_Delivery_2026-11-17.zip`
(local: `~/workspace/relaylint/RelayLint_R8_Validator_v1.5.3_Delivery_2026-11-17.zip`)

## Package identity

| Field | Value |
|---|---|
| Delivery version | 1.5.3 |
| Preregistration version | 1.5.0 (procedure v1.2.2 verbatim; no new live run, no v1.5.3 preregistration exists) |
| Registry version | 1.5.0 (100 div tasks, revision 2; only the 20 review-only hidden tests changed) |
| RelayLint version | 0.1.0 |
| Manifest files | 7,791 (total 12,756,676 bytes) |
| Manifest SHA-256 | `64b948a1f0f6bb519a2f4ef7c37fce1031bf7c26739244086bab2582d1681934` |
| ZIP entries | 7,793 (manifest files + MANIFEST.json + SHA256SUMS.txt) |
| ZIP bytes | 7,072,166 |
| ZIP SHA-256 | `a67a7997aab465e0460647ef32f54c0c15c3a26eeae6b439eb8d02e10802bb66` |
| testzip | None (clean) |

Manifest regenerated with `tools/generate_manifest.py` (delivery_version
1.5.3; preregistration/registry stay 1.5.0). ZIP built with
`tools/build_delivery.py --out <path>` (`--out` is required since
FIX-R6 P2-08; the filename is now checked against the manifest
delivery_version by bounded version-token match, FIX-R8 P2-08).
Spot-check: all required evidence files present in the ZIP; ZIP
manifest identical to the disk manifest; first 200 manifest files
re-hashed from the ZIP with 0 mismatches; 520 div task files;
`analysis-v1.5.0.json` unchanged (diff +0.01, inconclusive).

**Note on this record:** like `R5_DELIVERY.md` in v1.5.0,
`R6_DELIVERY.md` in v1.5.1 and `R7_DELIVERY.md` in v1.5.2, this file
is a Drive-side delivery record written after the build with the
final ZIP identity; it is NOT inside the delivery ZIP. The ZIP does
contain `R7_DELIVERY.md`, `FINAL_REVIEW_R8.md`, `FIX_R8.md`, and
everything else this record describes.

## What changed in v1.5.3 (FIX-R8, after final review R8 FAIL on v1.5.2)

- P1-01 fixed (third bypass closed): review-only hidden tests now
  use Markdown-visibility parsing — HTML comments (`<!-- ... -->`,
  multi-line or unclosed) are stripped before parsing (newlines
  kept, only the comment span removed); finding lines indented 4+
  columns (tab = next multiple of 4) are indented code, not
  findings; bare finding lines count only at column 0 (1–3 column
  bare lines are list-item continuations); fences match by type AND
  length (a ``` block is not closed by ~~~, a shorter run does not
  close, a backtick fence info string may not contain backticks, a
  closing fence carries no info). All three R8 bypasses (HTML
  comment injection, indented code block injection, mismatched
  fence escape) now FAIL on the real hidden test, in both
  morphologies (hidden-only and hidden-plus-vacuous-real); the
  correct reference still passes. Adversarial negative controls
  0/580 pass (27 review-only variants incl. 12 new FIX-R8 ones);
  marker-only 0/100 pass; correct 100/100 pass. The 60 frozen
  review-only live outputs re-verify 51 pass / 9 fail, 0 mismatches.
  Only the 20 review-only `hidden_test.py` files changed; task text,
  acceptance and starters are byte-identical.
- P2-08 fixed: `build_delivery.py` version check now requires
  standalone version tokens with boundaries (`v1.5.2rc1`,
  `v1.5.2.1`, `xv1.5.2x` all exit 2 with no file written);
  regression tests added (`test_build_delivery` 8/8).
- P2-06 stays PARTIAL (no new live run, no back-filled timestamp;
  Drive-first process rule in force).
- No new live run. Live data is still the v1.5.0 300 rows (both
  comparisons INCONCLUSIVE); gate decision
  `fix_r8_complete_awaiting_new_review`; full suite 248 tests OK
  (skipped=1), acceptance 31/31. See `repo/reports/FIX_R8.md`.

## Drive files in this round

- New: `RelayLint_R8_Validator_v1.5.3_Delivery_2026-11-17.zip`,
  `FIX_R8.md`, `FINAL_REVIEW_R8.md`,
  `div-negative-controls-v1.5.3.json`, `gate-unittest-v1.5.3.txt`,
  `R8_DELIVERY.md` (this file).
- Updated in place (same fileId): `R2_GATE.json`, `run-state.json`,
  `MANIFEST.json`.
- Drive folder total after this round: 87 files.
