# Review

Status: REVIEWED

Findings:
- FINDING-1: `half_turquoise` uses integer division (`//`), which discards any fractional half and gives the wrong result for values that are not evenly divisible by two. It should use true division so the result is the input divided by 2, including fractional values. EVIDENCE: app.py
- FINDING-2: `legacy_turquoise` is unrenamed old code that was never renamed or reviewed, and it quadruples its input. Its behavior and ongoing use need attention so the legacy helper can be assessed and handled deliberately. EVIDENCE: module.py
