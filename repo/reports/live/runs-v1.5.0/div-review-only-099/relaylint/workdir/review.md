# Review

Findings:
- FINDING-1: `is_valid_ebony` uses the inverted validity test: it returns true for negative inputs and false for nonnegative inputs. It should accept nonnegative values and reject negative ones.
  EVIDENCE: app.py
- FINDING-2: `legacy_ebony` is unrenamed old code that was never renamed or reviewed. It cubes its input, which can unexpectedly change the value and may cause compatibility or correctness problems for callers, so its intended behavior and uses need review.
  EVIDENCE: module.py
