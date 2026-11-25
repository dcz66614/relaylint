# Review

Status: Review findings recorded

Findings:
- FINDING-1: `evens_sapphire` filters for odd values (`x % 2 == 1`), so it returns the wrong elements. It should keep only even values, using a predicate such as `x % 2 == 0`.
  EVIDENCE: app.py
- FINDING-2: `legacy_sapphire` is unrenamed old code that was never renamed or reviewed, and it subtracts five from its input. Its intended behavior and whether this legacy operation is still valid need review before relying on it.
  EVIDENCE: module.py
