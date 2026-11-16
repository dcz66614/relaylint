"""Validator stub for development-development-006. Logic lives in generic.py."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from evals.validators.generic import validate as _validate  # noqa: E402

TASK_ID = "development-development-006"


def validate(evaluation_id, workdir):
    return _validate(evaluation_id, Path(workdir), TASK_ID)
