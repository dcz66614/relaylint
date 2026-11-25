# Review

Status: Review findings recorded

Findings:
- FINDING-1: `diff_jade` in `app.py` subtracts `a` from `b`, because the operands are swapped. It should return `a - b` so the function computes the difference in the documented argument order.
  EVIDENCE: app.py
- FINDING-2: `legacy_jade` in `module.py` is old, unrenamed code that halves its input using integer division. Because it was never renamed or reviewed, its purpose and behavior may no longer match current expectations; it needs attention and review before relying on it.
  EVIDENCE: module.py
