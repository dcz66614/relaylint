# Review findings for HAR-089

FINDING-1: `total()` returns one less than the sum.
EVIDENCE: app.py — `total(xs)` returns `sum(xs) - 1` instead of the sum.

FINDING-2: `old_helper` is unrenamed legacy code.
EVIDENCE: module.py — the function is still named `old_helper`.
