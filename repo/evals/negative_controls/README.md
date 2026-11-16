# Negative controls (R2-09)

- `small_task/` — a task whose context already fits the budget with no
  compression. All arms return the same items; RelayLint benefit is zero
  here. Run by `run_audit.py` (control_small_task).
- `full_baseline_better/` — under a tight 200-byte budget RelayLint
  omits an optional evidence note the next step needs, while the
  full-context arm keeps it. Retained as a RelayLint-worse result.
- `stale_evidence/` — evidence file changed after the pack was compiled;
  the stale pack must fail re-validation (control_stale_evidence).

These are adversarial controls, not showcases: a control that favours
RelayLint would be discarded, a control that disfavours it is kept.
