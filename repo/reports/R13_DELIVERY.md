# R13 Delivery — Complete-Cascade / Matrix-Column-Major / Clip-Single-Axis / Mask-Stack / SVG-Paint / Fallback / Notation-Color4 / Allowlist Validator-Fix Delivery v1.5.8

**Date:** 2026-11-17. **Delivery file:**
`RelayLint_R13_Validator_v1.5.8_Delivery_2026-11-17.zip`
(local: `~/workspace/relaylint/RelayLint_R13_Validator_v1.5.8_Delivery_2026-11-17.zip`)

## Package identity

| Field | Value |
|---|---|
| Delivery version | 1.5.8 |
| Preregistration version | 1.5.0 (procedure v1.2.2 verbatim; no new live run, no v1.5.8 preregistration exists) |
| Registry version | 1.5.0 (100 div tasks, revision 2; only the 20 review-only hidden tests changed) |
| RelayLint version | 0.1.0 |
| Manifest files | 7,816 (total 17,383,371 bytes) |
| Manifest SHA-256 | `74a5ccc8839bfa713b75c98046bd0f3bb915c8b6015f5d588d5f4ccb03345832` |
| ZIP entries | 7,818 (manifest files + MANIFEST.json + SHA256SUMS.txt) |
| ZIP bytes | 7,878,662 |
| ZIP SHA-256 | `78f5dd1d47f4312d14288296ae80bf2b235165b6077183d173e35e97b0505592` |
| testzip | None (clean) |

Manifest regenerated with `tools/generate_manifest.py` (delivery_version
1.5.8; preregistration/registry stay 1.5.0). ZIP built with
`tools/build_delivery.py --out <path>` (`--out` is required since
FIX-R6 P2-08; the filename is checked against the manifest
delivery_version by bounded version-token match, FIX-R8 P2-08).
Spot-check: all required evidence files present in the ZIP; ZIP
manifest identical to the disk manifest; first 200 manifest files
re-hashed from the ZIP with 0 mismatches; 520 div task files;
`analysis-v1.5.0.json` unchanged (diff +0.01, inconclusive);
`run-state.json` inside the ZIP matches the disk copy; the
regenerated review-only hidden tests carry FIX-R13 and `import html`;
the ZIP's negative-controls report reads validator_version FIX-R13
and `adversarial_must_fail: pass 0 / fail 2840`.

**Note on this record:** like `R5_DELIVERY.md` in v1.5.0,
`R6_DELIVERY.md` in v1.5.1, `R7_DELIVERY.md` in v1.5.2,
`R8_DELIVERY.md` in v1.5.3, `R9_DELIVERY.md` in v1.5.4,
`R10_DELIVERY.md` in v1.5.5, `R11_DELIVERY.md` in v1.5.6 and
`R12_DELIVERY.md` in v1.5.7, this file is a Drive-side delivery
record written after the build with the final ZIP identity; it is
NOT inside the delivery ZIP. The ZIP does contain
`R12_DELIVERY.md`, `FINAL_REVIEW_R13.md`, `FIX_R13.md`, and
everything else this record describes.

## What changed in v1.5.8 (FIX-R13, after final review R13 FAIL on v1.5.7)

- P1-01 fixed (eighth bypass closed, by the reviewer's own
  prescription — repair the complete boundary of how visibility is
  computed, and establish a unified "unjudgeable → fail-closed"
  rule): review-only hidden tests now use the complete CSS cascade
  — every candidate declaration carries `(important, layer_rank,
  inline, specificity, order)` and the winner is taken in that
  order, so an unlayered normal declaration beats a layered one,
  the layer order reverses for `!important`, a layered
  `!important` beats an inline `!important`, a normal inline
  declaration still beats a normal stylesheet rule, and an inline
  `!important` still beats an unlayered stylesheet `!important`;
  custom properties follow the same rule for `var()` resolution.
  `matrix3d()` is extracted column-major (upper-left 3×3 = indices
  0,1,2,4,5,6,8,9,10; the old `vals[:9]` computed −1 for a singular
  matrix, and the docstring's "transposed determinant" reasoning
  is removed). `clip-path:inset()` hides when either axis reaches
  100%. Masks are a three-valued stack model (`mask-mode`
  alpha/luminance/`match-source` — luminance only for a
  `<mask-source>`, alpha for every image — `mask-composite`
  add/subtract/intersect/exclude, `mask` shorthand, and
  `-webkit-mask-box-image` under intersect; unjudgeable layers fail
  closed). SVG paint is computed (`fill`/`stroke`/`stroke-width`/
  `fill-opacity`/`stroke-opacity` with inheritance): a fill of
  `none` with no visible stroke draws nothing — the FIX-R12
  positive "fill=none is visible" was wrong and is corrected
  (fill="none" + visible stroke still passes). `<datalist>`,
  `<meter>`, `<progress>`, `<rp>` and `<map>` fallback content is
  hidden, as is the child text of SVG shapes. CSS scientific
  notation (`0e0`) parses; CSS Color 4 (`color()`, `oklch`,
  `oklab`, `lab`, `lch`, `hwb`, named colours) is judged by alpha,
  unknown colour functions fail closed; zero-contrast text (colour
  equal to an explicitly set background) hides. The
  unknown-property allowlist: any winning declaration whose
  property is neither visibility-relevant nor provably
  visibility-neutral hides the element (fail-closed). The
  Limitations audit corrected three false FIX-R12 claims
  (mask-mode/mask-composite unmodelled-but-not-fail-closed,
  matrix3d "supported", fill="none" does not hide) and the
  match-source gradient rule, which the battery caught backwards
  before delivery. All 28 R13 attacks now FAIL on the real hidden
  test; the battery is 49/49 as expected (16 positives PASS,
  33 attacks FAIL); adversarial negative controls 0/2840 pass
  (28 new FIX-R13 variants, each 0/20); marker-only 0/100 pass;
  correct 100/100 pass. The 60 frozen review-only live outputs
  re-verify 51 pass / 9 fail, 0 mismatches.
