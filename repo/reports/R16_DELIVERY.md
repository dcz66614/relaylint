# R16 Delivery — RelayLint v1.5.11 (validator fix, no new live run)

## What this delivery is

A validator-fix delivery for final review R16 (new conversation, round 1
— the first round in that conversation, FINAL_VERDICT: FAIL on v1.5.10
only, P1-01 still OPEN; R4 PASS for v1.2.3 unaffected). The reviewer built
5 new attacks with the real validator plus Chromium actual rendering and
element-screenshot pixel checks; 5/5 wrongly passed on v1.5.10. The
reviewer asked the next round not to add five attack-name patches but to
establish a conservative principle for unknown mechanisms and verify it
executes. FIX-R16 repairs the five computation boundaries the reviewer
named (font glyph fill, unjudgeable-font fallback, percentage layout
dimensions, horizontal clip geometry, option label) under that
principle — any visibility-relevant quantity that cannot be determined
is treated as hiding the text — and corrects the two FIX-R15
description errors (the WOFF2/CFF/local "fail-closed" claim is false in
the fallback scenario; a non-zero bounding box is not a non-empty
outline). FIX-R15.md is a historical record and is NOT rewritten; the
corrections are in FIX_R16.md.

Live data is UNCHANGED from v1.5.0: 300 runs (native 97/100, plain 96/100,
relaylint 97/100), tokens 5,739,129 / 7,500,000, 301 calls, cost unknown
(null). No new live run was made for this delivery, and none should be
dispatched before a final-review PASS.

This file was written AFTER the ZIP below was built, so it can carry the
ZIP's own figures without self-reference. It is therefore NOT inside the
v1.5.11 ZIP (the same convention as R15_DELIVERY.md, which was not in the
v1.5.10 ZIP); it is uploaded to Drive alongside the ZIP and lands in the
next delivery's ZIP.

## Package identity

| Field | Value |
|---|---|
| File | `RelayLint_R16_Validator_v1.5.11_Delivery_2026-11-17.zip` |
| ZIP entries | 7,833 (manifest files + MANIFEST.json + SHA256SUMS.txt) |
| ZIP bytes | 8,742,125 |
| ZIP SHA-256 | `67dac1f5758b172e189eebdcccc326d7190b5915098dc915adcaf06abc42c816` |
| ZIP testzip | clean (no bad file) |
| Manifest files | 7,831 (total 22,554,772 bytes) |
| Manifest SHA-256 | `b50f35fa74e9e710c49c42429ddc35358e9b338f7beef24e0adff5838de64449` |
| delivery_version | 1.5.11 |
| preregistration_version | 1.5.0 |
| registry_version | 1.5.0 |
| Drive | RelayLint folder id `1kU6waFYUWNkEVxboiMufhBCEcOBbTAcS` |

preregistration_version and registry_version stay 1.5.0: no v1.5.11
preregistration or task corpus exists, and the FIX-R3 rule still applies —
never stamp a version that does not exist. The ZIP was built with an
explicit `--out` (`tools/build_delivery.py --out <path>`); the old default
that once overwrote the v1.2.3 delivery is gone. P2-08 direct re-check
before the build: `v1.5.11rc1`, `v1.5.11.1`, `xv1.5.11x` each exit 2, no
file written.

One build hygiene note: the first build of this ZIP swept in four
`repo/.pytest_cache/` files created by the derivable-test pytest run
(the same accident as R15; the builder excludes `__pycache__/*.pyc`
but not `.pytest_cache/`). They were removed, the manifest regenerated,
and the ZIP rebuilt; the figures above are the rebuilt ZIP's (7,833
entries, sha `67dac1f5…`). The first build's figures were 7,837 entries /
8,743,854 B / sha `8bf6605e…` and are superseded — the first ZIP file
was overwritten by the rebuild with the same filename.

## What changed (dual aperture, P2-12)

- **Regeneration diff** (working-tree generated files vs the v1.5.10
  delivery ZIP, `fix-r16-work/check_regen_diff.py`): exactly 20 files
  changed, all `evals/tasks/div/div-review-only-*/hidden_test.py`;
  task.json / acceptance.json hashes changed 0; registry diff: 20
  entries, all `hidden_test_sha256`, nothing else; 0 files missing
  from the ZIP baseline. **REGEN-DIFF CHECK: PASS.**
