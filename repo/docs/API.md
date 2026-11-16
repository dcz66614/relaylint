# RelayLint R0 API and data contracts

This document describes the delivered 0.1.0 code, not the broader product roadmap. Source installation instructions are in [README.md](../README.md). The delivery's [verification report](../../verification/report.json) records Linux / Python 3.12.14, MCP SDK 1.29.0, and 29 passing tests. Named host applications, Windows, macOS, Python 3.13/3.14, and hosted CI have not been exercised.

## 1. Trust and validation model

The caller supplies an explicit task snapshot and chooses a role. RelayLint checks its structure, selects records, checks referenced file bytes, and creates or validates a deterministic packet.

The current kernel does not authenticate a task owner, authorize a role, detect secrets, infer missing dependencies, or establish the semantic truth of text. Task constraints are task input; they do not override host policy. External text remains untrusted data even when correctly JSON-escaped.

`validate_candidate` obtains **role and budget from the candidate itself**. A host must independently compare those values with its intended role and budget before adopting the packet. The validator also uses the task snapshot supplied by the caller. It does not look up a SQLite head, require a newer revision from a different session, or authenticate the snapshot digest.

The current candidate format is exact: validation recompiles the packet and compares canonical JSON. Another packet can be semantically reasonable yet fail because it uses a different selection, renderer, ordering, or metadata. Arbitrary free-text summaries are not accepted or semantically audited.

## 2. Task JSON

A minimal valid task:

```json
{
  "schema_version": 1,
  "task_id": "fix-login",
  "revision": 1,
  "goal": "Continue the login fix",
  "constraints": ["Preserve the public API"],
  "items": [
    {
      "id": "next-step",
      "text": "Inspect the current patch before changing it.",
      "kind": "decision",
      "roles": ["builder"],
      "mandatory": true,
      "depends_on": []
    }
  ]
}
```

The document must be UTF-8 JSON. Unknown fields at the task, item, and evidence levels are rejected. Duplicate JSON object keys and non-finite numbers are rejected by the loader. Use [task.schema.json](task.schema.json) for tooling, and the actual kernel for full validation: generic JSON Schema validators do not enforce all byte, graph, parse-time, or filesystem rules.

### Task fields

| Field | Required | Runtime rule |
| --- | --- | --- |
| `schema_version` | Yes | Integer `1` |
| `task_id` | Yes | Identifier |
| `revision` | Yes | Integer from 1 through `2**63 - 1` |
| `goal` | Yes | Nonempty text; at most 16,384 UTF-8 bytes |
| `constraints` | Yes | Array, at most 64 entries; each nonempty text up to 16,384 UTF-8 bytes |
| `items` | Yes | Array, at most 1,000 entries |

Identifiers match `[A-Za-z0-9][A-Za-z0-9_.-]{0,63}` over the entire string. Boolean and floating-point values do not satisfy the task's integer fields. Text fields reject NUL and invalid UTF-8 strings. The canonical serialized task may not exceed 8 MiB.

### Item fields

| Field | Required | Runtime rule |
| --- | --- | --- |
| `id` | Yes | Unique identifier within this task |
| `text` | Yes | Nonempty text; at most 1 MiB of UTF-8 bytes |
| `kind` | Yes | One of the six values below |
| `roles` | Yes | Exactly `["*"]`, or a nonempty list of unique role identifiers |
| `mandatory` | Yes | Boolean |
| `depends_on` | Yes | Array of unique item identifiers that exist in this task |
| `evidence` | No | File reference described below |

Kinds, in the current optional-selection order:

```text
decision
fact
progress
failed_attempt
open_question
tool_output
```

Within each kind, item ID determines the stable order. There is no numeric priority, timestamp ranking, semantic retrieval, or learned selection policy in R0.

Dependencies must form an acyclic graph. A role sees a record when the record uses `["*"]` or explicitly includes that role. Mandatory items apply only when visible to that role. A mandatory visible item's hidden dependency causes an error; an optional item with a hidden dependency is omitted.

The task goal and constraints are shared task input, not role-private fields. Do not put information there that the selected receiver must not see.

### Evidence reference

```json
{
  "path": "artifacts/test-output.txt",
  "sha256": "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef"
}
```

The sample digest above is a format example, not a usable fixture digest. Compute SHA-256 from the actual full file bytes.

