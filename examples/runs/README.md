# Recorded runs for Hardpass 3.0.0

Four reviewed runs and their records, made on 27 December 2026. Each folder holds the frozen contract, one snapshot and evidence map per round, the packet sent to each critic, each critic's returned response, the report the controller assembled, and the verifier's decision (`gate-N.json`).

| Run | What was reviewed | Rounds | Last decision |
| --- | --- | --- | --- |
| [skill-3.0](skill-3.0) | The Hardpass 3.0.0 package itself | 12 | PASS in round 12 (Design 9, Content 9.5, Language 9.5, Verification 10), from the independent release reviewers |
| [design-demo](design-demo) | “Improve this” on a default landing page | 8 | PASS in round 8 (Design 9, Content 10, Language 10, Visual QA 9.5), from the second set of critics, under defect-bound scores |
| [writing-demo](writing-demo) | “Improve this” on an English release note and a pt-BR notice | 5 | PASS in round 5 (Design 10, Content 9.5, Language 10, Verification 9.5) |
| [site](site) | The public page, `docs/index.html` | see folder | The page is reviewed again after every change to it. Its decisions are `site/gate-N.json`, the highest N being the latest; this table does not repeat them |

The package and both demos stand at PASS in their latest round. The page's decisions are in its gate files; the page itself always shows its own previous round, because it cannot list the review of the version being reviewed.

## How the runs were made

The following description covers the original runs through site round 8. One controller (Claude Fable 5.2) built and repaired those candidates. Each round, four new subagents (Claude Sonnet) each received one role, the bound packet and the evidence map, and wrote one response file. They were told not to read other reviews or earlier scores; one site reviewer reported that it did open records of the other runs, and says so in its response. The verifier binds each response to the contract, round, snapshot and evidence map. It cannot show who wrote a response.

## Site update for 3.0.1

Starting with site round 9, Codex used the existing site contract and separate, role-specific agent contexts. The page reports the previous edition’s result. The new [check-order replay](../check-order) uses synthetic review records with both published verifiers. Its decisions are independent of the page reviews.

## What went wrong in the process

- **Round 1 of skill-3.0 has no gate decision.** One reviewer stopped at a network permission prompt and never returned. See [round-1-note.md](skill-3.0/round-1-note.md).
- **The controller edited two candidates before running the gate on the reviewed snapshot** (round 3 of skill-3.0 and design-demo). The verifier answered BLOCKED because the files no longer matched. The edits were set aside, the gate was rerun on the reviewed files, and the edits were restored. The recorded round 3 decisions are from that rerun.
- **New critics each round did not converge.** Each round closed the findings it was given and the next reviewers raised others. In writing-demo they also disagreed across rounds: round 1 asked for the documentation pointer back, round 2 called it filler, round 3 rejected a sentence added to satisfy both, and round 4 rejected the wording round 3 had proposed.

These are recorded as lessons in [lessons.jsonl](lessons.jsonl), in the format of `skills/hardpass/references/self-improvement.md`. The owner acted on two of them directly, outside that procedure: repair rounds now return to the same critic, and scores are bound to reproducible defects.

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

## Rounds 5 to 12 of the package, and round 5 of the writing demo

Both runs moved to defect-bound scores and went back to the critics who had reviewed round 4. The contracts used before that are kept as `contract-before-defect-bound.json`.

- **Writing demo.** The unsupported closing line of the release note was removed and the notice's title now names the front desk and the extension. Round 5 passed. Two critics record the removed line as lost content (a minor defect each); the facts file does not support that line, so it stayed out.
- **Package, rounds 5 to 8, returning critics.** Round 5 was BLOCKED: the Design review cited no evidence for one required coverage item. Rounds 5 to 7 found real contradictions that earlier edits had introduced (a link to the wrong reference file, a small-edit exception that waived the contract, three files still requiring a fresh final review, a test file missing from the captured command's inputs). Round 8 passed with four scores of 10.
- **Package, rounds 9 to 12, independent release review.** The skill asks for a second, new set of critics when the work is a release, so four new critics reviewed the round 8 candidate. They scored it 6, 8.5, 7 and 9.5 and found defects the first set had missed: the diff guard missed `|| true` in plain `diff -u` output and in git's quoted non-ASCII paths; the protocol said every reproduced defect fails the gate, which is false for a minor one; and several smaller gaps. Each serious finding was reproduced by the controller and is recorded in `finding-checks-N.json`. Rounds 10 to 12 repaired them with the same four critics. Two of those repairs introduced new narrow defects in the guard's handling of deleted files, each caught in the next round.

Round 12 passed with four minor findings open, about two things (three critics raised the second): `SKILL.md` is about 12% longer than in 2.2.0, against the brief's assumption that it would not grow materially; and the guard reports a modified test file as deleted when a `diff -ruN` header carries an epoch timestamp for it. The package has not been edited since that review.

## Rounds 3 to 5 of the page

The page was rebuilt after round 2: a Before/After toggle replaced the drag comparison, the ledger shows the latest round of each run with every round in a disclosure, and the price line was removed at the owner's request. Two of the four round 2 critics could not be resumed by the host; two new critics took those roles in round 3 and were given the earlier findings of the role without the scores. Round 3 found the replay table cut off on phones and two statements that did not match these notes; round 4 found an overclaim introduced by the round 3 repair. Round 5 passed. The owner then asked for the drag handle back alongside the buttons, and it returned for mouse users on wide screens. Round 6 passed but found that a touchscreen laptop could still move the handle while scrolling; the first repair missed the first gesture (round 7, REVISE); the second turns the handle off whenever a touch pointer exists and puts back any change a touch makes (round 8).

## What is still open

| Run | Open after the last round |
| --- | --- |
| skill-3.0 | `SKILL.md` is about 12% longer than in 2.2.0. The diff guard reports a modified test file as deleted when a `diff -ruN` header gives it an epoch timestamp. |
| design-demo | Ten minor findings, four of them preferences; two are departures from the page's own direction file. |
| writing-demo | Two critics count the removed vague line of the release note as lost content. |
| site | See the findings in its latest review file; after round 8 they were preferences about the comparison control and a label, plus corrections to these notes. |

No benchmark against a plain prompt has been run on 3.0.0. The reviewers and the builder are models from one family, and every run was done once.

## Edits made after the last review

None to the package, the design demo, the writing demo or the page: each is exactly the set of files reviewed in its last round.
