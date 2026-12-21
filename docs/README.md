# OCC documentation map

Last reviewed: 2026-12-20. This is the routing guide for the documentation in this folder. It records where material belongs and the close-out rule for a change.

## Where each kind of record goes

| Material | Home | Rule |
| --- | --- | --- |
| Agent working notes | [`../AGENTS.md`](../AGENTS.md) | Environment and routing for AI agents (macOS/zsh copy-paste rules, Docker preflight, checkout checks). Read with the authoritative project docs. |
| Dated handover or session wrap-up | [`handover/`](handover/) | Point-in-time state of a change or session: what changed, verification, outstanding work and **lessons learned**. Never the only home for a durable lesson. |
| Durable lessons | [`lessons/`](lessons/) | Cross-session lessons, corrections and practices to keep. Canonical index: [lessons/README.md](lessons/README.md). |
| Content-design baseline and review | [`content-design/`](content-design/) | Phase 0/0.1 baseline, published Phase 1A/1B changes, close-out, and the completed Phase 1C navigation implementation. Phase 1C merged as `b8e2b4c5` and its reviewed baseline was promoted. The Phase 1D.1 Adoption page-navigation pilot is approved for merge but not yet merged. Start with [content-design/README.md](content-design/README.md). |
| Point-in-time review or audit | [`reviews/`](reviews/) | Evidence-based assessment with a scope, date and disposition. Do not use this folder as the lessons archive. |
| Proposed assurance method or manual review plan | [`assurance/`](assurance/) | Design or plan, not evidence that it happened. See [assurance/README.md](assurance/README.md). |
| Architecture decision | [`adr/`](adr/) | Accepted decision record with status and consequences. Add a new ADR or supersede an old one; do not rewrite history silently. See [adr/README.md](adr/README.md). |
| Active implementation plan | [`plans/`](plans/) | Current plan with status and acceptance criteria. This includes [diagrams.md](plans/diagrams.md) and [patient-journey-illustrations.md](plans/patient-journey-illustrations.md). |
| Research note or working paper | [`research/`](research/) | Sources, interpretation and limits. Empirical records stay in `data/research.json`; the proposed agenda is `data/research-programme.json`. |
| MCP contract and operations | [`mcp/`](mcp/) | The shared read-only contract, deployment history and evaluation. Lessons from that work are in [lessons/mcp-contract.md](lessons/mcp-contract.md). |
| Profiles, procurement and adoption guidance | [`profiles/`](profiles/), [`procurement/`](procurement/), [`adoption/`](adoption/) | Domain guidance, not assurance evidence. |
| Software method and evidence notes | [`software/`](software/) | Method, limits and dated snapshots for software records. |
| Included third-party licence texts | [`licenses/`](licenses/) | Upstream licence text for included third-party code; notices and attribution stay in [`THIRD-PARTY-NOTICES.md`](../THIRD-PARTY-NOTICES.md) and [`attribution.md`](attribution.md). |

## Close-out rule

Every dated handover or wrap-up must contain a level-two `Lessons learned` section. That section must either:

- name the new or changed durable lesson and link to its entry in [`lessons/`](lessons/), or
- state clearly that there are no new durable lessons.

The durable lesson belongs in `lessons/`, not only in the handover. The handover can keep a short summary. A "Reflections" heading alone is not a substitute for the explicit `Lessons learned` section and link. The full checklist is in [handover/README.md](handover/README.md).

Put the handover and its lessons entry in the same pull request as the change. Do not rely on a later cleanup to reconstruct what was learned.

## Reviews, assurance and lessons are different

- `assurance/` holds **proposed methods and review plans**. A plan has not assessed anything.
- `reviews/` holds **dated reviews and audits**. A review records a disposition about a particular scope; it may produce a lesson, but the durable lesson is filed under `lessons/`.
- `lessons/` holds **what to do differently next time**, with dates and links to the evidence or handover that prompted it.

At 2026-12-21, `data/assessments.json` contains seven assessment records: all seven record local automated API-test results (EHRbase pass; CaboLabs partial; HAPI FHIR pass; FerroEHR pass; OpenCR partial; Snowstorm pass; X-Road partial); none is proposed. No independent OCC assessment has been accepted. Do not describe a plan, a local run or a review as independent assurance. See the [software assessment programme](assurance/assessment-programme.md), the [CaboLabs retrieval finding](reviews/2026-12-21-cabolabs-lhr-retrieval.md), the [exchange kit](assurance/occ-exchange-r001-test-kit.md), the [registry kit](assurance/occ-registry-r001-test-kit.md), the [terminology kit](assurance/occ-terminology-r002-test-kit.md), the [mediator kit](assurance/occ-information-mediator-r001-test-kit.md) and the [FerroEHR LHR run](../../demo/lhr-assessment/evidence/ferroehr-run.json).

## Architecture decisions

[adr/README.md](adr/README.md) is the index. The six original decisions (0001–0006) are still accepted and were reviewed on 2026-12-18. Decisions from the governance, research-programme, MCP and requirements-provenance work are recorded as 0007–0010. Update the index and add a new ADR when a decision changes; an accepted ADR is superseded, not silently rewritten.

## Plans and diagrams

The diagram plan was moved to [`plans/diagrams.md`](plans/diagrams.md) on 2026-12-18; `assets/diagrams/` remains the asset directory, not a documentation folder. `plans/` is the single home for current implementation plans.

## Status

This map is maintained by normal pull-request edits. It is not generated. If a new documentation folder is added, add a row here and use the same three-way distinction: state, review or evidence, and durable lesson.
