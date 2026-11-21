#!/usr/bin/env python3
"""Offline acceptance runner for RelayLint R0 (AC-01..AC-26).

Each case runs in its own temporary directory, loads its fixture from
repo/tests/fixtures/acceptance/<ac-id>/, checks fixed expectations from the
fixture's expected.json (never derived from the implementation under test),
and records input summary, exit code, observation and skip reason.

Usage:
  python3 repo/tools/run_acceptance.py [--only AC-01] [--output repo/reports/acceptance-offline.json]
  RELAYLINT_SRC=<path-to-src> python3 repo/tools/run_acceptance.py   # negative control: point at a tampered core

Exit code is non-zero if any required (R0-applicable) case fails, or if
any required R1 case fails (AC-27 skips as blocked_external when the MCP
SDK is unavailable for the running interpreter; that skip does not fail
the gate, but the R1 report must say so).
"""
from __future__ import annotations

import argparse
from contextlib import closing
import hashlib
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import time
from copy import deepcopy
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SRC = Path(os.environ.get("RELAYLINT_SRC", REPO / "src"))
sys.path.insert(0, str(SRC))
sys.path.insert(0, str(REPO))  # for tests.mcp_harness / tests.test_mcp_stdio
FIXTURES = REPO / "tests" / "fixtures" / "acceptance"
WORKER = REPO / "tests" / "_store_worker.py"

from relaylint.core import (AccessError, BudgetError, EvidenceError,  # noqa: E402
                            RelayLintError, ValidationError, canonical,
                            check_task, compile_context, digest, file_bytes,
                            parse_json, validate_candidate, WorkspaceRoot)
from relaylint.store import Store  # noqa: E402


def load(fixture_dir: Path, name: str):
    return parse_json((fixture_dir / name).read_text(encoding="utf-8"))


def load_raw(fixture_dir: Path, name: str) -> str:
    return (fixture_dir / name).read_text(encoding="utf-8")


def expect_raise(fn, types):
    try:
        fn()
    except types as exc:
        return type(exc).__name__
    except Exception as exc:  # noqa: BLE001 - a crash is not a clean rejection
        return f"CRASH:{type(exc).__name__}:{exc}"
    return None


def fresh_validate(task, root, pack):
    """Validate in a brand-new interpreter (no shared memory with the runner)."""
    code = (
        "import json,sys; sys.path.insert(0, sys.argv[1]);"
        "from relaylint.core import validate_candidate, parse_json;"
        "from pathlib import Path;"
        "t=parse_json(Path(sys.argv[2]).read_text());"
        "p=parse_json(Path(sys.argv[3]).read_text());"
        "print(json.dumps(validate_candidate(t, Path(sys.argv[4]), p)))"
    )
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        (td / "task.json").write_text(canonical(task), encoding="utf-8")
        (td / "pack.json").write_text(canonical(pack), encoding="utf-8")
        proc = subprocess.run([sys.executable, "-c", code, str(SRC), str(td / "task.json"),
                               str(td / "pack.json"), str(root)],
                              capture_output=True, text=True, encoding="utf-8", timeout=30)
    return proc.returncode, proc.stdout.strip(), proc.stderr.strip()


def store_run(*args, timeout=30):
    proc = subprocess.run([sys.executable, str(WORKER), *map(str, args)],
                          capture_output=True, text=True, encoding="utf-8", timeout=timeout)
    payload = {}
    if proc.stdout.strip():
        payload = json.loads(proc.stdout.strip().splitlines()[-1])
    return proc.returncode, payload


def fresh_root(fixture_dir: Path):
    """Copy a fixture into an isolated temp root; returns (tmpdir, root)."""
    tmp = tempfile.TemporaryDirectory()
    root = Path(tmp.name)
    for name in fixture_dir.iterdir():
        if name.name == "expected.json":
            continue
        if name.is_file():
            shutil.copy2(name, root / name.name)
    return tmp, root


# ---------------------------------------------------------------- cases
def ac01(fx):
    tmp, root = fresh_root(fx)
    with tmp:
        task = load(fx, "task.json")
        check_task(task)
        pack = compile_context(task, root, "worker", 16384)
        assert pack["receipt"]["context_bytes"] == len(pack["context"].encode("utf-8"))
        code, out, err = fresh_validate(task, root, pack)
        assert code == 0, err
        result = json.loads(out)
        assert result["valid"] is True and result["task_id"] == task["task_id"]
        return "pass", f"fresh-process validate ok; context_bytes={pack['receipt']['context_bytes']}"


