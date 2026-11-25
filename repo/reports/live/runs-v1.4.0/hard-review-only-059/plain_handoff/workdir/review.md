# Review findings

FINDING-1: `total()` returns an incorrect total.
EVIDENCE: app.py — `total()` returns one less than the sum of its input values.

FINDING-2: `old_helper` is unrenamed legacy code and needs attention.
EVIDENCE: module.py — the legacy helper remains named `old_helper`.
