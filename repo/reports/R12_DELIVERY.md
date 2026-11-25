# R12 Delivery — Correct-Cascade / SVG / Fallback / Matrix / Text-Fill-Mask Validator-Fix Delivery v1.5.7

**Date:** 2026-11-17. **Delivery file:**
`RelayLint_R12_Validator_v1.5.7_Delivery_2026-11-17.zip`
(local: `~/workspace/relaylint/RelayLint_R12_Validator_v1.5.7_Delivery_2026-11-17.zip`)

## Package identity

| Field | Value |
|---|---|
| Delivery version | 1.5.7 |
| Preregistration version | 1.5.0 (procedure v1.2.2 verbatim; no new live run, no v1.5.7 preregistration exists) |
| Registry version | 1.5.0 (100 div tasks, revision 2; only the 20 review-only hidden tests changed) |
| RelayLint version | 0.1.0 |
| Manifest files | 7,811 (total 15,843,431 bytes) |
| Manifest SHA-256 | `32788077d8299fef97d3a72c52045e92d6b837865fc987183aaaed1af25778cb` |
| ZIP entries | 7,813 (manifest files + MANIFEST.json + SHA256SUMS.txt) |
| ZIP bytes | 7,586,638 |
| ZIP SHA-256 | `70f18579a7905f6b091fb46a640beb9fdb69bd269cc932bce8c64cda8c920318` |
| testzip | None (clean) |

Manifest regenerated with `tools/generate_manifest.py` (delivery_version
1.5.7; preregistration/registry stay 1.5.0). ZIP built with
`tools/build_delivery.py --out <path>` (`--out` is required since
FIX-R6 P2-08; the filename is checked against the manifest
delivery_version by bounded version-token match, FIX-R8 P2-08).
Spot-check: all required evidence files present in the ZIP; ZIP
manifest identical to the disk manifest; first 200 manifest files
re-hashed from the ZIP with 0 mismatches; 520 div task files;
`analysis-v1.5.0.json` unchanged (diff +0.01, inconclusive);
`run-state.json` inside the ZIP matches the disk copy; the
regenerated review-only hidden tests carry FIX-R12 and `import html`;
the ZIP's negative-controls report reads validator_version FIX-R12
and `adversarial_must_fail: pass 0 / fail 2280`.

**Note on this record:** like `R5_DELIVERY.md` in v1.5.0,
`R6_DELIVERY.md` in v1.5.1, `R7_DELIVERY.md` in v1.5.2,
`R8_DELIVERY.md` in v1.5.3, `R9_DELIVERY.md` in v1.5.4,
`R10_DELIVERY.md` in v1.5.5 and `R11_DELIVERY.md` in v1.5.6, this
file is a Drive-side delivery record written after the build with
the final ZIP identity; it is NOT inside the delivery ZIP. The ZIP
does contain `R11_DELIVERY.md`, `FINAL_REVIEW_R12.md`, `FIX_R12.md`,
and everything else this record describes.

## What changed in v1.5.7 (FIX-R12, after final review R12 FAIL on v1.5.6)

- P1-01 fixed (seventh bypass closed, by the reviewer's own
  prescription — repair the complete boundary of how visibility is
  computed, do not patch one CSS property at a time): review-only
  hidden tests now use the real CSS cascade — every candidate
  declaration carries `(important, inline, specificity, order)` and
  the winner is taken in that order, so a stylesheet `!important`
  beats a normal inline declaration, a normal inline declaration
  still beats a normal stylesheet rule, and an inline `!important`
  still beats a stylesheet `!important`; custom properties follow
  the same rule for `var()` resolution. SVG presentation attributes
  (`visibility`, `opacity`, `fill-opacity`, `stroke-opacity`,
  `display`, `color`, `fill`) are read on `<svg>` elements and their
  descendants at lowest cascade priority; the visibility-family
  properties inherit, and a child may override an inherited hidden
  value with an explicit visible one (`visibility:visible`
  restores). Unsupported SVG structures (`foreignObject`, `use`,
  `animate`, `defs`, `symbol`, `marker`, `pattern`, `clipPath`,
  `mask`, `desc`, `metadata`) hide their subtree (local
  fail-closed). `<canvas>`, `<video>`, `<audio>` and `<object>`
  fallback content is hidden. `matrix()` / `matrix3d()` are
  evaluated by determinant (zero → zero area → hidden; unparseable
  → fail-closed); `skew`/`skewX`/`skewY` near ±90° hide; any unknown
  transform function fails closed; `transform: none` is still
  visible. `-webkit-text-fill-color` / `text-fill-color` transparent
  hides; `mask` / `mask-image` hides only when every gradient stop
  is fully transparent, a `url()` mask or an undecidable stop fails
  closed. The Limitations audit corrected three false FIX_R11
  claims: mask/mask-image are now modelled, matrix()/matrix3d()
  are now evaluated, and `!important` now participates in the
  cascade (see `FIX_R12.md` Step 5). All 12 R12 attacks now FAIL on
  the real hidden test; the correct reference still passes, as do a
  visible div, dialog open, details open, inline comment/code,
  `Hello <name>`, a double-encoded entity, non-hiding stylesheet
  rules (`opacity:0.5`, `inset(10%)`, `scale(0.5)`,
  `content-visibility:auto`, `var()` resolving to `block`, `:root`
  override, `@keyframes`/`@font-face`-only stylesheets), and the 12
  new FIX-R12 positives (inline `!important` beating stylesheet
  `!important`, normal inline beating normal stylesheet, SVG
  visible-override inheritance, `fill="none"`, visible SVG,
  `mask-image:none`, opaque and partial masks, identity and
  non-zero-determinant matrices, `rotate(45deg)`,
  `fill-opacity="1"`). Attack battery 124/124 (baseline 88/124 on
  the v1.5.6 hidden test); adversarial negative controls 0/2280
  pass (19 new FIX-R12 variants, each 0/20); marker-only 0/100
  pass; correct 100/100 pass. The 60 frozen review-only live
  outputs re-verify 51 pass / 9 fail, 0 mismatches.
