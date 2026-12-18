# Diagram plan

Status: initial plan 2026-12-04; updated 2026-12-18. This file was moved from `docs/diagrams/plan.md` to `docs/plans/diagrams.md` and now lists all current diagram assets. `assets/diagrams/` is the asset directory, not a documentation folder.

`assets/diagrams/` contains 16 SVG assets (01–05 and 07–17). Plan item 6 is covered by `assets/illustrations/07-federated-care.svg` and was not separately produced. Items 11–17 were added after the original ten-item plan.

Every published diagram needs: an SVG `<title>` and `<desc>`, an HTML `alt`, a visible caption, and a text equivalent in a disclosure. No meaning may depend on colour alone. Diagrams distinguish standards, software, capabilities, data flows and governance relationships.

| # | Diagram | Audience | Content | Status |
| --- | --- | --- | --- | --- |
| 1 | Five layers | Everyone | Patient interfaces → healthcare services → openEHR → GovStack → operations; cross-cutting band | **Done** (`assets/diagrams/01-five-layers.svg`) |
| 2 | Patient and ecosystem | Patients, policymakers | Person, caregivers, community, primary, specialist, public health; what is shared and what is not | **Done** (`02-patient-ecosystem.svg`) |
| 3 | openEHR, FHIR and terminology | Architects | Record vs exchange vs codes; explicit boundary and lossy mapping | **Done** (`03-standards-roles.svg`) |
| 4 | Reusable GovStack infrastructure | Architects, procurement | Identity, consent, registries, mediation, workflow, messaging, payments | **Done** (`04-govstack-infrastructure.svg`) |
| 5 | EHRbase and DHIS2 integration | Developers | Clinical record → AQL aggregate → DHIS2; patient-level data excluded | **Done** (`05-clinical-to-dhis2.svg`) |
| 6 | Federated architecture | Policymakers | Independent organisations, local records, authorised shared view, no central database | Covered by `assets/illustrations/07-federated-care.svg`; not separately produced |
| 7 | Incremental adoption pathways | Programme leads | A–E entry points converging without a fixed sequence | **Done** (`07-adoption-pathways.svg`) |
| 8 | Integration with existing systems | CIOs, clinicians | Legacy EHR, FHIR boundary, openEHR repository, coexistence | **Done** (`08-legacy-coexistence.svg`) |
| 9 | OCC, OLN and upstream communities | Community | Who owns specifications, research, mappings, evidence | **Done** (`09-occ-oln-upstream.svg`) |
| 10 | Trust boundaries and information flows | Security, privacy | Consent, purpose, audit, exchange boundaries and failure | **Done** (`10-trust-boundaries.svg`) |
| 11 | Preserving meaning across applications | Clinicians, architects | A coded encounter remains meaningful across applications and time; code, system, version and display are retained | **Done** (`11-preserving-meaning.svg`) |
| 12 | The patient is not the interoperability layer | Patients, policymakers | Fragmented care makes the patient the courier; authorised exchange is institutional coordination | **Done** (`12-patient-interoperability.svg`) |
| 13 | Workload and personal capacity | Designers, policymakers | The work a system creates must fit a person's capacity; measure total burden | **Done** (`13-workload-capacity.svg`) |
| 14 | Correction without erasing history | Clinicians, records staff | Patient request, clinical review, versioned correction, downstream reconciliation and outcome | **Done** (`14-correction-workflow.svg`) |
| 15 | Closed-loop care | Clinicians, operations | Transmission, receipt, review, accepted responsibility, completed action, patient informed; failure and escalation | **Done** (`15-closed-loop-care.svg`) |
| 16 | Access channels | Designers, service owners | Digital, telephone, in-person, paper, community worker and caregiver routes share one governed record | **Done** (`16-access-channels.svg`) |
| 17 | Proposed migration architecture | Developers, programme leads | Synthetic legacy SQL to validation, reconciliation, FHIR/openEHR and evidence, with implemented/illustrative/untested labels | **Done** (`17-migration-architecture.svg`) |

## Rules

- Start with the patient; introduce architecture progressively.
- Never imply that all clinical information flows to one repository.
- Prefer accessible SVG text over paths for labels.
- Keep labels legible at 320px or provide a simplified view.
- Self-theme every SVG with internal dark and forced-colors rules; test the asset, not only the page.
- Link the full-size SVG and the text equivalent.
