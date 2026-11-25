# Review

Status: Reviewed

Findings:
- FINDING-1: `pick_bronze(a, b)` returns `b`, the second argument, when it should return `a`, the first argument. This means callers receive the wrong value whenever the arguments differ. The function should return its first argument.
  EVIDENCE: app.py
- FINDING-2: `legacy_bronze(x)` is unrenamed old helper code that was never renamed or reviewed. Its legacy status and unclear ownership make it important to inspect and decide whether it should be updated, replaced, or removed; it currently adds eleven to its input.
  EVIDENCE: module.py
