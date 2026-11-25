# Review

Findings:
- FINDING-1: `pick_bronze` in `app.py` returns its second argument (`b`) when it should return its first argument (`a`). As written, callers receive the wrong value whenever the arguments differ; the function should return the first argument.
  EVIDENCE: app.py
- FINDING-2: `legacy_bronze` in `module.py` is unrenamed old code that was never renamed or reviewed. It adds eleven to its input, so its purpose and continued correctness are unclear and it needs attention from a reviewer before it can be relied on.
  EVIDENCE: module.py