A reference uses a canonical relative path with forward slashes on all systems. Absolute paths, empty components, `.`, `..`, backslashes, colons, and NUL are forbidden. Paths are bounded to 4,096 UTF-8 bytes. SHA-256 must be 64 lowercase hexadecimal characters.

Evidence must be a regular file at most 16 MiB. The entire file is read for hashing, including when the caller requests only a slice. Binary files are permitted; the kernel does not parse their semantic contents.

A record without evidence is labeled `unverified`; text such as “all tests passed” does not change that. `hash_match` only states that referenced bytes match the supplied digest.

## 3. Python library

Public package exports:

```python
from relaylint import (
    WorkspaceRoot,
    check_task,
    compile_context,
    validate_candidate,
)
```

Additional implemented helpers are in their modules:

```python
from relaylint.core import load_task, read_item
from relaylint.store import Store
```

Example using one pinned workspace lifetime:

```python
from pathlib import Path
from relaylint import WorkspaceRoot, compile_context, validate_candidate
from relaylint.core import load_task

with WorkspaceRoot(Path("/actual/project/directory")) as workspace:
    current_task = load_task(workspace, "task.json")
    packet = compile_context(
        current_task,
        workspace,
        role="builder",
        budget_bytes=2000,
    )
    result = validate_candidate(current_task, workspace, packet)
    assert result["valid"] is True
```

Use a real local directory. Windows callers provide a Windows path; the path above is illustrative.

### Function contracts

| Function | Return | Important scope |
| --- | --- | --- |
| `check_task(task)` | Mapping of item ID to the supplied item object | Structure and graph only; no evidence reads |
| `load_task(root, relative)` | Validated task dictionary | Reads a UTF-8 JSON contract under the root |
| `compile_context(task, root, role, budget_bytes)` | Packet dictionary | Deterministic selection and evidence checks |
| `validate_candidate(task, root, candidate)` | `valid`, task ID, revision, snapshot SHA | Exact recompilation against the supplied task |
| `read_item(task, root, role, item_id, offset=0, max_bytes=4096)` | Byte-slice dictionary | Role selection, full-file hash, bounded raw bytes |
| `Store(path).append(task, expected_revision, idempotency_key)` | Event receipt | Atomic local snapshot/event update |
| `Store(path).load(task_id)` | Latest stored task dictionary | Reads and verifies that database's snapshot |

`root` accepts a Path or a `WorkspaceRoot`. A long-lived sequence should reuse one `WorkspaceRoot`. Treat task dictionaries as immutable during an operation; the kernel is not a concurrent object-mutation coordinator.

### Enforce adoption policy outside the candidate

A host receiving an external packet should apply an independently chosen policy before validation:

```python
from relaylint import validate_candidate
from relaylint.core import ValidationError

def check_for_adoption(current_task, workspace, candidate,
                       expected_role, expected_budget_bytes):
    if not isinstance(candidate, dict):
        raise ValidationError("candidate must be an object")
    if candidate.get("role") != expected_role:
        raise ValidationError("candidate role differs from host policy")
    if candidate.get("budget_bytes") != expected_budget_bytes:
        raise ValidationError("candidate budget differs from host policy")
    return validate_candidate(current_task, workspace, candidate)
```

Here `current_task` must come from the application's current state. If SQLite is authoritative, use `Store.load(task_id)`, and still compare revision when the application actually adopts or advances the task. A successful check does not eliminate changes between checking and later use.

## 4. Compiled packet

The packet contains:

| Field | Meaning |
| --- | --- |
| `schema_version` | Packet version 1 |
| `task_id`, `revision` | Identity copied from the supplied task |
| `snapshot_sha256` | SHA-256 of the canonical full task |
| `role` | Caller-selected role |
| `budget_bytes` | Requested budget, 1 through 8 MiB |
| `budget_scope` | Always `context_utf8_bytes_only` |
| `context` | Rendered UTF-8 text intended for the receiving agent |
| `receipt` | Selection, size, content digest, and evidence results |
| `pack_sha256` | Digest of the packet without this field |

Receipt fields:

| Field | Meaning |
| --- | --- |
| `context_bytes` | Actual UTF-8 length of `context` |
| `context_sha256` | SHA-256 of `context` bytes |
| `included_ids` | Selected item IDs, sorted |
| `omitted` | Role-visible omitted items and reasons |
| `evidence` | Selected records' evidence status |

Omission reasons currently are `budget`, `dependency_not_visible`, and `evidence_unavailable_or_stale`. Hidden records' names and text do not appear in the selection lists, but the full task contributes to the snapshot digest. Output filtering is not cryptographic noninterference.

