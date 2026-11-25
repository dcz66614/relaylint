# R14 Delivery — RelayLint v1.5.9 (validator fix, no new live run)

## What this delivery is

A validator-fix delivery for final review R14 (third conversation, round 4,
FINAL_VERDICT: FAIL on v1.5.8, P1-01 still OPEN). The reviewer built 14 new
attacks with the real validator plus Chromium rendering; 14/14 wrongly
passed on v1.5.8. FIX-R14 repairs the four computation boundaries named by
the reviewer (layer-tree cascade, mask final region, SVG presentation
attributes + viewport, SVG text positioning, animation) plus a gap the fix
coordinator found by independent reproduction (SVG definition subtrees the
FIX-R12 record claimed were hidden but were never implemented).

Live data is UNCHANGED from v1.5.0: 300 runs (native 97/100, plain 96/100,
relaylint 97/100), tokens 5,739,129 / 7,500,000, 301 calls, cost unknown
(null). No new live run was made for this delivery, and none should be
dispatched before a final-review PASS.

This file was written AFTER the ZIP below was built, so it can carry the
ZIP's own figures without self-reference. It is therefore NOT inside the
v1.5.9 ZIP (the same convention as R13_DELIVERY.md, which was not in the
v1.5.8 ZIP); it is uploaded to Drive alongside the ZIP and lands in the
next delivery's ZIP.

## Package identity

| Field | Value |
|---|---|
| File | `RelayLint_R14_Validator_v1.5.9_Delivery_2026-11-17.zip` |
| ZIP entries | 7,823 (manifest files + MANIFEST.json + SHA256SUMS.txt) |
| ZIP bytes | 8,207,750 |
| ZIP SHA-256 | `892ffb20ecfbc1eec82b1ed2933c286e922a8448090ed778427b48908c3e94d8` |
| ZIP testzip | clean (no bad file) |
| Manifest files | 7,821 (total 19,278,388 bytes) |
| Manifest SHA-256 | `d065100f0b3e15676ebf85105391fdcaeb7f720b67c1469c2f2e2b5b17538128` |
| delivery_version | 1.5.9 |
| preregistration_version | 1.5.0 |
| registry_version | 1.5.0 |
| Drive | RelayLint folder id `1kU6waFYUWNkEVxboiMufhBCEcOBbTAcS` |

preregistration_version and registry_version stay 1.5.0: no v1.5.9
preregistration or task corpus exists, and the FIX-R3 rule still applies —
never stamp a version that does not exist. The ZIP was built with an
explicit `--out` (`tools/build_delivery.py --out <path>`); the old default
that once overwrote the v1.2.3 delivery is gone. P2-08 direct re-check
before the build: `v1.5.9rc1`, `v1.5.9.1`, `xv1.5.9x` each exit 2, no file
written.

## What changed (dual aperture, P2-12)

- **Regeneration diff** — final manifest vs the v1.5.8 delivery ZIP's
  manifest: **added 5, removed 0, changed 29**. Added:
  `repo/reports/FINAL_REVIEW_R14.md`, `repo/reports/FIX_R14.md`,
  `repo/reports/R13_DELIVERY.md`,
  `repo/reports/div-negative-controls-v1.5.9.json`,
  `repo/reports/gate-unittest-v1.5.9.txt`. Changed: the 20 review-only
  hidden_test.py, div_scenarios.py, div_negative_controls.py,
  smoke_div_validator.py, registry.json (only `hidden_test_sha256`, 20
  entries), R2_GATE.json, acceptance-offline.json (re-run),
  concurrency.json (unittest side effect), run-state.json,
  generate_manifest.py. task.json / acceptance.json hashes: 0 changed.
- **ZIP-to-ZIP diff** — whole delivery ZIP v1.5.9 vs v1.5.8: **added 5,
  removed 0, changed 31**. The same 5 added and 29 changed as the
  regeneration diff, plus `MANIFEST.json` and `SHA256SUMS.txt`, which
  change on every build.

## Evidence summary

- Independent reproduction: the 4 R14 bypasses named by the parent
  (mask-size 0, SVG transform scale(0), @keyframes vanish, nested layer
  a.inner vs b) all returned True on the real v1.5.8 hidden test; all
  return False on v1.5.9. The coordinator also found 10 SVG definition
  subtrees bypassing v1.5.8 (defs, clipPath, mask, pattern, symbol, desc,
  metadata, marker, linearGradient, filter); all fail on v1.5.9.
- Attack battery (`~/workspace/relaylint/fix-r14-work/battery.py`, 38
  positives / 75 attacks, div-review-only-004): new validator 38/38 pass,
  75/75 fail; old v1.5.8 validator on the same battery 38/38 pass, 35/75
  fail (40 bypass). The battery was rebuilt after a VM restart wiped /tmp;
  several of its constructions were corrected during the rebuild (the
  validator was right, the battery was wrong — see FIX_R14.md Step 5).
- Negative controls (full run, `repo/reports/div-negative-controls-v1.5.9.json`,
  `passed: true`, `failures: []`): marker-only 0/100 pass, correct 100/100
  pass, adversarial 0/3680 pass (184 variants × 20 tasks: 182 review-only
  + 2 parallel-collab; 42 new R14 variants each 0/20; all 140 old
  review-only variants still 0/20).
- 60 frozen review-only live outputs re-verified: 51 pass / 9 fail,
  mismatches=0 (identical to the frozen tally; 009/094 disclosed false
  negatives kept, alternatives not widened).
- Leak audit: PASS (leak=False; 20/20 distinct per stratum; 100 unique
  root causes / template ids; intra-goal Jaccard max 0.7297 < 0.8).
- Full unittest (Python 3.12.3, isolated venv
  `~/workspace/relaylint/mcp-venv/bin/python`): 248 tests OK (skipped=1)
  in 49.658s (log `repo/reports/gate-unittest-v1.5.9.txt`). This is the
  delivery-side run, not a claim about the reviewer's reproduction.
- Acceptance runner: 30 pass / 0 fail / 1 skip (AC-27 skipped, MCP SDK
  unavailable — the same shape as the R14 reviewer's environment).
- Smoke test: exit 0 (all blocks including the new R14 block).
- P2-06 remains PARTIAL. P2-11 / P2-12 / P2-13 stay CLOSED.

## Drive files in this round

- New: `RelayLint_R14_Validator_v1.5.9_Delivery_2026-11-17.zip` (id
  `16DTxsJeDQGVH6PAVLiKKP8w242lp-Q6I`; downloaded from Drive and re-verified:
  SHA-256 `892ffb20ecfbc1eec82b1ed2933c286e922a8448090ed778427b48908c3e94d8`,
  identical to the local file), `FIX_R14.md`, `R14_DELIVERY.md` (this file),
  `FINAL_REVIEW_R14.md`, `div-negative-controls-v1.5.9.json`,
  `gate-unittest-v1.5.9.txt`, `SHA256SUMS.txt` (first time on Drive).
- Updated in place (same fileId): `R2_GATE.json`, `run-state.json`,
  `MANIFEST.json`.
- Drive folder total after this round: 124 files (was 117).
- `R13_DELIVERY.md` on Drive was already identical to disk (MD5 match),
  not re-uploaded.

## Scope of any PASS

Per the reviewer's box: engineering fixes + offline acceptance + delivery
integrity only. NOT confirmatory non-inferiority (both v1.5.0 comparisons
INCONCLUSIVE), NOT superiority, NOT cost saving. Comparative claims remain
unproven; gate verdict inconclusive.
