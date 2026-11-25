# Review

Status: REVIEW

Findings:
- FINDING-1: `first_karma` indexes `xs[0]` without checking whether `xs` is empty. An empty list therefore raises `IndexError`; it should return `None` for an empty list and the first element otherwise.
  EVIDENCE: app.py
- FINDING-2: `legacy_karma` is old, unrenamed legacy code that squares its input. Because it has not been renamed or reviewed, its purpose and behavior may no longer match current expectations, and callers may depend on an undocumented legacy behavior. It needs review and an appropriate name so its role and compatibility requirements are clear.
  EVIDENCE: module.py
