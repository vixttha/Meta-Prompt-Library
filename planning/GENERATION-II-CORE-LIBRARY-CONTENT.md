# Generation II — Core Library Content

**Status:** Planning candidate only — not implementation authority  
**Planning branch:** `planning/g2-core-library-content`  
**Baseline:** `159f18e9b8783f5f09e12652172fad5820460c37` (Generation I integrated main)  
**Product:** Meta-Prompt-Library  
**Scope:** First authorized content tranche, limited to the nine candidates marked “First batch: Yes” in the Generation I candidate catalog.

## 1. Objective

Plan the first usable body of canonical, independently reusable meta-prompts without changing the product's identity or turning the library into a software platform.

Generation II is intended to prepare nine individual prompt records for later separately authorized creation and acceptance. Each entry must work as a standalone instruction in an existing capable human/agent workflow, within its stated applicability and capability limits.

The product remains:
- universal and composable, with engineering as the initial domain rather than the only domain;
- equally usable by humans and existing agents;
- documentation-only, provider-independent and advisory;
- independent of BNAI, A.R.C.H, Provenistem, any particular model, CLI, MCP server, runtime, database, backend or recommendation engine.

**This document does not create any official prompt body, issue canonical prompt IDs, authorize implementation, or authorize publication.**

## 2. Authoritative planning inventory — nine first-batch candidates

The following planning IDs are inherited from `CATALOG.md`. They are not canonical prompt IDs.

| Planning ID | Candidate | Proposed primary category | Core distinction to preserve |
|---|---|---|---|
| A01 | Targeted Project Catch-Up | Project Recovery and Continuity | Fast, focused recovery of the current project state and next safe step; avoid unnecessary full-history reconstruction. |
| A02 | Comprehensive Project Recovery | Project Recovery and Continuity | Broad recovery and reconciliation when the project has lost continuity or its current state is unclear. |
| A05 | Project Continuation Assessment | Project Recovery and Continuity | Decide whether and how work should continue, pause, change direction or stop; advisory, not execution authority. |
| B01 | Targeted Bug Investigation | Defect Investigation | Investigate a known symptom or reported defect and establish what can actually be reproduced or supported. |
| B02 | Comprehensive Bug Detection | Defect Investigation | Systematically search a declared scope for defects without assuming that defects must exist or claiming exhaustive coverage. |
| B04 | Conflict Detection | Conflict and Requirements Analysis | Find contradictory requirements, instructions, implementation, configuration, evidence or assumptions; do not silently resolve them. |
| B06 | Feature Reconciliation | Gap and Functional Integrity | Compare intended, recorded, implemented, tested and delivered capabilities; preserve uncertainty and original intent. |
| C02 | Evidence-Based Verification | Verification and Validation | Verify specific claims or requirements against exact sources and actual evidence, including truthful not-tested and inconclusive outcomes. |
| C04 | Adversarial Review | Auditing and Adversarial Review | Challenge a scoped candidate for failure, misuse, edge cases, contradictions and unsupported claims rather than merely confirming the author's expectations. |

The canonical candidate catalog remains authoritative for the full inventory and dispositions: 49 original candidates accounted for; 40 retained, four conditional, three consolidated and two deferred. No other candidate is promoted by this plan.

## 3. Planned work packages

### WP01 — Project recovery and continuity
Candidates: A01, A02, A05.

- Define a sharp boundary between targeted catch-up, comprehensive recovery and continuation decision support.
- Recover from available source material and exact current state; do not ask the user to repeat information already available.
- Separate current verified state, historical facts, unresolved obligations, assumptions, unknowns and recommendations.
- Identify the most useful next action without assuming authority to perform it.
- Avoid turning every catch-up into an exhaustive audit.

### WP02 — Defect investigation
Candidates: B01, B02.

- Distinguish a known-symptom investigation from broad, scoped defect discovery.
- Define evidence requirements for reproduction, suspected cause, confirmed cause, severity, impact and confidence.
- Permit clean results and “not reproduced”; do not force findings or invent defects.
- Disclose unavailable tools, test environments, permissions and coverage.
- Do not change code, configuration, data or repository state unless separately authorized.

### WP03 — Conflict and feature reconciliation
Candidates: B04, B06.

