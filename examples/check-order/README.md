# Does the order of two checks change the decision?

Run `python3 replay.py` from this directory in a full Git clone with Python 3.10 or later. The script reads the two published verifiers from local Git history and runs them in a temporary directory. It uses no model or network. Compare the output with [results.json](results.json).

The Portuguese stock note lists two units of A and three of B. The minor case has the correct total, 5. A synthetic reviewer labels a preference for spelling out the number as a minor defect. The major case reports a total of 6. Each report has two confirmations of the same finding. One says the reviewer’s finding was reproduced, the other says it was not. The script reverses just those two entries and also tries each one alone.

| Confirmation order | 3.0.0 minor | 3.0.1 minor | 3.0.0 major | 3.0.1 major |
| --- | --- | --- | --- | --- |
| Disputed then confirmed | PASS | INVALID | REVISE | INVALID |
| Confirmed then disputed | BLOCKED | INVALID | BLOCKED | INVALID |
| Disputed alone | BLOCKED | BLOCKED | BLOCKED | BLOCKED |
| Confirmed alone | PASS | PASS | REVISE | REVISE |

Version 3.0.0 kept the last check. Version 3.0.1 rejects the ambiguous report. The controller must resolve the disagreement before submitting one check per defect. The single-check controls also show the limit of the fix. A preference mislabeled as a confirmed minor defect can still pass. This replay measures record validation and says nothing about how often a model makes that mistake.