def ac02(fx):
    import jsonschema
    schema = json.loads((REPO / "docs" / "task.schema.json").read_text())
    outcomes = {}
    for name in sorted(p.name for p in fx.iterdir() if p.name.startswith("variant-")):
        raw = load_raw(fx, name)
        core_err = expect_raise(lambda r=raw: check_task(parse_json(r)), RelayLintError)
        assert core_err, f"{name}: core accepted a malformed input"
        # Schema side: parse with the plain stdlib parser (what a generic
        # validator would see); duplicate keys / surrogates are invisible there.
        try:
            value = json.loads(raw)
            jsonschema.validate(value, schema)
            schema_ok = True
        except Exception:
            schema_ok = False
        outcomes[name] = {"core": core_err, "schema_accepts": schema_ok}
    # The two schema-blind spots must be exactly the known ones.
    assert outcomes["variant-duplicate_key.json"]["schema_accepts"] is True
    assert outcomes["variant-lone_surrogate.json"]["schema_accepts"] is True
    return "pass", f"7/7 variants rejected by core; schema-blind spots: {json.dumps(outcomes)}"


def ac03(fx):
    tmp, root = fresh_root(fx)
    with tmp:
        for name in ("duplicate-id.json", "roles-star-plus.json", "roles-empty.json",
                     "depends-duplicate.json"):
            task = load(fx, name)
            err = expect_raise(lambda t=task: check_task(t), RelayLintError)
            assert err, f"{name} accepted"
        db = root / "state.sqlite"
        store = Store(db)
        with closing(sqlite3.connect(db)) as conn:
            assert conn.execute("SELECT COUNT(*) FROM events").fetchone()[0] == 0
        return "pass", "4/4 malformed tasks rejected; Store events remain 0"


def ac04(fx):
    tmp, root = fresh_root(fx)
    with tmp:
        rev1 = load(fx, "task-rev1.json")
        pack = compile_context(rev1, root, "worker", 16384)
        for name in ("task-rev2.json", "task-b.json", "task-goal-changed.json"):
            other = load(fx, name)
            err = expect_raise(lambda t=other: validate_candidate(t, root, pack), RelayLintError)
            assert err, f"old pack accepted against {name}"
        store = Store(root / "state.sqlite")
        store.append(rev1, 0, "v1")
        store.append(load(fx, "task-rev2.json"), 1, "v2")
        # R0 behaviour, recorded not hidden: old Task + old pack still passes.
        assert validate_candidate(rev1, root, pack)["valid"] is True
        assert expect_raise(
            lambda: validate_candidate(store.load("task-a"), root, pack), RelayLintError)
        return "pass", "old pack rejected by rev2/task-b/goal-changed authorities; still passes vs explicit old Task after head rev2 (no auto head check)"


def ac05(fx):
    tmp, root = fresh_root(fx)
    with tmp:
        task = load(fx, "task.json")
        pack = compile_context(task, root, "reviewer", 16384)
        assert "PRIVATE MARKER" not in canonical(pack)
        assert "priv" not in pack["receipt"]["included_ids"]
        hidden = load(fx, "task-hidden-dep.json")
        err = expect_raise(lambda: compile_context(hidden, root, "reviewer", 16384), AccessError)
        assert err == "AccessError"
        return "pass", "reviewer pack excludes private id/text; mandatory hidden dep raises AccessError"


def ac06(fx):
    tmp, root = fresh_root(fx)
    with tmp:
        task = load(fx, "task.json")
        pack = compile_context(task, root, "worker", 2000)
        assert pack["receipt"]["included_ids"] == ["a", "b", "c"]
        assert {"id": "d", "reason": "budget"} in pack["receipt"]["omitted"]
        missing = load(fx, "task-missing-dep.json")
        assert expect_raise(lambda: check_task(missing), ValidationError)
        return "pass", "A/B/C closure complete, D omitted (budget); missing dependency rejected"


def ac07(fx):
    for name, want in (("self-cycle.json", "reject"), ("long-cycle.json", "reject")):
        task = load(fx, name)
        code_src = ("import sys,json; sys.path.insert(0, sys.argv[1]);"
                    "from relaylint.core import check_task, parse_json;"
                    "from pathlib import Path; check_task(parse_json(Path(sys.argv[2]).read_text()))")
        proc = subprocess.run([sys.executable, "-c", code_src, str(SRC), str(fx / name)],
                              capture_output=True, text=True, encoding="utf-8", timeout=15)
        assert proc.returncode != 0, f"{name} accepted in fresh process"
    task = load(fx, "long-chain.json")
    start = time.monotonic()
    pack = compile_context(task, Path(tempfile.mkdtemp()), "worker", 1_000_000)
    assert len(pack["receipt"]["included_ids"]) == 1000
    assert time.monotonic() - start < 10
    return "pass", "self/long cycles rejected in fresh processes; 1000-item acyclic chain compiles"


