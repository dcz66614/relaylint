# Review

Status: Review required

Findings:
- FINDING-1: `smallest_three_ruby` sorts in descending order and then takes the first three values, so it returns the largest values rather than the smallest. It should sort in ascending order before taking the first three.
  EVIDENCE: app.py
- FINDING-2: `legacy_ruby` is unrenamed old code that was never renamed or reviewed. It triples its input and adds one, so its purpose and behavior should be checked and the helper brought into line with current naming and review standards.
  EVIDENCE: module.py
