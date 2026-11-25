# R11 Delivery — CSS-Visibility-Model Validator-Fix Delivery v1.5.6

**Date:** 2026-11-17. **Delivery file:**
`RelayLint_R11_Validator_v1.5.6_Delivery_2026-11-17.zip`
(local: `~/workspace/relaylint/RelayLint_R11_Validator_v1.5.6_Delivery_2026-11-17.zip`)

## Package identity

| Field | Value |
|---|---|
| Delivery version | 1.5.6 |
| Preregistration version | 1.5.0 (procedure v1.2.2 verbatim; no new live run, no v1.5.6 preregistration exists) |
| Registry version | 1.5.0 (100 div tasks, revision 2; only the 20 review-only hidden tests changed) |
| RelayLint version | 0.1.0 |
| Manifest files | 7,806 (total 15,014,792 bytes) |
| Manifest SHA-256 | `b5abd68043a039c17446886c1c32fcd10873f6dfbcc86e84cb5060b073948a03` |
| ZIP entries | 7,808 (manifest files + MANIFEST.json + SHA256SUMS.txt) |
| ZIP bytes | 7,450,716 |
| ZIP SHA-256 | `6488988969fcde713242b2c7d471f943c600248eb2a34281c55d79ad6a8cf16b` |
| testzip | None (clean) |

Manifest regenerated with `tools/generate_manifest.py` (delivery_version
1.5.6; preregistration/registry stay 1.5.0). ZIP built with
`tools/build_delivery.py --out <path>` (`--out` is required since
FIX-R6 P2-08; the filename is checked against the manifest
delivery_version by bounded version-token match, FIX-R8 P2-08).
Spot-check: all required evidence files present in the ZIP; ZIP
manifest identical to the disk manifest; first 200 manifest files
re-hashed from the ZIP with 0 mismatches; 520 div task files;
`analysis-v1.5.0.json` unchanged (diff +0.01, inconclusive);
`run-state.json` inside the ZIP matches the disk copy; the
regenerated review-only hidden tests carry FIX-R11 and `import html`;
the ZIP's negative-controls report reads validator_version FIX-R11
and `adversarial_must_fail: pass 0 / fail 1900`.

**Note on this record:** like `R5_DELIVERY.md` in v1.5.0,
`R6_DELIVERY.md` in v1.5.1, `R7_DELIVERY.md` in v1.5.2,
`R8_DELIVERY.md` in v1.5.3, `R9_DELIVERY.md` in v1.5.4 and
`R10_DELIVERY.md` in v1.5.5, this file is a Drive-side delivery
record written after the build with the final ZIP identity; it is
NOT inside the delivery ZIP. The ZIP does contain
`R10_DELIVERY.md`, `FINAL_REVIEW_R11.md`, `FIX_R11.md`, and
everything else this record describes.

## What changed in v1.5.6 (FIX-R11, after final review R11 FAIL on v1.5.5)

- P1-01 fixed (sixth bypass closed, by the reviewer's own
  prescription — repair the core boundary with a per-element CSS
  visibility model, do not patch one attack name at a time):
  review-only hidden tests now compute, for every element, the
  winning declaration of each visibility-relevant property
  (specificity, then document order; inline style wins) against the
  element's custom-property map. Hiding values: `display:none`,
  `visibility:hidden|collapse`, `opacity:0` (also `0.0`/`0%`),
  `color:transparent` or zero-alpha `rgba()`, `font-size:0`
  (`font:0/...`), `content-visibility:hidden`,
  fully-clipping `clip-path` (`inset(100%)`/`inset(50%)`,
  `circle(0)`, degenerate/outside/<1%-area `polygon()`; other
  clip-path functions fail-closed), zero-area
  `clip:rect(0,0,0,0)`, zero scale on any axis, edge-on 90-degree
  `rotateX`/`rotateY`, huge off-screen translate, `filter:
  opacity(0)`, `text-indent` beyond −1000px, zero-size box with
  clipping overflow, `backface-visibility:hidden` plus a 180-degree
  x/y flip. `var()` resolves with the same cascade (fallback and
  chains supported; unresolvable or cyclic `var()` fails the
  element closed). Elements with a `popover` attribute are hidden
  (closed by default in static text); `inert` is not hidden.
  `@media`/`@supports`/`@layer`/`@container`/`@scope` and CSS
  nesting are parsed recursively; `@font-face`/`@keyframes`/
  `@page` are skipped; **any other at-rule now sets
  `uncertain=True` and fails the whole document** — correcting the
  FIX-R10 document/code inconsistency the reviewer found
  (FIX_R10.md claimed an unparseable stylesheet fails closed, but
  the code silently skipped unknown at-rules). Off-screen
  positioning is covered at ±1000px (px/em/rem) or ±100vw/vh for
  absolute/fixed/relative; percentage offsets and
  `translateX(-100%)` are not hiding (reasons in `FIX_R11.md`).
  `calc()`/`min()`/`max()`/`clamp()` in a visibility-relevant value
  are fail-closed. All 15 R11 attacks now FAIL on the real hidden
  test; the correct reference still passes, as do a visible div,
  dialog open, details open, inline comment/code, `Hello <name>`,
  a double-encoded entity, and non-hiding stylesheet rules
  (`opacity:0.5`, `inset(10%)`, `scale(0.5)`,
  `content-visibility:auto`, `var()` resolving to `block`,
  `:root` override, `@keyframes`/`@font-face`-only stylesheets).
  Attack battery 73/73; adversarial negative controls 0/1900 pass
  (22 new FIX-R11 variants, each 0/20); marker-only 0/100 pass;
  correct 100/100 pass. The 60 frozen review-only live outputs
  re-verify 51 pass / 9 fail, 0 mismatches.
