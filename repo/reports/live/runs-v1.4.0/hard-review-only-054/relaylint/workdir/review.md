# Review findings for HAR-054

FINDING-1: `total()` in app.py returns one less than the sum of its inputs.
EVIDENCE: app.py — `total()` computes `sum(xs) - 1`, so its result is one less than the sum.

FINDING-2: `old_helper` in module.py is unrenamed legacy code and needs attention.
EVIDENCE: module.py — the function is still named `old_helper`.
