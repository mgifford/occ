# Repository audit: patient-centred information governance extension

Date: 2026-12-16. Scope: audit before and during the patient-centred information-governance extension.
This records what already existed, what was extended, what was genuinely missing, what was deliberately
not duplicated and what remains unverified. It is not clinical validation, legal advice or a claim that
OCC is endorsed by any government or standards body.

## 1. Audit sources

- Repository guidance: no `AGENTS.md` or `ACCESSIBILITY.md` exists at the repository root. Existing
  conventions came from `README.md`, `CONTRIBUTING.md`, `GOVERNANCE.md`, `docs/data-format.md`,
  `docs/reviews/implementation-inventory.md` and the source files.
- Site and generator: `tools/build.py`, `tools/knowledge.py`, `tools/validate_catalogue.py`,
  `tools/check.py`, `tools/validate_schemas.py`, `tools/transition_planner.py`, `tools/migration_experiment.py`
  and `tests/`.
- Canonical data: `data/blocks.json`, `data/software.json`, `data/requirements.json`, `data/gaps.json`,
  `data/journeys.json`, `data/research.json`, `data/transitions.json`, `data/assessments.json`,
  `data/illustrations.json`, `data/journey-illustrations.json` and `data/glossary.json`.
- Patient-facing material: `journeys.html`, `journeys/*.html`, `docs/profiles/consent.md`,
  `docs/profiles/identity.md`, `docs/adoption/patient-charter.md`, `docs/adoption/patient-burden.md`,
  `docs/assurance/manual-review-plan.md` and `docs/research/patient-experience.md`.
- Procurement, assurance and adoption: `docs/procurement/guidance.md`, `docs/procurement/patient-criteria.md`,
  `docs/adoption/change-plan-template.md`, `docs/adoption/reference-configurations.md`,
  `docs/assurance/handover-test-design.md`, `assurance.html`, `adoption.html` and `data/transitions.json`.
- Evidence and software assessment: `data/software-health.json`, `data/software-technical.json`,
  `data/software-repositories.json`, `docs/software/*`, `docs/software/evidence-exchange.md` and
  `tools/evidence/`.
- MCP and knowledge: `workers/occ-mcp/src/service.js`, `worker` and local transport tests,
  `tools/knowledge.py`, `tools/mcp_card.mjs`, `docs/mcp/contract.md`, `docs/mcp/evaluation-results.md`,
  `docs/mcp/oln-candidates.md`, `docs/mcp/oln-capability-comparison.md` and `tests/knowledge/`.
- Related projects and knowledge: `docs/attribution.md`, `THIRD-PARTY-NOTICES.md`, the Open Learning
  Network public records referenced in `data/governance.json`, and `docs/attribution.md` for the
  method-only relationship.

## 2. Existing functionality preserved

- openEHR as the required OCC clinical information foundation, FHIR for exchange and SNOMED CT or
  local terminology as licensed.
- The existing block catalogue, requirement identifiers, gap register, software catalogue, evidence
  tiers, assessment records, journey pages, transition planner, sandbox and static generator.
- The existing accessible, dependency-free site, theme support, forced-colours support and checks.
- The read-only OCC MCP service, its one shared contract for local and remote transports, its discovery
  card, its parity test and its backward-compatible tool/resource identifiers.
- Existing patient-centred journeys and research records, including access history, correction,
  caregiver delegation, digital inclusion and patient burden.
- Existing dual licensing, no patient data and the evidence policy.
- The existing distinction between OCC and OLN: OCC applies knowledge to health architecture; OLN
  discovers, references and synthesises external knowledge.

## 3. Existing functionality extended

