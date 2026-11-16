# RelayLint

RelayLint is a multi-agent context checking and assembly tool: it keeps
declared constraints, evidence and state together when context is compressed,
models are switched, or work is handed over — and reports when selected
evidence has changed or required context will not fit.

## Status

R2 v1.2.3 (2026-11-15). Independent final review, round 4 of 5 in the same
review conversation: **FINAL_VERDICT: PASS** (GPT-6, Extra High thinking).
The PASS covers the R2 engineering fixes and delivery acceptance. It is not
proof of superiority, confirmatory non-inferiority, or cost savings.

## What the evidence actually shows

- Live pilot v1.2.0: 12 pilot tasks × 3 arms
  (`native_full_context` / `plain_handoff` / `relaylint`), 36/36 runs,
  931,430 / 1,000,000 tokens, cost unknown.
- Primary comparison (RelayLint vs `plain_handoff`): paired diff 0.0,
  0 discordant pairs, conservative 97.5% Clopper–Pearson interval
  [−0.306, 0.306] — **inconclusive** (degenerate, pilot-scale only).
- Secondary comparison (vs `native_full_context`): paired diff +0.083,
  conservative interval [−0.305, 0.427] — also inconclusive.
- Codex adoption via RelayLint MCP verified live in 4 sessions (A–D);
  Claude Code adoption is `blocked_external` (needs the owner's PC).
- The 60-task heldout confirmatory run (60 × 3 arms, ~180 runs, ~4.5M
  tokens) has not run yet; it needs a budget decision and a frozen
  preregistration v1.3.0.

## Layout

- `START_HERE.md` — start here.
- `repo/` — the implementation: Python library + CLI + optional MCP stdio
  server, tests, evals, reports. See `repo/README.md`.
- `specs/` — architecture, contracts, evaluation, compatibility, adoption plan.
- `docs/` — project proposal and implementation plan.
- `muse/` — task list, acceptance cases, autonomy policy, boot prompt.
- `research/` — research notes and source ledger.
- `MANIFEST.json` / `SHA256SUMS.txt` — full file manifest (1,244 files) and
  hashes for this delivery
  (`RelayLint_R2_Live_v1.2.3_Delivery_2026-11-15.zip`,
  SHA-256 `1602a6411786e3c1dd70af2381143f5f89027e61f1acdd5a1b6e7580eb1272fc`;
  the delivery ZIP itself lives on Google Drive, not in this repo).

## Tests

```bash
cd repo
python -m unittest discover -s tests          # 224 pass, 1 skip (delivery env)
PYTHONPATH=src python tools/run_acceptance.py  # 31/31 acceptance cases
```

The MCP-dependent tests need the MCP SDK (`pip install ".[mcp]"` in `repo/`);
without it, the MCP acceptance case is skipped.

## License

MIT — see `LICENSE`.
