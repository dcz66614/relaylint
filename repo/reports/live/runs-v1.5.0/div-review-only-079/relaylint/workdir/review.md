# Review

Status: Review only

Findings:
- FINDING-1: `shout_amber` converts the input to lowercase, but a shout function should use uppercase; it should return the input in uppercase. EVIDENCE: app.py
- FINDING-2: `legacy_amber` is unrenamed old code that was never renamed or reviewed. It takes the remainder on division by five, so its behavior and intended purpose need review before relying on it. EVIDENCE: module.py
