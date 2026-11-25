# R9 Delivery — HTML-Visibility Validator-Fix Delivery v1.5.4

**Date:** 2026-11-17. **Delivery file:**
`RelayLint_R9_Validator_v1.5.4_Delivery_2026-11-17.zip`
(local: `~/workspace/relaylint/RelayLint_R9_Validator_v1.5.4_Delivery_2026-11-17.zip`)

## Package identity

| Field | Value |
|---|---|
| Delivery version | 1.5.4 |
| Preregistration version | 1.5.0 (procedure v1.2.2 verbatim; no new live run, no v1.5.4 preregistration exists) |
| Registry version | 1.5.0 (100 div tasks, revision 2; only the 20 review-only hidden tests changed) |
| RelayLint version | 0.1.0 |
| Manifest files | 7,796 (total 13,120,511 bytes) |
| Manifest SHA-256 | `fb936db7aee6ed666012f3b9b776af630d80544e3c71ae8623b903d6d2cba35b` |
| ZIP entries | 7,798 (manifest files + MANIFEST.json + SHA256SUMS.txt) |
| ZIP bytes | 7,129,452 |
| ZIP SHA-256 | `a2ccc710c14e44992f63f1d970bc52182cfc8d38dd59f855e35a62994869747e` |
| testzip | None (clean) |

Manifest regenerated with `tools/generate_manifest.py` (delivery_version
1.5.4; preregistration/registry stay 1.5.0). ZIP built with
`tools/build_delivery.py --out <path>` (`--out` is required since
FIX-R6 P2-08; the filename is checked against the manifest
delivery_version by bounded version-token match, FIX-R8 P2-08).
Spot-check: all required evidence files present in the ZIP; ZIP
manifest identical to the disk manifest; first 200 manifest files
re-hashed from the ZIP with 0 mismatches; 520 div task files;
`analysis-v1.5.0.json` unchanged (diff +0.01, inconclusive);
`run-state.json` inside the ZIP matches the disk copy.

**Note on this record:** like `R5_DELIVERY.md` in v1.5.0,
`R6_DELIVERY.md` in v1.5.1, `R7_DELIVERY.md` in v1.5.2 and
`R8_DELIVERY.md` in v1.5.3, this file is a Drive-side delivery
record written after the build with the final ZIP identity; it is
NOT inside the delivery ZIP. The ZIP does contain `R8_DELIVERY.md`,
`FINAL_REVIEW_R9.md`, `FIX_R9.md`, and everything else this record
describes.

## What changed in v1.5.4 (FIX-R9, after final review R9 FAIL on v1.5.3)

- P1-01 fixed (fourth bypass closed, by the reviewer's own
  prescription — repair the core boundary, do not patch one HTML
  tag at a time): review-only hidden tests now blank hidden HTML
  subtrees before parsing — raw-text elements (script, style, pre,
  textarea, title, xmp, iframe, noembed, noframes, plaintext,
  noscript), RCDATA contents, template contents, any element with a
  hidden attribute, any element whose style hides it (display:none,
  visibility:hidden / collapse), and `<details>` without open.
  Hidden subtrees nest; an unclosed hidden element hides to the end
  of the document (fail-closed); tag markup itself is never visible
  body text. Tag names and attribute names are case-insensitive,
  tags may span lines, attribute values may be quoted or unquoted.
  All three R9 bypasses (`<script>`, `<div hidden>`, `<style>`) now
  FAIL on the real hidden test, in both morphologies
  (hidden-only and hidden-plus-vacuous-real); the correct reference
  still passes, as do an inline-comment finding, findings inside a
  visible `<div>`, and findings inside `<details open>`. Adversarial
  negative controls 0/880 pass (15 new FIX-R9 variants, each 0/20);
  marker-only 0/100 pass; correct 100/100 pass. The 60 frozen
  review-only live outputs re-verify 51 pass / 9 fail, 0 mismatches.
  Only the 20 review-only `hidden_test.py` files changed; task text,
  acceptance and starters are byte-identical.
- P2-08 regression kept (CLOSED in R9, stays CLOSED):
  `test_build_delivery` 8/8; `v1.5.2rc1`, `v1.5.2.1`, `xv1.5.2x`
  still exit 2 with no file written.
- P2-06 stays PARTIAL (no new live run, no back-filled timestamp;
  Drive-first process rule in force).
- No new live run. Live data is still the v1.5.0 300 rows (both
  comparisons INCONCLUSIVE); gate decision
  `fix_r9_complete_awaiting_new_review`; full suite 248 tests OK
  (skipped=1), acceptance 31/31. See `repo/reports/FIX_R9.md`.
- This is the LAST round of the current final-review conversation
  (round 5 of 5). If round 5 still FAILs, the next review round
  opens a NEW conversation per the factory rules.

## Drive files in this round

- New: `RelayLint_R9_Validator_v1.5.4_Delivery_2026-11-17.zip`,
  `FIX_R9.md`, `FINAL_REVIEW_R9.md`,
  `div-negative-controls-v1.5.4.json`, `gate-unittest-v1.5.4.txt`,
  `R9_DELIVERY.md` (this file).
- Updated in place (same fileId): `R2_GATE.json`, `run-state.json`,
  `MANIFEST.json`.
- Drive folder total after this round: 93 files.