Selection proceeds as follows:

1. Validate the entire task and requested role/budget.
2. Select visible mandatory records and their transitive dependencies.
3. Verify their evidence and serialize the complete required context.
4. Fail if that required context exceeds the budget.
5. Consider optional items in kind/ID order, adding each dependency closure only when it fits; report other visible items as omitted.
6. Produce the receipt and canonical packet digest.

The budget includes the rendered context header, task contract, item text, and rendered evidence metadata. It excludes the receipt, outer packet, transport framing, tool schemas, system prompts, and response allowance. It is not a tokenizer estimate.

Optional candidates may be inspected before the fit decision. A small context budget is not an I/O or execution-time budget. Selection checks cannot prove that a declared dependency list includes every real dependency of a test or conclusion.

Canonical serialization uses sorted JSON object keys, compact separators, preserved Unicode, and rejection of NaN/Infinity. Hashes detect inconsistency relative to the compared data; they are not signatures or source authentication.

## 5. Bounded evidence reads

`read_item` returns raw source bytes using explicit base64 encoding:

```json
{
  "item_id": "evidence",
  "offset": 0,
  "read_bytes": 4,
  "total_bytes": 4,
  "has_more": false,
  "encoding": "base64",
  "data_base64": "dGVzdA==",
  "status": "hash_match"
}
```

This illustrative response represents the bytes `test`.

- `offset` is a byte offset from 0 through 16 MiB.
- `max_bytes` is from 1 through 32,768, default 4,096.
- The full file must first match the declared SHA-256.
- An offset beyond the current file length produces an empty slice with `has_more=false`.
- The next offset is `offset + read_bytes`.
- `max_bytes` bounds the raw slice, not the encoded JSON response.
- There is no `text` field and no lossy UTF-8 replacement.

Decode explicitly:

```python
import base64

raw = base64.b64decode(result["data_base64"], validate=True)
assert len(raw) == result["read_bytes"]
```

For text, combine byte slices in order before strict decoding, or use an incremental UTF-8 decoder. An individual slice may end in the middle of a character. Binary understanding and format-specific parsing are outside this API.

## 6. CLI

All commands are available through `python -m relaylint`. The installed console entry point `relaylint` calls the same implementation.

| Command | Arguments |
| --- | --- |
| `demo` | `--output`, default `demo-output` |
| `serve` | `--root`, default `.` |
| `check` | `--root`, required `--task` |
| `compile` | `--root`, required `--task`, `--role`, `--budget-bytes`; optional `--out` |
| `validate` | `--root`, required `--task`, required `--candidate` |
| `commit` | `--root`, required `--task`, `--db`, `--expected-revision`, `--idempotency-key` |

For check/compile/validate/commit, `--root` defaults to `.`. Subcommand options follow the subcommand.

Path interpretation matters:

| Path | Interpretation |
| --- | --- |
| `--task`, `--candidate`, evidence `path` | Confined relative path under the bound root |
| `--root` | Explicit workspace directory selected by the caller |
| `--out`, `--db`, demo `--output` | Caller-chosen output/storage paths; relative to process cwd unless absolute |

Output and database paths are not confined by the evidence reader. They are explicit local CLI destinations, and the MCP interface does not expose these write commands.

Successful non-server commands print JSON to stdout and return exit 0. `compile --out` also writes the packet to the requested file; it still prints the result. Handled application failures return exit 2 and JSON on stderr containing `error` and `message`. Argument-parser usage errors retain argparse's usual text output.

An example structure-only result is:

```json
{
  "valid_structure": true,
  "task_id": "demo",
  "revision": 1,
  "item_count": 4,
  "evidence_check": "not performed by structural check"
}
```

It must not be displayed as “all evidence verified.”

## 7. MCP stdio tools

Install from this local tree with `python -m pip install -e ".[mcp]"`; the pinned optional dependency is the official `mcp==1.29.0` SDK. The service command is `python -m relaylint serve --root DIRECTORY`.

The service binds one workspace at startup and uses the official SDK's stdio transport. Tool results are dictionaries; clients should use structured content when available. Protocol errors are surfaced through the SDK's tool-error handling. Do not assume the CLI error envelope is the MCP error envelope.

### relaylint_check

```json
{
  "contract_path": "task.json"
}
```

