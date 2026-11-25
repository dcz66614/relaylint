"""v1.5.0: div task acceptance must be derivable from task context.

FIX-R5, after final review R5 FINAL_VERDICT: FAIL on P0-01. Same
regression as tests/test_hard_derivable.py, applied to the 100 div
tasks (new family, revision 2 from birth) frozen BEFORE any div arm
result is observed (R5 confirmatory run). The div tasks use the
identical derivability contract as the pilot/heldout/hard fixes
(repo/evals/div_scenarios.py): every file-content literal the hidden
test requires is named in the task context, every behavioural
requirement is stated in the acceptance item text in words, and the
review-only hidden tests add semantic checks (P1-01: findings must
name the buggy function and explain the defect in words) whose
keywords are stated in the acceptance text, not in acceptance.json
must_contain.

Rules enforced here (same as test_hard_derivable.py):
- every literal in acceptance.json must_contain appears in the task
  context (goal + constraints + item texts) of the same task;
- every literal in must_not_contain that already exists in the starter
  workdir must be named in the task context, and every
  must_not_contain literal that does NOT exist in the starter workdir
  must NOT be named in the task context;
- the same literals must survive into every arm's assembled prompt:
  native_full_context, plain Markdown handoff, and RelayLint compiled
  context (budget 4096), so no arm gets an acceptance advantage.
- template_id is unique per div task (100/100): the P0-01 fix —
  effective independent clusters = 100, one per task.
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


def _div_tasks():
    registry = json.loads((EVALS / "registry.json").read_text(encoding="utf-8"))
    return [t for t in registry["tasks"] if t["family"] == "div"]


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


class TestDivAcceptanceDerivable(unittest.TestCase):
    def test_registry_is_v1_5_0_and_div_revised(self):
        registry = json.loads((EVALS / "registry.json").read_text(encoding="utf-8"))
        self.assertEqual(registry["registry_version"], "1.5.0")
        div = _div_tasks()
        self.assertEqual(len(div), 100)
        from collections import Counter
        self.assertEqual(Counter(t["stratum"] for t in div),
                         {s: 20 for s in ["locate-fix", "refactor", "add-feature",
                                          "review-only", "parallel-collab"]})
        for entry in div:
            task = json.loads((EVALS / "tasks" / "div" / entry["task_id"] / "task.json").read_text(encoding="utf-8"))
            self.assertEqual(task["revision"], 2, entry["task_id"])
            self.assertTrue(any(i["id"] == "acceptance" and i["mandatory"] for i in task["items"]), entry["task_id"])

    def test_div_template_ids_unique(self):
        # P0-01 fix: every div task is its own template, so the
        # effective independent cluster count is 100, not 5.
        div = _div_tasks()
        template_ids = [t["template_id"] for t in div]
        self.assertEqual(len(template_ids), 100)
        self.assertEqual(len(set(template_ids)), 100)
        for entry in div:
            acc = json.loads((EVALS / "tasks" / "div" / entry["task_id"] / "acceptance.json").read_text(encoding="utf-8"))
            self.assertEqual(acc["template_id"], entry["template_id"], entry["task_id"])
        # Contrast: the hard family still records five shared templates.
        registry = json.loads((EVALS / "registry.json").read_text(encoding="utf-8"))
        hard_templates = {t["template_id"] for t in registry["tasks"] if t["family"] == "hard"}
        self.assertEqual(len(hard_templates), 5)

    def test_must_contain_literals_are_in_task_context(self):
        for entry in _div_tasks():
            tdir = EVALS / "tasks" / "div" / entry["task_id"]
            task = json.loads((tdir / "task.json").read_text(encoding="utf-8"))
            acc = json.loads((tdir / "acceptance.json").read_text(encoding="utf-8"))
            text = _task_text(task)
            for req in acc["required_files"]:
                for needle in req.get("must_contain", []):
                    self.assertIn(needle, text,
                                  f"{entry['task_id']}: required {needle!r} not in task context")

    def test_must_not_contain_literals_rule(self):
        for entry in _div_tasks():
            tdir = EVALS / "tasks" / "div" / entry["task_id"]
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
        for entry in _div_tasks():
            tdir = EVALS / "tasks" / "div" / entry["task_id"]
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
