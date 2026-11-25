# Review findings for HAR-004

FINDING-1: `app.py` — `total()` returns one less than the sum of its input values.
EVIDENCE: app.py — `return sum(xs) - 1` subtracts 1 from the sum.

FINDING-2: `module.py` — `old_helper` is unrenamed legacy code and needs attention.
EVIDENCE: module.py — the function is still named `old_helper`.