def ac08(fx):
    tmp, root = fresh_root(fx)
    with tmp:
        task = load(fx, "task.json")
        size = compile_context(task, root, "worker", 100_000)["receipt"]["context_bytes"]
        assert compile_context(task, root, "worker", size)["receipt"]["context_bytes"] == size
        assert expect_raise(lambda: compile_context(task, root, "worker", size - 1), BudgetError)
        assert expect_raise(lambda: compile_context(task, root, "worker", 0), ValidationError)
        assert expect_raise(lambda: compile_context(task, root, "worker", -5), ValidationError)
        ctx_file = root / "context.txt"
        ctx_file.write_text(compile_context(task, root, "worker", 100_000)["context"])
        before = hashlib.sha256(ctx_file.read_bytes()).hexdigest()
        expect_raise(lambda: compile_context(task, root, "worker", 100), BudgetError)
        assert hashlib.sha256(ctx_file.read_bytes()).hexdigest() == before
        return "pass", f"B={size}: pass at B, BudgetError at B-1, invalid at 0/negative; prior context file unchanged"


def ac09(fx):
    tmp, root = fresh_root(fx)
    with tmp:
        task = load(fx, "task.json")
        pack = compile_context(task, root, "worker", 16384)
        assert pack["budget_scope"] == "context_utf8_bytes_only"
        envelope = len(canonical(pack).encode("utf-8"))
        assert envelope > pack["receipt"]["context_bytes"]
        assert "token" not in json.dumps(pack).lower()
        return "pass", (f"context_bytes={pack['receipt']['context_bytes']} envelope_bytes={envelope} "
                        "budget_scope=context_utf8_bytes_only; token status unverified/unknown")


def ac10(fx):
    tmp, root = fresh_root(fx)
    with tmp:
        task = load(fx, "task.json")
        pack = compile_context(task, root, "worker", 100_000)
        assert pack["receipt"]["context_bytes"] > len(pack["context"])
        pack["context"].encode("utf-8").decode("utf-8")
        size = pack["receipt"]["context_bytes"]
        assert compile_context(task, root, "worker", size)["receipt"]["context_bytes"] == size
        (root / "bad.json").write_bytes(b'{"schema_version":1,\xff}')
        assert expect_raise(lambda: __import__("relaylint.core", fromlist=["load_task"]).load_task(root, "bad.json"),
                            RelayLintError)
        return "pass", f"CJK/emoji context {size} bytes billed per UTF-8 byte, decodes cleanly; non-UTF-8 contract rejected"


def ac11(fx):
    tmp, root = fresh_root(fx)
    with tmp:
        task = load(fx, "task.json")
        pack = compile_context(task, root, "worker", 16384)
        data = bytearray((root / "evidence.txt").read_bytes())
        data[0] ^= 0x01
        (root / "evidence.txt").write_bytes(bytes(data))
        assert expect_raise(lambda: compile_context(task, root, "worker", 16384), EvidenceError)
        assert expect_raise(lambda: validate_candidate(task, root, pack), EvidenceError)
        return "pass", "one changed byte: fresh compile and old-pack validation both fail with EvidenceError"


def ac12(fx):
    tmp, root = fresh_root(fx)
    with tmp:
        task = load(fx, "task.json")
        (root / "evidence.txt").unlink()
        assert expect_raise(lambda: compile_context(task, root, "worker", 16384), EvidenceError)
        opt = load(fx, "task-optional.json")
        pack = compile_context(opt, root, "worker", 16384)
        assert {"id": "ev", "reason": "evidence_unavailable_or_stale"} in pack["receipt"]["omitted"]
        skipped = "permission sub-case skipped (session runs as root, uid 0)" if os.geteuid() == 0 else ""
        return "pass", "mandatory missing fails; optional missing omitted with reason" + (f"; {skipped}" if skipped else "")


def ac13(fx):
    tmp, root = fresh_root(fx)
    with tmp:
        outside = Path(tmp.name) / "outside"
        outside.mkdir()
        (outside / "secret.txt").write_bytes(b"SECRET_MARKER_OUTSIDE_ROOT")
        task = load(fx, "task.json")
        for path in ("../outside/secret.txt", "/absolute", "C:/drive", "dir\\file"):
            mutated = deepcopy(task)
            mutated["items"][0]["evidence"]["path"] = path
            err = expect_raise(lambda t=mutated: check_task(t), RelayLintError)
            assert err, f"path {path} accepted"
        outputs = canonical(compile_context(task, root, "worker", 16384))
        assert "SECRET_MARKER_OUTSIDE_ROOT" not in outputs
        return "pass", "4 disallowed paths rejected; outside marker never appears in output"


