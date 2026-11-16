# CLI examples (generated with the real CLI)

From `repo/` with `PYTHONPATH=src`:

```sh
python -m relaylint check --root examples/cli --task task.json
python -m relaylint compile --root examples/cli --task task.json \
  --role worker --budget-bytes 16384 --out examples/cli/pack.json
python -m relaylint validate --root examples/cli --task task.json --candidate pack.json
python -m relaylint demo --output /tmp/relaylint-demo
```

Expected: `check` reports `valid_structure: true`; `compile` writes
`pack.json` with `budget_scope: context_utf8_bytes_only`; `validate`
reports `valid: true`. Failures exit 2 with a JSON error on stderr and
nothing but the specified data on stdout.
