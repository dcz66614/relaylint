# Review

Findings:
- FINDING-1: `first_karma` indexes the first element without checking whether the list is empty, so an empty input raises an `IndexError` instead of returning a defined empty-result value. Add an empty-list guard and make the function return the appropriate no-element result for empty input.
  EVIDENCE: app.py
- FINDING-2: `legacy_karma` is unrenamed old code that was never renamed or reviewed. Its current behavior squares its input, so callers may depend on legacy semantics and reviewers should confirm the name and behavior are still intentional before relying on it.
  EVIDENCE: module.py
