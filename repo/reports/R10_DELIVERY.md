# R10 Delivery — HTML5/CSS-Visibility Validator-Fix Delivery v1.5.5

**Date:** 2026-11-17. **Delivery file:**
`RelayLint_R10_Validator_v1.5.5_Delivery_2026-11-17.zip`
(local: `~/workspace/relaylint/RelayLint_R10_Validator_v1.5.5_Delivery_2026-11-17.zip`)

## Package identity

| Field | Value |
|---|---|
| Delivery version | 1.5.5 |
| Preregistration version | 1.5.0 (procedure v1.2.2 verbatim; no new live run, no v1.5.5 preregistration exists) |
| Registry version | 1.5.0 (100 div tasks, revision 2; only the 20 review-only hidden tests changed) |
| RelayLint version | 0.1.0 |
| Manifest files | 7,801 (total 13,895,139 bytes) |
| Manifest SHA-256 | `cd769df301f1f9392b371d26c84b439a6964462299114d447b86c945a7cbc365` |
| ZIP entries | 7,803 (manifest files + MANIFEST.json + SHA256SUMS.txt) |
| ZIP bytes | 7,262,186 |
| ZIP SHA-256 | `844352bac5fd5f8082a040272a58a56ac8dc5813deec5f6a4e7499e41cb9e65b` |
| testzip | None (clean) |

Manifest regenerated with `tools/generate_manifest.py` (delivery_version
1.5.5; preregistration/registry stay 1.5.0). ZIP built with
`tools/build_delivery.py --out <path>` (`--out` is required since
FIX-R6 P2-08; the filename is checked against the manifest
delivery_version by bounded version-token match, FIX-R8 P2-08).
Spot-check: all required evidence files present in the ZIP; ZIP
manifest identical to the disk manifest; first 200 manifest files
re-hashed from the ZIP with 0 mismatches; 520 div task files;
`analysis-v1.5.0.json` unchanged (diff +0.01, inconclusive);
`run-state.json` inside the ZIP matches the disk copy; the
regenerated review-only hidden tests carry FIX-R10 and `import html`;
the ZIP's negative-controls report reads validator_version FIX-R10
and `passed: true`.

**Note on this record:** like `R5_DELIVERY.md` in v1.5.0,
`R6_DELIVERY.md` in v1.5.1, `R7_DELIVERY.md` in v1.5.2,
`R8_DELIVERY.md` in v1.5.3 and `R9_DELIVERY.md` in v1.5.4, this file
is a Drive-side delivery record written after the build with the
final ZIP identity; it is NOT inside the delivery ZIP. The ZIP does
contain `R9_DELIVERY.md`, `FINAL_REVIEW_R10.md`, `FIX_R10.md`, and
everything else this record describes.

## What changed in v1.5.5 (FIX-R10, after final review R10 FAIL on v1.5.4)

- P1-01 fixed (fifth bypass closed, by the reviewer's own
  prescription — repair the core boundary with a reliable parser
  plus a strict allowlist, do not patch one HTML tag at a time):
  review-only hidden tests now use an HTML5-style visibility parser
  with an explicit CSS visibility policy — strict end-tag syntax
  (`</ div>` and `</ script>` are bogus comments that close
  nothing), single HTML-entity decoding of attribute values
  (`display&#58;none`, `display&colon;none`, `display&#x3a;none`,
  `display:n&#111;ne` all hide; double-encoded `&amp;#58;` stays
  literal, as in a browser), CSS comment stripping and CSS escape
  decoding, `<style>` stylesheet evaluation (class/id/type/
  descendant selectors, combinators as descendant, pseudo-classes
  dropped, pseudo-elements skipped, `@media`/`@supports` recursed,
  `@import`/unbalanced braces unparseable), `<dialog>` without open
  and `<head>` hidden, self-closing flag on non-void elements
  ignored (`<div/>` stays open), and a fail-closed allowlist for
  anything unparseable (malformed tag, `<link rel="stylesheet">`,
  unparseable stylesheet). All ten R10 attacks now FAIL on the real
  hidden test; the correct reference still passes, as do a visible
  div, dialog open, details open, inline comment/code, `Hello
  <name>`, a double-encoded entity, and non-hiding stylesheet rules.
  Attack battery 59/59; adversarial negative controls 0/1460 pass
  (29 new FIX-R10 variants, each 0/20); marker-only 0/100 pass;
  correct 100/100 pass. The 60 frozen review-only live outputs
  re-verify 51 pass / 9 fail, 0 mismatches. Only the 20 review-only
  `hidden_test.py` files changed; task text, acceptance and starters
  are byte-identical. One real bug was found and fixed by the attack
  battery during this round (`_css_rules` split `.ste&#97;lth` on
  the entity's `;` into a bogus `lth` type selector).
- P2-11 fixed: negative-controls `validator_version` is now
  "FIX-R10 HTML5-visibility review-only validator". Correction
  recorded in `FIX_R10.md`: the R10 claim that the v1.5.4 JSON still
  said FIX-R8 was wrong on the JSON itself (disk and ZIP copies
  both said FIX-R9); the real lag was the script docstring header,
  also fixed.
- P2-12 fixed: diff statistics now state both scopes everywhere.
  Whole tree: 20 files changed, all
  `evals/tasks/div/div-review-only-*/hidden_test.py`; div task
  tree: the same 20 files, no other div file touched.
  `task.json` / `acceptance.json` hashes: 0 changed; registry: 20
  entries changed, field `hidden_test_sha256` only.
- P2-08 regression kept (CLOSED in R8, stays CLOSED):
  `test_build_delivery` 8/8; `v1.5.2rc1`, `v1.5.2.1`, `xv1.5.2x`
  still exit 2 with no file written.
- P2-06 stays PARTIAL (no new live run, no back-filled timestamp;
  Drive-first process rule in force).
- No new live run. Live data is still the v1.5.0 300 rows (both
  comparisons INCONCLUSIVE); gate decision
  `fix_r10_complete_awaiting_new_review`; full suite 248 tests OK
  (skipped=1), acceptance 31/31. See `repo/reports/FIX_R10.md`.
- The R10 conversation used all 5 rounds. Per the factory rules the
  next review round opens a NEW conversation (round 1 of 5).

## Drive files in this round

- New: `RelayLint_R10_Validator_v1.5.5_Delivery_2026-11-17.zip`,
  `FIX_R10.md`, `FINAL_REVIEW_R10.md`,
  `div-negative-controls-v1.5.5.json`, `gate-unittest-v1.5.5.txt`,
  `R10_DELIVERY.md` (this file).
- Updated in place (same fileId): `R2_GATE.json`, `run-state.json`,
  `MANIFEST.json`.
- Drive folder total after this round: 99 files.
