# Review

Findings:
- FINDING-1: `numbers_maple` uses `range(n)`, which stops before `n` and leaves out the endpoint. It should include `n` in the returned sequence by using an inclusive range (for example, `range(n + 1)`).
  EVIDENCE: app.py
- FINDING-2: `legacy_maple` is unrenamed old code that was never renamed or reviewed. It negates its input, so callers expecting the original value could get a surprising result; review its intended behavior and update or clearly identify it before relying on it.
  EVIDENCE: module.py
