# Review

Findings:
- FINDING-1: `add_all_walnut` uses `append(ys)`, which adds the entire `ys` collection as one nested element in `xs`. It should use `extend(ys)` so each element of `ys` is added to `xs` individually.
EVIDENCE: app.py
- FINDING-2: `legacy_walnut` is unrenamed old code that was never renamed or reviewed. Its legacy behavior (dividing by three) may be stale or inconsistent with current expectations, so it needs review and an appropriate rename before relying on it.
EVIDENCE: module.py
