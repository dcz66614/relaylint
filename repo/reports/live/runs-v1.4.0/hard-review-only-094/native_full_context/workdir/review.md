# Review draft for HAR-094

FINDING-1: `total()` in app.py returns one less than the sum of its inputs.
EVIDENCE: app.py — `total(xs)` returns `sum(xs) - 1`.

FINDING-2: `old_helper` in module.py is unrenamed legacy code and needs attention.
EVIDENCE: module.py — the helper remains named `old_helper`.
