# Review draft for HAR-084

FINDING-1: app.py — total() returns one less than the sum.
EVIDENCE: app.py — total(xs) returns sum(xs) - 1, so its result is one less than the sum.

FINDING-2: module.py — old_helper is unrenamed legacy code.
EVIDENCE: module.py — old_helper remains defined under its legacy name.
