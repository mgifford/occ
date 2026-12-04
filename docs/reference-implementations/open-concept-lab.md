# Open Concept Lab

Status: evaluated from upstream sources, 2026-12-04. No OCC deployment or test has been executed.

## What it is

OCL is collaborative terminology management: dictionaries, collections, value sets, mappings, a
TermBrowser, an AI-assisted Mapper (beta) and a FHIR terminology interface. It manages terminology; it
is not a clinical record.

## Verified facts

- Code: **MPL-2.0 with the OCL Healthcare Disclaimer**. Documentation: CC BY 4.0.
- API release checked: **2.3.282**; TermBrowser 2.1.167; `oclweb3` is marked **not released**.
- FHIR Core is documented as **beta**: `$lookup`, `$validate-code`, `$expand`, `$translate`.
  ConceptMap is supported; `$subsumes` is not listed in the reviewed docs.
- Deployment: hosted, managed or self-hosted, with Docker images published by the project.
- Imported content keeps its own licence; OCL does not grant SNOMED CT or other content rights.

## Integration evidence

- OpenMRS dictionary management and CIEL import are documented.
- OpenHIE, DHIS2 and openEHR/EHRbase integration are **not verified** by OCC. A documented API is not a
  demonstrated clinical integration.

## OCC role

Candidate for collaborative dictionaries, local concepts, reviewed mappings and value-set
distribution (deployment model A or C). Not a substitute for the clinical record or for full
SNOMED CT reasoning.

## Open questions

- openEHR binding pattern and versioned collection references.
- Supported operation subset in the current release and its stability.
- Routing alongside Snowstorm, and ownership when results disagree.
- Export format and licensing of derived mappings.

See `docs/profiles/terminology.md` and `docs/research/terminology-licensing.md`.
