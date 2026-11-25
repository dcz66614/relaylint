# Review

Status: Review findings recorded

Findings:
- FINDING-1: `get_name_topaz` reads the dictionary entry `nom`, which is the wrong key for retrieving a name. It should use the name entry (`name`) so callers get the person's name from the dictionary.
  EVIDENCE: app.py
- FINDING-2: `legacy_topaz` is unrenamed old code that was never renamed or reviewed. Its behavior (`x + 7`) should be checked against the current intended logic and naming before it is relied on, since its legacy status leaves its purpose and correctness unverified.
  EVIDENCE: module.py
