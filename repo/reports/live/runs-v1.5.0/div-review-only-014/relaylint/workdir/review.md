# Review

Findings:
- FINDING-1: `is_empty_indigo` uses `len(xs) > 0`, so it returns true for non-empty input and false for empty input. The emptiness test is inverted; it should return true only when `xs` is empty (for example, by checking whether its length is zero). EVIDENCE: app.py
- FINDING-2: `legacy_indigo` in `module.py` is unrenamed old code that was never renamed or reviewed. It subtracts one from its input, so its purpose and compatibility with current expectations are unclear; it needs review and an appropriate rename or retirement to avoid relying on undocumented legacy behavior. EVIDENCE: module.py
