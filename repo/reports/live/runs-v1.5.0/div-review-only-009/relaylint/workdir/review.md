# Review

Findings:
- FINDING-1: `scale_hazel` multiplies every value by 3, which is the wrong scale factor. It should multiply each value by 2 so the values are doubled.
  EVIDENCE: app.py
- FINDING-2: `legacy_hazel` is unrenamed old code that was never renamed or reviewed. It adds three to its input, so its behavior and whether it still belongs in the code need review before it is relied on.
  EVIDENCE: module.py