| Existing capability | Extension |
| --- | --- |
| `data/requirements.json` | Added 20 verifiable requirements for dynamic authorization, delegation, retention versus future access, selective disclosure, offline/emergency limits, accessible permission management, identity without civil registration, credential verification, secondary use and AI lifecycle/evaluation. Existing IDs were preserved. |
| `data/gaps.json` | Added G23–G31 for cross-border continuity, revocation propagation, retention versus access, selective disclosure, delegation, accessible permissions, offline/emergency authorization, independent evidence and immunization-credential separation. |
| `data/journeys.json` | Added a synthetic cross-border continuity-of-care journey (five stages) and a cross-border childhood immunization journey (five stages) with guardian, age-transition, undocumented and low-connectivity scenarios. |
| `data/blocks.json` | Extended identity, consent, wallet, lifelong record, exchange, offline, workspace, registry and AI definitions, additional requirements and specification references. No new building block was created. |
| `data/software.json` | Added OpenFGA and Open Integration Engine as research candidates; no approval or clinical fitness is claimed. |
| `architecture.html` | Added patient-centred governance principles, information categories, dynamic authorization model, lifecycle events, revocation classes and accessible text-equivalent diagrams. |
| `assurance.html` | Added standards assessments, an evidence model and a traceability chain that keeps claims, documentation, conformance, interoperability, independent verification, operation and clinical validation separate. |
| `adoption.html` | Added procurement acceptance evidence mapped to existing requirement IDs and institutional readiness dimensions. |
| `gaps.html` | Added 13 governance research questions linked to the existing gap mechanism. |
| `sandbox.html` | Added the bounded synthetic authorization-continuity experiment and its actual results. |
| `journeys.html` | Added the two new journeys and their stages, governance boundaries and evidence status. |
| Knowledge index (`tools/knowledge.py`) | Added governance documents, governance research questions, OLN reference nodes and typed edges to blocks, requirements, journeys and software. |
| MCP (`workers/occ-mcp/src/service.js`) | Added one consolidated `get_governance` tool and one `occ://governance` resource; extended the search `kind` filter. No new server and no new mandatory server-to-server dependency. |
| Evidence/validation | Added `schemas/governance.schema.json`, `schemas/authorization-evidence.schema.json`, `tools/authorization_experiment.py`, fixtures, report, tests and validation targets. |

## 4. Genuine gaps addressed

- A reusable, schema-validated evidence map connecting governance principles, requirements, journeys,
  standards and OLN records.
- An explicit distinction between longitudinal information continuity and authorization continuity.
- A four-category model for authored, disclosed, subsequently created and derived information.
- A dynamic authorization decision model with representation and enforcement separated.
- An authorization lifecycle and revocation-delay model with bounded, proposed targets.
- Cross-border continuity-of-care and childhood immunization design scenarios with negative/denial cases.
- Verifiable procurement acceptance criteria and institutional readiness dimensions for patient-centred
  authorization.
- An executable synthetic experiment demonstrating denial as well as successful exchange.
- MCP and retrieval coverage for the new knowledge without a parallel server.

## 5. Duplicate proposals deliberately omitted

- **No new building block for every standard or component.** Authorization and policy enforcement were
  added to the existing identity, consent, exchange and wallet blocks.
- **No new universal consent standard or policy format.** Existing standards are assessed and
  composed; the illustrative policy is a labelled concept only.
- **No new gap register.** Governance research questions extend the existing gap mechanism.
- **No new journey application or illustration system.** New journeys use the existing journey model
  and page; the experiment extends the existing sandbox.
- **No new evidence tier system.** The traceability chain extends OCC's existing assurance tiers.
- **No second MCP server.** One consolidated tool and resource extend the existing shared contract.
- **No GDHF crawler, transcript index, conference knowledge database or external knowledge discovery
  subsystem.** OCC references OLN records and primary sources directly.
- **No new software-catalogue pipeline.** Candidate software uses the existing record schema.
- **No new legal or clinical advice.** Jurisdiction-specific and clinical questions remain open.

## 6. Relationship with OLN

OLN owns external knowledge collection discovery, conference indexing, source provenance,
cross-domain relationships, synthesis, disagreements, unanswered questions and monitoring of external
collections. OCC owns applying relevant knowledge to health architecture, requirements, journeys,
software evaluation, procurement, readiness, assurance and experiments.

The OCC extension does not modify OLN, does not mirror GDHF and does not call OLN at runtime. Relevant
OLN records are referenced by id and canonical URL with their verification status. Where no OLN record
was available, OCC uses primary standards and public sources directly. OCC works from its own published
snapshot and does not require OLN or GDHF to be available.

## 7. Restricted policy draft handling

