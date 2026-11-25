# Review

Findings:
- FINDING-1: `combine_pearl` converts both inputs to strings and concatenates them, so values such as 2 and 3 produce `23` rather than their numeric sum, 5. It should add the inputs numerically.
  EVIDENCE: app.py
- FINDING-2: `legacy_pearl` is unrenamed legacy helper code that was never renamed or reviewed. It adds 100 to its input, which may preserve an undocumented old behavior and can mislead callers or maintainers; it needs review and an intentional name and behavior before continued use.
  EVIDENCE: module.py