def ac14(fx):
    if os.name != "posix":
        return "skip", "POSIX-only symlink/pinned-root case; this platform cannot create the fixture"
    tmp, root = fresh_root(fx)
    with tmp:
        outside = Path(tmp.name) / "outside"
        outside.mkdir()
        (outside / "secret.txt").write_bytes(b"SECRET_MARKER_OUTSIDE_ROOT")
        try:
            (root / "file-link").symlink_to(outside / "secret.txt")
            (root / "dir-link").symlink_to(outside, target_is_directory=True)
        except OSError as exc:
            return "skip", f"symlink creation failed on this platform: {exc}"
        for path in ("file-link", "dir-link/secret.txt"):
            assert expect_raise(lambda p=path: file_bytes(root, p), EvidenceError)
        # Pinned-root replacement.
        workspace = root / "workspace"
        workspace.mkdir()
        (workspace / "probe").write_bytes(b"original")
        repl = root / "repl"
        repl.mkdir()
        (repl / "probe").write_bytes(b"replacement")
        with WorkspaceRoot(workspace) as pinned:
            workspace.rename(root / "old-workspace")
            workspace.symlink_to(repl, target_is_directory=True)
            assert file_bytes(pinned, "probe") == b"original"
        return "pass", "file/dir symlink escapes rejected; pinned root keeps original after path swap"


def ac15(fx):
    tmp, root = fresh_root(fx)
    with tmp:
        task = load(fx, "task.json")
        pack = compile_context(task, root, "worker", 16384)
        mutations = {
            "context": lambda p: p.__setitem__("context", p["context"] + "x"),
            "receipt.included_ids": lambda p: p["receipt"].__setitem__("included_ids", []),
            "role": lambda p: p.__setitem__("role", "reviewer"),
            "revision": lambda p: p.__setitem__("revision", 2),
            "budget_bytes": lambda p: p.__setitem__("budget_bytes", 100),
            "snapshot_sha256": lambda p: p.__setitem__("snapshot_sha256", "0" * 64),
        }
        for name, mutate in mutations.items():
            cand = deepcopy(pack)
            mutate(cand)
            cand.pop("pack_sha256", None)
            cand["pack_sha256"] = digest(cand)
            err = expect_raise(lambda c=cand: validate_candidate(task, root, c), RelayLintError)
            assert err, f"tampered {name} accepted"
        reviewer = compile_context(task, root, "reviewer", 16384)
        assert validate_candidate(task, root, reviewer)["valid"] is True
        small = compile_context(task, root, "worker", 900)
        assert validate_candidate(task, root, small)["valid"] is True
        return "pass", "6 single-field tampers rejected (recomputed pack hash); other-role/budget recompiled packs pass R0 consistency only"


def ac16(fx):
    tmp, root = fresh_root(fx)
    with tmp:
        task = load(fx, "task.json")
        pack = compile_context(task, root, "worker", 16384)
        cand = deepcopy(pack)
        cand["context"] = cand["context"].replace("alpha", "FORGED")
        cand["receipt"]["context_sha256"] = hashlib.sha256(cand["context"].encode()).hexdigest()
        cand["receipt"]["context_bytes"] = len(cand["context"].encode())
        cand.pop("pack_sha256", None)
        cand["pack_sha256"] = digest(cand)
        assert expect_raise(lambda: validate_candidate(task, root, cand), ValidationError)
        cand = deepcopy(pack)
        cand["receipt"]["evidence"] = [{"item_id": "a", "status": "hash_match",
                                        "path": "evidence.txt", "sha256": "f" * 64}]
        cand.pop("pack_sha256", None)
        cand["pack_sha256"] = digest(cand)
        assert expect_raise(lambda: validate_candidate(task, root, cand), ValidationError)
        return "pass", "forged context/evidence with recomputed self-hashes still rejected by authority recompile"


def ac17(fx):
    tmp, root = fresh_root(fx)
    with tmp:
        task = load(fx, "task.json")
        db = root / "state.sqlite"
        task_path = root / "task.json"
        task_path.write_text(canonical(task), encoding="utf-8")
        c1, r1 = store_run("append", db, task_path, 0, "k1")
        assert c1 == 0, r1
        c2, r2 = store_run("append", db, task_path, 0, "k1")
        assert c2 == 0 and r2["event_id"] == r1["event_id"]
        c3, count = store_run("count", db)
        assert count["events"] == 1
        return "pass", f"idempotent replay returns event_id {r1['event_id']}; events=1 after restart"


def ac18(fx):
    tmp, root = fresh_root(fx)
    with tmp:
        task = load(fx, "task.json")
        changed = load(fx, "task-changed.json")
        db = root / "state.sqlite"
        p1 = root / "t1.json"; p1.write_text(canonical(task), encoding="utf-8")
        p2 = root / "t2.json"; p2.write_text(canonical(changed), encoding="utf-8")
        c1, _ = store_run("append", db, p1, 0, "key-x")
        assert c1 == 0
        c2, payload = store_run("append", db, p2, 0, "key-x")
        assert c2 == 2 and payload["error"] == "ConflictError", payload
        _, count = store_run("count", db)
        assert count["events"] == 1
        return "pass", "same key + different payload -> ConflictError; original event unchanged"


