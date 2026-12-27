# Code quality lens

Read with [engineering.md](engineering.md) when the deliverable is code. Engineering covers behavior and evidence. This lens covers what the change leaves behind for the next reader. It adds observations to the four existing critics; it is not a fifth critic, a style guide, or a reason to refactor code the brief did not touch.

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

A change that passes because a test was skipped, a lint rule disabled, a type error cast away, or a pipeline step allowed to fail has not passed. `scripts/diffguard.py` reads a unified diff and reports added lines that match common forms of this, plus files where more assertion lines were removed than added. Use it as a captured check when the task has a diff:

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

Replace `SKILL_DIR` with the installed path, write the diff against the agreed base to `change.diff`, and snapshot it. A match is a lead: a skip with a stated, reviewed reason can stand, in which case record the finding and the reason instead of listing the command as a required check. The pattern list is finite and textual. A clean result does not show that no check was weakened.

## Sources and credit

Original Hardpass synthesis; no upstream text or workflow is reproduced.

- [Matt Pocock's skills](https://github.com/mattpocock/skills) (MIT): separate standards and spec review in `code-review`, deep modules in `codebase-design`, and independent expected values in `tdd`.
- [Addy Osmani's agent-skills](https://github.com/addyosmani/agent-skills) (MIT): behavior-preserving simplification, change sizing, and the idea of catching silenced checks from `constraint-driven-development`.
- [andrej-karpathy-skills](https://github.com/multica-ai/andrej-karpathy-skills) (MIT): changes limited to what the request requires.
- [Ponytail](https://github.com/DietrichGebert/ponytail) (MIT): the smallest complete change, as adapted in `engineering.md`.
