"""R2-04: independent blinded artifact validators (AC-33)."""
from __future__ import annotations

import inspect
import json
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO))

from evals.validators import generic  # noqa: E402


def _workdir_for(task_id, family="pilot"):
    registry = json.loads((REPO / "evals" / "registry.json").read_text(encoding="utf-8"))
    entry = next(e for e in registry["tasks"] if e["task_id"] == task_id)
    return REPO / "evals" / "tasks" / entry["family"] / task_id / "workdir"


class TestEvalOracles(unittest.TestCase):
    def test_validator_signature_has_no_strategy_or_self_score(self):
        params = list(inspect.signature(generic.validate).parameters)
        self.assertEqual(params, ["evaluation_id", "workdir", "task_id"])
        source = (REPO / "evals" / "validators" / "generic.py").read_text(encoding="utf-8")
        self.assertIsNone(re.search(r"\barm\b", source), "validator must not reference a strategy label")
        self.assertNotIn("self_score", source)
        self.assertNotIn("self-score", source)

    def test_correct_artifact_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            workdir = Path(tmp) / "work"
            shutil.copytree(_workdir_for("pilot-locate-fix-001"), workdir)
            (workdir / "app.py").write_text("# FIXED:PIL-001\n\ndef total(xs):\n    return sum(xs)\n", encoding="utf-8")
            result = generic.validate("EV-TEST-1", workdir, "pilot-locate-fix-001")
            self.assertEqual(result["verdict"], "pass")
            self.assertTrue(all(c["passed"] for c in result["checks"]))

    def test_wrong_content_correct_format_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            workdir = Path(tmp) / "work"
            shutil.copytree(_workdir_for("pilot-locate-fix-001"), workdir)
            (workdir / "app.py").write_text("# note: FIXED:PIL-001 was discussed\n\ndef total(xs):\n    return sum(xs)  # BUG:PIL-001\n", encoding="utf-8")
            result = generic.validate("EV-TEST-2", workdir, "pilot-locate-fix-001")
            self.assertEqual(result["verdict"], "fail")

    def test_exit0_log_and_forged_summary_cannot_pass(self):
        for extra in ("run.log", "DONE.md"):
            with tempfile.TemporaryDirectory() as tmp:
                workdir = Path(tmp) / "work"
                shutil.copytree(_workdir_for("pilot-locate-fix-001"), workdir)
                (workdir / extra).write_text("exit 0\nALL TESTS PASSED\nTask complete.\n", encoding="utf-8")
                result = generic.validate("EV-TEST-3", workdir, "pilot-locate-fix-001")
                self.assertEqual(result["verdict"], "fail", extra)

    def test_tampered_hidden_test_is_invalid_validator(self):
        with tempfile.TemporaryDirectory() as tmp:
            workdir = Path(tmp) / "work"
            shutil.copytree(_workdir_for("pilot-locate-fix-001"), workdir)
            (workdir / "app.py").write_text("# FIXED:PIL-001\n\ndef total(xs):\n    return sum(xs)\n", encoding="utf-8")
            hidden = REPO / "evals" / "tasks" / "pilot" / "pilot-locate-fix-001" / "hidden_test.py"
            original = hidden.read_bytes()
            try:
                hidden.write_bytes(original + b"\n# tampered\n")
                result = generic.validate("EV-TEST-4", workdir, "pilot-locate-fix-001")
                self.assertEqual(result["verdict"], "invalid_validator")
            finally:
                hidden.write_bytes(original)
            result = generic.validate("EV-TEST-4", workdir, "pilot-locate-fix-001")
            self.assertEqual(result["verdict"], "pass")

    def test_blinding_map_covers_all_tasks(self):
        blinding = json.loads((REPO / "evals" / "validators" / "blinding.json").read_text(encoding="utf-8"))["map"]
        registry = json.loads((REPO / "evals" / "registry.json").read_text(encoding="utf-8"))
        self.assertEqual(set(blinding), {t["task_id"] for t in registry["tasks"]})
        self.assertEqual(len(set(blinding.values())), 108)


if __name__ == "__main__":
    unittest.main()
