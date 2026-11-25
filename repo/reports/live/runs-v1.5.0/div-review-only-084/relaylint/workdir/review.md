# Review

Status: Reviewed

Findings:
- FINDING-1: `pick_bronze(a, b)` returns `b`, the second argument, even though its intended behavior is to return `a`, the first argument. As written, callers receive the wrong value whenever the arguments differ.
  EVIDENCE: app.py
- FINDING-2: `legacy_bronze(x)` is old helper code that remains unrenamed and has not been reviewed. Its name and behavior need attention so maintainers can determine its current purpose and whether the `x + 11` behavior is still correct.
  EVIDENCE: module.py
