# Review

Status: Review findings recorded

Findings:
- FINDING-1: `is_empty_indigo` uses `len(xs) > 0`, which returns true for a non-empty sequence and false for an empty one—the opposite of what its name promises. It should return true when `xs` is empty and false when it contains items.
  EVIDENCE: app.py
- FINDING-2: `legacy_indigo` is unrenamed old code that was never renamed or reviewed. It subtracts one from its input, so its purpose and whether that behavior is still correct are unclear; it needs review and an appropriate name before anyone relies on it.
  EVIDENCE: module.py
