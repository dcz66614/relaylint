"""Re-verify the 60 frozen div review-only live outputs with the CURRENT
review-only validator (FIX-R11, P1-01).

After final review R6 FINAL_VERDICT: FAIL (v1.5.0 only) on P1-01 still
open, the review-only hidden tests were rewritten to check each finding
inside its own section (per-finding segmentation + negation handling).
The 60 live outputs are FROZEN evidence (pilot-v1.5.0.jsonl,
runs-v1.5.0/); they are NOT re-run or edited here. This script replays
the new validator over the frozen workdirs and requires the result to
match the frozen verdict exactly: 51 pass / 9 fail, with no per-row
difference. Any difference means the new validator either kills a
genuinely correct output or rescues a genuinely wrong one, and must be
investigated before delivery — never silently re-counted.

Usage: python3 evals/negative_controls/reverify_review_only_live.py
Exit 0 only when all 60 rows match the frozen JSONL verdicts.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
EVALS = REPO / "evals"
LIVE = REPO / "reports" / "live"
RUNS = LIVE / "runs-v1.5.0"


def _load_hidden_test(task_id: str):
    path = EVALS / "tasks" / "div" / task_id / "hidden_test.py"
    spec = importlib.util.spec_from_file_location(f"ht_{task_id}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    # CRLF-tolerant like evals/validators/generic.py::_sha (CI run #6).
    return mod, hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def main() -> int:
    registry = json.loads((EVALS / "registry.json").read_text(encoding="utf-8"))
    reg = {t["task_id"]: t for t in registry["tasks"]}
    rows = [json.loads(line) for line in
            (LIVE / "pilot-v1.5.0.jsonl").read_text(encoding="utf-8").splitlines()
            if line.strip()]
    review_only = [r for r in rows if r["task_id"].startswith("div-review-only-")]
    mismatches = []
    counts = {"pass": 0, "fail": 0}
    for row in review_only:
        task_id, arm = row["task_id"], row["arm"]
        mod, sha = _load_hidden_test(task_id)
        if sha != reg[task_id]["hidden_test_sha256"]:
            mismatches.append(f"{task_id}: hidden_test.py hash != registry "
                              f"({sha[:12]} vs {reg[task_id]['hidden_test_sha256'][:12]})")
            continue
        workdir = RUNS / task_id / arm / "workdir"
        try:
            mod.check(str(workdir))
            new_pass = True
        except AssertionError as exc:
            new_pass = False
            reason = str(exc)
        except Exception as exc:  # noqa: BLE001 - any other error is a mismatch
            mismatches.append(f"{task_id} {arm}: validator raised "
                              f"{type(exc).__name__}: {exc}")
            continue
        counts["pass" if new_pass else "fail"] += 1
        old_pass = row["result"]["success"] == 1
        if new_pass != old_pass:
            mismatches.append(
                f"{task_id} {arm}: frozen={'PASS' if old_pass else 'FAIL'} "
                f"new={'PASS' if new_pass else 'FAIL'}"
                + ("" if new_pass else f" ({reason})"))
    print(f"reverify_review_only_live: {len(review_only)} frozen outputs, "
          f"new validator pass={counts['pass']} fail={counts['fail']}, "
          f"mismatches={len(mismatches)}", flush=True)
    for m in mismatches:
        print(f"  MISMATCH: {m}", flush=True)
    return 0 if not mismatches else 1


if __name__ == "__main__":
    raise SystemExit(main())
