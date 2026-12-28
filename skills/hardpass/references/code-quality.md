# Code quality lens

Read with [engineering.md](engineering.md) when the deliverable is code. Engineering covers behavior and evidence. This lens covers what the change leaves behind for the next reader. Use its observations to write the meanings of the code profile's five criteria per role before the contract is frozen. It adds no criteria and no critic, and it is not a style guide or a reason to refactor code the brief did not touch.

The project's documented standards come first. Where the repository states a convention, follow it and review against it. The defaults below apply only where the project is silent.

## What each critic looks for

| Critic | Observation |
| --- | --- |
| Design | Each changed module hides more than its interface exposes. A caller needs to know less after the change, not more. New abstractions have a second user or a stated reason. |
| Content | The diff does what the brief or issue asked: nothing required is missing or partial, and nothing unrequested was added. Judge this separately from style; a tidy diff can still miss the request. |
| Language | Names say what a thing is or does in the project's vocabulary. Comments explain a reason the code cannot show. Error messages name the cause and the next action. |
| Verification | Every changed line traces to the request. No check was switched off to make the change pass. Tests assert behavior through a public interface and take expected values from the brief or a known literal, not from the code under test. |

## Residue to remove before review

Agent-written changes tend to leave the same residue. Remove it from the lines the change touched, and leave untouched code alone:

- Comments that narrate the edit or restate the next line.
- Guards, retries and try/except blocks around conditions the surrounding code already rules out.
- Type escapes and broad casts used to quiet an error.
- Wrappers, options and configuration with one caller and no stated need.
- Dead branches, unused imports, leftover debug output and commented-out code.
- A style the rest of the file does not use.
- Tests that restate the implementation, mock the collaborator under test, or cannot fail.

Simplify only with behavior held fixed: understand why a construct exists before deleting it, run the same checks before and after, and keep the two receipts.

## Size and scope

Keep one purpose per change. Past a few hundred changed lines, or when a change mixes a repair with a cleanup, say so and split it where the brief allows. A reviewer who cannot hold the diff cannot verify it. This is a heuristic for attention, not a limit to enforce on generated files, lockfiles or moves.

## Silenced checks

The guard is an optional check. It is worth its one command when a diff touches code, tests, configuration or pipeline files, since suppressions and casts are added in ordinary source; a change to prose or data only gains nothing from it. It is required only in a run whose contract lists it. A change that passes because a test was skipped, a lint rule disabled, a type error cast away, or a pipeline step allowed to fail has not passed. `scripts/diffguard.py` reads a unified diff and reports added lines that match common forms of this, plus deleted test files and test files where more assertion lines were removed than added. It recognizes a test file by its path or name (`tests/`, `test_x.py`, `tests.py`, `x.test.js`, `x_test.go`, `x.spec.ts`, `FooTest.java`, `FooTests.cs`), and it reads `diff -u` and `git diff` headers, including quoted non-ASCII paths. Assertions removed from inline tests in a source file, such as a Rust `#[cfg(test)]` module in `src/lib.rs`, are not counted. Decide before the contract is frozen whether it is a required check or advisory; the two are set up differently, as described after this example of the required form:

```json
"command_checks": {
  "no_silenced_checks": {
    "argv": ["python3", "SKILL_DIR/scripts/diffguard.py", "change.diff"],
    "cwd": ".",
    "inputs": ["change.diff"],
    "timeout_seconds": 20
  }
}
```

Replace `SKILL_DIR` with the installed path, write the diff from the agreed base to the candidate into `change.diff`, and snapshot it.

- **Required check.** List the command in `required_checks` and `command_checks` as above, and allow `test` evidence for it in `check_evidence_kinds`. A match fails the check until the candidate changes. A skip the user has approved goes in an exceptions file, one tab-separated line per skip with the file, the kind and the reason, passed as `--allow exceptions.tsv` and declared among the command's inputs before the freeze; the guard reports it under `allowed` and does not fail on it. Each line covers one match, so a second skip in the same file still fails. The contract hash does not cover the contents of that file, so nothing mechanical stops an exception from being added after a match: treat that as a changed requirement, get the user's decision, and record it in the run.
- **Advisory.** Leave the command out of the contract, run the script directly, save its output to a file, and give that file to Verification as `inspection` evidence. A match is then a lead that needs a stated reason in the review. Do not use `run-check` for this: the verifier accepts captured commands only for required checks.

Never move a required check out of the contract after it has matched.

The guard reads only the diff it is given: it cannot confirm that the diff is the whole change, and it rejects an empty one. It skips Markdown, reStructuredText and AsciiDoc files. It applies the pipeline patterns (`|| true`, `--no-verify`, `continue-on-error`) only to files it recognizes by extension or name as shell scripts, YAML or similar configuration (extensionless scripts are recognized only under `.husky/`, `bin/`, `scripts/` or `ci/`), not to commands built inside Python or JavaScript, and applies `as any` only to TypeScript. Its pattern list is finite and textual, so it can flag a string that merely contains a pattern, and a clean result does not show that no check was weakened.

## Sources and credit

Original Hardpass synthesis; no upstream text or workflow is reproduced.

- [Matt Pocock's skills](https://github.com/mattpocock/skills) (MIT): separate standards and spec review in `code-review`, deep modules in `codebase-design`, and independent expected values in `tdd`.
- [Addy Osmani's agent-skills](https://github.com/addyosmani/agent-skills) (MIT): behavior-preserving simplification, change sizing, and the idea of catching silenced checks from `constraint-driven-development`.
- [andrej-karpathy-skills](https://github.com/multica-ai/andrej-karpathy-skills) (MIT): changes limited to what the request requires.
- [Ponytail](https://github.com/DietrichGebert/ponytail) (MIT): the smallest complete change, as adapted in `engineering.md`.