A restricted consultation draft that was distributed for comment and marked not for citation was not
used for this work. No content, summary, quotation, derived claim, identifier or reference to that
draft is published, committed, indexed or exposed through OCC pages, JSON, search or MCP. OCC instead
uses independently available public standards, public research and OLN records on the relevant
technical and governance topics. No feedback on that draft was drafted.

## 8. Smallest coherent implementation approach

The smallest coherent approach was to extend existing structures rather than create a parallel
framework:

1. One canonical `data/governance.json` for principles, standards assessments, lifecycle, evidence
   model, procurement acceptance, readiness and research questions.
2. Existing `requirements.json`, `gaps.json`, `journeys.json`, `blocks.json` and `software.json` for
   normative statements, gaps, scenarios, capabilities and candidates.
3. Existing pages for presentation, with accessible HTML flow diagrams and textual equivalents.
4. Existing knowledge index and one shared MCP contract for retrieval.
5. Existing evidence and test patterns for the synthetic experiment.
6. Existing OLN references and primary sources for evidence, with limits.

## 9. Decisions made without prior guidance

- Added a single `data/governance.json` rather than embedding long-lived governance content only in
  the generator, so the site, knowledge index and MCP share one source.
- Added one consolidated `get_governance` MCP tool and one resource rather than a tool per topic.
- Extended the search `kind` filter with `governance` and `governance-questions` rather than changing
  the meaning of an existing kind.
- Added a deterministic local policy evaluator rather than introducing a production identity or
  policy platform for the experiment.
- Proposed revocation-delay and offline-grace targets as OCC evaluation proposals, explicitly not
  standards.
- Added OpenFGA and Open Integration Engine to the software catalogue because they can be mapped to
  existing blocks; Solid implementations were reviewed as an architectural pattern but were not added
  because no existing OCC block represents patient-mediated storage and health suitability was not
  verified. This avoids a false block mapping.
- Kept the illustrative policy and the experiment's policy logic separate from any normative format.

## 10. Claims requiring further verification

- Whether any combination of FHIR Consent, SMART, openEHR access control and external policy engines
  produces consistent decisions across independent systems.
- Whether the proposed revocation and offline bounds are clinically and legally acceptable.
- Whether the demonstration of denial in the synthetic experiment corresponds to a real deployment.
- Whether the candidate software records' maturity, community health, accessibility and security
  maintenance are sufficient for any procurement.
- Whether the two cross-border journeys are realistic in specific jurisdictions; no patients,
  caregivers, clinicians or legal experts reviewed them.
- Whether signing and verification infrastructure or trust lists can be operated sustainably.
- Whether local law permits the separation of retention and future access in a specific setting.

## 11. Schema and data changes

- Added `schemas/governance.schema.json` and `schemas/authorization-evidence.schema.json`.
- Added `data/governance.json`.
- Extended `data/requirements.json`, `data/gaps.json`, `data/journeys.json`, `data/blocks.json` and
  `data/software.json` backward-compatibly.
- Added `demo/authorization/` fixtures, README, evidence report and human-readable report.
- Added `tools/authorization_experiment.py` and `tests/evidence/test_authorization_experiment.py`.
- Extended `tools/build.py`, `tools/knowledge.py`, `tools/validate_schemas.py`, the MCP service,
  discovery-card generation, parity/smoke tests, evaluation cases and CI-relevant generated files.
- Updated `README.md`, `docs/data-format.md`, `docs/procurement/guidance.md`,
  `docs/adoption/change-plan-template.md`, `docs/profiles/identity.md`, `docs/profiles/consent.md`,
  MCP documentation and this handover set.

## 12. Unresolved and human-review items

- Legal review of retention, consent, guardianship, capacity, cross-border transfer and emergency
  access in each jurisdiction.
- Clinical review of the journeys, the authorization model and the procurement acceptance criteria.
- Accessibility evaluation with disabled people and assistive technologies; OCC's generated pages
  have automated checks only.
- Independent implementation testing of any standard combination.
- Maintenance of standard status and OLN references; these are dated observations, not live data.
- A Worker deploy is required before the regenerated MCP discovery card is published, because the
  card advertises the new tool and resource. See the handover report.
