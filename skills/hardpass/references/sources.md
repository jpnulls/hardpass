# Sources, attribution, and boundaries

Hardpass is an original orchestration skill authored by **Jeferson Propheta**. Sources were reviewed on **2026-12-04**; the agent-browser, Impeccable, security-audit-skill, Superpowers, Matt Pocock, Addy Osmani, andrej-karpathy-skills and Graphify rows were added on **2026-12-27**. The bundled lenses are concise, newly worded adaptations; they do not install or reproduce entire upstream skills. Upstream projects may change after this date. No affiliation or endorsement is implied.

## Specialist sources

| Source | Author / license | Use in this package |
| --- | --- | --- |
| [Emil Design Engineering](https://github.com/emilkowalski/skills/blob/main/skills/emil-design-eng/SKILL.md) | Emil Kowalski; [MIT](https://github.com/emilkowalski/skills/blob/main/LICENSE) | Interaction craft and appropriate motion, summarized in `craft.md`. |
| [Apple Design](https://github.com/emilkowalski/skills/blob/main/skills/apple-design/SKILL.md) | Emil Kowalski; MIT as above | Immediate feedback and interruptible movement. This is Emil's interpretation of Apple talks. |
| [Designing Fluid Interfaces](https://developer.apple.com/videos/play/wwdc2018/803/) | Apple, WWDC 2018 | Primary conceptual reference, linked rather than redistributed. |
| [Unslop](https://github.com/heydamir/unslop) | Damir Sokolovsky; [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | Product-specific visual direction and refinement. Adapted into the Design lens; the original multi-pass workflow is replaced by the shared Hardpass controller. |
| [Humanizer](https://github.com/blader/humanizer) | Siqi Chen; [MIT](https://github.com/blader/humanizer/blob/main/LICENSE) | Natural editorial voice and preservation of supported meaning. Condensed into the Language lens. |
| [Ponytail](https://github.com/DietrichGebert/ponytail) | DietrichGebert; [MIT](https://github.com/DietrichGebert/ponytail/blob/main/LICENSE) | Minimal complete implementations and meaningful checks. Adapted in `engineering.md`; no global hooks or persistent plugin state. |
| [Agent-Reach](https://github.com/Panniantong/Agent-Reach) | Agent Eyes; [MIT](https://github.com/Panniantong/Agent-Reach/blob/main/LICENSE) | Optional read-only source retrieval. The Content critic still verifies claim support. Adapted in `integrations.md`; no automatic installation or session transfer. |
| [Hallmark](https://github.com/Nutlope/hallmark) | Hallmark contributors; [MIT](https://github.com/Nutlope/hallmark/blob/main/LICENSE) | Relevant design and visual-audit principles. This is Nutlope's design skill, not the separate engineering daemon. Its additional production loop is not imported. |
| [Hairline](https://github.com/lucasmarkes/hairline) | Lucas Marques; [MIT](https://github.com/lucasmarkes/hairline/blob/main/LICENSE) | Optional useful line illustrations, restrained interaction, and still-state craft. No toolkit is bundled. |
| [Anatomy](https://github.com/wheresryan22/anatomy) | Ryan; [MIT](https://github.com/wheresryan22/anatomy/blob/main/LICENSE) | Necessary mechanism explanations with a verified model and budget-aware visual scope. No geometry kit is bundled. |
| [Caveman / caveman-compress](https://github.com/JuliusBrussee/caveman) | Julius Brussee; [Apache-2.0 for current v3+](https://github.com/JuliusBrussee/caveman/blob/main/LICENSING.md) | An original concise-dispatch adaptation and optional named-file compression. No upstream source is bundled; older directory listings may show an obsolete MIT label. |
| [agent-browser](https://github.com/vercel-labs/agent-browser) | Vercel Labs; Apache-2.0 | Optional capture route for rendered evidence, described in `integrations.md`. No tool is bundled or installed. |
| [Impeccable](https://github.com/pbakaus/impeccable) | Paul Bakaus; Apache-2.0 | Its deterministic `detect` command as an optional captured check. No rules or source are bundled. |
| [security-audit-skill](https://github.com/cloudflare/security-audit-skill) | Cloudflare; MIT | The lead-then-disproof discipline for changed trust boundaries. The multi-phase audit is not imported. |
| [Superpowers](https://github.com/obra/superpowers) | Jesse Vincent; [MIT](https://github.com/obra/superpowers/blob/main/LICENSE) | `systematic-debugging` and `verification-before-completion` inform diagnosis before repair in `engineering.md`. |
| [Matt Pocock's skills](https://github.com/mattpocock/skills) | Matt Pocock; MIT | `diagnosing-bugs` and `tdd` inform the failing-command-first repair and known-bad receipts. |
| [Addy Osmani's agent-skills](https://github.com/addyosmani/agent-skills) | Addy Osmani; MIT | Behavior-preserving simplification, change sizing and silenced-check detection inform `code-quality.md`. |
| [andrej-karpathy-skills](https://github.com/multica-ai/andrej-karpathy-skills) | multica-ai; MIT | Changes limited to the request, in `code-quality.md`. |
| [Graphify](https://github.com/Graphify-Labs/graphify) | Graphify Labs; license not verified here, so nothing from it is adapted or bundled | Optional caller and test lookup, in `integrations.md`. Nothing is bundled. |
| [Gauntlet Loop reference](https://github.com/robonuggets/gauntlet-loop) | Jay E at RoboNuggets; CC BY 4.0; technique credits Matt Shumer | Reference-based criticism and concern about score inflation. This package executes its own four-critic loop and adds fixed criteria, evidence verification, budgets, and state. |

Retain these credits and indicate changes when redistributing adaptations. Own authorship of this controller does not transfer ownership of upstream contributions. Upstream MIT notices apply to any upstream text/code later copied substantially; this package links upstream projects and supplies original paraphrases, not their implementations.

[Lemo-Opuscar](https://github.com/lemomo-ai/lemo-opuscar) is an optional, separately obtained video-production capability, used for this project's requested demo. Its code is MIT; its current guide/style Markdown has separate [CC BY-NC 4.0 terms](https://github.com/lemomo-ai/lemo-opuscar/blob/main/LICENSE) with permission for output films. We do not redistribute or relicense its production guides inside this package. Verify its current terms before using or redistributing upstream materials.

## Primary engineering references

- [Building effective agents](https://www.anthropic.com/research/building-effective-agents), Anthropic, 2024-12-19: simple orchestration patterns, parallel evaluation, and evaluator–optimizer loops. Use architectural ideas; the page notes that tooling has since changed.
- [Demystifying evals for AI agents](https://www.anthropic.com/research/demystifying-evals-for-ai-agents), Anthropic, 2026-01-09: outcomes and actual tool evidence matter more than an agent's claim of success.
- [Harness design for long-running application development](https://www.anthropic.com/research/harness-design-long-running-apps), Anthropic, 2026-03-24: independent evaluation, practical design criteria, and the possibility of plateauing or regressing results.
- [Building strong safety evaluations](https://www.anthropic.com/research/building-strong-safety-evaluations), Anthropic, 2026-11-13: measurement validity and documented grading. Applying these measurement disciplines to creative review is our engineering inference, not a claim that this article validates artistic scores.
- [Agent Skills specification](https://agentskills.io/specification): portable `SKILL.md` packaging and progressive disclosure.

## Recursive improvement

The procedure in `self-improvement.md` is original. Its references to Anthropic's skill-creator, Superpowers' writing-skills (MIT), SkillOpt, EvoSkill and Skill∞ are listed in that file. The skill-creator and the three arXiv papers are cited as reading only: no text, code, prompt or benchmark from them is adapted or bundled, so their licenses are not restated here, and their reported results do not validate this procedure.

## What is original here

The four-role rubric, compact intake, round definition, dependency-aware review policy, acceptance predicate, stopping rules, record protocol, Python verifier, and tests were written for this package. The default threshold of nine and the stagnation policy are configurable product choices, not scientifically proven universal constants.

Do not describe this skill as proven to produce a particular speedup, guaranteed AAA results, human authorship, or AI-detector evasion. It makes quality requirements inspectable and repeated work more selective. Its real performance depends on the host model, available tools, artifact, and chosen scope.


## Version 2: task fit, evaluation, and visual direction

The task profiles, typed coverage protocol, and preserve/evolve/explore policy are original Hardpass synthesis. Sources inform choices; they do not establish this skill's measured superiority or a guarantee of original output.

- [Agent Skills: evaluating output quality](https://agentskills.io/skill-creation/evaluating-skills): realistic tasks, isolated runs, edge cases, and comparisons against a baseline.
- [Anthropic frontend-design skill](https://github.com/anthropics/skills/blob/main/skills/frontend-design/SKILL.md): subject-specific visual decisions and critique before implementation. Consult its own license before redistributing upstream files; no upstream file is bundled here.
- [Apple Human Interface Guidelines: branding](https://developer.apple.com/design/human-interface-guidelines/branding): identity with usable, familiar behavior.
- [Emil Kowalski: You Don't Need Animations](https://emilkowal.ski/ui/you-dont-need-animations): purpose and frequency of use govern motion.
- [Vercel: how to prompt v0](https://vercel.com/blog/how-to-prompt-v0): concrete product, context, and constraints. No v0-specific performance result is claimed for Hardpass.
- [Wadinambiarachchi et al., CHI 2024](https://arxiv.org/abs/2403.11164): an image-ideation experiment found fixation on initial examples. Its setting does not prove universal model behavior or validate our comparison heuristic quantitatively.