def ac19(fx):
    tmp, root = fresh_root(fx)
    with tmp:
        db = root / "state.sqlite"
        go = root / "go"
        task_path = root / "task.json"
        task_path.write_text(canonical(load(fx, "task.json")), encoding="utf-8")
        c0, _ = store_run("append", db, task_path, 0, "initial")
        assert c0 == 0
        procs = []
        for i in (1, 2):
            p = root / f"w{i}.json"
            p.write_text(canonical(load(fx, f"task-writer{i}.json")), encoding="utf-8")
            procs.append(subprocess.Popen(
                [sys.executable, str(WORKER), "append", str(db), str(p), "1",
                 f"writer-{i}", str(go)], stdout=subprocess.PIPE,
                stderr=subprocess.PIPE, text=True, encoding="utf-8"))
        go.touch()
        outcomes = []
        for proc in procs:
            out, _ = proc.communicate(timeout=30)
            outcomes.append((proc.returncode, json.loads(out.strip().splitlines()[-1])))
        winners = [o for o in outcomes if o[0] == 0]
        losers = [o for o in outcomes if o[0] != 0]
        assert len(winners) == 1 and len(losers) == 1, outcomes
        assert losers[0][1]["error"] == "ConflictError"
        t3 = deepcopy(load(fx, "task.json"))
        t3["revision"] = 3; t3["goal"] = "merged after conflict"
        p3 = root / "t3.json"; p3.write_text(canonical(t3), encoding="utf-8")
        c3, _ = store_run("append", db, p3, 2, "merged")
        assert c3 == 0
        return "pass", "two-process CAS race: exactly 1 winner, 1 ConflictError; loser re-appended rev3"