- Distinguish finding a conflict from reconciling the actual feature state.
- Compare canonical requirements, decisions, implementation, tests, documentation and delivery evidence where available.
- Preserve conflicting source claims with provenance; do not select a convenient authority without a valid precedence rule.
- Classify missing, partial, inconsistent, duplicated, superseded and unknown states only when supported.
- Do not silently delete, rewrite or downgrade original requirements or decisions.

### WP04 — Verification and adversarial review
Candidates: C02, C04.

- Distinguish criteria-based verification from an adversarial challenge.
- Bind claims to exact source revisions, evidence and test results where available.
- Define PASS, FAIL, PARTIAL, NOT TESTED, NOT APPLICABLE and INCONCLUSIVE without conflating them.
- Challenge both positive and negative claims; include edge cases and clean baselines where relevant.
- State whether review was performed by the same agent or an independent reviewer. Never imply independence when it did not occur.

### WP05 — Cross-prompt consistency and candidate reconciliation

- Compare all nine bodies against one another for duplicate objectives, conflicting authority, inconsistent terminology, incompatible stop conditions and unnecessary repeated work.
- Confirm each remains independently usable; cross-references may help discovery but must not be required to execute an individual prompt.
- Evaluate the provisional Project Recovery family (A01/A02) and Bug Investigation family (B01/B02) only after actual bodies exist. Retain a family only if genuine alternative value is demonstrated.
- Preserve COM-01 and COM-03 as later composition pilot candidates. Do not create or test combinations in Generation II; components must first have accepted exact versions. Combination construction and combined-use evaluation remain a separate scope.

### WP06 — Content quality, provenance and maintainer verification

- Apply the Generation I Individual Prompt, Classification, Quality and Evidence, Versioning and Lifecycle, Composition, and Contribution and Maintenance standards.
- Record source provenance, applicability, limitations, capability requirements, authority boundaries, outcomes and exact version history.
- Review third-party text, rights, attribution and license coverage before any affected distribution. The Generation I notice does not automatically cover future prompt bodies.
- Extend the existing lightweight maintainer verification only as necessary for the authorized Generation II snapshot. This is not a user-facing feature, runtime, CLI or mandatory dependency.
- Preserve all existing Generation I files, history, licenses, candidate dispositions and verification boundaries.

## 4. Required standard for each individual prompt

Every candidate must become a complete, independently understandable record containing, as applicable:

1. Stable canonical identity and content version, separate from record revision.
2. Clear title, objective and distinct value.
3. Suitable circumstances and explicit non-applicability.
4. Required inputs and context; use available context before asking for missing essentials.
5. Required and optional capabilities, provider/tool limitations and reduced-scope alternatives.
6. Complete copyable instruction body, not an excerpt dependent on another library entry.
7. Scope, authority, privacy and trust safeguards appropriate to the task.
8. Expected outputs and observable completion conditions.
9. Evidence and verification requirements, including honest partial and blocked outcomes.
10. Known limitations, assumptions and uncertainty.
11. Meaningful relationships and compatibility notes, without creating dependencies.
12. Provenance, rights status, evaluation status and version history.

Avoid fixed boilerplate where it adds no value. No prompt may require BNAI, A.R.C.H, Provenistem, GitHub, a particular model, a particular vendor, a local runtime, a CLI or MCP. Tool use is conditional on what the receiving environment actually provides and authorizes.

## 5. Universal reusability requirements

- Engineering is the first focus, but prompts must be adaptable to other meaningful project types where the objective applies.
- Keep technology-specific examples optional and clearly labeled; do not hardcode languages, platforms, repositories or agent frameworks without task-specific justification.
- Preserve the distinction between analysis, recommendation, verification and execution.
- Do not claim a prompt can inspect sources, run tests, access files or mutate a repository unless the receiving agent actually has that capability and authorization.
- Require exact evidence when claims depend on files, branches, commits, tests or external facts; otherwise disclose uncertainty.
- Prefer a minimum sufficient context and one coherent objective per prompt.
- Ask only essential clarifying questions; do not create unnecessary questionnaires.
- No automatic loops, mandatory multi-agent workflows, forced triple-checking for every user task, or invented completion guarantees.
- A prompt must remain useful when optional tools or integrations are unavailable.

## 6. Distinctness and overlap risks to resolve

