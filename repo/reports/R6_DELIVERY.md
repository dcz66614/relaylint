# R6 Delivery — Validator-Fix Delivery v1.5.1

**Date:** 2026-11-17. **Delivery file:**
`RelayLint_R6_Validator_v1.5.1_Delivery_2026-11-17.zip`
(local: `~/workspace/relaylint/RelayLint_R6_Validator_v1.5.1_Delivery_2026-11-17.zip`)

## Package identity

| Field | Value |
|---|---|
| Delivery version | 1.5.1 |
| Preregistration version | 1.5.0 (procedure v1.2.2 verbatim; no new live run, no v1.5.1 preregistration exists) |
| Registry version | 1.5.0 (100 div tasks, revision 2; only the 20 review-only hidden tests changed) |
| RelayLint version | 0.1.0 |
| Manifest files | 7,781 (total 12,333,386 bytes) |
| Manifest SHA-256 | `c65ae1892a62c696f036bdd82512f10d4e276d659e70198f5ea35057b5da342c` |
| ZIP entries | 7,783 (manifest files + MANIFEST.json + SHA256SUMS.txt) |
| ZIP bytes | 6,990,975 |
| ZIP SHA-256 | `0648417d9228a431b455733a4c3430eb36b0b0d1c909f0be57bb4ea404da15b2` |
| testzip | None (clean) |

Manifest regenerated with `tools/generate_manifest.py` (delivery_version
1.5.1; preregistration/registry stay 1.5.0). ZIP built with
`tools/build_delivery.py --out <path>` (`--out` is required since
FIX-R6 P2-08; the filename was checked against the manifest
delivery_version before writing). Spot-check: all required evidence
files present in the ZIP (including `R5_DELIVERY.md`, now inside the
package for the first time — FIX-R6 P2-07); ZIP manifest identical to
the disk manifest; first 200 manifest files re-hashed from the ZIP
with 0 mismatches; 520 div task files; corrected
`analysis-v1.5.0.json` inside the ZIP (note names v1.5.0, numbers
unchanged: diff +0.01, inconclusive).

**Note on this record:** like `R5_DELIVERY.md` in v1.5.0, this file is
a Drive-side delivery record written after the build with the final
ZIP identity; it is NOT inside the delivery ZIP. The ZIP does contain
`R5_DELIVERY.md` (FIX-R6 P2-07), `FINAL_REVIEW_R6.md`, `FIX_R6.md`,
and everything else the delivery record describes.

## What changed in v1.5.1 (FIX-R6, after final review R6 FAIL on v1.5.0)

- P1-01 fixed: review-only hidden tests now validate each finding
  inside its own section (per-finding segmentation + negation
  handling). Adversarial negative controls 0/120 pass; the 60 frozen
  review-only live outputs re-verify 51 pass / 9 fail, 0 mismatches.
  Only the 20 review-only `hidden_test.py` files changed; task text,
  acceptance and starters are byte-identical.
- P2-02: `live_hard` in `R2_GATE.json` marked `historical_voided`.
  P2-03: R4 diff corrected to 16 modified. P2-06: preregistration
  external-timestamp limitation recorded honestly + Drive-first
  process rule for future live runs. P2-07: R5 summary placeholder
  filled with real numbers; `R5_DELIVERY.md` in the ZIP. P2-08:
  `build_delivery.py --out` required + filename-vs-version check.
  P2-09: missing `--live` path exits 2. P2-10: `analysis-v1.5.0.json`
  note names v1.5.0 (numbers unchanged).
- No new live run. Live data is still the v1.5.0 300 rows (both
  comparisons INCONCLUSIVE); gate decision
  `fix_r6_complete_awaiting_new_review`; full suite 243 tests OK
  (skipped=1), acceptance 31/31. See `repo/reports/FIX_R6.md`.

## Drive upload

- Folder: RelayLint, id `1kU6waFYUWNkEVxboiMufhBCEcOBbTAcS`.
- Delivery ZIP uploaded 2026-11-17 as a new file:
  `RelayLint_R6_Validator_v1.5.1_Delivery_2026-11-17.zip`, fileId
  `13ckVF3lrxv_3Zlvu5Qwn-CbZ8OGejbD0`.
- New evidence files uploaded alongside (v1.5.1 names, no collisions):
  `FIX_R6.md` (`1vtVdznqqDJVMpp5dlILYt1S2L-GlWjCr`),
  `R6_DELIVERY.md` (this file,
  `17VtdnSSkZA5JcME9YhJjQyh3o_D7nxCR`),
  `FINAL_REVIEW_R6.md` (`1ZoYWwI0jJJkJik51tMJ-_Zb5zHWpFYFP`),
  `div-negative-controls-v1.5.1.json`
  (`1wKVAwaYpNdNQEZmGRkAnX8x6wVzpFou1`),
  `gate-unittest-v1.5.1.txt` (`19izUSawVpp6j6AGaBxpxoAK7cezNZ3Be`).
  Folder now holds 75 files (69 + 6 new); every uploaded file's Drive
  size was checked byte-for-byte against the local copy.
- Existing files replaced in place, same fileIds: `R2_GATE.json`,
  `run-state.json`, `MANIFEST.json`, `analysis-v1.5.0.json`,
  `R5_HARD_SUMMARY.md`, `R4_HARD_SUMMARY.md`,
  `benchmark-audit-v1.5.0.json`.
