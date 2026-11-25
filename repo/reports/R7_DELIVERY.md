# R7 Delivery — Strict Finding-Structure Validator-Fix Delivery v1.5.2

**Date:** 2026-11-17. **Delivery file:**
`RelayLint_R7_Validator_v1.5.2_Delivery_2026-11-17.zip`
(local: `~/workspace/relaylint/RelayLint_R7_Validator_v1.5.2_Delivery_2026-11-17.zip`)

## Package identity

| Field | Value |
|---|---|
| Delivery version | 1.5.2 |
| Preregistration version | 1.5.0 (procedure v1.2.2 verbatim; no new live run, no v1.5.2 preregistration exists) |
| Registry version | 1.5.0 (100 div tasks, revision 2; only the 20 review-only hidden tests changed) |
| RelayLint version | 0.1.0 |
| Manifest files | 7,786 (total 12,528,961 bytes) |
| Manifest SHA-256 | `20133d5f1fce16bae288aadcdeee422e901185e8600cb68ccf77b2456c2d1ebd` |
| ZIP entries | 7,788 (manifest files + MANIFEST.json + SHA256SUMS.txt) |
| ZIP bytes | 7,031,606 |
| ZIP SHA-256 | `7c84e363b891f9131a37911fb562cb638f68e4b0a464325f3ec6c8bf387b46e5` |
| testzip | None (clean) |

Manifest regenerated with `tools/generate_manifest.py` (delivery_version
1.5.2; preregistration/registry stay 1.5.0). ZIP built with
`tools/build_delivery.py --out <path>` (`--out` is required since
FIX-R6 P2-08; the filename is now checked against the manifest
delivery_version by exact version-token match, FIX-R7 P2-08).
Spot-check: all required evidence files present in the ZIP; ZIP
manifest identical to the disk manifest; first 200 manifest files
re-hashed from the ZIP with 0 mismatches; 520 div task files;
`analysis-v1.5.0.json` unchanged (diff +0.01, inconclusive).

**Note on this record:** like `R5_DELIVERY.md` in v1.5.0 and
`R6_DELIVERY.md` in v1.5.1, this file is a Drive-side delivery
record written after the build with the final ZIP identity; it is
NOT inside the delivery ZIP. The ZIP does contain `R6_DELIVERY.md`,
`FINAL_REVIEW_R7.md`, `FIX_R7.md`, and everything else this record
describes.

## What changed in v1.5.2 (FIX-R7, after final review R7 FAIL on v1.5.1)

- P1-01 fixed (second bypass closed): review-only hidden tests now
  use strict finding-structure parsing — a FINDING-n marker counts
  only at a finding line start, outside fenced code blocks and
  outside Index/Contents/Glossary/References/Bibliography/Appendix
  sections; exactly FINDING-1 then FINDING-2, each once, in order —
  plus postposed negation handling (question-negation, negated
  restatement, standalone denial, correctness retraction, 300-char
  window). Both R7 bypasses (index-marker injection, postposed
  negation) now FAIL on the real hidden test; the correct reference
  still passes. Adversarial negative controls 0/340 pass (15
  review-only variants incl. 11 new FIX-R7 ones); marker-only 0/100
  pass; correct 100/100 pass. The 60 frozen review-only live
  outputs re-verify 51 pass / 9 fail, 0 mismatches. Only the 20
  review-only `hidden_test.py` files changed; task text, acceptance
  and starters are byte-identical.
- P2-08 fixed: `build_delivery.py` version check is now exact
  version-token matching (`v1.5.10` no longer passes a `v1.5.1`
  manifest); regression tests added (1.5.1 builds, 1.5.10 exits 2
  with no file written).
- P2-06 stays PARTIAL (no new live run, no back-filled timestamp;
  Drive-first process rule in force).
- No new live run. Live data is still the v1.5.0 300 rows (both
  comparisons INCONCLUSIVE); gate decision
  `fix_r7_complete_awaiting_new_review`; full suite 245 tests OK
  (skipped=1), acceptance 31/31. See `repo/reports/FIX_R7.md`.

## Drive files in this round

- New: `RelayLint_R7_Validator_v1.5.2_Delivery_2026-11-17.zip`,
  `FIX_R7.md`, `FINAL_REVIEW_R7.md`,
  `div-negative-controls-v1.5.2.json`, `gate-unittest-v1.5.2.txt`,
  `R7_DELIVERY.md` (this file).
- Updated in place (same fileId): `R2_GATE.json`, `run-state.json`,
  `MANIFEST.json`.
- Drive folder total after this round: 81 files.
