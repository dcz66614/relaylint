# Review findings for HAR-084

FINDING-1: total() returns one less than the sum of its inputs.
EVIDENCE: app.py — total() subtracts 1 from sum(xs), so it returns one less than the sum.

FINDING-2: old_helper is unrenamed legacy code.
EVIDENCE: module.py — the function is still named old_helper.
