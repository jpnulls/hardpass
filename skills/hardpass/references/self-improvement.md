# Recursive improvement

Ordinary runs use only section 1: when a run ends in one of the listed outcomes, record one lesson and continue. Read the rest only when the user asks to maintain or improve the skill, or when the host has standing authorization for that work. The loop improves three things under one rule: the work, the skill, and this procedure.

| Level | What changes | Who judges the change |
| --- | --- | --- |
| Run | The candidate, through the repair loop in `SKILL.md`. | The frozen contract and four critics. |
| Skill | Instructions, references, verifier and evaluation catalog. | The previous accepted version, held fixed. |
| Procedure | This file and the way lessons become edits. | The same previous accepted version. |

The third row makes the process recursive: a change to how the skill improves is itself a candidate, with a failing case, a bounded edit and a regression check. The one fixed part is section 4, which no cycle may change.

## 1. Record a lesson when a run exposes one

Append one JSON line to `.hardpass/lessons.jsonl` when a run ends in one of these outcomes, and skip the step when none occurred. The only other lines in the file are the `rejected_edit` records that section 3 writes.

| `kind` | Record when |
| --- | --- |
| `escaped_defect` | A material defect surfaced after PASS, through the user, a later run or real use. |
| `false_block` | The gate or a critic blocked work that later evidence showed was acceptable. |
| `wasted_work` | A step repeated or produced records nobody used, with a measured cost. |
| `user_correction` | The user had to restate a requirement the brief already contained. |
| `stall` | The run ended STALLED or changed strategy without closing a finding. |

Each line holds an `id` unique in the file, `date`, `run_id`, `skill_version`, `kind`, for an escaped defect its `severity` (`minor`, `major` or `blocker`), a one-sentence `observation`, the `evidence` path, the skill instruction that led to the outcome as `cause` (its file and section, or `unknown` when no instruction can be identified), and the smallest `counterexample` that reproduces it. Record what was observed. Leave out credentials, private content and facts that belong to one task only. A lesson is a report, not a rule; it changes nothing by itself.

## 2. Decide whether to act

Propose a change when one cause appears in two independent runs, or once when an escaped defect was major or blocking. Otherwise keep collecting. These thresholds are a practical default, not a measured optimum.

## 3. One improvement cycle

1. **Freeze the judge and the held-out set.** Snapshot the current controller, rubric, verifier and evaluation catalog. Record in the same snapshot which cases will measure regression: the full verifier suite, and every catalog scenario whose `profile` field matches a task profile the lesson touches, never fewer than three scenarios, listed by ID. When fewer than three match, use the whole catalog instead. Run that set on the frozen version and keep the results as the baseline. Every decision in this cycle uses that snapshot, and the set does not change after the edit is written.
2. **Reproduce first.** Turn the lesson into a case that fails today: a verifier test for record logic, or a catalog scenario for agent behavior, run by a fresh worker that cannot see the expectation. If the current skill passes it, the lesson is not reproduced. Record that and stop.
3. **Make one bounded edit.** Work in a separate copy of the skill; the frozen copy from step 1 stays untouched as the judge, and the installed files are not modified. Change the smallest text or code that addresses the cause. Prefer tightening or deleting to adding. State the predicted effect before measuring.
4. **Measure against the set fixed before the edit.** The editor can read the catalog, so the protection is that the set was chosen and its baseline recorded in step 1, not that it is hidden. The new case must pass. The held-out set recorded in step 1 must not regress. Record instruction size and the files read at startup, so an improvement that slows every run is visible.
5. **Accept or reject on the measurement.** Keep the edit only when the failing case now passes and nothing held out got worse. Otherwise revert it and append a line with `kind: rejected_edit` to `.hardpass/lessons.jsonl`, holding `lesson` (the lesson's `id`), `edit` (what was changed) and `reason` (the measurement that rejected it), so the same idea is not tried again unexamined.
6. **Deliver a proposal.** Hand over the patch, the before and after results and a changelog entry. The owner decides the release. An installed skill never rewrites its own files during a run.

Stop after two rejected edits for the same lesson and report the evidence. A cycle uses the time and cost limits of the request that started it.

## 4. Edits this procedure may not make

- Lower a threshold, remove a required check, or relax an evidence kind so that existing work passes.
- Delete or weaken a verifier test, or change the rubric's scoring anchors.
- Change or delete an evaluation case because the candidate fails it. A case changes only with a separately stated changed requirement, judged under the frozen catalog.
- Widen authority to spend, publish, merge, install or edit files outside the proposal.
- Let the candidate judge itself. The new controller is exercised as the thing under test, never as the referee of its own acceptance.
- Claim an improvement beyond the measured cases, or count an unrun scenario as evidence.
- Remove, reorder or loosen the steps of sections 2 and 3: the thresholds, the frozen judge and held-out set, reproduction before the edit, and acceptance on the measurement.
- Change this section. The limits here change only when the owner asks for that change directly, never as the outcome of a cycle.

## Sources and scope

Original Hardpass procedure. It extends the existing self-maintenance rule in `SKILL.md` and has not been run end to end with a model.

- [Anthropic skill-creator](https://github.com/anthropics/skills/blob/main/skills/skill-creator/SKILL.md): baseline comparisons and measured iterations on a skill.
- [Superpowers writing-skills](https://github.com/obra/superpowers/blob/main/skills/writing-skills/SKILL.md): observe the failure without the change before writing the change.
- [SkillOpt](https://arxiv.org/abs/2605.23904): bounded add, delete and replace edits accepted only when validation improves, with rejected edits kept as feedback.
- [EvoSkill](https://arxiv.org/abs/2603.02766): skill revisions driven by analysis of execution failures.
- [Skill∞](https://arxiv.org/abs/2610.35434): improving the procedure that then improves the skills.

These papers report results for their own systems and benchmarks. They do not validate this procedure.
