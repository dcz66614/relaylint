# Review

Findings:
- FINDING-1: `shout_amber` in `app.py` converts its input to lowercase, which is the wrong case for a shouting function. It should return the input in uppercase so the text is shouted.
  EVIDENCE: app.py
- FINDING-2: `legacy_amber` in `module.py` is unrenamed old code that was never renamed or reviewed. It returns the remainder modulo five, so its behavior and naming need attention to confirm it is intentional and consistent with current expectations.
  EVIDENCE: module.py
