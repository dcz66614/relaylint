# Provider usage & cost inputs (R2-03)

- `price-snapshot.json` — FIXTURE per-1k rates dated 2026-11-15, for
  hand-checkable mock math only (AC-32). NOT a live provider price list.
  A live run replaces it with a dated snapshot from the provider's
  published pricing; past observations are never re-priced silently.
- `mock_samples.json` — the AC-32 mock sample, labelled `mock`:
  main new 100 / cached 200 / output 50, one summary auxiliary call,
  one failed retry. Hand-computed observable total: **$3.80**.
  Mock results are never merged into live reports.
- Real provider responses, when they exist, are stored redacted
  (`raw_usage_redacted`) with the request association ID kept in the
  field structure; secrets are never stored.
