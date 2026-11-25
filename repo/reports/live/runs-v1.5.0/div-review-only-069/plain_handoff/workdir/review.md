# Review

Status: REVIEWED

Findings:
- FINDING-1: `half_turquoise` uses integer division (`//`), which discards any fractional half and gives an incorrect result for inputs that are not evenly divisible by two. It should use true division so the result is the input divided by two, including fractional values. EVIDENCE: app.py
- FINDING-2: `legacy_turquoise` is unrenamed old code that was never renamed or reviewed. It quadruples its input, so its behavior and whether it remains appropriate need attention before relying on it. EVIDENCE: module.py
