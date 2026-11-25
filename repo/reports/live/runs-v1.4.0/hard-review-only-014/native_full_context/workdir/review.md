# Review draft for HAR-014

FINDING-1: app.py's total() returns one less than the sum of its inputs.
EVIDENCE: app.py — total() returns sum(xs) - 1, so its result is one less than the sum.

FINDING-2: module.py contains old_helper, unrenamed legacy code that needs attention.
EVIDENCE: module.py — old_helper remains defined under its legacy name.