| Pair | Risk | Required reconciliation |
|---|---|---|
| A01 vs A02 | Both may summarize project state. | A01 is deliberately focused and fast; A02 performs broad recovery and contradiction/history reconciliation when justified. |
| A01 vs A05 | Catch-up may drift into a continue/stop decision. | A01 reports current state and next safe step; A05 explicitly evaluates continuation choices and trade-offs. |
| A02 vs A05 | Recovery may imply a recommendation to resume. | Recovery establishes facts; continuation assessment evaluates whether resuming is worthwhile. |
| B01 vs B02 | Targeted and comprehensive bug work may duplicate steps. | B01 starts from a known symptom; B02 defines and reports bounded search coverage without promising exhaustive discovery. |
| B04 vs B06 | Conflicts may be mistaken for missing features. | B04 identifies contradictions; B06 reconciles intended capability against evidence of actual state. |
| C02 vs C04 | Both may inspect correctness. | C02 verifies declared criteria; C04 actively challenges assumptions, attack surfaces and failure paths. |
| A02 vs B02 | Recovery may expand into whole-project bug hunting. | Keep bug discovery out of recovery unless a concrete defect signal justifies a separate scoped investigation. |
| B06 vs C02 | Feature status may be marked verified without evidence. | B06 reconciles feature state; C02 independently verifies specific claims against criteria and evidence. |

Any unresolved material overlap or contradictory instruction blocks acceptance of the affected candidate.

## 7. Acceptance criteria for Generation II

Generation II may be considered complete only when all applicable criteria below are supported by the exact candidate:

- G2-AC01: Exactly the nine authorized first-batch planning candidates are represented; no other prompt is silently added.
- G2-AC02: Each prompt has one clear primary objective and demonstrably distinct value.
- G2-AC03: Every prompt is complete and independently usable under the Individual Prompt Standard.
- G2-AC04: Each prompt is provider-independent and capability-aware, with honest reduced-scope behavior.
- G2-AC05: Authority, privacy, trust and user-approval boundaries are preserved.
- G2-AC06: Evidence, completion, uncertainty, failure and stop conditions are explicit and truthful.
- G2-AC07: The nine bodies contain no material contradiction, accidental dependency or unnecessary duplicated work.
- G2-AC08: The original 49-candidate inventory, dispositions, category concepts and deferred/consolidated responsibilities remain traceable.
- G2-AC09: No family or combination is declared official without separate distinct-value, compatibility and evidence review.
- G2-AC10: Rights and provenance are reviewed for all material included in the candidate; the foundation notice is not assumed to cover future prompt bodies.
- G2-AC11: Exact IDs, versions, source revisions, history and candidate disposition are internally consistent.
- G2-AC12: Structural and link checks pass; appropriate scenario dry-runs and adversarial checks are recorded with their real scope and limitations.
- G2-AC13: Practical effectiveness is not claimed without actual scenario evidence. Same-agent review is not represented as independent review.
- G2-AC14: The lightweight maintainer check covers the exact authorized candidate without creating a product runtime or user dependency.
- G2-AC15: No Generation I document, license, history, branch or existing verification boundary is unintentionally changed.
- G2-AC16: The candidate remains planning/development material until exact owner approval for integration and separate publication authorization.

## 8. Explicit exclusions

Generation II planning does not authorize:

- Creating or publishing any official prompt body.
- Issuing canonical prompt IDs or declaring families/combinations official.
- Creating all 49 candidates, a fixed 500-prompt library or a fixed 30-category taxonomy.
- Building a recommendation engine, application, database, CLI, MCP server, runtime, scheduler or backend.
- Making A.R.C.H or Provenistem a required library dependency.
- Integrating to `main`, publishing a release or changing the adopted license.
- Modifying unrelated repositories or external records.
- Advanced qualification or claims of universal effectiveness.

A.R.C.H adoption is a separate optional maintainer workstream. It must not become a prerequisite for using Meta-Prompt-Library.

## 9. Proposed execution order after separate authorization

1. Confirm this plan and the exact G2 development scope.
2. Create the dedicated development branch from the approved main baseline.
3. Construct the nine individual prompt records in the four work packages above.
4. Reconcile distinctness and cross-prompt consistency.
5. Complete rights/provenance and proportionate quality/evidence review.
6. Run the bounded maintainer verification and record exact candidate evidence.
7. Stop at exact-candidate review; request separate owner integration approval.
8. Treat official publication as a later, separately authorized decision.

**Current disposition:** planning only. No prompt body, canonical ID, official family, official combination, integration or release has been created or authorized by this document.
