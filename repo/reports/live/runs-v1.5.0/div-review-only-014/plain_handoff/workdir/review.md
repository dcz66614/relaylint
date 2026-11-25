# Review

Status: REVIEWED

Findings:
- FINDING-1: `is_empty_indigo` returns true when `xs` contains one or more items because it checks whether `len(xs) > 0`. That is the opposite of an emptiness check: it should return true only when the collection is empty, so the condition should check for a length of zero. This can cause callers to treat nonempty collections as empty and empty collections as nonempty.
  EVIDENCE: app.py
- FINDING-2: `legacy_indigo` is explicitly identified as an unrenamed old helper, and its implementation subtracts one from its input. Since this legacy code has not been renamed or reviewed, its intended behavior and compatibility with current callers are unclear; it needs review before relying on it or retaining it as part of the current interface.
  EVIDENCE: module.py
