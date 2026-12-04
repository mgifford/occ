# Diagram plan (X-1)

Ten diagrams, patient-first. Every published diagram needs: an SVG `<title>` and `<desc>`, an HTML
`alt`, a visible caption, and a text equivalent in a disclosure. No meaning may depend on colour alone.
Diagrams distinguish standards, software, capabilities, data flows and governance relationships.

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

## Rules

- Start with the patient; introduce architecture progressively.
- Never imply that all clinical information flows to one repository.
- Prefer accessible SVG text over paths for labels.
- Keep labels legible at 320px or provide a simplified view.
- Self-theme every SVG with internal dark and forced-colors rules; test the asset, not only the page.
- Link the full-size SVG and the text equivalent.
