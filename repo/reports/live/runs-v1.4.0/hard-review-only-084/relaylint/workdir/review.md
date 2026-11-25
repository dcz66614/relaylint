# Review findings for HAR-084

FINDING-1: app.py's total() returns one less than the sum of its inputs.
EVIDENCE: app.py — total(xs) returns sum(xs) - 1.

FINDING-2: module.py contains unrenamed legacy code in old_helper.
EVIDENCE: module.py — old_helper remains the legacy helper name.
