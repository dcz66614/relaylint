"""Independent blinded artifact validator.

The validator consumes ONLY: a blinded evaluation_id, the final workdir,
and the frozen acceptance.json + hidden_test.py of the task it belongs
to. It never receives a strategy label, an agent's own score, or any
summary text produced by the agent under test. A completion summary,
a pretty report, or an exit-0 log cannot produce a pass on their own:
the frozen hidden test and the file-content checks decide.

Validator integrity: the hidden test hash is checked against
repo/evals/registry.json before it runs. A modified hidden test makes
the verdict "invalid_validator" (a failure, never a pass).
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
EVALS = REPO / "evals"


def _sha(path: Path) -> str:
    # CRLF-tolerant: a Windows checkout converts LF to CRLF, while the
    # registry records LF hashes; normalize line endings before hashing
    # (CI run #6, Windows: validate() returned invalid_validator for all
    # 12 pilot tasks, failing all 3 replay tests). A real content change
    # still changes the normalized hash.
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def _registry_entry(task_id: str) -> dict:
    registry = json.loads((EVALS / "registry.json").read_text(encoding="utf-8"))
    for entry in registry["tasks"]:
        if entry["task_id"] == task_id:
            return entry
    raise ValueError(f"unknown task_id in registry: {task_id}")


def validate(evaluation_id: str, workdir: Path, task_id: str) -> dict:
    """Validate one final workdir. No strategy identity is accepted here."""
    workdir = Path(workdir)
    entry = _registry_entry(task_id)
    tdir = EVALS / "tasks" / entry["family"] / task_id
    acceptance = json.loads((tdir / "acceptance.json").read_text(encoding="utf-8"))
    hidden_path = tdir / "hidden_test.py"
    checks = []
    verdict = "pass"

    if _sha(hidden_path) != entry["hidden_test_sha256"]:
        return {"evaluation_id": evaluation_id, "task_id": task_id,
                "verdict": "invalid_validator",
                "checks": [{"name": "hidden_test_hash", "passed": False,
                            "detail": "hidden test hash mismatch vs registry; validator refused to run"}],
                "validator_sha256": _sha(Path(__file__)),
                "hidden_test_sha256": _sha(hidden_path)}
    if _sha(tdir / "acceptance.json") != entry["acceptance_sha256"]:
        return {"evaluation_id": evaluation_id, "task_id": task_id,
                "verdict": "invalid_validator",
                "checks": [{"name": "acceptance_hash", "passed": False,
                            "detail": "acceptance hash mismatch vs registry"}],
                "validator_sha256": _sha(Path(__file__)),
                "hidden_test_sha256": _sha(hidden_path)}

    for req in acceptance["required_files"]:
        fpath = workdir / req["path"]
        if not fpath.is_file():
            checks.append({"name": f"file:{req['path']}", "passed": False, "detail": "missing file"})
            verdict = "fail"
            continue
        text = fpath.read_text(encoding="utf-8")
        ok = True
        for needle in req.get("must_contain", []):
            if needle not in text:
                checks.append({"name": f"contains:{req['path']}:{needle}", "passed": False,
                               "detail": "required content missing"})
                ok = False
        for needle in req.get("must_not_contain", []):
            if needle in text:
                checks.append({"name": f"absent:{req['path']}:{needle}", "passed": False,
                               "detail": "forbidden content present"})
                ok = False
        if ok:
            checks.append({"name": f"file:{req['path']}", "passed": True, "detail": "content checks passed"})
        else:
            verdict = "fail"

    # hidden_test.py only defines check(workdir); always invoke it via the
    # driver. A bare `python hidden_test.py` exits 0 without checking
    # anything and must never count as a pass.
    driver = subprocess.run(
        [sys.executable, "-c",
         f"import sys; sys.path.insert(0, {str(tdir)!r}); "
         f"import hidden_test; hidden_test.check({str(workdir)!r}); print('hidden_test:pass')"],
        capture_output=True, text=True, encoding="utf-8", timeout=60)
    hidden_passed = driver.returncode == 0 and "hidden_test:pass" in driver.stdout
    detail = "hidden test passed" if hidden_passed else (
        (driver.stderr or driver.stdout).strip().splitlines()[-1]
        if (driver.stderr or driver.stdout).strip() else "hidden test failed")
    checks.append({"name": "hidden_test", "passed": hidden_passed, "detail": detail})
    if not hidden_passed:
        verdict = "fail"

    return {"evaluation_id": evaluation_id, "task_id": task_id, "verdict": verdict,
            "checks": checks, "validator_sha256": _sha(Path(__file__)),
            "hidden_test_sha256": _sha(hidden_path)}
