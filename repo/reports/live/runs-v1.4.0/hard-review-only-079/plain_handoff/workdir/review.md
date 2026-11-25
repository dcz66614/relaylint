# Review draft for HAR-079

FINDING-1: app.py total() returns one less than the sum.
EVIDENCE: app.py — total() returns sum(xs) - 1, so its result is one less than the sum.

FINDING-2: module.py contains unrenamed legacy code.
EVIDENCE: module.py — old_helper is still present as legacy code and has not been renamed.
