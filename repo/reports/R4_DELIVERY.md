# R4 Delivery — Hard Confirmatory Run v1.4.0

**Date:** 2026-11-16. **Delivery file:**
`RelayLint_R4_Hard_v1.4.0_Delivery_2026-11-16.zip`
(local: `~/workspace/relaylint/RelayLint_R4_Hard_v1.4.0_Delivery_2026-11-16.zip`)

## Package identity

| Field | Value |
|---|---|
| Delivery version | 1.4.0 |
| Preregistration version | 1.4.0 (procedure v1.2.2 verbatim) |
| Registry version | 1.4.0 (100 hard tasks, revision 2) |
| RelayLint version | 0.1.0 |
| Manifest files | 5,072 (total 8,470,155 bytes) |
| Manifest SHA-256 | `ade4a584d85d647c8516ceef895795e3eca50e1808bd5d50343ab0ca89012e73` |
| ZIP entries | 5,074 (manifest files + MANIFEST.json + SHA256SUMS.txt) |
| ZIP bytes | 4,710,265 |
| ZIP SHA-256 | `a397601ede50653a7f9f88d2a22e5b5e70d20b0b5c64ab8c1a213f7f76201218` |
| testzip | None (clean) |

Manifest regenerated with `tools/generate_manifest.py` (version stamps
updated 1.3.0 → 1.4.0; all three versions exist, so no version is
fabricated). ZIP built with `tools/build_delivery.py --out <path>`.
Spot-check: manifest hashes match ZIP contents for
`analysis-v1.4.0.json`, `pilot-v1.4.0.jsonl`, `preregistration-v1.4.0.json`.

## What is in it

- Hard confirmatory run: 300/300 runs, `pilot-v1.4.0.jsonl`, token ledger
  (6,104,600/7,500,000), 300 `runs-v1.4.0/` arm dirs,
  `LIVE_RUN_v1.4.0.json`.
- Frozen paired analysis `analysis-v1.4.0.json` +
  `quality-cost-v1.4.0.csv`: primary vs plain_handoff diff +0.01,
  conservative [−0.043, +0.062], 1 discordant pair (relaylint-only) —
  **non-inferiority PASS**; secondary vs native_full_context diff +0.04,
  conservative [−0.034, +0.109], 4 discordant pairs (relaylint-only) —
  **non-inferiority PASS**. No superiority claim and no cost-saving claim
  (cost unknown; relaylint used ~7% more tokens than plain_handoff).
- Gate R4 (`R2_GATE.json`), summary (`R4_HARD_SUMMARY.md`),
  preregistration v1.4.0, registry v1.4.0, leak audit
  (`benchmark-audit-v1.4.0.json`), full suite evidence (232 tests OK).
- v1.2.0 pilot and v1.3.0 heldout files stay archived inside the package
  (separate rows, never merged with hard rows).

## Drive upload

- Folder: RelayLint, id `1kU6waFYUWNkEVxboiMufhBCEcOBbTAcS`.
- Note: this delivery record is a Drive-side record; it is NOT inside the
  delivery ZIP (same as R3_DELIVERY.md in v1.3.0), so the package-identity
  figures above can be final.
- Delivery ZIP uploaded 2026-11-16 ~12:47 UTC as a new file:
  `RelayLint_R4_Hard_v1.4.0_Delivery_2026-11-16.zip`, fileId
  `1n1sDG3GR1ifxnBCTV5bOxCi0myEAuSY2` (4,710,265 bytes; sha256
  `a397601ede50653a7f9f88d2a22e5b5e70d20b0b5c64ab8c1a213f7f76201218`).
- Existing files replaced in place, same fileIds: `R2_GATE.json`
  (`1BHshG-cjt4XWGvRLT4tsGYXxTan7wqPM`, now R4 content), `run-state.json`
  (`1LnVNcP55KBTcrS5omQYz28gEoqLpoJ24`), `MANIFEST.json`
  (`12xBirtsrABmZ4Wq5Z82NXMQAbYcTF1wo`, v1.4.0).
- New evidence files uploaded alongside (v1.4.0 names, no collisions):
  `analysis-v1.4.0.json` (`1_0LassoDM7JjbKEixZ-ddfAj_toyf2ne`),
  `quality-cost-v1.4.0.csv` (`1TCIH6y87793_JZl1j8L75pAsx6JEefnm`),
  `R4_HARD_SUMMARY.md` (`15-ZmANq-CcV7TTl0AKrXVp_d0vDHWjyS`),
  `R4_DELIVERY.md` (this file, `1xcALTL3uYpX7L4k-brn-vC8Tao6tA_04`),
  `preregistration-v1.4.0.json` (`1AK1kFsGqlc2xcIoZnEa7HmNWvu6G_85U`),
  `gate-unittest-v1.4.0.txt` (`1aojYYVPLj7r2GNwt_gwXHt_ByZmoGtWq`),
  `pilot-v1.4.0.jsonl` (`1IrUsEXBWlGeJ3zWVI-DWPFYfK04AKWN2`),
  `token-ledger-v1.4.0.json` (`1z9cGTPlFu4O_INT0det4R-qOeS-u_PNx`),
  `LIVE_RUN_v1.4.0.json` (`1ILGx0SnFNukVXkmJmZWkRqXLAC2hDwMD`),
  `benchmark-audit-v1.4.0.json` (`15RnMpQhPaOL36DIBHh06Kri1uBX_Au-o`).
