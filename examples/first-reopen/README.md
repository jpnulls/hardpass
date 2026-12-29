# Two repairs that passed the wrong test

A repair can pass every check even when the original bug would have passed them all too. Here are two small, synthetic examples based on failures we reproduced in browser tests. The examples use different data and simple Python functions so you can inspect the whole comparison without a browser, a model or an account.

## Run the comparison

From the repository root with Python 3.10 or later, run

```sh
python3 examples/first-reopen/replay.py
```

Use `--keep /path/to/a/new/directory` to inspect the generated contracts, test files, reports, command receipts and decisions. Use a fresh directory each time. The receipts may include local paths. Inspect them before sharing.

[Tasks, broken code, repairs and tests](replay.py) · [Eight recorded outcomes and input hashes](results.json) · [Hardpass verifier](../../skills/hardpass/scripts/gate.py)

## What slipped through

**Invoice.** A customer orders six units at $40. The saved line reopens as 40 units at $6. A test checks the total, $240, and passes on both versions. The extra assertion checks the quantity and price separately. It fails on the broken version and passes on the repair.

**Address book.** An order ships to Lima and gets billed to Quito. The first save swaps the cities. Saving again swaps them back. A test that checks only the final record passes. The extra assertion checks the first saved record as well. It catches the reversal.

## What changed the decision

Each row below is a pair of runs through Hardpass 3.0.2. The product code, test bytes and simulated reviewer scores are identical within a pair. Both runs collect the command results before and after the repair. The second run requires the failure on the known-bad code through `sensitivity_checks` and submits the corresponding receipt.

| Task | Test | Broken | Repaired | Requirement off | Requirement on |
| --- | --- | --- | --- | --- | --- |
| Invoice | Total | Passed | Passed | PASS | BLOCKED |
| Invoice | Total and fields | Failed | Passed | PASS | PASS |
| Address book | Second save | Passed | Passed | PASS | BLOCKED |
| Address book | Both saves | Failed | Passed | PASS | PASS |

The two **BLOCKED** decisions concern the evidence for the repair. The repaired code was correct in all eight runs. Without the requirement, both inadequate tests earned a pass. With it, the verifier rejected both and still accepted both stronger tests. The script checks that the blocked decisions came from a passing run on the broken version and that only the product file changed between the two command receipts.

## How to use this on your repair

Choose a failing example that reproduces the reported behavior. Keep the test fixed across the repair. For a check named `behavior`, declare the product file that may change in a schema 3 contract.

```json
{
  "sensitivity_checks": {
    "behavior": ["product.py"]
  }
}
```

Keep both the product and the test in the command's declared inputs. Record the failing run, repair the product, then run the same test again. If both versions pass, improve the test first and collect a fresh pair of receipts.

The Hardpass CLI made the decisions. The four reviewer scores were fixed at 10/10 to isolate the effect of the requirement. A person still has to choose a meaningful fault and inspect why the test failed. This comparison measures one verifier feature. It does not measure how often a model finds bugs, how fast developers work or whether another tool could enforce the same rule.
