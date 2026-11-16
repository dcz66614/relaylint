# Fix the flaky test and keep the current constraints.
task_id: import-example revision: 1

## Constraints
- Only use the allowed root.
- Do not edit test expectations.

## Items
- [fact] observe (roles: *; mandatory: true)
  The test fails on retry.
  evidence: evidence.txt sha256:7160d44889741b8648c3296fae319e583bae1f377c68f20b1145a4523314c3a1
  origin: original_observation
- [decision] decide (roles: worker; mandatory: true; depends_on: observe)
  Patch the retry logic.
  origin: user_constraint
- [tool_output] note (roles: *; mandatory: false)
  Third-party note from the tracker.
  origin: third_party_data
