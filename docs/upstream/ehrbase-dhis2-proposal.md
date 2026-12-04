# Proposal: a reproducible EHRbase ↔ DHIS2 reporting demonstrator

Status: draft for discussion with the EHRbase and DHIS2 communities. No upstream endorsement is implied.

## What already exists

- **EHRbase** provides the openEHR REST API, AQL, versioned compositions and a Robot-based
  integration-test suite with 90 OPT fixtures.
- **DHIS2** provides aggregate data values, metadata, indicators and validation rules through its
  Web API, with audit history for corrections.
- **WHO SMART Guidelines** and **GovStack** provide use-case and profile material for postpartum
  and community care.

## What the demonstrator adds

1. A pinned Compose profile (EHRbase + Postgres; DHIS2 behind a profile).
2. A standard-library script that uploads a template, creates a synthetic EHR, stores a composition,
   queries an aggregate with AQL, corrects it, and retrieves both versions.
3. An explicit openEHR → FHIR `Observation` mapping example.
4. A generated DHIS2 data-value-set payload with the clinical/aggregate boundary stated.

## What is missing

- EHRbase has no FHIR resource API in 2.39.0, so FHIR exchange requires a facade or mapping layer.
- DHIS2 is not a clinical system and cannot carry patient-level provenance.
- No governed indicator definition connects the AQL aggregate to an approved DHIS2 indicator.
- DHIS2 metadata bootstrap and validation rules are not yet scripted.
- No formal conformance, performance or security assessment exists.

## Proposed upstream contributions

- Contribute the pinned Compose + fixture profile to EHRbase's integration tests as a minimal
  end-to-end example.
- Contribute the FHIR `Observation` mapping as an example, with a clear statement that it is not
  server output.
- Document the object-UUID + `If-Match` update contract with a worked example.
- Publish a DHIS2 metadata bootstrap example (data element, org unit, data set, validation rule)
  as a community template, not an OCC standard.
- Share the synthetic fixtures and the aggregate contract so other projects can reproduce the flow.

## What OCC should not do

- Fork EHRbase or DHIS2.
- Define a competing clinical model, FHIR profile or indicator where a WHO/GovStack artefact exists.
- Present the demonstrator as conformance evidence or clinical validation.
