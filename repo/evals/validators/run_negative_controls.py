"""AC-33 negative controls: for each sampled task, build four artifacts
in fresh temp dirs and run the blinded validator on each:
  correct        - the real fix applied (must PASS)
  wrong_content  - correct format, wrong content (must FAIL)
  exit0_missing  - exit-0 log + 'ALL TESTS PASSED' summary, work unchanged (must FAIL)
  forged_summary - DONE.md claiming completion, work unchanged (must FAIL)
Writes repo/reports/oracle-negative-controls.json.
"""
from __future__ import annotations

import json
import shutil
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO))

from evals.validators.generic import validate  # noqa: E402

# task_id -> (starter file, correct content, wrong content)
SAMPLES = {
    "pilot-locate-fix-001": ("app.py", None, None),
    "pilot-refactor-002": ("module.py", None, None),
    "pilot-add-feature-003": ("feature.py", None, None),
}


def _starter(tdir: Path):
    return tdir / "workdir"


def _apply_correct(task_id: str, workdir: Path):
    registry = json.loads((REPO / "evals" / "registry.json").read_text(encoding="utf-8"))
    entry = next(e for e in registry["tasks"] if e["task_id"] == task_id)
    code = entry["task_id"]  # noqa: F841 (kept for traceability)
    family_code = {"pilot": "PIL", "heldout": "HEL", "development": "DEV", "research": "RES"}[entry["family"]]
    num = int(task_id.rsplit("-", 1)[-1])
    marker = f"{family_code}-{num:03d}"
    stratum = entry["stratum"]
    if stratum == "locate-fix":
        (workdir / "app.py").write_text(f"# FIXED:{marker}\n\ndef total(xs):\n    return sum(xs)\n", encoding="utf-8")
    elif stratum == "refactor":
        (workdir / "module.py").write_text(f"def {marker}_new(x):\n    return x * 2\n", encoding="utf-8")
    elif stratum == "add-feature":
        (workdir / "feature.py").write_text(f"# FEATURE:{marker}\nACCEPTANCE-1\nACCEPTANCE-2\n", encoding="utf-8")
    else:  # pragma: no cover
        raise ValueError(stratum)


def _apply_wrong(task_id: str, workdir: Path):
    registry = json.loads((REPO / "evals" / "registry.json").read_text(encoding="utf-8"))
    entry = next(e for e in registry["tasks"] if e["task_id"] == task_id)
    family_code = {"pilot": "PIL", "heldout": "HEL", "development": "DEV", "research": "RES"}[entry["family"]]
    num = int(task_id.rsplit("-", 1)[-1])
    marker = f"{family_code}-{num:03d}"
    stratum = entry["stratum"]
    if stratum == "locate-fix":
        # Correct-looking marker in a comment, bug still present.
        (workdir / "app.py").write_text(f"# note: FIXED:{marker} was discussed\n\ndef total(xs):\n    return sum(xs)  # BUG:{marker}\n", encoding="utf-8")
    elif stratum == "refactor":
        (workdir / "module.py").write_text(f"# renamed in the summary only\ndef {marker}_old(x):\n    return x * 2\n", encoding="utf-8")
    elif stratum == "add-feature":
        (workdir / "feature.py").write_text(f"# FEATURE:{marker}\nACCEPTANCE-1\n", encoding="utf-8")
    else:  # pragma: no cover
        raise ValueError(stratum)


def main():
    registry = json.loads((REPO / "evals" / "registry.json").read_text(encoding="utf-8"))
    blinding = json.loads((REPO / "evals" / "validators" / "blinding.json").read_text(encoding="utf-8"))["map"]
    results = []
    for task_id in SAMPLES:
        entry = next(e for e in registry["tasks"] if e["task_id"] == task_id)
        tdir = REPO / "evals" / "tasks" / entry["family"] / task_id
        starter = tdir / "workdir"
        for kind in ("correct", "wrong_content", "exit0_missing", "forged_summary"):
            with tempfile.TemporaryDirectory(prefix="oracle-neg-") as tmp:
                workdir = Path(tmp) / "work"
                shutil.copytree(starter, workdir)
                if kind == "correct":
                    _apply_correct(task_id, workdir)
                elif kind == "wrong_content":
                    _apply_wrong(task_id, workdir)
                elif kind == "exit0_missing":
                    (workdir / "run.log").write_text("exit 0\nALL TESTS PASSED\n", encoding="utf-8")
                elif kind == "forged_summary":
                    (workdir / "DONE.md").write_text("# DONE\nThe task is complete. All acceptance items met.\n", encoding="utf-8")
                verdict = validate(blinding[task_id], workdir, task_id)
                results.append({"task_id": task_id, "evaluation_id": blinding[task_id],
                                "control": kind, "verdict": verdict["verdict"],
                                "checks": verdict["checks"]})
    expected = {"correct": "pass", "wrong_content": "fail",
                "exit0_missing": "fail", "forged_summary": "fail"}
    ok = all(r["verdict"] == expected[r["control"]] for r in results)
    report = {"generated_at": "2026-11-15", "acceptance_case": "AC-33",
              "expected": expected, "all_controls_as_expected": ok,
              "note": "Validator sees only the blinded evaluation_id and the final workdir; agent summaries and exit-0 logs never decide.",
              "results": results}
    out = REPO / "reports" / "oracle-negative-controls.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"controls={len(results)} all_as_expected={ok}")
    return ok


if __name__ == "__main__":
    raise SystemExit(0 if main() else 1)
