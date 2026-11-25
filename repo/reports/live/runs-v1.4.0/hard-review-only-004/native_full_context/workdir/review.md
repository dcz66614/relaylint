# Review draft for HAR-004

FINDING-1: `total()` in `app.py` returns one less than the sum.
EVIDENCE: app.py — `total()` returns `sum(xs) - 1`, so its result is one less than the sum.

FINDING-2: `module.py` contains `old_helper`, which is unrenamed legacy code.
EVIDENCE: module.py — the function is still named `old_helper`.
