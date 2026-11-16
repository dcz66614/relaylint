# Contributing to RelayLint

Start with a reproducible handoff failure and the smallest fixture that shows it.
The reference kernel is intentionally small. Changes should preserve the v1
schema or introduce an explicit versioned migration.

Run the local test and demo commands in README. A behavior change needs a test
that fails before the change and passes afterward. Include the exact platform,
Python version, SDK version and source revision in any compatibility report.

Keep context bytes, protocol bytes, tokens, latency and billed cost separate.
Fixtures and stub providers are useful engineering checks; label them clearly
and never mix them into live model results. Describe what a check actually
proves. A matching hash is not a claim that the underlying statement is true.

For a host adapter, provide evidence of the complete receive-check-use cycle,
including a failed check. A server listing tools is not sufficient. Do not
inspect private host databases or bypass a host's trust mechanism by default.

Third-party projects are useful baselines and potential integration partners.
Respect their licenses and attribution; this repository's MIT license covers
the original files in this repository, not external papers or dependencies.

The included workflow is a proposed CI configuration. The delivery status
records which environments have actually been run. Add a supported-platform
claim only after the relevant real environment passes.
