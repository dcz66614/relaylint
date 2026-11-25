# R3 Delivery — Heldout Confirmatory Run v1.3.0

**Date:** 2026-11-16. **Delivery file:**
`RelayLint_R3_Heldout_v1.3.0_Delivery_2026-11-16.zip`
(local: `~/workspace/relaylint/RelayLint_R3_Heldout_v1.3.0_Delivery_2026-11-16.zip`)

## Package identity

| Field | Value |
|---|---|
| Delivery version | 1.3.0 |
| Preregistration version | 1.3.0 (procedure v1.2.2 verbatim) |
| Registry version | 1.3.0 (60 heldout tasks revision 2) |
| RelayLint version | 0.1.0 |
| Manifest files | 2,375 (total 4,852,162 bytes) |
| Manifest SHA-256 | `d0280c607d36b7947a397b1f3902e5391025a3f543376dfbce528d9425f7311a` |
| ZIP entries | 2,377 (manifest files + MANIFEST.json + SHA256SUMS.txt) |
| ZIP bytes | 2,498,972 |
| ZIP SHA-256 | `783880e9636fbd2f52b21cd9b4217618937ecf03b0b236700703f1aa3c12b97f` |
| testzip | None (clean) |

Manifest regenerated with `tools/generate_manifest.py` (version stamps updated
1.2.3/1.2.2/1.2.0 → 1.3.0/1.3.0/1.3.0; all three versions exist, so no version is
fabricated). ZIP built with `tools/build_delivery.py --out <path>`. Spot-check:
manifest hashes match ZIP contents for `analysis-v1.3.0.json`,
`pilot-v1.3.0.jsonl`, `preregistration-v1.3.0.json`.

## What is in it

- Heldout confirmatory run: 180/180 runs, `pilot-v1.3.0.jsonl`, token ledger
  (4,277,340/5,000,000), 1,116 `runs-v1.3.0/` entries, `LIVE_RUN_v1.3.0.json`.
- Frozen paired analysis `analysis-v1.3.0.json` + `quality-cost-v1.3.0.csv`:
  primary vs plain_handoff diff 0.0, conservative [−0.070, 0.070], 0 discordant —
  **inconclusive**; secondary vs native_full_context diff +0.0167, conservative
  [−0.070, 0.102], 1 discordant (relaylint-only) — **inconclusive**.
- Gate R3 (`R2_GATE.json`), summary (`R3_HELDOUT_SUMMARY.md`), preregistration
  v1.3.0, registry v1.3.0, full suite evidence (228 tests OK).
- v1.2.0 pilot files stay archived inside the package (separate rows, never
  merged with heldout rows).

## Drive upload

- Folder: RelayLint, id `1kU6waFYUWNkEVxboiMufhBCEcOBbTAcS`.
- Delivery ZIP uploaded 2026-11-16 ~01:26 UTC as a new file:
  `RelayLint_R3_Heldout_v1.3.0_Delivery_2026-11-16.zip`, fileId
  `1zi9ps5ocQ1f4SWJzfVhwKmGF5vlslv2Q` (2,498,972 bytes; sha256
  `783880e9636fbd2f52b21cd9b4217618937ecf03b0b236700703f1aa3c12b97f`).
- Existing files replaced in place, same fileIds: `R2_GATE.json`
  (`1BHshG-cjt4XWGvRLT4tsGYXxTan7wqPM`, now R3 content), `run-state.json`
  (`1LnVNcP55KBTcrS5omQYz28gEoqLpoJ24`), `MANIFEST.json`
  (`12xBirtsrABmZ4Wq5Z82NXMQAbYcTF1wo`, v1.3.0).
- New evidence files uploaded alongside (v1.3.0 names, no collisions):
  `analysis-v1.3.0.json` (`1BcsBqJMIni8-9U1SQ9huJFYIFPqIPkuY`),
  `quality-cost-v1.3.0.csv` (`1pX8IVXdiWe7erL-vkYmZD-gGAUCYi-u-`),
  `R3_HELDOUT_SUMMARY.md` (`1mvYS94YAQeI_KWgq9vxtmHjpWpJTOO9u`),
  `R3_DELIVERY.md` (this file, `1rm7iojPASZN7EF1iad_bzgUp6nGhgCh2`),
  `preregistration-v1.3.0.json` (`1_QSGxqyDyvuEtRFUpsEzc1bs1bA2d7oR`),
  `gate-unittest-v1.3.0.txt` (`1XXLTOEyrABqZtsffxtMSg4XkJN5Fb5K6`),
  `pilot-v1.3.0.jsonl` (`1HI4WWOXelYXlAa0ZXzdDTbefWvPbssgA`),
  `token-ledger-v1.3.0.json` (`1Yd8NEd-4PleR08zrOAy2LY-koCC27tp1`),
  `LIVE_RUN_v1.3.0.json` (`1kwK1Lc7HZPsPMpclyrqV_okHwCVoiuGE`).
- Note: the copy of this file inside the delivery ZIP was frozen before the
  upload ran, so it carries the "(Upload result recorded below…)" placeholder
  instead of the fileIds above; the Drive copy here is the live record.
