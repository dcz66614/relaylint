# Review

Status: REVIEWED

Findings:
- FINDING-1: `shout_amber` converts its input to lowercase, so it returns the wrong case. It should convert the input to uppercase to match the function's intended shouting behavior.
  EVIDENCE: app.py
- FINDING-2: `legacy_amber` is unrenamed old code that was never renamed or reviewed. It returns the remainder after division by five, so its purpose and correctness need attention before it is relied on.
  EVIDENCE: module.py
