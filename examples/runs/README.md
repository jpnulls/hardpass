# Recorded runs for Hardpass 3.0.0

Four reviewed runs and their records, made on 27 December 2026. Each folder holds the frozen contract, one snapshot and evidence map per round, the packet sent to each critic, each critic's returned response, the report the controller assembled, and the verifier's decision (`gate-N.json`).

| Run | What was reviewed | Rounds | Last decision |
| --- | --- | --- | --- |
| [skill-3.0](skill-3.0) | The Hardpass 3.0.0 package itself | 4 | REVISE (Design 6.5, Content 8.5, Language 8, Verification 10) |
| [design-demo](design-demo) | “Improve this” on a default landing page | 8 | PASS in round 8 (Design 9, Content 10, Language 10, Visual QA 9.5), from the second set of critics, under defect-bound scores |
| [writing-demo](writing-demo) | “Improve this” on an English release note and a pt-BR notice | 4 | REVISE (Design 9.5, Content 10, Language 8.5, Verification 10) |
| [site](site) | The public page, `docs/index.html` | 2 | BLOCKED (one criterion left unscored; Design 6, Content 7, Visual QA 7.5) |

One run stands at PASS. The other three stopped below the bar; that is a budget stop, not an acceptance.

## How the runs were made

One controller (Claude Fable 5.2) built and repaired every candidate. Each round, four new subagents (Claude Sonnet) each received one role, the bound packet and the evidence map, and wrote one response file. They were told not to read other reviews or earlier scores; one site reviewer reported that it did open records of the other runs, and says so in its response. The verifier binds each response to the contract, round, snapshot and evidence map. It cannot show who wrote a response.

## What went wrong in the process

- **Round 1 of skill-3.0 has no gate decision.** One reviewer stopped at a network permission prompt and never returned. See [round-1-note.md](skill-3.0/round-1-note.md).
- **The controller edited two candidates before running the gate on the reviewed snapshot** (round 3 of skill-3.0 and design-demo). The verifier answered BLOCKED because the files no longer matched. The edits were set aside, the gate was rerun on the reviewed files, and the edits were restored. The recorded round 3 decisions are from that rerun.
- **New critics each round did not converge.** Each round closed the findings it was given and the next reviewers raised others. In writing-demo they also disagreed across rounds: round 1 asked for the documentation pointer back, round 2 called it filler, round 3 rejected a sentence added to satisfy both, and round 4 rejected the wording round 3 had proposed.

These three are recorded as lessons in [lessons.jsonl](lessons.jsonl) for the improvement procedure in `skills/hardpass/references/self-improvement.md`. None has been acted on.

## Rounds 5 to 8 of the design demo

After round 4 the page was rebuilt with two specialist skills loaded (`emil-design` for motion and press feedback, `impeccable` for colour, bans and its detector), and each repair round went back to the critic that had reviewed that role.

| Round | Reviewers | Design | Content | Language | Visual QA | Gate |
| --- | --- | --- | --- | --- | --- | --- |
| 4 | new set | 6 | 10 | 8.5 | 7.5 | REVISE |
| 5 | same four as round 4 | 8 | 10 | 9.5 | 7.5 | REVISE |
| 6 | same four | 9.5 | 10 | 10 | 10 | PASS |
| 7 | four new, same page (only the detector record changed) | 7.5 | 9.5 | 7.5 | 8.5 | REVISE |
| 8 | same four as round 7, repaired page, defect-bound scores | 9 | 10 | 10 | 9.5 | PASS |

Two round 7 majors reverse what earlier critics asked for: the demo notice wording that the round 5 Language critic requested, and the export button placed above the tags, which the round 4 Design critic requested. Round 7 also found things nobody had checked: forced-colours mode, and a trace that lists hidden sizing notes as if they were shown. Those are open.

What this measures: on this page, replacing the reviewers moved a role's score by up to 2.5 points out of 10 with no change to the work. A bar of 9 on every role is inside that noise.

The owner chose how to settle it: a score may drop only for a defect another person can reproduce; a preference is always minor. That rule is now `defect_bound_scores` in the verifier (11 tests), and the contract for this run carries it from round 8; rounds 1 to 7 used [contract-rounds-1-7.json](design-demo/contract-rounds-1-7.json). For round 8 the reproducible round 7 findings were repaired (the notice that implied a real app, forced-colours state, the trace that listed hidden notes, the oversized phone button, the unsupported "find them again by tag") and the page went back to the same four critics.

Round 8 passed with ten minor findings still open, none blocking: two places where the page departs from its own direction file (mono used for two reading lines; the red mark colour also used for the arrival flash), the forced-colours screenshots captured mid-transition, the dead controls when JavaScript is off, and four preferences. The page has not been edited since.

## Edits made after the last review

These changes were made after round 4 (round 2 for the site) and have not been reviewed. The scores above do not cover them.

- `code-quality.md` and `CHANGELOG.md`: the diff guard's limits are stated as the code implements them (test files are recognized by name; extensionless scripts are not; the exceptions file is not covered by the contract hash).
- `SKILL.md`: the integrations line names the code graph; one ambiguous sentence about the lessons file was split.
- `README.md`: a Status section.
- `integrations.md`: a table that hands a stage to a specialist skill when the host has one installed (interaction craft, test-first change, diagnosis, code review, security review). Not yet exercised in a run.
- `docs/index.html`: regenerated with the final decisions; on touch screens the comparison uses two buttons instead of a drag, because a vertical swipe moved the slider; wording corrected where reviewers found it inaccurate.

The writing demo output is exactly the file reviewed in round 4. The design demo output is exactly the file reviewed in round 8.
