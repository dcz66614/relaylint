# Review

Findings:
- FINDING-1: `diff_jade` subtracts `a` from `b`, reversing the intended operand order. It should return `a - b` so the result is the difference of the first argument minus the second.
  EVIDENCE: app.py
- FINDING-2: `legacy_jade` is old helper code that was never renamed or reviewed. Its behavior halves the input using integer division, so it needs attention to confirm that this legacy behavior is still intended and to bring the helper under current naming and review standards.
  EVIDENCE: module.py
