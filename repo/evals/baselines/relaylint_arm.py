"""RelayLint arm: the real core compile_context path (offline, deterministic)."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from relaylint.core import compile_context  # noqa: E402

from . import result_contract, same_start_conditions  # noqa: E402


def run(task, role, budget_bytes, workdir: Path | None = None):
    same_start_conditions(task, role, budget_bytes)
    root = workdir or Path(".")
    pack = compile_context(task, root, role, budget_bytes)
    return result_contract("relaylint", task["task_id"], "ok", pack["context"],
                           "relaylint_compile_context",
                           error=None) | {"pack_sha256": pack["pack_sha256"],
                                          "snapshot_sha256": pack["snapshot_sha256"],
                                          "budget_scope": pack["budget_scope"]}
