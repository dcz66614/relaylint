"""Generate one thin validator stub per frozen task plus the blinded
evaluation_id map. Stubs only bind a task_id; all logic lives in
generic.py, so a stub cannot smuggle a strategy label or a self-score.
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent

STUB = '''"""Validator stub for {task_id}. Logic lives in generic.py."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from evals.validators.generic import validate as _validate  # noqa: E402

TASK_ID = "{task_id}"


def validate(evaluation_id, workdir):
    return _validate(evaluation_id, Path(workdir), TASK_ID)
'''


def main():
    registry = json.loads((HERE.parent / "registry.json").read_text(encoding="utf-8"))
    blinding = {}
    for i, entry in enumerate(registry["tasks"], start=1):
        ev = f"EV-{i:04d}"
        blinding[entry["task_id"]] = ev
        (HERE / f"{entry['task_id']}.py").write_text(
            STUB.format(task_id=entry["task_id"]), encoding="utf-8")
    (HERE / "blinding.json").write_text(
        json.dumps({"note": "Blinded IDs only; the validator never sees a strategy label.",
                    "map": blinding}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8")
    print(f"wrote {len(blinding)} validator stubs + blinding.json")


if __name__ == "__main__":
    main()