- P2-12 stays CLOSED (diff statistics below are stated in both
  scopes separately, as in R11/R12; the regeneration diff is 20
  modified files, the ZIP-to-ZIP diff is added 5 / modified 31 /
  removed 0).
- P2-13 stays CLOSED (`run-state.json` top-level `next_action`
  synchronised in the same edit that records FIX-R13; the tasks
  list was audited and no other stale field was found).
- P2-11 stays CLOSED (reviewer-confirmed in R11, R12 and R13).
- P2-08 regression kept (CLOSED in R8, stays CLOSED):
  `test_build_delivery` 8/8; `v1.5.8rc1`, `v1.5.8.1`, `xv1.5.8x`
  verified directly against the v1.5.8 manifest — each exits 2
  with no file written.
- P2-06 stays PARTIAL (no new live run, no back-filled timestamp;
  Drive-first process rule in force).
- No new live run. Live data is still the v1.5.0 300 rows (both
  comparisons INCONCLUSIVE); gate decision
  `fix_r13_complete_awaiting_new_review`; full suite 248 tests OK
  (skipped=1), acceptance 31/31. See `repo/reports/FIX_R13.md`.
- The R13 conversation has used 3 of 5 rounds. Per the factory
  rules the next review round is round 4 of the same conversation.

## Diff scopes (stated separately, never mixed)

- **Regeneration diff** — re-running `generate_tasks.py` against
  the v1.5.7 delivery's task tree: exactly 20 files changed, all
  `evals/tasks/div/div-review-only-*/hidden_test.py` (the 20
  review-only tasks); 1,467 task files byte-identical;
  `task.json` / `acceptance.json` hashes: 0 changed; registry: 20
  entries changed, field `hidden_test_sha256` only. (The
  `__pycache__` bytecode files under the 20 review-only task
  directories changed hash as a byproduct of running the new
  validator; they are excluded from the delivery by
  `tools/build_delivery.py` and are not counted here.)
- **ZIP-to-ZIP diff** — whole delivery ZIP v1.5.8 vs v1.5.7:
  added 5 (`repo/reports/FINAL_REVIEW_R13.md`,
  `repo/reports/FIX_R13.md`, `repo/reports/R12_DELIVERY.md`,
  `repo/reports/div-negative-controls-v1.5.8.json`,
  `repo/reports/gate-unittest-v1.5.8.txt`), modified 31 (29
  manifest files — `div_scenarios.py`, 2 negative-controls
  scripts, `registry.json`, the 20 review-only `hidden_test.py`,
  `R2_GATE.json`, `acceptance-offline.json`, `concurrency.json`,
  `run-state.json`, `generate_manifest.py` — plus `MANIFEST.json`
  and `SHA256SUMS.txt`, which change on every build), removed 0.
  (`acceptance-offline.json` and `concurrency.json` are regenerated
  by the acceptance runner and the test suite; their content changes
  are the run outputs, not hand edits.)

## Drive files in this round

- New: `RelayLint_R13_Validator_v1.5.8_Delivery_2026-11-17.zip`,
  `FIX_R13.md`, `FINAL_REVIEW_R13.md` (if not already uploaded),
  `div-negative-controls-v1.5.8.json`, `gate-unittest-v1.5.8.txt`,
  `R13_DELIVERY.md` (this file).
- Updated in place (same fileId): `R2_GATE.json`, `run-state.json`,
  `MANIFEST.json`.
