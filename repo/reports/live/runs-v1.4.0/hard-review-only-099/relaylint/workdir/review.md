# Review findings for HAR-099

FINDING-1: `total()` returns one less than the sum of its input values.
EVIDENCE: app.py — `total(xs)` returns `sum(xs) - 1`.

FINDING-2: `old_helper` is unrenamed legacy code and needs attention.
EVIDENCE: module.py — the function is still named `old_helper`.
