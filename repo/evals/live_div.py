"""FIX-R5 confirmatory div runner (preregistration v1.5.0).

Runs 100 div tasks x 3 arms (native_full_context, plain_handoff,
relaylint) = 300 runs, one fresh `codex exec` per run. The receiving
session gets ONLY the arm's context artifact as its prompt (plus an
identical short work instruction): that artifact IS the handoff
(1 handoff per run). Div tasks are revision 2 from birth (registry v1.5.0):
acceptance is derivable from task context, same method as the v1.2.0
pilot fix; hidden tests additionally import the model's code and run it.
The div pool replaces the hard pool (R5 P0-01: hard was 5 templates x 20
copies); the v1.4.0 hard 300 rows are retained as a 5-template
parameterised experiment and are never merged with div rows.

Token guard: cumulative tokens (own calls only, probe included) are
tracked in repo/reports/live/token-ledger-v1.5.0.json. No new run starts
once total + 15,000 (minimum observed call cost) would exceed the
7,500,000 cap. Cost is always unknown (no price snapshot for
gpt-6-luna): never 0.

Success is decided ONLY by the blinded validator
(evals/validators/generic.py) on the final workdir. Model self-report
never counts. Resume-safe: completed rows in pilot-v1.5.0.jsonl are
skipped, so a re-invocation after an interruption continues where the
previous run stopped.

v1.5.0 paths are separate from the v1.2.0 pilot archive
(reports/live/runs-v1.2.0/, pilot-v1.2.0.jsonl, token-ledger-v1.2.0.json),
the v1.3.0 heldout archive (reports/live/runs-v1.3.0/,
pilot-v1.3.0.jsonl, token-ledger-v1.3.0.json) and the v1.4.0 hard archive
(reports/live/runs-v1.5.0/, pilot-v1.5.0.jsonl, token-ledger-v1.5.0.json):
old results are never overwritten or merged with new ones.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
EVALS = REPO / "evals"
LIVE = REPO / "reports" / "live"
RUNS = LIVE / "runs-v1.5.0"
LEDGER_PATH = LIVE / "token-ledger-v1.5.0.json"
PILOT_PATH = LIVE / "pilot-v1.5.0.jsonl"

sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO))

from evals.baselines import native_full_context, plain_handoff, relaylint_arm  # noqa: E402
from evals.validators.generic import validate  # noqa: E402

MODEL = "gpt-6-luna"
CODEX_BIN = "/home/hatch/workspace/codex-bin/codex"  # v1.1.1: system codex lacks colocated code-mode host
ROLE = "worker"
BUDGET = 4096
TIMEOUT = 600
TOKEN_CAP = 7_500_000
MIN_CALL_COST = 15_000  # minimum observed single-call cost; guard margin
TASKS = sorted(p.name for p in (EVALS / "tasks" / "div").iterdir())
ARMS = ["native_full_context", "plain_handoff", "relaylint"]
TOKEN_RE = re.compile(r"tokens used\s*\n\s*([\d,]+)")

WRAPPER = ("Work in the current directory only. Complete the task in the "
           "context below by editing files in this directory. Do not modify "
           "files outside this directory. Do not write explanations or "
           "summaries; just do the work and stop.")


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def load_ledger() -> dict:
    if LEDGER_PATH.exists():
        return json.loads(LEDGER_PATH.read_text(encoding="utf-8"))
    return {"cap_tokens": TOKEN_CAP, "cap_usd": None, "total_tokens": 0,
            "total_tokens_estimated": 0, "calls": []}


def save_ledger(ledger: dict) -> None:
    LEDGER_PATH.write_text(json.dumps(ledger, indent=2) + "\n", encoding="utf-8")


def record_call(ledger: dict, label: str, tokens, estimated: bool) -> None:
    counted = tokens if tokens is not None else 20_000
    ledger["total_tokens"] += counted
    if estimated:
        ledger["total_tokens_estimated"] += counted
    ledger["calls"].append({"label": label, "tokens": tokens,
                            "tokens_counted": counted, "estimated": estimated,
                            "at": utcnow()})
    save_ledger(ledger)


def build_prompt(arm: str, task: dict, workdir: Path) -> str:
    if arm == "native_full_context":
        ctx = native_full_context.assemble_full_context(task, ROLE, BUDGET)["context"]
    elif arm == "plain_handoff":
        ctx = plain_handoff.run(task, ROLE, BUDGET)["context"]
    else:
        ctx = relaylint_arm.run(task, ROLE, BUDGET, workdir)["context"]
    return WRAPPER + "\n\n--- CONTEXT ---\n\n" + ctx


def run_codex(prompt: str, cwd: Path):
    """One codex exec call. Returns (exit_code, stdout, stderr, seconds)."""
    cmd = [CODEX_BIN, "exec", "--skip-git-repo-check", "--approve-for-me",
           "-m", MODEL, "-c", "model_reasoning_effort=low", prompt]
    t0 = time.monotonic()
    try:
        proc = subprocess.run(cmd, cwd=str(cwd), stdin=subprocess.DEVNULL,
                              capture_output=True, text=True, encoding="utf-8", timeout=TIMEOUT)
        return proc.returncode, proc.stdout, proc.stderr, time.monotonic() - t0
    except subprocess.TimeoutExpired as exc:
        return None, exc.stdout or "", exc.stderr or "", time.monotonic() - t0


def parse_tokens(text: str):
    m = TOKEN_RE.search(text)
    return int(m.group(1).replace(",", "")) if m else None


def main() -> int:
    ledger = load_ledger()
    done = set()
    if PILOT_PATH.exists():
        for line in PILOT_PATH.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            if row.get("source_label") == "live" and row.get("status") in (
                    "completed", "failed_timeout", "failed_transport"):
                done.add((row["task_id"], row["arm"]))
    rows = []
    stopped_by_guard = False
    for task_id in TASKS:
        tdir = EVALS / "tasks" / "div" / task_id
        task = json.loads((tdir / "task.json").read_text(encoding="utf-8"))
        for arm in ARMS:
            if (task_id, arm) in done:
                print(f"SKIP (already live): {task_id} {arm}", flush=True)
                continue
            if ledger["total_tokens"] + MIN_CALL_COST > TOKEN_CAP:
                print(f"GUARD STOP: total={ledger['total_tokens']} + "
                      f"{MIN_CALL_COST} > cap={TOKEN_CAP}; no new run.",
                      flush=True)
                stopped_by_guard = True
                break
            run_dir = RUNS / task_id / arm
            workdir = run_dir / "workdir"
            run_dir.mkdir(parents=True, exist_ok=True)
            if workdir.exists():
                shutil.rmtree(workdir)
            shutil.copytree(tdir / "workdir", workdir)
            prompt = build_prompt(arm, task, workdir)
            (run_dir / "prompt.txt").write_text(prompt, encoding="utf-8")
            started = utcnow()
            t0 = time.monotonic()
            exit_code, stdout, stderr, seconds = run_codex(prompt, workdir)
            # Retry once, only on transient transport failure: nonzero exit
            # (or timeout) with no token line, i.e. the model never completed.
            attempts = 1
            tokens = parse_tokens(stdout + "\n" + stderr)
            if exit_code != 0 and tokens is None and ledger["total_tokens"] + MIN_CALL_COST <= TOKEN_CAP:
                print(f"RETRY (transport, no tokens): {task_id} {arm}",
                      flush=True)
                attempts = 2
                exit_code, stdout, stderr, seconds = run_codex(prompt, workdir)
                tokens = parse_tokens(stdout + "\n" + stderr)
            finished = utcnow()
            (run_dir / "stdout.txt").write_text(stdout, encoding="utf-8")
            (run_dir / "stderr.txt").write_text(stderr, encoding="utf-8")
            estimated = tokens is None
            record_call(ledger, f"live-{task_id}-{arm}", tokens, estimated)
            if exit_code is None:
                status = "failed_timeout"
            elif exit_code == 0:
                status = "completed"
            else:
                status = "failed_transport" if tokens is None else "completed"
            verdict = validate(f"live-{task_id}-{arm}", workdir, task_id)
            (run_dir / "verdict.json").write_text(
                json.dumps(verdict, indent=2) + "\n", encoding="utf-8")
            success = 1 if verdict.get("verdict") == "pass" else 0
            latency_ms = int(round(seconds * 1000))
            row = {"run_id": f"live-{task_id}-{arm}", "task_id": task_id,
                   "task_family": "div", "arm": arm, "status": status,
                   "result": {"success": success, "observable_cost_usd": None,
                              "latency_ms": latency_ms,
                              "tokens_used": tokens,
                              "tokens_estimated": estimated,
                              "exit_code": exit_code,
                              "attempts": attempts,
                              "validator_verdict": verdict.get("verdict")},
                   "source_label": "live",
                   "run_dir": f"repo/reports/live/runs-v1.5.0/{task_id}/{arm}",
                   "model": MODEL, "codex_binary": CODEX_BIN, "started_at": started,
                   "finished_at": finished}
            (run_dir / "run.json").write_text(
                json.dumps(row, indent=2) + "\n", encoding="utf-8")
            rows.append(row)
            with open(PILOT_PATH, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")
            print(f"DONE {task_id} {arm}: status={status} "
                  f"success={success} tokens={tokens} "
                  f"total={ledger['total_tokens']} "
                  f"latency_ms={latency_ms}", flush=True)
        if stopped_by_guard:
            break
    attempted = len(rows)
    print(f"DIV SUMMARY: attempted_this_run={attempted} "
          f"total_tokens={ledger['total_tokens']} "
          f"guard_stopped={stopped_by_guard}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
