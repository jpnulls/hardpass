# Changelog

## 3.0.2 · 2026-12-28

- A critic read “criteria IDs” as a field named `criteria_ids`. The verifier requires `criteria`, so an otherwise useful review could fail validation. Each packet now includes a blank `finding_template` outside the response, with `kind` and `evidence` when defect-bound scoring is enabled.
- Added a round-trip test through the CLI. Scoring, thresholds and validation rules are unchanged. Saved reports keep their original schema.

## 3.0.1 · 2026-12-28

- The verifier now rejects duplicate checks for one defect, including conflicting checks in either order. Previously the last entry won and could cause a false PASS.
- In defect-bound reviews, a check must point to an existing defect. References to preferences, negative indices and missing findings now return INVALID. A single disputed defect still blocks the review.

## 3.0.0 · Hardpass · 2026-12-27 (America/Sao_Paulo)

- Defect-bound scores (`defect_bound_scores`): a score may drop only for a finding marked as a reproducible defect; preferences are always minor; the controller records a reproduction for each serious defect. Added after the same page passed with one set of critics and failed with another.
- Repair rounds return to the same critic for each role, and their full review of the final candidate is final. A fresh set is added only when the user asks for independent confirmation or the work is a release.
- Installed specialist skills are handed the stage they cover (interaction craft, test-first change, diagnosis, code review, security review) when the stage is large enough to repay loading one; small or one-line tasks keep the adapted lens.
- Renamed the skill to **Hardpass**, invoked as `hardpass`, in its own repository. The package is `skills/hardpass`. Runs saved under `.proofcraft/` or `.gauntlet/` remain resumable. Earlier entries below keep the names in use when they were written.
- “Improve this” with an attached artifact now starts without questions, unless two readings would produce different deliverables and the artifact cannot settle which; then it asks one. The audience, purpose and constraints are read from the artifact and recorded as assumptions. Delivery is the artifact and the usual compact receipt, with the assumptions and main changes in at most five lines of it.
- Added a writing direction with preserve, evolve and explore modes. In evolve and explore, a text is rebuilt around the reader before it is polished, and rewrites should not converge on one voice. Text is worked and judged in its own language.
- Added a code-quality lens and `diffguard.py`, which reports added lines that skip a test, silence a lint or type error, exclude coverage or weaken a pipeline step, and test files, recognized by name, that are deleted or lose assertions. It reads a diff and runs nothing. Markdown and similar prose files are skipped, and an exceptions file records skips the user has approved, one line per skip.
- Added an optional code-graph capability for finding callers and tests of changed code.
- Added evaluation scenarios 11 and 12. Neither has been run with a model.

- A required check could pass without ever having failed, so a test too weak to notice the defect still satisfied the gate. Schema 3 contracts can now map checks to their inputs under test in `sensitivity_checks`. Each one needs a second captured attempt, `red_receipt`, in which the same frozen command failed by exit code while only those inputs differed from the reviewed candidate. A timeout, a launch error, a passing attempt, a failure on the candidate's own inputs or a changed test file blocks acceptance. The gate does not establish why the command failed. Contracts without the field keep their behavior and output. See the [replay](examples/check-sensitivity/README.md).
- Added diagnosis before repair to the engineering gate: reproduce with a failing command, test one stated cause at a time, and keep that command as the regression check.
- Added three optional capabilities: a capture route for rendered evidence, a deterministic design detector run as a captured check, and a scoped security review when a trust boundary changes. None is bundled or installed.
- Added a recursive improvement procedure. A recurring miss becomes a recorded lesson, then a case that fails on the current skill, then one bounded edit judged by the previous accepted version. The procedure applies to itself, may not weaken thresholds, checks or evaluation cases, and ends in a proposal for the owner.
- Added evaluation scenarios 9 and 10 for the known-bad receipt and for improvement under a fixed judge. Neither has been run with a model.
- Added verifier tests for the new field and for the diff guard. The command-gate suite also reruns with the field present and empty.

## 2.2.0 · 2026-12-27 (America/Sao_Paulo)

- A team could reuse the same artifact under a changed brief and carry over the wrong review. New schema 3 contracts can set `bind_reviews` to true. Each response must then match the contract, snapshot, evidence map and round. This prevents an evidence ID from silently changing meaning. Scored criteria cannot keep the default unfinished reason. The example enables it. Existing contracts keep their behavior.
- Added `critic-packet` to prepare one role at a time without distributing the other verdicts. The command runs locally and requires no model. Reviewer identity and production quality still need independent evidence.
- Removed the English-only instruction that could overwrite a product's language during repairs. The wizard and guide now distinguish the working language from the product locale.
- Added a portable Factory adapter. It explains when to apply specialist guidance, how to batch corrections and how to test for data loss that leaves counts unchanged.
- Fixed a false rejection when the Python API received a project root through a directory alias, including temporary folders on macOS. Files outside the resolved root remain rejected.


## 2.1.0 · 2026-12-05 (America/Sao_Paulo)

- Added schema 3 with required observable criterion meanings and an explicit `command_checks` map. Tasks without executable checks use an empty map; schema-1 and schema-2 records retain compatibility with limitations warnings.
- Added `gate.py run-check` to execute an authorized frozen argument list and capture the working directory, timeout, run/check identity, input hashes before and after execution, complete byte logs, exit result and elapsed capture window. Existing receipt paths are not overwritten; retries preserve failed attempts.
- Bound executable-check acceptance to the frozen command specification, run identity, declared input files and recorded logs in the reviewed snapshot. Failed, timed-out, launch-error, input-mutating or stale receipts cannot satisfy their command gate. `gate.py check` remains read-only; command capture is neither a sandbox nor authenticated attestation.
- Added a prebuild challenge for plausible wrong results that could pass the proposed checks, using meaningful known-bad fixtures where applicable. Content and Verification review this within the existing four-role workflow.
- Clarified early timing scope and self-maintenance: preserve the earliest observable start, disclose a late timing window, and freeze the old controller/rubric/verifier while evaluating their proposed replacement.
- Added a current primary-source comparison and explicit usage boundaries. No exclusive mechanism, comparative superiority or measured speedup is claimed.
- The [self-review campaign](examples/self-review-2026-12-06/README.md) records baseline observations, candidate test results and review status. Its folder uses the UTC date, December 6. Final review and publication evidence are recorded separately in the campaign receipt.

