# Review draft for HAR-064

FINDING-1: `total()` in app.py returns one less than the sum.
EVIDENCE: app.py — `total(xs)` returns `sum(xs) - 1`, so its result is one less than the sum.

FINDING-2: `module.py` contains unrenamed legacy code.
EVIDENCE: module.py — `old_helper` is still present as an unrenamed legacy function.
