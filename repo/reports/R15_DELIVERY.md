# R15 Delivery — RelayLint v1.5.10 (validator fix, no new live run)

## What this delivery is

A validator-fix delivery for final review R15 (third conversation, round 5
— the last round in that conversation, FINAL_VERDICT: FAIL on v1.5.9 only,
P1-01 still OPEN; R4 PASS for v1.2.3 unaffected). The reviewer built 5 new
attacks with the real validator plus WeasyPrint rendering; 5/5 wrongly
passed on v1.5.9. FIX-R15 repairs the five computation boundaries the
reviewer named (font glyph visibility, line-height × clip, mask
shorthand/longhand cascade, SVG percentage viewport, interactive HTML
select/option) plus two gaps the fix coordinator found by independent
reproduction (a `-webkit-mask` shorthand the old code ignored entirely,
and the `font` shorthand's family/weight/style).

Live data is UNCHANGED from v1.5.0: 300 runs (native 97/100, plain 96/100,
relaylint 97/100), tokens 5,739,129 / 7,500,000, 301 calls, cost unknown
(null). No new live run was made for this delivery, and none should be
dispatched before a final-review PASS.

This file was written AFTER the ZIP below was built, so it can carry the
ZIP's own figures without self-reference. It is therefore NOT inside the
v1.5.10 ZIP (the same convention as R14_DELIVERY.md, which was not in the
v1.5.9 ZIP); it is uploaded to Drive alongside the ZIP and lands in the
next delivery's ZIP.

## Package identity

| Field | Value |
|---|---|
| File | `RelayLint_R15_Validator_v1.5.10_Delivery_2026-11-17.zip` |
| ZIP entries | 7,828 (manifest files + MANIFEST.json + SHA256SUMS.txt) |
| ZIP bytes | 8,542,051 |
| ZIP SHA-256 | `0bf4f9bdb8d30b9654af636cce1d8455db529e5188f40f97de522f9da2670623` |
| ZIP testzip | clean (no bad file) |
| Manifest files | 7,826 (total 21,234,515 bytes) |
| Manifest SHA-256 | `86829f0a1850dc2e8b9f562966d2acbc1c00f40d56c1a445e739a20c85b5f4a1` |
| delivery_version | 1.5.10 |
| preregistration_version | 1.5.0 |
| registry_version | 1.5.0 |
| Drive | RelayLint folder id `1kU6waFYUWNkEVxboiMufhBCEcOBbTAcS` |

preregistration_version and registry_version stay 1.5.0: no v1.5.10
preregistration or task corpus exists, and the FIX-R3 rule still applies —
never stamp a version that does not exist. The ZIP was built with an
explicit `--out` (`tools/build_delivery.py --out <path>`); the old default
that once overwrote the v1.2.3 delivery is gone. P2-08 direct re-check
before the build: `v1.5.10rc1`, `v1.5.10.1`, `xv1.5.10x` each exit 2, no
file written.

One build hygiene note: the first build of this ZIP swept in four
`repo/.pytest_cache/` files created by the derivable-test pytest run
(the builder excludes `__pycache__/*.pyc` but not `.pytest_cache/`).
They were removed, the manifest regenerated, and the ZIP rebuilt; the
figures above are the rebuilt ZIP's (7,828 entries, sha
`0bf4f9bd…`). The first build's figures were 7,832 entries /
8,543,760 B / sha `3c083b81…` and are superseded — the first ZIP file
was overwritten by the rebuild with the same filename.

## What changed (dual aperture, P2-12)

- **Regeneration diff** — final manifest vs the v1.5.9 delivery ZIP's
  manifest: **added 5, removed 0, changed 28**. Added:
  `repo/reports/FINAL_REVIEW_R15.md`, `repo/reports/FIX_R15.md`,
  `repo/reports/R14_DELIVERY.md`,
  `repo/reports/div-negative-controls-v1.5.10.json`,
  `repo/reports/gate-unittest-v1.5.10.txt`. Changed: the 20 review-only
  hidden_test.py, div_scenarios.py, div_negative_controls.py,
  registry.json (only `hidden_test_sha256`, 20 entries), R2_GATE.json,
  acceptance-offline.json (re-run), concurrency.json (unittest side
  effect), run-state.json, tools/generate_manifest.py.
- **ZIP-to-ZIP diff** — file lists and sizes of the v1.5.9 and v1.5.10
  ZIPs: **added 5, removed 0, changed 28** (same counts; the two
  apertures differ in composition only as expected — the regeneration
  aperture sees registry.json and concurrency.json content changes,
  the ZIP aperture sees MANIFEST.json and SHA256SUMS.txt size changes
  instead). No unexpected file in either aperture.

## Drive files in this round

- New: `RelayLint_R15_Validator_v1.5.10_Delivery_2026-11-17.zip` (id
  `1I2cUq-TD788nE2azCN2gtnRbI3aBuqNq`; downloaded from Drive and re-verified:
  SHA-256 `0bf4f9bdb8d30b9654af636cce1d8455db529e5188f40f97de522f9da2670623`,
  identical to the local file), `FIX_R15.md`, `R15_DELIVERY.md` (this file),
  `FINAL_REVIEW_R15.md`, `div-negative-controls-v1.5.10.json`,
  `gate-unittest-v1.5.10.txt`.
- Updated in place (same fileId): `R2_GATE.json`, `run-state.json`,
  `MANIFEST.json`, `SHA256SUMS.txt`.
- Drive folder total after this round: 130 files (was 124).
- `R14_DELIVERY.md` on Drive was already identical to disk (SHA-256 match),
  not re-uploaded.

## Scope of any PASS

- 5 R15 attacks independently reproduced on v1.5.9 (5/5 bypass), all
  blocked on v1.5.10 (0/5 bypass).
- Attack battery: positives 48/48 pass, attacks 85/85 fail (133 cases).
- Negative controls: marker-only 0/100, correct 100/100, adversarial
  0/3880 (194 variants × 20; 10 new R15 variants each 0/20).
- 60 frozen review-only live outputs re-verified: 51 pass / 9 fail,
  mismatches=0 (frozen tally unchanged; 009/094 false negatives kept).
- Full unittest: 248 tests OK (skipped=1) in 34.048s, Python 3.12.3,
  mcp-venv, PYTHONPATH=`<repo>/src`.
- Acceptance runner: 31 pass / 0 fail / 0 skip (AC-27 passes: MCP SDK
  1.29.0 present).
- Derivability: tests/test_div_derivable.py 5/5. Leak audit: PASS
  (leak=False).
- Gate: R15-post-fix, decision fix_r15_complete_awaiting_new_review;
  comparative_claims unproven; verdict inconclusive. P2-06 stays
  PARTIAL; P2-08 CLOSED; P2-11/P2-12/P2-13 stay CLOSED.
