# Example fixture

`demo/` contains one original synthetic Task v1, its deterministic builder pack,
an evidence file and the observed demo summary. The evidence text is a fixture;
it is not the output of a real pytest run or a model-quality evaluation.

Run `python -m relaylint demo --output demo-output` after installing the local
project, or use the source commands in README. This regenerates the fixture,
checks a valid pack, rejects a modified pack, rejects an insufficient required
budget, changes evidence to confirm rejection, then restores the fixture.

Do not use the included pack after changing the task or evidence. Compile it
again. The example's 1400 budget applies only to UTF-8 bytes in `context`.
`receipt` and the protocol envelope are outside that budget.
