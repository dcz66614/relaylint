# Review draft for HAR-089

FINDING-1: `total()` in `app.py` returns one less than the sum of its inputs.
EVIDENCE: app.py — `total(xs)` returns `sum(xs) - 1`, so its result is one less than the sum.

FINDING-2: `module.py` contains legacy code that still needs attention.
EVIDENCE: module.py — `old_helper` is unrenamed legacy code.
