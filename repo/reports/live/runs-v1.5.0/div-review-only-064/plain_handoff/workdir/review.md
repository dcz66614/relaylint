# Review

Status: REVIEWED

Findings:
- FINDING-1: `get_name_topaz` reads the dictionary entry `'nom'`, which is the wrong key for retrieving a name. It should read the expected name key `'name'` so callers receive the name value instead of requiring a nonstandard key. EVIDENCE: app.py
- FINDING-2: `legacy_topaz` is unrenamed old code that adds seven to its input, and its purpose and compatibility expectations have not been reviewed. It needs attention to determine whether this legacy behavior is still required and to rename or remove the helper consistently with the current code. EVIDENCE: module.py
