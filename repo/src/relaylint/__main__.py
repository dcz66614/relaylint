"""CLI. Demo and core commands need only Python's standard library."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import sys
from .core import (BudgetError, EvidenceError, RelayLintError, ValidationError,
                   canonical, check_task, compile_context, file_bytes, load_task,
                   parse_json, validate_candidate, WorkspaceRoot)
from .store import Store


def demo(output: Path) -> dict:
    output.mkdir(parents=True, exist_ok=True)
    original = b"pytest result: 2 passed; revision demo-v1\n"
    (output / "evidence.txt").write_bytes(original)
    task = {"schema_version": 1, "task_id": "demo", "revision": 1,
            "goal": "Continue the patch without repeating completed work.",
            "constraints": ["Only report evidence that exists.", "Do not edit test expectations."],
            "items": [
                {"id": "test-observation", "text": "Two checks passed at demo-v1; this is synthetic demo evidence.",
                 "kind": "fact", "roles": ["*"], "mandatory": False, "depends_on": [],
                 "evidence": {"path": "evidence.txt", "sha256": hashlib.sha256(original).hexdigest()}},
                {"id": "resume", "text": "Inspect the current patch before the next change.",
                 "kind": "decision", "roles": ["builder"], "mandatory": True,
                 "depends_on": ["test-observation"]},
                {"id": "verbose-log", "text": "Repeated tool output. " * 300,
                 "kind": "tool_output", "roles": ["*"], "mandatory": False, "depends_on": []},
                {"id": "reviewer-private", "text": "PRIVATE DEMO TEXT",
                 "kind": "decision", "roles": ["reviewer"], "mandatory": True, "depends_on": []},
            ]}
    (output / "task.json").write_text(json.dumps(task, ensure_ascii=False, indent=2), encoding="utf-8")
    event = Store(output / "state.sqlite").append(task, 0, "demo-initial")
    pack = compile_context(task, output, "builder", 1400)
    (output / "pack.json").write_text(json.dumps(pack, ensure_ascii=False, indent=2), encoding="utf-8")
    checks = {"valid_pack": validate_candidate(task, output, pack)["valid"]}
    corrupted = parse_json(canonical(pack))
    corrupted["context"] += "tampered"
    for name, operation, error_type in [
        ("tamper_rejected", lambda: validate_candidate(task, output, corrupted), ValidationError),
        ("undersized_budget_rejected", lambda: compile_context(task, output, "builder", 1), BudgetError),
    ]:
        try:
            operation()
        except error_type:
            checks[name] = True
        else:
            raise AssertionError(name + " failed")
    (output / "evidence.txt").write_bytes(b"changed evidence")
    try:
        validate_candidate(task, output, pack)
    except EvidenceError:
        checks["stale_evidence_rejected"] = True
    else:
        raise AssertionError("stale evidence was accepted")
    finally:
        (output / "evidence.txt").write_bytes(original)
    validate_candidate(task, output, pack)
    result = {"demo": "offline synthetic fixture; no LLM quality or token-savings measurement",
              "checks": checks, "event": event, "context_bytes": pack["receipt"]["context_bytes"],
              "budget_bytes": pack["budget_bytes"], "budget_scope": pack["budget_scope"],
              "omitted": pack["receipt"]["omitted"]}
    (output / "demo-result.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


def main(argv=None) -> int:
    # Windows console default encoding is cp1252: reconfigure stdio to
    # UTF-8 so non-ASCII results (e.g. CJK goals/evidence paths) print
    # instead of raising UnicodeEncodeError (CI run #6, Windows).
    for _stream in (sys.stdout, sys.stderr):
        try:
            _stream.reconfigure(encoding="utf-8")
        except Exception:
            pass
    parser = argparse.ArgumentParser(prog="relaylint")
    commands = parser.add_subparsers(dest="command", required=True)
    demo_parser = commands.add_parser("demo")
    demo_parser.add_argument("--output", default="demo-output")
    server = commands.add_parser("serve")
    server.add_argument("--root", default=".")
    for name in ("check", "compile", "validate", "commit"):
        sub = commands.add_parser(name)
        sub.add_argument("--root", default=".")
        sub.add_argument("--task", required=True, help="relative contract path inside root")
        if name == "compile":
            sub.add_argument("--role", required=True)
            sub.add_argument("--budget-bytes", type=int, required=True,
                help="UTF-8 context bytes only; excludes receipt, pack, protocol and host prompts")
            sub.add_argument("--out", help="optional pack output path")
        if name == "validate":
            sub.add_argument("--candidate", required=True, help="relative pack path inside root")
        if name == "commit":
            sub.add_argument("--db", required=True)
            sub.add_argument("--expected-revision", type=int, required=True)
            sub.add_argument("--idempotency-key", required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == "demo":
            result = demo(Path(args.output))
        elif args.command == "serve":
            from .mcp_server import serve
            serve(Path(args.root))
            return 0
        else:
            with WorkspaceRoot(Path(args.root)) as root:
                task = load_task(root, args.task)
                if args.command == "check":
                    result = {"valid_structure": True, "task_id": task["task_id"],
                              "revision": task["revision"], "item_count": len(check_task(task)),
                              "evidence_check": "not performed by structural check"}
                elif args.command == "compile":
                    result = compile_context(task, root, args.role, args.budget_bytes)
                    if args.out:
                        Path(args.out).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
                elif args.command == "validate":
                    candidate = parse_json(file_bytes(root, args.candidate).decode("utf-8"))
                    result = validate_candidate(task, root, candidate)
                else:
                    result = Store(Path(args.db)).append(task, args.expected_revision, args.idempotency_key)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (RelayLintError, OSError, UnicodeError, ImportError) as exc:
        print(json.dumps({"error": type(exc).__name__, "message": str(exc)}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

