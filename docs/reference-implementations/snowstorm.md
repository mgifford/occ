# Snowstorm

Status: evaluated from upstream sources, 2026-12-04. No OCC deployment or test has been executed.

## What it is

Snowstorm is SNOMED International's open-source terminology server, built on Elasticsearch. It
provides a read-only FHIR terminology API and a specialist SNOMED CT API used by the SNOMED Browser and
authoring platform.

## Verified facts

- Licence: **Apache-2.0**, verified from `LICENSE.md`.
- Release checked: **11.0.0**.
- Two APIs: read-only HL7 FHIR terminology API (SNOMED CT, LOINC, ICD-10 and others) and a specialist
  SNOMED CT API for branches, authoring, ECL and history.
- ECL v2.0; multiple editions and extensions; multilingual search.
- Docker deployment; Elasticsearch dependency; no commercial support from SNOMED International.
- Software licence does not grant content rights; loading an edition requires a SNOMED CT licence.

## Limitations

- FHIR API is read-only.
- Collaborative dictionary management, cross-terminology mapping and publication workflow are not its
  primary purpose.
- Operational requirements (memory, storage, indexing, backup) are not evaluated by OCC.
- `$subsumes` support was not verified in this review.

## OCC role

Candidate for advanced SNOMED CT services (deployment model B or C) where licensed and clinically
justified: hierarchies, ECL, reference sets and editions. Not a prerequisite for a first terminology
service.

## Open questions

- Recommended pattern alongside OCL.
- Preservation of edition information in openEHR compositions.
- Behaviour when content is unavailable or an edition changes.
