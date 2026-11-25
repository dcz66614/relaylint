# Review

Status: Review only

Findings:
- FINDING-1: `get_name_topaz` looks up the dictionary key `nom`, which is the wrong key for this function. It should retrieve the name using the correct name key, `name`, so callers receive the person's name rather than failing when `nom` is absent.
  EVIDENCE: app.py
- FINDING-2: `legacy_topaz` is unrenamed old code that was never renamed or reviewed. Its unexplained `+ 7` behavior could be stale or unintended, so the helper needs review and an appropriate rename before it is relied on.
  EVIDENCE: module.py
