# Assessment starter pack review

Status: review complete, execution not started. 2026-12-07.

## Scope

Five proposed tests are stored in `data/assessments.json` and rendered on the assurance page. They
exist to test the evidence schema, validator and page, not to demonstrate product suitability.

| Record | Requirement | Specification state | Execution gap |
| --- | --- | --- | --- |
| EHRbase with longitudinal health record | OCC-LHR-R001 | openEHR Reference Model 1.1.0 | Clean environment, synthetic composition, assessor |
| Snowstorm with terminology services | OCC-TERMINOLOGY-R002 | HL7 FHIR R4 terminology service | Licensed SNOMED CT edition and synthetic concept set |
| HAPI FHIR with health information exchange | OCC-EXCHANGE-R001 | HL7 FHIR R4 | Versioned profile, synthetic bundle, receiving organisation |
| OpenCR with patient identity and client registry | OCC-REGISTRY-R001 | OpenCR documentation, version unpinned | Synthetic duplicate clients, matching thresholds, assessor |
| X-Road with information mediator | OCC-GOVSTACK-INFORMATION-MEDIATOR-R001 | GovStack Information Mediator, version unpinned | Mediator deployment, member organisations, clinical payload |

## Findings

- The records are schema-valid and clearly marked `proposed-test`, `not-tested`.
- Each record names one requirement and one specification.
- Each record now has explicit acceptance evidence that can be observed.
- No record has an assessor, environment, fixture, execution date or result.
- OpenCR and GovStack specification versions are not pinned. The test must record the version actually
  used or mark the result inconclusive.
- The tests are deliberately narrow. They do not cover accessibility, security, clinical safety,
  operational recovery or accessibility conformance.
- Passing one requirement would not establish product conformance, clinical suitability or
  procurement readiness.
- No synthetic data has been created or reviewed yet.
- No independent assessor has been assigned.

## Next steps

1. Assign an owner and environment for each test.
2. Pin the software and specification versions before execution.
3. Create or approve synthetic fixtures.
4. Record assessor, date, method, artifacts and result in the assessment record.
5. Add limitations and unresolved failures, including when a test is inconclusive.
6. Do not turn a pass into a conformance or clinical claim.

## Evidence rule

A proposed test becomes evidence only when the method, fixtures, versions, result, assessor and
limitations are recorded. Until then, the correct result is `not-tested`.
