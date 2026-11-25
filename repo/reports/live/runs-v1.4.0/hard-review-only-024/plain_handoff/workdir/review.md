# Review findings for HAR-024

FINDING-1: `total()` returns one less than the sum.
EVIDENCE: app.py — `total(xs)` returns `sum(xs) - 1`.

FINDING-2: `old_helper` is unrenamed legacy code and needs attention.
EVIDENCE: module.py — the function remains named `old_helper`.
