# Review findings for HAR-029

FINDING-1: `total()` produces an incorrect result by subtracting one from the sum.
EVIDENCE: app.py — `total()` returns `sum(xs) - 1` instead of the sum.

FINDING-2: `old_helper` is legacy code that still needs to be renamed.
EVIDENCE: module.py — the function is still named `old_helper`.
