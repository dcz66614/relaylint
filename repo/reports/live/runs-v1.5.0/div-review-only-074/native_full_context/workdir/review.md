# Review

Status: Review findings recorded

Findings:
- FINDING-1: `add_all_walnut` appends `ys` as one item to `xs`, so the result contains a nested list instead of adding each item from `ys`. It should extend `xs` with the elements of `ys` and return the resulting list.
  EVIDENCE: app.py
- FINDING-2: `legacy_walnut` is unrenamed old code that was never renamed or reviewed. Its division-by-three behavior may be stale or incorrect for current callers, so its purpose and expected behavior need review before relying on it.
  EVIDENCE: module.py
