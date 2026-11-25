# Review

Status: REVIEW REQUIRED

Findings:
- FINDING-1: `first_karma` indexes the first element of `xs` without checking whether the list is empty. An empty list therefore raises an index error instead of handling the no-value case; it should guard against an empty list and return the appropriate empty-case result without indexing. EVIDENCE: app.py
- FINDING-2: `legacy_karma` is unrenamed old code that was never renamed or reviewed. It squares its input, so its behavior and whether it is still appropriate are unclear to current callers; it needs review and an intentional name that communicates its behavior before relying on it. EVIDENCE: module.py