## Documentation and film branding · 2026-12-05

- Completed active JP Proofcraft branding across the film, captions, poster, cover, creator kit, and production docs. Updated the film’s installation selector to `jp-proofcraft`, showed until-pass as the default, and aligned the fourth critic with Verification.
- Preserved the published cinematic audio stream while rerendering the picture. The film remains an explicitly fictional workflow example.
- Corrected obsolete skill links, the creator kit’s invocation, upstream naming, and the root attribution path. Existing repository and Pages addresses remain compatible. Historical evidence is preserved.
- The installed skill remains version 2.0.1; this is a presentation and documentation update.
- A final currency audit verified the deployed guide and media, aligned the roadmap with completed tests, updated the issue-form version example, and separated browser playback evidence from offline film validation.

## 2.0.1 · 2026-12-05

- Ran all eight catalog scenarios, three blinded same-task controls, independent content/language/verification/design reviews with disclosed scopes, and actual cloud-browser visual checks. Published the artifacts and limitations in the [test campaign](examples/validation-2026-12-05/README.md).
- Added an explicit optional `execution_receipt` path. The controller writes this receipt after the gate; it is excluded from primary deliverables and the snapshot. Substantive reports remain reviewed deliverables. Four regression tests bring the verifier suite to 73 passing tests.
- Separated review-only assessment completion from the assessed target's status. A supported assessment of an incomplete post-and-demo bundle can pass while the original target remains BLOCKED.
- Made small-task records proportional, limited reference reads, and kept criterion judgments in one place. A copy retest reduced its receipt from 1,037 to 173 words; elapsed-time improvement was not demonstrated.
- Required complete command receipts for successful and failed checks, and explicit task-root fixture resolution. Historical missing logs remain disclosed rather than reconstructed.
- Required portable SVG/CSS control icons when font coverage is unverified. A missing-glyph defect was repaired and rendered again.
- Kept default threshold 9 and `max_rounds: null`. Blind comparisons tied with plain prompts in this limited sample; no general quality, speed, or originality advantage is claimed.

## 2.0.0 · 2026-12-05

- Renamed the invocation to **jp-proofcraft**, displayed as **JP Proofcraft**, by Jeferson Propheta. The repository URL remains stable; the canonical package is now `skills/jp-proofcraft`.
- Fixed intake so “use defaults” cannot bypass material audience, channel, outcome, or source decisions.
- Added seven task profiles with domain-specific criteria and per-deliverable acceptance. Verification includes Visual QA when relevant; the stable record key remains `visual_qa`.
- Added preserve/evolve/explore visual directions, compact concept selection, structural comparisons, and authorized local direction history. One chosen candidate is built.
- Fixed launch-copy evaluation and separated audience-facing content from run reports.
- Added schema-2 declared deliverables, typed evidence obligations, reviewer coverage, score/finding consistency, and recorded time/cost checks. Schema 1 remains readable with a limitations warning.
- Corrected the visual guide's universal motion/design instruction so nonvisual tasks receive appropriate defaults.
- Added an eight-case behavioral evaluation catalog. The validation record distinguishes executed trials, structural tests, and untested scenarios.

## 1.1.1 · 2026-12-05

- Made the setup wizard and autonomous until-pass default explicit. Round limits are optional and never inferred.
- Clarified that the first complete passing review is final; no duplicate four-critic confirmation is needed.
- Added regression coverage for continuing beyond two rounds, configured per-critic targets, and an explicit two-round limit; 42 tests pass.
- Added hard-cost-cap preflight and actual listening requirements for relevant media reviews.

## Demo soundtrack update · 2026-12-04

- Replaced the isolated plucked notes with an original cinematic score: sampled strings, low brass, a deep pulse, concert percussion, and a controlled build.
- Preserved the approved encoded video stream, timing, and captions.

## 1.1.0 · 2026-12-04

- Added a visual usage guide with a round selector, optional time limit, and copyable prompt.
- Added a 40-second Lemo-Opuscar workflow demo with English captions, original music, production source, and measured delivery checks.
- Added selective capability guidance for Agent-Reach retrieval and Hallmark interface checks.
- Added Hairline for useful line illustrations and Anatomy for necessary mechanism explanations, within the existing run budget.
- Added compact internal dispatch inspired by Caveman, with exact requirements and evidence preserved. Distinguished this adaptation from executing the upstream file compressor.
- Added public distribution guidance, a creator kit, an adoption plan, citation metadata, and issue forms.
- Kept one controller and four scoring critics. Optional capabilities share the same contract, evidence, and stopping rules.

## 1.0.1 · 2026-12-04

- Made the complete workflow English-only, including intake, examples, critic instructions, reports, metadata, and generated text.
- Set the example contract's working language and locale to English.

## 1.0.0 · 2026-12-04

- Released the four-critic build, review, and repair workflow with a default target of 9/10 in each category.
- Added fixed rounds, time and cost limits, evidence reuse, final review requirements, and explicit terminal states.
- Added the Emil/Apple, Unslop, Humanizer, and Ponytail craft adapters.
- Added the Python evidence verifier, contract template, and deterministic tests.
