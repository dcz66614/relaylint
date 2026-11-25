# Review

Findings:
- FINDING-1: `numbers_maple` uses `range(n)`, which stops before `n` and therefore omits the endpoint. It should include the full sequence from 0 through `n` (for example, by using `range(n + 1)`).
EVIDENCE: app.py
- FINDING-2: `legacy_maple` is unrenamed old code that negates its input. It needs attention because its legacy status and behavior have not been reviewed or brought in line with current naming and expectations.
EVIDENCE: module.py