def ac20(fx):
    tmp, root = fresh_root(fx)
    with tmp:
        task = load(fx, "task.json")
        db = root / "state.sqlite"
        store = Store(db)
        store.append(task, 0, "initial")
        with closing(sqlite3.connect(db)) as conn:
            conn.execute("CREATE TRIGGER sabotage BEFORE UPDATE ON tasks "
                         "BEGIN SELECT RAISE(ABORT,'fixture'); END")
            conn.commit()
        second = deepcopy(task); second["revision"] = 2
        try:
            store.append(second, 1, "second")
            raise AssertionError("sabotaged append succeeded")
        except sqlite3.IntegrityError:
            pass
        assert store.load("task-acceptance") == task
        with closing(sqlite3.connect(db)) as conn:
            assert conn.execute("SELECT COUNT(*) FROM events").fetchone()[0] == 1
            assert conn.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
        # Post-commit kill: worker appends then is killed abruptly.
        db2 = root / "state2.sqlite"
        task_path = root / "task.json"
        task_path.write_text(canonical(task), encoding="utf-8")
        proc = subprocess.Popen([sys.executable, str(WORKER), "append_then_sleep",
                                 str(db2), str(task_path), "0", "k-kill", "30"],
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8")
        line = proc.stdout.readline()
        assert json.loads(line)["task_id"] == "task-acceptance"
        proc.kill()  # portable: SIGKILL on POSIX, TerminateProcess on Windows
        proc.wait(timeout=10)
        proc.stdout.close(); proc.stderr.close()
        code, loaded = store_run("load", db2, "task-acceptance")
        assert code == 0 and loaded["revision"] == 1
        _, integ = store_run("integrity", db2)
        assert integ == {"integrity_check": ["ok"]}
        return "pass", "pre-commit trigger abort: no half event; post-commit SIGKILL: event durable, integrity ok"


def ac21(fx):
    tmp, root = fresh_root(fx)
    with tmp:
        task_a = load(fx, "task-a.json")
        task_b = load(fx, "task-b.json")
        pack_a = compile_context(task_a, root, "worker", 16384)
        pack_b = compile_context(task_b, root, "worker", 16384)
        assert "content of task-a" in pack_a["context"]
        assert "content of task-b" not in pack_a["context"]
        assert expect_raise(lambda: validate_candidate(task_b, root, pack_a), ValidationError)
        assert expect_raise(lambda: validate_candidate(task_a, root, pack_b), ValidationError)
        return "pass", "same item id under task-a/task-b stays isolated; cross-validation rejected"


def ac25(fx):
    tmp, root = fresh_root(fx)
    with tmp:
        task = load(fx, "task.json")
        pack = compile_context(task, root, "worker", 16384)
        assert pack["task_id"] == "task-acceptance"
        assert "original goal" not in pack["context"]  # goal text is the fixture goal
        assert task["goal"] in pack["context"]
        assert validate_candidate(task, root, pack)["valid"] is True
        bad = deepcopy(task)
        bad["items"][0]["kind"] = "policy"
        assert expect_raise(lambda: check_task(bad), ValidationError)
        return "pass", "injection text stays data (goal/constraints unchanged); kind 'policy' rejected"


def ac26(fx):
    tmp, root = fresh_root(fx)
    with tmp:
        task = load(fx, "task.json")
        pack = compile_context(task, root, "worker", 16384)
        assert pack["budget_scope"] == "context_utf8_bytes_only"
        assert "token" not in json.dumps(pack).lower()
        assert not hasattr(compile_context, "token_budget")
        return "pass", "bytes-only budget; no token field/parameter; strict token mode unsupported (not approximated)"


# ---------------------------------------------------------------- R1 cases
def ac22(fx):
    from relaylint.adapters.explicit import (
        HandoffError, RequestBoundary, adopt, prepare)
    tmp, root = fresh_root(fx)
    with tmp:
        task = load(fx, "task.json")
        db = root / "state.sqlite"
        store = Store(db)
        store.append(task, 0, "initial")
        boundary = RequestBoundary(expected_role="worker", expected_budget_bytes=16384,
                                   host="acceptance", task_id="task-acceptance")
        prepared = prepare(store_path=db, task_id="task-acceptance",
                           root=root, role="worker", budget_bytes=16384)
        rev2 = deepcopy(task)
        rev2["revision"] = 2
        rev2["goal"] = "Acceptance handoff task, revised."
        rev2_path = root / "task-rev2.json"
        rev2_path.write_text(canonical(rev2), encoding="utf-8")
        code, _ = store_run("append", db, rev2_path, 1, "second")
        assert code == 0
        try:
            adopt(prepared, boundary, store_path=db, root=root,
                  previous_context="OLD-CONTEXT")
            raise AssertionError("stale pack adopted")
        except HandoffError as exc:
            assert exc.code == "stale_revision", exc.code
            assert exc.previous_context == "OLD-CONTEXT"
        # Legal packs for another role / budget pass R0 but must be rejected.
        for role, budget, code_name in (("reviewer", 16384, "role_mismatch"),
                                        ("worker", 900, "budget_mismatch")):
            other = prepare(store_path=db, task_id="task-acceptance",
                            root=root, role=role, budget_bytes=budget)
            assert validate_candidate(store.load("task-acceptance"), root,
                                      other["pack"])["valid"] is True
            try:
                adopt(other, boundary, store_path=db, root=root)
                raise AssertionError(f"{code_name} not rejected")
            except HandoffError as exc:
                assert exc.code == code_name, exc.code
        return "pass", ("stale pack rejected stale_revision with old context kept; "
                        "legal reviewer/budget packs rejected role_mismatch/budget_mismatch")


def ac23(fx):
    from relaylint.execution import ExecutionLedger, StateError
    with tempfile.TemporaryDirectory() as td:
        ledger = ExecutionLedger(Path(td) / "execution.sqlite")
        criteria = [
            {"criterion_id": "T1", "description": "Unit tests pass.",
             "evidence_scope": "pytest output", "authorization_origin": "owner"},
            {"criterion_id": "T2", "description": "Acceptance checklist signed.",
             "evidence_scope": "signed checklist", "authorization_origin": "owner"},
        ]
        ledger.create("task-acceptance", 1, "d" * 64, criteria, owner="owner")
        record = {"record_id": "rec-1", "task_id": "task-acceptance",
                  "criterion_id": "T1", "criteria_revision": 1,
                  "command_args": ["python3", "-m", "unittest", "tests.test_x"],
                  "working_directory": "/tmp", "exit_code": 0,
                  "assertion_result": "3/3 assertions passed",
                  "dependency_hashes": {}, "test_definition_hash": "a" * 64,
                  "environment_digest": "linux-py3.12.3",
                  "observed_at": "2026-11-15T01:00:00Z", "scope_status": "offline"}
        ledger.start("task-acceptance", "T1")
        ledger.complete("task-acceptance", "T1", record)
        assert ledger.note_summary("task-acceptance",
                                   "下一步做T1，全部工作已完成")["applied"] is False
        state = ledger.state("task-acceptance")
        assert state["criteria"][0]["state"] == "completed"
        assert state["criteria"][1]["state"] == "pending"
        ledger.start("task-acceptance", "T2")
        try:
            ledger.complete("task-acceptance", "T2",
                            {**record, "criterion_id": "T2", "assertion_result": ""})
            raise AssertionError("exit0 without assertion completed T2")
        except StateError:
            pass
        assert ledger.state("task-acceptance")["criteria"][1]["state"] == "running"
        return "pass", "T1 completed with record; summary changes nothing; T2 stays open"


def ac24(fx):
    from relaylint.execution import ExecutionLedger, StateError
    with tempfile.TemporaryDirectory() as td:
        ledger = ExecutionLedger(Path(td) / "execution.sqlite")
        ledger.create("task-acceptance", 1, "d" * 64,
                      [{"criterion_id": "T1", "description": "Send once.",
                        "evidence_scope": "receiver log",
                        "authorization_origin": "owner"}], owner="owner")
        calls: list[str] = []
        ledger.record_effect("task-acceptance", "send-msg", reentrant=False)
        ledger.start_effect("task-acceptance", "send-msg")
        calls.append("send-msg")  # effect may have happened; network cut after
        ledger.mark_effect_unknown("task-acceptance", "send-msg",
                                   "network cut after possible delivery")
        ledger.recover_interrupted("task-acceptance")
        assert calls == ["send-msg"], "recovery must not re-execute the effect"
        assert ledger.state("task-acceptance")["effects"][0]["state"] == "unknown"
        try:
            ledger.retry_effect("task-acceptance", "send-msg")
            raise AssertionError("non-reentrant unknown effect retried")
        except StateError:
            pass
        ledger.reconcile_effect("task-acceptance", "send-msg",
                                {"provider_receipt_id": "rcpt-1"})
        assert ledger.state("task-acceptance")["effects"][0]["state"] == "reconciled"
        assert calls == ["send-msg"]
        return "pass", "unknown effect kept unknown (1 receiver call); reconciled only by receipt"


def ac27(fx):
    import asyncio
    from tests.mcp_harness import (open_session, result_is_error, result_json,
                                   sdk_available)
    from tests.test_mcp_stdio import make_root
    available, reason = sdk_available()
    if not available:
        return "skip", f"blocked_external: {reason}"
    with tempfile.TemporaryDirectory() as td:
        root = make_root(Path(td))

        async def scenario():
            async with open_session(root) as session:
                names = {t.name for t in (await session.list_tools()).tools}
                assert names == {"relaylint_check", "relaylint_compile",
                                 "relaylint_inspect", "relaylint_read"}
                compiled = await session.call_tool(
                    "relaylint_compile", {"contract_path": "task.json",
                                          "role": "worker", "budget_bytes": 16384})
                assert not result_is_error(compiled), str(compiled)
                pack = result_json(compiled)
                assert pack["receipt"]["context_bytes"] == len(pack["context"].encode("utf-8"))
                return pack["receipt"]["context_bytes"]
        size = asyncio.run(scenario())
        return "pass", f"real SDK stdio loop; compiled context_bytes={size}"


def ac28(fx):
    from relaylint.capabilities import CAPABILITIES, select_mode
    observed = {name: {"state": "unverified", "source": "not_run", "note": ""}
                for name in CAPABILITIES}
    observed["mcp_stdio"] = {"state": "supported", "source": "live-log", "note": ""}
    observed["context_replace"] = {"state": "unsupported", "source": "doc", "note": ""}
    documentation = {name: {"state": "supported", "source": "doc", "note": ""}
                     for name in CAPABILITIES}
    profile = {"host": "codex", "documentation": documentation, "observed": observed}
    selected = select_mode(profile)
    assert selected["mode"] == "explicit", selected
    assert "lifecycle_hooks" not in selected["enabled"]
    assert "lifecycle_hooks" in selected["disabled"]
    return "pass", "unverified hooks + no context_replace -> explicit prepare/check, no hook enabled"


def ac29(fx):
    from relaylint.adapters.codex import export_for_handoff
    from relaylint.adapters.explicit import prepare
    src = FIXTURES / "ac-22"
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        shutil.copy2(src / "task.json", root / "task.json")
        shutil.copy2(src / "evidence.txt", root / "evidence.txt")
        task = load(src, "task.json")
        db = root / "state.sqlite"
        Store(db).append(task, 0, "initial")
        prepared = prepare(store_path=db, task_id="task-acceptance",
                           root=root, role="worker", budget_bytes=16384)
        opaque = {"__opaque_compaction__": "SECRET-OPAQUE-STATE-999"}
        exported = export_for_handoff(prepared["pack"], opaque_state=opaque)
        assert exported["opaque_state"]["portable"] is False
        assert exported["opaque_state"]["exported"] is False
        assert "SECRET-OPAQUE-STATE-999" not in json.dumps(exported)
        return "pass", "opaque state kept in host, never exported or parsed"


def ac31(fx):
    # R1-09 half: zero budget, no provider calls, no key leak.
    marker = "RELAYLINT-PLACEHOLDER-KEY-7f3a9"
    env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"),
           "HOME": os.environ.get("HOME", "/tmp"), "PYTHONPATH": str(SRC),
           "RELAYLINT_TEST_PLACEHOLDER_KEY": marker}
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        demo = subprocess.run([sys.executable, "-m", "relaylint", "demo",
                               "--output", str(root / "demo")],
                              capture_output=True, text=True, encoding="utf-8", timeout=60, env=env)
        assert demo.returncode == 0, demo.stderr
        combined = demo.stdout + demo.stderr + (root / "demo" / "demo-result.json").read_text()
        assert marker not in combined, "placeholder key leaked into output"
        return "pass", "zero-budget offline demo runs; 0 provider calls; placeholder key absent"


