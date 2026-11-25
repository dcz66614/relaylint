# Review

Status: REVIEW

Findings:
- FINDING-1: `compute_denim` uses `y` in its calculation, so it returns twice the second argument and ignores `x`. It should calculate from the intended input `x` instead.
  EVIDENCE: app.py
- FINDING-2: `legacy_denim` is unrenamed old code that was never renamed or reviewed. Its subtraction of nine may preserve outdated behavior, so it needs attention and review before anyone relies on it.
  EVIDENCE: module.py