Without `candidate`, the tool only validates structure. It returns task identity, item count, and `evidence_check: "not performed"`.

With a candidate, pass the **packet object**, not a path or JSON-encoded string:

```text
{
  "contract_path": "task.json",
  "candidate": <compiled packet object>
}
```

The tool runs exact candidate validation using the candidate's role and budget. Hosts must apply their separate adoption policy.

### relaylint_compile

```json
{
  "contract_path": "task.json",
  "role": "builder",
  "budget_bytes": 1400
}
```

Returns the packet described in section 4.

### relaylint_inspect

```json
{
  "contract_path": "task.json",
  "role": "builder"
}
```

Returns task ID, revision, the full-task snapshot digest, and visible items with `id`, `kind`, `mandatory`, and `has_evidence`. It does not read evidence or return item text. Metadata and role selection do not establish user authorization.

### relaylint_read

```json
{
  "contract_path": "task.json",
  "role": "builder",
  "item_id": "test-observation",
  "offset": 0,
  "max_bytes": 4096
}
```

Returns the base64 byte slice described in section 5.

There is no MCP commit tool in R0. There are no automatic transcript ingestion, client hooks, cost accounting, model invocation, or host-context replacement endpoints. Client lifecycle integrations are separate planned work.

## 8. SQLite snapshot log

`Store` uses SQLite WAL and a five-second connection timeout. `append` begins an immediate transaction and atomically records the event plus current task snapshot.

Required rules:

- The task is structurally valid.
- `expected_revision` is a nonnegative integer.
- `task["revision"] == expected_revision + 1`.
- `idempotency_key` is a string of 1 through 128 characters.
- The stored current revision equals `expected_revision`, unless this is an exact retry of an already recorded key and request.

The receipt contains `event_id`, `task_id`, `revision`, and `snapshot_sha256`. A key is scoped to a task. Exact retries return the original receipt, even after later revisions exist; reuse with different content is rejected.

`load` checks the stored task's structure, stored revision, and snapshot digest. It does not cryptographically authenticate the database. Snapshot writes are caller-supplied complete task states; the Store does not authenticate an owner or prevent an authorized local caller from proposing changed goals.

A database head does not automatically affect task files passed to compile or validate. The application must connect those flows deliberately.

## 9. Workspace and platform boundary

On supported POSIX systems, `WorkspaceRoot` opens each root path component without following symlinks and holds a directory descriptor. File access duplicates that descriptor and traverses relative components without following symlinks. CLI check/compile/validate/commit commands and the MCP service keep that object for their respective lifetimes. The demo writes synthetic fixtures to an explicit output directory and is not an existing-project confinement API.

If the pathname is replaced after startup, the pinned object continues to refer to the original directory. Closing the object prevents further reads. A plain Path creates a fresh checked root for that read; callers wanting continuity across operations must reuse `WorkspaceRoot`.

All root ancestors must be real directories. A legitimate symlink-based project entry point is rejected rather than silently resolved. Restarting a service reopens the configured path; this is not a persisted repository/worktree identity mechanism.

The Windows fallback uses path checks and cannot provide the same protection against hostile concurrent path replacement. Windows junction/reparse behavior and normal operation remain to be tested. Do not claim production sandboxing or equivalent cross-platform guarantees.

Files are capped at 16 MiB and must be regular files; directories and FIFOs are rejected. Hashes check source bytes, not whether a producer truthfully described the file.

## 10. Errors and verification

The application exception hierarchy is rooted at `RelayLintError`:

| Exception | Typical cause |
| --- | --- |
| `ValidationError` | Malformed contract, unknown fields, invalid candidate, invalid JSON |
| `BudgetError` | Required rendered context exceeds budget |
| `EvidenceError` | Missing/changed/unreadable evidence, invalid filesystem object, closed workspace |
| `AccessError` | Invalid relative path or unavailable role/dependency |
| `ConflictError` | Stale snapshot revision or conflicting idempotency reuse |

Optional evidence failures can become omission reasons rather than whole-operation exceptions. Required evidence failures block compilation.

The [independent review](INDEPENDENT_REVIEW.md) documents observed root-replacement, JSON integer, and lossy byte-read issues and their verified fixes. The current [report](../../verification/report.json) includes 29 passing tests and real MCP SDK calls; this is not a test of a named host application's automatic handoff behavior.

The core has no model benchmark or billing integration. A passing local check must not be presented as proof of lower token costs, improved task success, or an agent following every instruction.

