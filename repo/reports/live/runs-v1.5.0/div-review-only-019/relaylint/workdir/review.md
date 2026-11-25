# Review

Findings:
- FINDING-1: `diff_jade(a, b)` subtracts `a` from `b`, reversing the operands. It should return `a - b` so the result represents the first argument minus the second.
  EVIDENCE: app.py
- FINDING-2: `legacy_jade` is unrenamed old code that was never renamed or reviewed. Its behavior of halving the input may be stale or unintended, so it needs review before relying on it.
  EVIDENCE: module.py
