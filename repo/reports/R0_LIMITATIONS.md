# R0 Limitations (verified, not aspirational)

These limits were demonstrated by the R0 test runs; they are part of the
release, not footnotes to be fixed silently later.

## Byte budget is context bytes only
- `budget_scope = context_utf8_bytes_only` in every pack. Only
  `len(context.encode('utf-8'))` is guaranteed against `budget_bytes`.
- Receipt, pack envelope, MCP framing, host prompts and model tokens are
  NOT covered. Envelope bytes are reported separately and are larger than
  context bytes (e.g. AC-09: context 501 B, envelope 1070 B).
- No tokenizer exists in v1. A strict token mode is unsupported, not
  approximated as characters/4. Host/token budget is **unverified**.

## Roles are host-supplied, not authentication
- `repo/docs/task.schema.json`: "Roles filter output and are not
  authentication." Any caller-chosen identifier string is accepted as a
  role; there is no login, token check, tenant isolation or authorization
  in the library. Multi-tenant use requires a trusted host (R1 adapters).

## Integrity is not authentication
- `validate_candidate` checks consistency against the caller-supplied
  Task and the disk evidence root. A pack compiled from an
  attacker-controlled Task validates against that same Task.
- If the authoritative Task or the evidence root is compromised, v1 gives
  no protection. Hash equality proves the bytes match, nothing more.

## No automatic SQLite head connection in R0
- `validate_candidate` does not query the Store. After revision 2 is
  committed, an old Task + old pack still passes R0 validation; only the
  current head Task rejects it (AC-04). The old-pass must not be read as
  "current version". Expected role/budget binding and head checks are
  R1-03 scope.

## Pinned-root identity is process-lifetime only
- A `WorkspaceRoot` file descriptor keeps the original directory after the
  path is swapped, but only while the process lives. A restart rebinds and
  does not prove it is the same directory identity.

## Platform and environment gaps (this run)
- Linux only, Python 3.12.3 tested. Python 3.11 is the declared minimum
  (`requires-python >= 3.11`) but was **not** tested here. Windows/macOS
  were not tested.
- MCP SDK (`mcp==1.29.0`) is **not installed**; the stdio round-trip test
  is skipped and `relaylint serve` exits 2 with `ImportError`. R1-01 is
  blocked until the SDK can be obtained (network may be unavailable).
- The chmod-000 unreadable-evidence boundary could not be exercised
  because the test session runs as root (uid 0); recorded as skip, not pass.
- No real model calls, no live hosts, no network use anywhere in R0.
  The demo is a synthetic offline fixture: "no LLM quality or
  token-savings measurement".

## Not implemented in R0
- AC-22 (prepare/adopt with expected role/budget + head check), AC-23
  (execution-state sidecar), AC-24 (external-effect recovery): R1/R2 scope.
- No PyPI publication: the wheel is local-only (`repo/dist/`).

## What R0 does guarantee (with evidence)
- Full suite: 106 tests OK (2 documented skips). Acceptance runner:
  23/23 required R0 cases pass, exit 0; negative control (neutered
  validator) fails AC-04/15/16/21 and exits 1.
- Deterministic compile, mandatory closure, atomic optional groups,
  cross-process CAS/idempotency, tamper rejection even with recomputed
  self-hashes, and a clean offline venv install.
