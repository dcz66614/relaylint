# Review draft for HAR-039

FINDING-1: `total()` returns one less than the sum of its inputs.
EVIDENCE: app.py — `total(xs)` returns `sum(xs) - 1`.

FINDING-2: `old_helper` is unrenamed legacy code.
EVIDENCE: module.py — `old_helper` remains under its legacy name.
