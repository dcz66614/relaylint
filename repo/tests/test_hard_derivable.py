"""R4 (v1.4.0): hard task acceptance must be derivable from task context.

Same regression as tests/test_heldout_derivable.py, extended to the 100
hard tasks (new family, revision 2 from birth) frozen BEFORE any hard
arm result is observed (R4 confirmatory run, option C: harder task
pool). The v1.1.1 live pilot proved revision-1 acceptance is not
derivable: acceptance.json demanded literal markers that never appeared
in task.json, so the result measured marker-guessing, not context
quality. The hard tasks use the identical derivability contract as the
pilot/heldout fixes (repo/evals/generate_tasks.py HARD_ACCEPTANCE_TEXT);
hidden_test.py adds behavioural checks (it imports the model's code and
runs it), but every file-content literal the hidden test requires is
still named in the task context, and every behavioural requirement is
stated in the acceptance item text in words.

Rules enforced here (see evals/generate_tasks.py HARD_ACCEPTANCE_TEXT):
- every literal in acceptance.json must_contain appears in the task
  context (goal + constraints + item texts) of the same task;
- every literal in must_not_contain that already exists in the starter
  workdir must be named in the task context (the model has to remove or
  rename it), and every must_not_contain literal that does NOT exist in
  the starter workdir must NOT be named in the task context (never prime
  a forbidden token the model could otherwise echo into the file);
- the same literals must survive into every arm's assembled prompt:
  native_full_context, plain Markdown handoff, and RelayLint compiled
  context (budget 4096), so no arm gets an acceptance advantage.
"""
from __future__ import annotations

import json
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
EVALS = REPO / "evals"

import sys
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO))

from evals.baselines import native_full_context, plain_handoff, relaylint_arm  # noqa: E402

ROLE = "worker"
BUDGET = 4096


def _hard_tasks():
    registry = json.loads((EVALS / "registry.json").read_text(encoding="utf-8"))
    return [t for t in registry["tasks"] if t["family"] == "hard"]


def _task_text(task: dict) -> str:
    parts = [task["goal"]] + list(task.get("constraints", []))
    parts += [item["text"] for item in task["items"]]
    return "\n".join(parts)


def _starter_text(tdir: Path) -> str:
    out = []
    for path in sorted((tdir / "workdir").rglob("*")):
        if path.is_file():
            out.append(path.read_text(encoding="utf-8", errors="replace"))
    return "\n".join(out)


class TestHardAcceptanceDerivable(unittest.TestCase):
    def test_registry_is_v1_5_0_and_hard_revised(self):
        registry = json.loads((EVALS / "registry.json").read_text(encoding="utf-8"))
        self.assertEqual(registry["registry_version"], "1.5.0")
        hard = _hard_tasks()
        self.assertEqual(len(hard), 100)
        from collections import Counter
        self.assertEqual(Counter(t["stratum"] for t in hard),
                         {s: 20 for s in ["locate-fix", "refactor", "add-feature",
                                          "review-only", "parallel-collab"]})
        for entry in hard:
            task = json.loads((EVALS / "tasks" / "hard" / entry["task_id"] / "task.json").read_text(encoding="utf-8"))
            self.assertEqual(task["revision"], 2, entry["task_id"])
            self.assertTrue(any(i["id"] == "acceptance" and i["mandatory"] for i in task["items"]), entry["task_id"])

    def test_must_contain_literals_are_in_task_context(self):
        for entry in _hard_tasks():
            tdir = EVALS / "tasks" / "hard" / entry["task_id"]
            task = json.loads((tdir / "task.json").read_text(encoding="utf-8"))
            acc = json.loads((tdir / "acceptance.json").read_text(encoding="utf-8"))
            text = _task_text(task)
            for req in acc["required_files"]:
                for needle in req.get("must_contain", []):
                    self.assertIn(needle, text,
                                  f"{entry['task_id']}: required {needle!r} not in task context")

    def test_must_not_contain_literals_rule(self):
        for entry in _hard_tasks():
            tdir = EVALS / "tasks" / "hard" / entry["task_id"]
            task = json.loads((tdir / "task.json").read_text(encoding="utf-8"))
            acc = json.loads((tdir / "acceptance.json").read_text(encoding="utf-8"))
            text = _task_text(task)
            starter = _starter_text(tdir)
            for req in acc["required_files"]:
                for needle in req.get("must_not_contain", []):
                    if needle in starter:
                        self.assertIn(needle, text,
                                      f"{entry['task_id']}: forbidden {needle!r} exists in starter "
                                      f"but is never named in task context")
                    else:
                        self.assertNotIn(needle, text,
                                         f"{entry['task_id']}: forbidden {needle!r} is primed "
                                         f"in task context though it is absent from the starter")

    def test_must_contain_literals_survive_into_every_arm_prompt(self):
        for entry in _hard_tasks():
            tdir = EVALS / "tasks" / "hard" / entry["task_id"]
            task = json.loads((tdir / "task.json").read_text(encoding="utf-8"))
            acc = json.loads((tdir / "acceptance.json").read_text(encoding="utf-8"))
            needles = [n for req in acc["required_files"] for n in req.get("must_contain", [])]
            contexts = {
                "native_full_context": native_full_context.assemble_full_context(task, ROLE, BUDGET)["context"],
                "plain_handoff": plain_handoff.run(task, ROLE, BUDGET)["context"],
                "relaylint": relaylint_arm.run(task, ROLE, BUDGET, tdir / "workdir")["context"],
            }
            for arm, ctx in contexts.items():
                for needle in needles:
                    self.assertIn(needle, ctx,
                                  f"{entry['task_id']} {arm}: required {needle!r} missing from prompt")


if __name__ == "__main__":
    unittest.main()
