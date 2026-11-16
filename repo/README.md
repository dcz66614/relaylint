# RelayLint

RelayLint checks the task packet one agent hands to the next. It keeps declared constraints and file references together, and reports when selected evidence has changed or required context will not fit.

This repository contains an R0 reference implementation: a local Python library, CLI, SQLite snapshot log, and optional MCP stdio server. The core makes no model calls.

[中文说明](README.zh-CN.md) · [API and data contracts](docs/API.md) · [Independent review](docs/INDEPENDENT_REVIEW.md)

## Two-minute demo

From this repository's directory, with Python already installed, run this source-only command in PowerShell or a regular terminal:

```text
python -c "import sys; sys.path.insert(0, 'src'); from relaylint.__main__ import main; raise SystemExit(main(['demo', '--output', 'demo-output']))"
```

It needs no model key, Docker, installed RelayLint package, or network access. It writes synthetic fixtures into `demo-output/`; use a new output directory if that name already contains your own work.

The demo compiles a packet, rejects a modified packet, rejects an impossible budget, changes an evidence file to make the old packet invalid, and restores the fixture. Relevant output from the delivered version:

```json
{
  "checks": {
    "valid_pack": true,
    "tamper_rejected": true,
    "undersized_budget_rejected": true,
    "stale_evidence_rejected": true
  },
  "context_bytes": 838,
  "budget_bytes": 1400,
  "budget_scope": "context_utf8_bytes_only"
}
```

Open `demo-output/task.json`, `pack.json`, and `demo-result.json` to see the inputs and results. The “tests passed” text in this fixture is synthetic data; the demo does not run an application test suite or measure model quality. “Two-minute” describes this short walkthrough, not a measured clean-machine installation guarantee.

## Install from this source tree

Package metadata allows Python 3.11 and later. This delivery was actually tested on **Linux with Python 3.12.14**. Windows PowerShell 5.1/7 and Python 3.13/3.14 are targets awaiting validation.

Create a virtual environment:

```text
python -m venv .venv
```

**Windows PowerShell**, without activating the environment:

```powershell
.\.venv\Scripts\python.exe -m pip install -e .
.\.venv\Scripts\python.exe -m relaylint demo --output demo-installed
```

**Linux / macOS command form**:

```text
./.venv/bin/python -m pip install -e .
./.venv/bin/python -m relaylint demo --output demo-installed
```

The commands install this local directory. No public RelayLint package is assumed to exist. The core has no runtime dependencies, but pip may download its build requirements during installation. The source-only demo above avoids that installation step.

In the examples below, `python` means the interpreter from this environment. Use its explicit executable path if the environment is not activated.

## Work with a task

```text
python -m relaylint check --root demo-output --task task.json
python -m relaylint compile --root demo-output --task task.json --role builder --budget-bytes 1400 --out demo-output/pack-custom.json
python -m relaylint validate --root demo-output --task task.json --candidate pack-custom.json
```

- `check` validates the task structure. It does **not** check whether evidence files exist or match their hashes.
- `compile` keeps the goal, constraints, role-visible mandatory items, and their dependencies; it adds optional items when they fit. Required stale evidence blocks compilation; optional stale evidence is omitted with a reason.
- `validate` reconstructs the exact expected packet from the supplied task, current evidence, and the candidate's own role and budget. The caller must separately enforce the intended role and budget.
- `--task` and `--candidate` are paths relative to `--root`. `--out` is an explicit output path relative to the process working directory unless absolute.
- A byte budget covers the UTF-8 `context` string only. It excludes receipts, the full packet, MCP framing, host instructions, and model tokens.

The CLI also supports an explicit snapshot commit:

```text
python -m relaylint commit --root demo-output --task task.json --db demo-output/committed.sqlite --expected-revision 0 --idempotency-key first-snapshot
```

This records revision 1 in a separate database. Repeating the same request with the same key returns the same receipt. A stale revision or a reused key with a different payload is rejected.

Compilation and validation do not automatically compare a task file with the database head. Applications that use the ledger must load the current snapshot and enforce their own adoption/version check. The log is not an identity or authorization system.

