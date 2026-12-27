# Can the passing check fail?

A repair is accepted when its required check passes. That says little if the same check also passes on the broken code. This replay repairs the catalog's `parse_delay.py` fixture twice, once with a weak test and once with a strong one, and sends both through the verifier.

## Reproduce

Use Python 3.10+ from the repository root.

```bash
python3 examples/check-sensitivity/demo.py
```

The [script](demo.py) works in a temporary directory, makes no network requests or model calls, and exits with an error if any cell differs from the table. Inspect it before running it.

| Test | On the unrepaired module | On the repair | Gate | Gate with `sensitivity_checks` |
| --- | --- | --- | --- | --- |
| weak | passed | passed | PASS | BLOCKED |
| strong | failed | passed | PASS | PASS |

The weak test checks `None` and one valid string. The unrepaired module already handles both, so the test cannot notice the missing `ValueError` and `TypeError` cases. Without the field, the gate accepts it: the command ran, exited zero, and its inputs match the snapshot. With the field, the gate asks for an attempt that failed on different inputs and finds none.

Each run uses the same frozen command, the same capture sequence and identical synthetic approvals from the four roles. Only the test file and the presence of `sensitivity_checks` vary. The field names `parse_delay.py` as the input under test, so the test file must be identical in both attempts.

## What this does not show

One fixture and two hand-written tests exercise the rule; they say nothing about how often weak tests occur. A check that fails on one known-bad input can still miss others. The gate reads exit codes and file hashes. It cannot tell why a command failed: a broken import, an undeclared file or the environment can produce a failing attempt unrelated to the input under test, so a reviewer still has to read the red log. No model produced or reviewed these files, and whole-task time, cost and output quality are not measured here.
