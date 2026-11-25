# Review findings for HAR-014

FINDING-1: `total()` returns one less than the sum of its inputs.
EVIDENCE: app.py — `total(xs)` returns `sum(xs) - 1`, so its result is one less than the sum.

FINDING-2: `old_helper` is unrenamed legacy code and needs attention.
EVIDENCE: module.py — the function is still named `old_helper`.