- P2-12 stays CLOSED (diff statistics below are stated in both
  scopes separately, as in R11; the regeneration diff is 20
  modified files, the ZIP-to-ZIP diff is added 5 / modified 31 /
  removed 0).
- P2-13 stays CLOSED (`run-state.json` top-level `next_action`
  synchronised in the same edit that records FIX-R12; the tasks
  list was audited end-to-end and no other stale field was found).
- P2-11 stays CLOSED (reviewer-confirmed in R11 and R12).
- P2-08 regression kept (CLOSED in R8, stays CLOSED):
  `test_build_delivery` 8/8; `v1.5.6rc1`, `v1.5.6.1`, `xv1.5.6x`
  still exit 2 with no file written.
- P2-06 stays PARTIAL (no new live run, no back-filled timestamp;
  Drive-first process rule in force).
- No new live run. Live data is still the v1.5.0 300 rows (both
  comparisons INCONCLUSIVE); gate decision
  `fix_r12_complete_awaiting_new_review`; full suite 248 tests OK
  (skipped=1), acceptance 31/31. See `repo/reports/FIX_R12.md`.
- The R12 conversation has used 2 of 5 rounds. Per the factory
  rules the next review round is round 3 of the same conversation.

## Diff scopes (stated separately, never mixed)

- **Regeneration diff** — re-running `generate_tasks.py` against
  the v1.5.6 delivery's task tree: exactly 20 files changed, all
  `evals/tasks/div/div-review-only-*/hidden_test.py` (the 20
  review-only tasks); 1,467 task files byte-identical;
  `task.json` / `acceptance.json` hashes: 0 changed; registry: 20
  entries changed, field `hidden_test_sha256` only.
- **ZIP-to-ZIP diff** — whole delivery ZIP v1.5.7 vs v1.5.6:
  added 5 (`repo/reports/FINAL_REVIEW_R12.md`,
  `repo/reports/FIX_R12.md`, `repo/reports/R11_DELIVERY.md`,
  `repo/reports/div-negative-controls-v1.5.7.json`,
  `repo/reports/gate-unittest-v1.5.7.txt`), modified 31 (29
  manifest files — `div_scenarios.py`, 2 negative-controls
  scripts, `registry.json`, the 20 review-only `hidden_test.py`,
  `R2_GATE.json`, `acceptance-offline.json`, `concurrency.json`,
  `run-state.json`, `generate_manifest.py` — plus `MANIFEST.json`
  and `SHA256SUMS.txt`, which change on every build), removed 0.
  (`acceptance-offline.json` and `concurrency.json` are regenerated
  by the acceptance runner and the test suite; their content changes
  are the run outputs, not hand edits.)

## Drive files in this round

- New: `RelayLint_R12_Validator_v1.5.7_Delivery_2026-11-17.zip`,
  `FIX_R12.md`, `FINAL_REVIEW_R12.md`,
  `div-negative-controls-v1.5.7.json`, `gate-unittest-v1.5.7.txt`,
  `R12_DELIVERY.md` (this file).
- Updated in place (same fileId): `R2_GATE.json`, `run-state.json`,
  `MANIFEST.json`.
