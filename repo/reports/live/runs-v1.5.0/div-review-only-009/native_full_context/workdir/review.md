# Review

Status: REVIEW ONLY

Findings:
- FINDING-1: `scale_hazel` multiplies every input by 3, which is the wrong multiplier and produces incorrectly scaled results. It should multiply each input by the intended scale factor instead of tripling it.
  EVIDENCE: app.py
- FINDING-2: `legacy_hazel` is unrenamed old code that adds three to its input and has not been reviewed. Its purpose and behavior need to be checked so it can be properly named and assessed before continued use.
  EVIDENCE: module.py
