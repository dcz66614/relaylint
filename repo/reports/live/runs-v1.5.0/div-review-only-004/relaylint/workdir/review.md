# Review

Findings:
- FINDING-1: `total_granite` subtracts 1 from the sum of its inputs, so it returns a value one less than the actual total. It should return the sum of all values in `xs` without adjusting it.
  EVIDENCE: app.py
- FINDING-2: `legacy_granite` is unrenamed legacy code that doubles its input, but it has never been renamed or reviewed. Its purpose and behavior need review so callers can rely on a clearly named, understood helper.
  EVIDENCE: module.py
