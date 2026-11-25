# Review

Status: Review findings recorded

Findings:
- FINDING-1: `half_turquoise` uses integer division (`//`), which discards any fractional half. It should use true division so the result is the actual half of the input, including fractional results when needed.
  EVIDENCE: app.py
- FINDING-2: `legacy_turquoise` is unrenamed legacy code that was never renamed or reviewed. Its behavior of quadrupling the input needs attention so its intended purpose and correctness can be checked, and the helper can be brought into the current naming and review conventions.
  EVIDENCE: module.py