- **ZIP-to-ZIP diff** (file lists and sizes of the v1.5.10 and v1.5.11
  ZIPs): **added 5, removed 0, changed 30**. Added:
  `repo/reports/FINAL_REVIEW_R16.md`, `repo/reports/FIX_R16.md`,
  `repo/reports/R15_DELIVERY.md`,
  `repo/reports/div-negative-controls-v1.5.11.json`,
  `repo/reports/gate-unittest-v1.5.11.txt`. Changed: MANIFEST.json,
  SHA256SUMS.txt, the 20 review-only hidden_test.py, div_scenarios.py,
  div_negative_controls.py, registry.json (only `hidden_test_sha256`,
  20 entries), R2_GATE.json, acceptance-offline.json (re-run),
  concurrency.json (acceptance side effect), run-state.json,
  tools/generate_manifest.py (delivery_version 1.5.10 → 1.5.11).
  Div-tree scope: 20 modified, 0 added, 0 deleted. No unexpected file
  in either aperture. P2-12 stays CLOSED.

## Drive files in this round

- New: `RelayLint_R16_Validator_v1.5.11_Delivery_2026-11-17.zip` (id
  `1lWe-qVWBaqe8xx4KCdSKliBVrUChKcnl`; downloaded from Drive and
  re-verified: SHA-256
  `67dac1f5758b172e189eebdcccc326d7190b5915098dc915adcaf06abc42c816`,
  identical to the local file), `FIX_R16.md` (id
  `10pijsQevQhI2iyoI1jQOf0f_obUkhNyX`), `R16_DELIVERY.md` (this file),
  `FINAL_REVIEW_R16.md` (id `10OnQUhIOmXgxvPw6vycNpI4FjojxRqOc`),
  `div-negative-controls-v1.5.11.json` (id
  `1Tnk7EHJ9VczcTzcZusBdubXhsYwulxau`),
  `gate-unittest-v1.5.11.txt` (id `19u1dI7R5hS8S5gBABb-_-HsDQdbCqFT7`).
- Updated in place (same fileId): `R2_GATE.json`
  (`1BHshG-cjt4XWGvRLT4tsGYXxTan7wqPM`), `run-state.json`
  (`1LnVNcP55KBTcrS5omQYz28gEoqLpoJ24`), `MANIFEST.json`
  (`12xBirtsrABmZ4Wq5Z82NXMQAbYcTF1wo`), `SHA256SUMS.txt`
  (`1tSd37op_rrYQ3-YORXO-v86GaE_YT7fE`).
- Drive folder total after this round: 136 files (was 130).
- `R15_DELIVERY.md` on Drive was already identical to disk (5,652 bytes
  both sides), not re-uploaded.

## Scope of any PASS

- 5 R16 attacks independently reproduced on v1.5.10 (5/5 bypass), all
  blocked on v1.5.11 (0/5 bypass).
- Glyph fill computation verified numerically (cancel font area 0.0
  invisible; DejaVu A/O/e 678360.0/784454.7/568670.7 visible;
  cross-component cancellation 0.0 invisible). No Chromium or WeasyPrint
  exists on this VM, so there is no real browser-rendering verification
  in this round — recorded honestly in FIX_R16.md, not claimed.
- Attack battery: positives 57/57 pass, attacks 97/97 fail (154 cases).
- Negative controls: marker-only 0/100, correct 100/100, positive
  variants 20/20, adversarial 0/4020 (201 variants × 20; 7 new R16
  variants each 0/20; all old variants still 0/20).
- 60 frozen review-only live outputs re-verified: 51 pass / 9 fail,
  mismatches=0 (frozen tally unchanged; 009/094 false negatives kept).
- Full unittest: 248 tests OK (skipped=1) in 49.461s, Python 3.12.3,
  mcp-venv.
- Acceptance runner: 30 pass / 1 skip (AC-27: MCP SDK not importable
  under /usr/bin/python3) / 0 fail.
- Derivability: tests/test_div_derivable.py 5/5. Leak audit: PASS
  (leak=False).
- Gate: R16-post-fix, decision fix_r16_complete_awaiting_new_review;
  comparative_claims unproven; verdict inconclusive. **P1-01 is
  explicitly recorded as NOT closed before this round**
  (R2_GATE.json `p1_01_status_before_round`, at the reviewer's
  requirement). P2-06 stays PARTIAL; P2-08 CLOSED; P2-11/P2-12/P2-13
  stay CLOSED.
