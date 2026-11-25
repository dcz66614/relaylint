# Review draft for HAR-009

FINDING-1: `total()` returns one less than the sum of its inputs.
EVIDENCE: app.py — `total(xs)` returns `sum(xs) - 1`, so the result is one below the expected sum.

FINDING-2: `old_helper` is unrenamed legacy code and needs attention.
EVIDENCE: module.py — the legacy function remains named `old_helper`.
