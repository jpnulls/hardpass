# Engineering gate

Read when implementing or changing code. The builder applies this gate before criticism; it is not a fifth critic and does not start another loop.

Use the code/backend profile in [task-profiles.md](task-profiles.md). Apply only checks relevant to the changed behavior and its consequences. A small function does not need a service framework, a deployment pipeline, or a UI to become reviewable.

## Ponytail adapter

Use the smallest **complete** implementation of the agreed brief. Inspect affected callers and project conventions first. Reuse existing components and dependencies; prefer platform facilities when compatible with the project. Add abstractions only when the current task needs them. Repair the root cause and all affected integration points. Favor readable code over clever compression. Preserve required behavior, validation, error handling, security, and accessibility. Give meaningful new logic a focused behavioral test; cosmetic changes need no artificial test suite.

These principles are an original summary informed by [DietrichGebert/Ponytail](https://github.com/DietrichGebert/ponytail), available under [MIT](https://github.com/DietrichGebert/ponytail/blob/main/LICENSE). Load an existing trusted Ponytail skill if available; this adapter works without it. Do not install its full plugin, lifecycle hooks, or persistent global rules merely to execute this workflow.

## Behavior and boundaries

Before editing, identify the affected inputs, outputs, callers, state transitions, and invariants. State one or two concrete failure conditions the repair must prevent. Keep existing contracts compatible unless the brief explicitly changes them; update affected callers when a deliberate interface change is required.

For backend work, inspect applicable validation, authorization, persistence, and external-service boundaries. Success responses must reflect completed required work. Preserve useful error information without exposing sensitive data. Check transactions, partial failures, migrations, and rollback behavior only where the change affects them.

For automation, establish what starts the work, what records completion, and what happens after interruption. Where retries or repeated delivery can occur, bound timeouts/retries and verify required idempotency or duplicate handling. Check cancellation, resumption, concurrency, and irreversible side effects when the task actually uses them. Do not introduce this infrastructure speculatively.

## Diagnose before repairing

For a defect, obtain a failing observation before proposing a cause. Build the fastest deterministic command that fails on the reported symptom, then reduce it until every remaining input is needed. Without such a command, say what was tried and what access is missing; do not present a guess as a diagnosis.

State the suspected cause as a prediction that an observation could contradict, and test one change at a time. Repair the cause at the place it originates and keep the failing command as the regression check. For a small reversible edit made outside a recorded run, the failing command and the repair are enough. When that command is a required check in a recorded run, freeze the contract after the reproduction, when the file under test is known, with the check listed in `sensitivity_checks`; then capture its failing attempt before making the repair ([protocol](protocol.md#known-bad-receipts)); the pair of receipts then shows the outcome changed between the two states of the file under test. Whether the repair is the reason remains a reviewer's judgment from the logs. Remove temporary probes before the candidate is frozen.

If two repairs of the same symptom fail, stop patching. Recheck the reproduction and the assumed boundary before a third attempt; this is the strategy change the controller requires before STALLED.

This is an original summary informed by [diagnosing-bugs](https://github.com/mattpocock/skills/blob/main/skills/engineering/diagnosing-bugs/SKILL.md) and [tdd](https://github.com/mattpocock/skills/blob/main/skills/engineering/tdd/SKILL.md) in Matt Pocock's skills, and by [systematic-debugging](https://github.com/obra/superpowers/blob/main/skills/systematic-debugging/SKILL.md) and [verification-before-completion](https://github.com/obra/superpowers/blob/main/skills/verification-before-completion/SKILL.md) in Superpowers. Load a trusted installed copy when available, without its own intake or completion loop.

## Evidence required when relevant

- Run the project's applicable build, typecheck, and lint checks. Record commands and results; distinguish new failures from existing ones.
- Exercise the changed user-critical workflow and integration boundaries, including important failure states. Tests must detect a plausible regression.
- For nonvisual code, use behavioral outputs, state changes, logs, and targeted test receipts as evidence. A compile pass alone does not establish behavior; screenshots are unnecessary unless a visual surface is part of the task.
- Inspect changed trust boundaries, authorization, input handling, and sensitive output. Scan the proposed diff for secrets with available project tooling; never print secret values. Record unavailable checks.
- Check changed loading, rendering, and interaction behavior against the brief's performance budget. Label controlled measurements as lab evidence. Field claims require actual field data; never invent scores, benchmark statistics, or speedups.

Associate evidence with the candidate version. Re-run checks whose inputs changed. A mandatory failed or unavailable check prevents PASS even when all four critics score nine or higher.
