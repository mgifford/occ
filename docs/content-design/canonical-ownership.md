# Canonical content ownership proposal

Status: **proposal for review**, 2026-12-19. This map does not move or delete any
content. It gives a preferred home so later changes can link to an owner instead of
growing another parallel explanation.

## Rules for using this map

- The owner is the place to change a definition, claim, scope or qualification.
  Other pages may keep a short contextual summary and a link when it helps a reader.
- Raw structured facts belong in `data/*.json`, not in a page-specific copy.
  Pages and API views are rendered from that source.
- Evidence and interpretation remain distinct. The owner of an explanation does not
  automatically own the underlying evidence claim.
- Glossary entries may define a term briefly for every page that uses it. A glossary
  definition does not outrank the domain page for a substantive explanation.
- Contextual repetition is valuable when it answers the question a reader arrived
  with. Unnecessary duplication repeats the same long explanation with no distinct
  audience or purpose.
- No repeated content was removed during Phase 0. Remove or shorten a summary only
  after a verified correction and a content review.

## Topic ownership map

| Topic | Where it appears now | Preferred canonical home | Boundary for contextual summaries | Assessment |
| --- | --- | --- | --- | --- |
| Patient-centred care | Home “Four freedoms”, journeys, assurance research evidence; `docs/adoption/patient-charter.md`, `docs/adoption/patient-burden.md`, `docs/research/patient-experience.md` | Public proposition: [Home four freedoms](../../index.html#four-freedoms-one-goal). Concrete care expression: [journeys](../../journeys.html). Design-objective source: [patient charter](../adoption/patient-charter.md). | Other pages may say what the person experiences. Do not create a second charter or a generic “about patients” page. | The current summaries are contextual; no deletion needed. Clarify which is a commitment and which is research evidence. |
| Patient information continuity | Home and architecture, journeys, `data/governance.json` principle, research evidence, requirements OCC-LHR/OCC-PATIENT; `docs/research/continuity-without-permanent-access.md` | [Architecture: information continuity](../../architecture.html#information-continuity) and [principle](../../architecture.html#principle-patient-centred-information-continuity) for the proposal; journeys for examples; research records for evidence. | Product and adoption pages may summarise “the record follows the person”. Do not promise universal access or a legal right. | The topic is repeated appropriately as promise, design and evidence; the boundary between continuity and authorization is already explicit. |
| openEHR, FHIR and terminology roles | Home and architecture, `who-dpi-h.html`, `building-blocks.html`, `software.html`, glossary and ADR 0001/0002; `docs/profiles/terminology.md`, `docs/reference-implementations/` | [Architecture: standards and their responsibilities](../../architecture.html#standards-and-their-responsibilities), constrained by ADR 0001 and ADR 0002. Terminology profile detail belongs in [profiles/terminology](../profiles/terminology.md). | Short role statements on Home, building blocks and software are helpful orientation. Do not restate openEHR as an optional substitute for itself. | Good separation of architectural authority and profile detail. Terminology licensing is a distinct owner (`docs/research/terminology-licensing.md`). |
| Incremental modernization | Home “Start where you are”, `adoption.html`, `architecture.html#coexistence-with-existing-systems`, `sandbox.html`, `gaps.html`, `data/transitions.json`, procurement guidance, synthetic migration evidence | [Adoption](../../adoption.html) for the public pathway; `data/transitions.json` for pattern definitions and rules. [Strangler Fig](../../adoption.html#strangler-fig-overview) and [data-first](../../adoption.html#data-first) are distinct entries. | Home and related pages should summarize the route and link to Adoption. Do not duplicate the pattern library or imply that one pattern is mandatory. | The most important ownership issue for the next phase. It is currently distributed across a very long Adoption page and several other homes. |
| Clinical modeling | Architecture model sections, [building-blocks models](../../building-blocks.html#models), `who-dpi-h.html`, software capability records, glossary, `docs/reference-implementations/`, `demo/anc-pilot/` | [Architecture: the clinical model belongs to the care community](../../architecture.html#the-clinical-model-belongs-to-the-care-community) for the concept. [Clinical knowledge and models](../../building-blocks.html#models) for the capability and links. | Software and migration pages may describe how a product or workflow uses models. Do not present a template as a validated clinical model without review. | Good distinction between concept, capability, products and evidence. Keep ANC mapping evidence out of generic definitions. |
| Clinical safety | Architecture principles and cross-cutting requirements, `assurance.html#workflow-and-safety`, requirements OCC-PATIENT-R011/OCC-CLINICAL, `docs/research/clinically-led-design.md`, journey failure/fallback text | No single public synthesis exists today. Proposed provisional owner: [assurance: workflow and safety](../../assurance.html#workflow-and-safety), linked from architecture and journeys. The clinical design authority remains [clinically led design](../research/clinically-led-design.md). | Safety limits may appear in every product, migration and AI description. They should be concise and link back rather than create competing definitions. | Under-owned rather than over-duplicated. A future editorial review should decide whether one public explanation is needed; no new page was created. |
| Authorization and permitted access | Architecture [dynamic authorization model](../../architecture.html#authorization-model) and lifecycle, `data/governance.json`, [ADR 0007](../adr/0007-authorization-separate-from-record-continuity.md), [sandbox experiment](../../sandbox.html#authorization-experiment), research and assurance standards evidence, `docs/profiles/consent.md` | [Architecture: authorization model](../../architecture.html#authorization-model) and [authorization lifecycle](../../architecture.html#authorization-lifecycle); [ADR 0007](../adr/0007-authorization-separate-from-record-continuity.md) for the boundary. Sandbox owns the synthetic experiment write-up. | Other pages may state “permission follows current circumstances”. Do not collapse consent, identity, authentication and legal authority into one label. | Strong distinction exists. Preserve it and avoid calling the local policy experiment a production authorization service. |
| Software evaluation | `software.html`, `docs/software/*`, `data/software.json`, `data/software-health.json`, `data/software-technical.json`, `assurance.html#evidence-strength`, `docs/reviews/` and `docs/software/capabilities.md` | Public directory: [software.html](../../software.html). Method: [software methods](../software/). Evidence interpretation: [assurance: evidence strength](../../assurance.html#evidence-strength). | Procurement pages may summarize licensing and ratings; they should name the separate dimensions and link to the canonical record. | The catalogue combines many signals. The main ownership risk is treating community-health, maturity, documentation and clinical assurance as one score. The pages already state these are separate; keep that boundary prominent. |
| Community Health | [Software: Community Health labels](../../software.html#community-health-labels), `docs/software/health-snapshot.md`, `docs/software/community-health-methodology-v2.md`, [Community and offline care](../../building-blocks.html#community-and-offline-care), [community clinic journey](../../journeys/community-clinic.html) | For the heuristic label: [software.html — Community Health labels](../../software.html#community-health-labels) plus its method docs. For care delivered in a community setting: the journey and the `offline` block. | Do not use “Community Health” as an unqualified synonym for either the software-governance heuristic or community-based clinical care. A future naming decision should disambiguate them. | **Known ambiguity.** No wording change was made in Phase 0 because a new label affects many records, tests and translations. |
| Procurement | [Adoption](../../adoption.html), procurement and migration-package sections, software licensing/filter labels, `docs/procurement/guidance.md`, `docs/procurement/patient-criteria.md`, `data/transitions.json` packages, `data/governance.json` acceptance evidence | [Procurement guidance](../procurement/guidance.md) for method and sample clauses; [Adoption modular acquisition packages](../../adoption.html#modular-acquisition-packages) for the public overview. | Individual pages may name requirements and acceptance evidence. Do not turn examples or candidate software into procurement recommendations. | Repeated links are mostly navigational. A future pass should identify which one of the adoption sections is the primary entry for each procurement job. |
| WHO DPI-H alignment | [who-dpi-h.html](../../who-dpi-h.html), `data/who-dpi-h*.json`, Home and architecture summaries, gaps G32 and research questions | [WHO DPI-H alignment page](../../who-dpi-h.html) for OCC's interpretation; the five `data/who-dpi-h*.json` records for source, goal, component and review data. | Other pages may state a candidate relationship and link. Do not present an OCC mapping as WHO conformance, adoption or endorsement. | Good source/data separation. Preserve the WHO/ITU joint attribution and the distinction between the Draft V1.0 PDF and the separately recorded online folio. |
| Research methodology | [Research](../../research.html#research-methods), `docs/research/research-protocol.md`, `docs/data-format.md`, `docs/reviews/`, `api/knowledge.json` manifest | [Research protocol](../research/research-protocol.md) as the method source; [research methods](../../research.html#research-methods) is its public route. `docs/data-format.md` owns field-level provenance semantics. | Research pages and evidence cards may state their own scope and limits. Do not create another methodology layer or replace the existing evidence model. | Good, but the public route is not prominent relative to the long reference list. |
| Evidence strength | [Assurance: evidence strength](../../assurance.html#evidence-strength), `data/assessments.json`, `data/governance.json` evidence model, research provenance in `docs/data-format.md`, `docs/reviews/` | [Assurance evidence model](../../assurance.html#evidence-strength) for the public explanation; `docs/data-format.md` for record semantics; `data/assessments.json` for formal assessment plans. | Pages may mark claims as documented, proposed, synthetic or untested. Do not equate a documentation match, a software metric or a synthetic check with an assessment. | This is the clearest existing evidence owner. Keep criteria and status wording consistent with the schema. |
| Accessibility | `ACCESSIBILITY.md` (starter only), `docs/assurance/manual-review-plan.md`, [journeys accessibility section](../../journeys.html#where-accessibility-meets-clinical-risk), architecture principles, `assets/` and the accessibility tests | The intended policy home is [ACCESSIBILITY.md](../../ACCESSIBILITY.md), but it is not yet a completed statement. Until an owner completes it, the manual plan and automated test documentation are the working evidence. | Every content proposal should preserve accessible structure. Profiles and software records should state accessibility evidence or not-measured status; do not imply open source means accessible. | **Unresolved ownership.** Needs a named human owner, scope, known gaps and reporting channel. The current starter text must not be cited as a statement of conformance. |
| Sustainability | [SUSTAINABILITY.md](../../SUSTAINABILITY.md) (starter only), `assets/` no-remote-dependency policy, [research working paper OCC-WP-05](../../research.html#paper-OCC-WP-05), sustainability references and the accessibility/sustainability research question | Intended policy home: [SUSTAINABILITY.md](../../SUSTAINABILITY.md), once reviewed. The research agenda owns the evidence questions, not operational policy. | Pages may mention lower page weight, no tracking and system fonts as design choices. Do not claim an environmental benefit that was not measured. | **Unresolved ownership.** Similar to accessibility: an honest starter with TODOs is better than invented measurements, but it is not a complete policy. |

## Likely duplication worth leaving alone

The site repeats some material in different roles. These repetitions are useful and
should not be removed as “deduplication”:

- the short openEHR/FHIR/SNOMED role summary on the home page, followed by the full
  architecture;
- the same transition principles in the Adoption page and the generated transition
  data — the page is a view of the data, not a second source;
- the evidence qualification repeated on a record, its card and its related page —
  the qualification should travel with the claim;
- the glossary expansion of an acronym and the full definition on the relevant
  domain page;
- the patient-centred proposition on the home page, journeys and a research record,
  because each supports a different task.

## Duplication risks for later review

1. **Community Health** has two meanings in current use. Treat this as a naming
   decision, not an admonition to delete either meaning. Check every generated
   label and filter before changing it.
2. **“Evidence” and “assessment”** appear in many contexts. The canonical owner for
   the general model is Assurance; source verification belongs to `verified_at`,
   synthetic execution belongs to the demo evidence, and a formal assessment
   belongs to `data/assessments.json`. Do not collapse them into one “verified”
   badge.
3. **Adoption starting points, Strangler Fig and the transition planner** overlap by
   design. A later content-design phase should decide which page is the first task
   entry and which is deeper guidance, without copying the same cards again.
4. **Accessibility and sustainability** are not duplicated so much as under-owned.
   Avoid adding more statements until someone owns the completed policy.

## Proposed decision process

For a future proposal:

1. Name the audience task and the existing canonical home.
2. If the content is a short orientation, link to the owner instead of reproducing
   its detail.
3. If a distinct new explanation is necessary, record the relationship in this map
   and preserve the old anchor with a link or redirect.
4. Check that the owner and every reused summary carry the same qualification and
   review status.
5. Ask a human reviewer to decide contested ownership, especially for Community
   Health, clinical safety, accessibility and sustainability.