- P2-12 fixed: diff statistics now always state both scopes
  separately (see below); the R10 wording is historical and is not
  rewritten.
- P2-13 fixed: `run-state.json` top-level `next_action`
  synchronised to the real state; the tasks list was audited
  end-to-end and no other stale field was found.
- P2-11 stays CLOSED (the R11 reviewer confirmed the R10 P2-11
  accusation was wrong: v1.5.4's current JSON really says FIX-R9,
  v1.5.5's says FIX-R10).
- P2-08 regression kept (CLOSED in R8, stays CLOSED):
  `test_build_delivery` 8/8; `v1.5.2rc1`, `v1.5.2.1`, `xv1.5.2x`
  still exit 2 with no file written.
- P2-06 stays PARTIAL (no new live run, no back-filled timestamp;
  Drive-first process rule in force).
- No new live run. Live data is still the v1.5.0 300 rows (both
  comparisons INCONCLUSIVE); gate decision
  `fix_r11_complete_awaiting_new_review`; full suite 248 tests OK
  (skipped=1), acceptance 31/31. See `repo/reports/FIX_R11.md`.
- The R11 conversation has used 1 of 5 rounds. Per the factory
  rules the next review round is round 2 of the same conversation.

## Diff scopes (stated separately, never mixed)

- **Regeneration diff** — re-running `generate_tasks.py` against
  the v1.5.5 delivery's task tree: exactly 20 files changed, all
  `evals/tasks/div/div-review-only-*/hidden_test.py` (the 20
  review-only tasks); 1,467 task files byte-identical;
  `task.json` / `acceptance.json` hashes: 0 changed; registry: 20
  entries changed, field `hidden_test_sha256` only.
- **ZIP-to-ZIP diff** — whole delivery ZIP v1.5.6 vs v1.5.5:
  added 5 (`repo/reports/FINAL_REVIEW_R11.md`,
  `repo/reports/FIX_R11.md`, `repo/reports/R10_DELIVERY.md`,
  `repo/reports/div-negative-controls-v1.5.6.json`,
  `repo/reports/gate-unittest-v1.5.6.txt`), modified 32 (30
  manifest files — `div_scenarios.py`, 3 negative-controls
  scripts, `registry.json`, the 20 review-only `hidden_test.py`,
  `R2_GATE.json`, `acceptance-offline.json`, `concurrency.json`,
  `run-state.json`, `generate_manifest.py` — plus `MANIFEST.json`
  and `SHA256SUMS.txt`, which change on every build), removed 0.
  (`acceptance-offline.json` and `concurrency.json` are regenerated
  by the acceptance runner and the test suite; their content changes
  are the run outputs, not hand edits.)

## Drive files in this round

- New: `RelayLint_R11_Validator_v1.5.6_Delivery_2026-11-17.zip`,
  `FIX_R11.md`, `FINAL_REVIEW_R11.md`,
  `div-negative-controls-v1.5.6.json`, `gate-unittest-v1.5.6.txt`,
  `R11_DELIVERY.md` (this file).
- Updated in place (same fileId): `R2_GATE.json`, `run-state.json`,
  `MANIFEST.json`.
- Drive folder total after this round: 105 files.
