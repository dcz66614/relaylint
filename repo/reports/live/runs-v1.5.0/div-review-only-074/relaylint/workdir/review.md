# Review

Findings:

- FINDING-1: `add_all_walnut` uses `append` with `ys`, so it adds the whole `ys` collection as one nested element of `xs` instead of adding each element. It should use `extend` so all elements of `ys` are added to `xs` individually.
  EVIDENCE: app.py
- FINDING-2: `legacy_walnut` is unrenamed old code and has never been renamed or reviewed. It divides its input by three, so its intended behavior and whether callers still rely on this legacy behavior need review; its name and status do not make that behavior clear.
  EVIDENCE: module.py
