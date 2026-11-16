"""Import demo (R1-08): import the two sample files and print the result.

Run from repo/:
    PYTHONPATH=src python3 examples/import/run_import.py
"""
from __future__ import annotations

import json
from pathlib import Path

from relaylint.adapters.jsonl import import_jsonl
from relaylint.adapters.markdown import import_markdown

ROOT = Path(__file__).resolve().parent


def main():
    for name, importer in (("sample.md", import_markdown),
                           ("sample.jsonl", import_jsonl)):
        result = importer((ROOT / name).read_text(encoding="utf-8"))
        task = result["task"] or {}
        print(json.dumps({
            "file": name, "status": result["status"],
            "task_id": task.get("task_id"),
            "items": [i["id"] for i in task.get("items", [])],
            "provenance": result["provenance"],
            "loss_report": result["loss_report"],
        }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
