# R5 Delivery — Div Confirmatory Run v1.5.0

**Date:** 2026-11-16. **Delivery file:**
`RelayLint_R5_Hard_v1.5.0_Delivery_2026-11-16.zip`
(local: `~/workspace/relaylint/RelayLint_R5_Hard_v1.5.0_Delivery_2026-11-16.zip`)

## Package identity

| Field | Value |
|---|---|
| Delivery version | 1.5.0 |
| Preregistration version | 1.5.0 (procedure v1.2.2 verbatim) |
| Registry version | 1.5.0 (100 div tasks, revision 2) |
| RelayLint version | 0.1.0 |
| Manifest files | 7,774 (total 12,186,991 bytes) |
| Manifest SHA-256 | `0ce0b8402f8371c6cb889043278c641075b366762c5ab129a3e6411b781d63ad` |
| ZIP entries | 7,776 (manifest files + MANIFEST.json + SHA256SUMS.txt) |
| ZIP bytes | 6,949,652 |
| ZIP SHA-256 | `1254046c37f7a28cd31e21e25f08beec6a7b555d2627a962dd1bd316aff92ec0` |
| testzip | None (clean) |

Manifest regenerated with `tools/generate_manifest.py` (version stamps
1.5.0 across delivery / preregistration / registry). ZIP built with
`tools/build_delivery.py --out <path>`. Spot-check: manifest hashes
match ZIP contents for `analysis-v1.5.0.json`, `pilot-v1.5.0.jsonl`,
`preregistration-v1.5.0.json` (verified by the R4-pattern check: all
11 required evidence files present in the ZIP, 520 div task files,
2,160 `runs-v1.5.0/` files).

**Build note (honest):** the first build invocation ran without
`--out`, so the tool's stale default path overwrote the LOCAL copy of
`RelayLint_R2_Live_v1.2.3_Delivery_2026-11-15.zip` with v1.5.0
content. The Drive copy of the v1.2.3 ZIP was untouched, and the
local copy was restored from Drive afterwards (1,471,565 bytes,
testzip clean, 1,246 entries) — the overwrite is fully undone. The
R5 ZIP was then built with `--out` to its correct name; both builds
produced the identical SHA-256 above. The default `--out` in
`tools/build_delivery.py` still points at the v1.2.3 name — a later
round must pass `--out` explicitly (or fix the default) or it will
repeat this.

## What is in it

- Div confirmatory run: 300/300 runs, `pilot-v1.5.0.jsonl`, token ledger
  (5,739,129/7,500,000, 76.5%), 300 `runs-v1.5.0/` arm dirs,
  `LIVE_RUN_v1.5.0.json`, driver log `div-driver.log`.
- Frozen paired analysis `analysis-v1.5.0.json` +
  `quality-cost-v1.5.0.csv`: primary vs plain_handoff diff +0.01,
  conservative [−0.060, +0.079], 3 discordant pairs (2 relaylint-only,
  1 baseline-only) — **non-inferiority INCONCLUSIVE** (lower bound
  −0.060 < −0.05); secondary vs native_full_context diff 0.00,
  conservative [−0.062, +0.062], 2 discordant pairs (1 relaylint-only,
  1 baseline-only) — **non-inferiority INCONCLUSIVE** (lower bound
  −0.062 < −0.05). No superiority claim and no cost-saving claim
  (cost unknown; relaylint used ~3.5% more tokens than plain_handoff).
- Gate R5-post-run (`R2_GATE.json`), summary (`R5_HARD_SUMMARY.md`),
  preregistration v1.5.0, registry v1.5.0, FIX-R5 record, div dedup
  audit (`benchmark-audit-v1.5.0.json`), div negative controls
  (`div-negative-controls-v1.5.0.json`), full suite evidence (238
  tests OK).
- v1.2.0 pilot, v1.3.0 heldout and v1.4.0 hard files stay archived
  inside the package (separate rows, never merged with div rows; the
  hard rows are a 5-template parameterised experiment).

## Drive upload

- Folder: RelayLint, id `1kU6waFYUWNkEVxboiMufhBCEcOBbTAcS`.
- Note: this delivery record is a Drive-side record; it is NOT inside the
  delivery ZIP (same as R4_DELIVERY.md in v1.4.0), so the package-identity
  figures above can be final.
- Delivery ZIP uploaded 2026-11-16 ~23:49 UTC as a new file:
  `RelayLint_R5_Hard_v1.5.0_Delivery_2026-11-16.zip`, fileId
  `1aYmqGhPReZVZ30zzypFPjjhy6bTydorT` (6,949,652 bytes; sha256
  `1254046c37f7a28cd31e21e25f08beec6a7b555d2627a962dd1bd316aff92ec0`).
- Existing files replaced in place, same fileIds: `R2_GATE.json`
  (`1BHshG-cjt4XWGvRLT4tsGYXxTan7wqPM`, now R5-post-run content),
  `run-state.json` (`1LnVNcP55KBTcrS5omQYz28gEoqLpoJ24`),
  `MANIFEST.json` (`12xBirtsrABmZ4Wq5Z82NXMQAbYcTF1wo`, v1.5.0).
- New evidence files uploaded alongside (v1.5.0 names, no collisions):
  `R5_HARD_SUMMARY.md` (`12WVIG_CHtW_fK9Wgl244N8oCoVUdBJw_`),
  `analysis-v1.5.0.json` (`1cRQ1YC-VLDvmozAI9vsV_B0HXtU9SrsM`),
  `quality-cost-v1.5.0.csv` (`115GXZG2p7ukKcvPYhpS1pM6WS7akG2fX`),
  `FIX_R5.md` (`1qKnRx9eZLSJDK68U_f-gq59ehh7WCtBD`),
  `R5_DELIVERY.md` (this file, `1xqOsRrqNY1UB3Rc1Fh_xSR8ma9ssSC5j`),
  `preregistration-v1.5.0.json` (`1NpOHiXyNKBNkPu2doCyEUA2oa0Hx45a4`),
  `gate-unittest-v1.5.0.txt` (`19bKl422i6C_kuwpsJd2JtaMJGCwmr8WQ`),
  `pilot-v1.5.0.jsonl` (`1_iROSwg6F_2muP1DpwBS9ZkHyHXL4rWA`),
  `token-ledger-v1.5.0.json` (`1vnoahScunR4TQZCfn9R9fePwlgYOEarj`),
  `LIVE_RUN_v1.5.0.json` (`1iy_V9dhS6TIYI1ejRU0nrcBA3ri1eEXf`),
  `benchmark-audit-v1.5.0.json` (`153z0LhAi3B3RlbSC5wyIZXBghDzeIEzF`),
  `div-negative-controls-v1.5.0.json`
  (`1pL-0e5bHNu5e8h7LXjwyMOqIi7QFjdOZ`).