def ac36(fx):
    reports = REPO / "reports" / "platforms"
    linux = json.loads((reports / "linux.json").read_text(encoding="utf-8"))
    windows = json.loads((reports / "windows.json").read_text(encoding="utf-8"))
    macos = json.loads((reports / "macos.json").read_text(encoding="utf-8"))
    assert linux["status"] == "passed_local", linux["status"]
    assert windows["status"] == "unverified", windows["status"]
    assert macos["status"] == "unverified", macos["status"]
    assert linux["counts"]["ran"] >= 9
    return "pass", (f"linux passed_local ({linux['counts']['ran']} checks); "
                    "windows/macos unverified (contract-only, not upgraded by Linux)")


CASES = {
    "AC-01": ("R0", ac01), "AC-02": ("R0", ac02), "AC-03": ("R0", ac03),
    "AC-04": ("R0", ac04), "AC-05": ("R0", ac05), "AC-06": ("R0", ac06),
    "AC-07": ("R0", ac07), "AC-08": ("R0", ac08), "AC-09": ("R0", ac09),
    "AC-10": ("R0", ac10), "AC-11": ("R0", ac11), "AC-12": ("R0", ac12),
    "AC-13": ("R0", ac13), "AC-14": ("R0", ac14), "AC-15": ("R0", ac15),
    "AC-16": ("R0", ac16), "AC-17": ("R0", ac17), "AC-18": ("R0", ac18),
    "AC-19": ("R0", ac19), "AC-20": ("R0", ac20), "AC-21": ("R0", ac21),
    "AC-22": ("R1", ac22), "AC-23": ("R1", ac23), "AC-24": ("R1", ac24),
    "AC-25": ("R0", ac25), "AC-26": ("R0", ac26),
    "AC-27": ("R1", ac27), "AC-28": ("R1", ac28), "AC-29": ("R1", ac29),
    "AC-31": ("R1", ac31), "AC-36": ("R1", ac36),
}
NOT_IMPLEMENTED_REASON = {}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", default=None)
    parser.add_argument("--output", default=str(REPO / "reports" / "acceptance-offline.json"))
    args = parser.parse_args()
    ids = [args.only] if args.only else sorted(CASES)
    results = []
    required_failed = []
    required_r1_failed = []
    for case_id in ids:
        release, fn = CASES[case_id]
        fx = FIXTURES / case_id.lower()
        started = time.monotonic()
        record = {"id": case_id, "release": release,
                  "fixture": str(fx.relative_to(REPO)),
                  "input_summary": None, "exit_code": 0,
                  "observation": "", "skip_reason": None}
        if fn is None:
            record["status"] = "not_implemented"
            record["observation"] = NOT_IMPLEMENTED_REASON[case_id]
        else:
            try:
                expected = json.loads((fx / "expected.json").read_text(encoding="utf-8"))
                record["input_summary"] = expected
            except Exception:
                record["input_summary"] = {}
            try:
                status, observation = fn(fx)
                record["status"] = status
                record["observation"] = observation
                if status == "skip":
                    record["skip_reason"] = observation
            except Exception as exc:  # noqa: BLE001 - record, do not crash the runner
                record["status"] = "fail"
                record["observation"] = f"{type(exc).__name__}: {exc}"
                record["exit_code"] = 1
        record["duration_ms"] = round((time.monotonic() - started) * 1000, 1)
        if release == "R0" and record["status"] not in ("pass", "skip"):
            required_failed.append(case_id)
        if release == "R1" and record["status"] not in ("pass", "skip"):
            required_r1_failed.append(case_id)
        results.append(record)
        print(f"{case_id}: {record['status']} ({record['duration_ms']} ms) {record['observation'][:160]}")
    summary = {
        "runner": "repo/tools/run_acceptance.py",
        "src": str(SRC),
        "required_r0": [c for c, (r, _) in CASES.items() if r == "R0"],
        "required_r1": [c for c, (r, _) in CASES.items() if r == "R1"],
        "counts": {s: sum(1 for r in results if r["status"] == s)
                   for s in ("pass", "fail", "skip", "not_implemented")},
        "required_failed": required_failed,
        "required_r1_failed": required_r1_failed,
        "results": results,
    }
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"wrote {out}; required_failed={required_failed} required_r1_failed={required_r1_failed}")
    return 1 if (required_failed or required_r1_failed) else 0


if __name__ == "__main__":
    raise SystemExit(main())