## Optional MCP server

Install the local MCP extra using the same interpreter:

```text
python -m pip install -e ".[mcp]"
```

It pins the official Python MCP SDK to `mcp==1.29.0`. Start the server with:

```text
python -m relaylint serve --root /absolute/path/to/workspace
```

A stdio client should launch this command itself. A manually started process waiting for input is expected. Configure an absolute Python executable and separate arguments; do not paste a whole shell command into a client's executable field.

The server exposes exactly four tools:

| Tool | Arguments | Behavior |
| --- | --- | --- |
| `relaylint_check` | `contract_path`, optional `candidate` object | Structure-only check without a candidate; exact packet validation with one |
| `relaylint_compile` | `contract_path`, `role`, `budget_bytes` | Compile a role-filtered context packet |
| `relaylint_inspect` | `contract_path`, `role` | Return visible item metadata |
| `relaylint_read` | `contract_path`, `role`, `item_id`, optional `offset=0`, `max_bytes=4096` | Check the full evidence hash, then return an exact byte slice as base64 |

The server root is selected at startup. Tools cannot choose a different root. The server does not expose snapshot writes, start model calls, intercept other tools, replace a client's context, or automatically inspect the host's entire conversation.

Client-specific capability evidence and installation examples are in [the delivery's compatibility specification](../specs/COMPATIBILITY.md). A local SDK round trip has passed; no RelayLint live task has yet been run in Claude Code, Codex, Cursor, Hermes, or the user's Muse environment.

## Know what a successful check means

- A file hash match means the file has the expected bytes. It does not prove a statement is true or that a test ran.
- A role is a caller-selected filter. It is not authentication, an ACL, or tenant isolation.
- Candidate validation checks this implementation's deterministic packet format. It is not a semantic audit of arbitrary summaries.
- A task snapshot is supplied by the caller. An old but internally consistent task is not automatically compared with a newer SQLite snapshot.
- The whole task contributes to the snapshot digest, including filtered records. Output filtering is not a promise that private-state changes are unobservable.
- Input record text is exported as provided. The implementation has no automatic secret redaction.
- Evidence can be binary. Bounded reads return base64 bytes rather than silently repairing malformed UTF-8 or partial characters.

On POSIX, CLI check/compile/validate/commit commands and the MCP service bind an open directory descriptor for their lifetime and reject symlinks in the root path and evidence path. Restarting binds the selected root again; this is not persistent workspace identity. Library callers can use `WorkspaceRoot` to share that lifetime across operations. The demo is a separate synthetic-fixture writer, not a confined operation on an existing project.

The Windows fallback is **not a security boundary against hostile concurrent path replacement**. Windows and macOS execution have not been tested in this delivery. Use the stated local, trusted-host scope.

## Verification

From an installed source environment:

```text
python -m unittest discover -s tests -v
```

Without the optional MCP dependency, the SDK protocol test is skipped. The delivered [verification report](../verification/report.json) records **29 passed, 0 failed, 0 skipped** with the MCP SDK installed, plus CLI and wheel checks. [Independent review](docs/INDEPENDENT_REVIEW.md) records six additional scenarios, three findings, and their verified fixes.

| Check | Delivery status |
| --- | --- |
| Linux / Python 3.12.14 core and CLI | Passed |
| MCP SDK 1.29.0 stdio initialize / list / calls | Passed |
| Named host applications running a real handoff task | Not run |
| Windows / macOS / Python 3.13 / Python 3.14 | Not run |
| Hosted CI | Not run |
| Model task quality, token savings, API costs | Not measured |

An upstream `pydantic_settings` warning about FastMCP's `lifespan` annotation is preserved in the logs. It did not prevent the recorded protocol calls from passing.

## Research starting point

The design was informed by NVIDIA's [You don't need long context](https://research.nvidia.com/labs/lpr/lfi/), alongside existing memory and handoff tools. This code does not reproduce that paper's experiments or claim its performance results. The delivery includes [research notes](../research/RESEARCH_SYNTHESIS.md) and a source ledger.

Version: 0.1.0. License: [MIT](LICENSE).

