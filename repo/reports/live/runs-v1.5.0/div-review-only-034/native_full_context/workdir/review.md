# Review

Status: Reviewed

Findings:
- FINDING-1: `numbers_maple` uses `range(n)`, which stops before `n` and therefore omits the endpoint. It should include `n` in the returned sequence (0 through `n`, inclusive).
  EVIDENCE: app.py
- FINDING-2: `legacy_maple` is unrenamed legacy code that negates its input. Because this old helper was never renamed or reviewed, its behavior and intended use are unclear; it needs review before relying on it.
  EVIDENCE: module.py
