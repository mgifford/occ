# Preservation comparison

- Baseline: `occ-preservation-2026-12-21-cabolabs-lhr-results`
- Observation: `6c15307832bcc4bfc65589631c853cfa21ae2bda44ba58497be57cdc3f5cec13`
- Baseline observation digest: `a9207a964c09c0b761eb836658a7a6c190a7cab6056cdb84920661412d942201`

This is a change report for review, not an automatic statement that the
change was approved. Removals, modifications and relocations need a
review decision; additions do not.

| Change | Count |
| --- | ---: |
| Added | 43 |
| Removed | 3 |
| Modified | 43 |
| Relocated | 0 |
| Needs review | 46 |

## By category

| Category | Added | Removed | Modified | Relocated |
| --- | ---: | ---: | ---: | ---: |
| assessment-result | 0 | 0 | 1 | 0 |
| linked-json | 5 | 0 | 0 | 0 |
| linked-resource | 7 | 0 | 6 | 0 |
| page-link | 11 | 2 | 0 | 0 |
| prose | 9 | 0 | 15 | 0 |
| public-json-hash | 0 | 0 | 4 | 0 |
| qualification | 2 | 0 | 8 | 0 |
| structured-field | 9 | 1 | 9 | 0 |

## Changes

- **added / linked-json** — `json-link:demo/exchange-assessment/evidence/hapi-run.json`.
- **added / linked-json** — `json-link:demo/exchange-assessment/fixtures/bundle-invalid.json`.
- **added / linked-json** — `json-link:demo/exchange-assessment/fixtures/bundle-valid.json`.
- **added / linked-json** — `json-link:demo/exchange-assessment/fixtures/observation-bp.profile.json`.
- **added / linked-json** — `json-link:demo/exchange-assessment/protocol.json`.
- **removed / structured-field** — `assessment:starter-hapi-fhir-exchange:artifacts`.
- **added / structured-field** — `assessment:starter-hapi-fhir-exchange:artifacts[0]`. Words: None → 5.
- **added / structured-field** — `assessment:starter-hapi-fhir-exchange:artifacts[1]`. Words: None → 4.
- **added / structured-field** — `assessment:starter-hapi-fhir-exchange:artifacts[2]`. Words: None → 5.
- **added / structured-field** — `assessment:starter-hapi-fhir-exchange:artifacts[3]`. Words: None → 5.
- **added / structured-field** — `assessment:starter-hapi-fhir-exchange:artifacts[4]`. Words: None → 6.
- **added / structured-field** — `assessment:starter-hapi-fhir-exchange:artifacts[5]`. Words: None → 4.
- **added / structured-field** — `assessment:starter-hapi-fhir-exchange:kit_id`. Words: None → 1.
- **added / structured-field** — `assessment:starter-hapi-fhir-exchange:limitations[2]`. Words: None → 26.
- **added / structured-field** — `assessment:starter-hapi-fhir-exchange:limitations[3]`. Words: None → 27.
- **modified / structured-field** — `assessment:starter-hapi-fhir-exchange:assessment_date`. Words: None → 1.
- **modified / structured-field** — `assessment:starter-hapi-fhir-exchange:assessment_type`. Words: 1 → 1.
- **modified / structured-field** — `assessment:starter-hapi-fhir-exchange:assessor`. Words: None → 7.
- **modified / structured-field** — `assessment:starter-hapi-fhir-exchange:assessor_independence`. Words: 1 → 1.
- **modified / structured-field** — `assessment:starter-hapi-fhir-exchange:evidence_type`. Words: 1 → 1.
- **modified / structured-field** — `assessment:starter-hapi-fhir-exchange:limitations[0]`. Words: 11 → 11.
- **modified / structured-field** — `assessment:starter-hapi-fhir-exchange:limitations[1]`. Words: 12 → 41.
- **modified / structured-field** — `assessment:starter-hapi-fhir-exchange:result`. Words: 1 → 1.
- **modified / structured-field** — `assessment:starter-hapi-fhir-exchange:software_version`. Words: None → 3.
- **added / qualification** — `assessment:starter-hapi-fhir-exchange:limitations[2]`. After: The profile is a draft standard profile, not a national or OCC conformance profile. Validation reported unknown LOINC code-system warnings because no terminolog Words: None → 26.
- **added / qualification** — `assessment:starter-hapi-fhir-exchange:limitations[3]`. After: The mapping is a one-way partial projection. It does not carry the openEHR template, version or audit trail and is not a lossless or inverse mapping claim. Words: None → 27.
- **modified / qualification** — `assessment:starter-hapi-fhir-exchange:assessment_date`. Before: null After: 2026-12-21 Words: None → 1.
- **modified / qualification** — `assessment:starter-hapi-fhir-exchange:assessment_type`. Before: proposed-test After: api-test Words: 1 → 1.
- **modified / qualification** — `assessment:starter-hapi-fhir-exchange:assessor`. Before: null After: OCC exchange assessment kit (automated local run) Words: None → 7.
- **modified / qualification** — `assessment:starter-hapi-fhir-exchange:assessor_independence`. Before: unknown After: none Words: 1 → 1.
- **modified / qualification** — `assessment:starter-hapi-fhir-exchange:evidence_type`. Before: unknown After: automated-test Words: 1 → 1.
- **modified / qualification** — `assessment:starter-hapi-fhir-exchange:limitations[0]`. Before: No versioned profile, synthetic bundle or receiving organisation has been agreed. After: Local automated API test only; no independent assessor or external reproduction. Words: 11 → 11.
- **modified / qualification** — `assessment:starter-hapi-fhir-exchange:limitations[1]`. Before: No OCC test has been executed and no conformance claim is made. After: Scoped to OCC-EXCHANGE-R001, one synthetic blood-pressure Bundle, HAPI FHIR 9.0.0 (image v9.0.0-1) and the R4 blood pressure profile version 4.0.1. It is not a  Words: 12 → 41.
- **modified / qualification** — `assessment:starter-hapi-fhir-exchange:result`. Before: not-tested After: pass Words: 1 → 1.
- **modified / assessment-result** — `starter-hapi-fhir-exchange`. Before: {'acceptance_criteria': ['The synthetic bundle is accepted only when it validates against the declared profile.', 'Validation failures identify the resource and After: {'assessment_type': 'api-test', 'result': 'pass', 'evidence_type': 'automated-test', 'assessor': 'OCC exchange assessment kit (automated local run)', 'assessmen
- **modified / prose** — `assurance.html#assessment-programme::p#2`. Before: Assessment status describes OCC’s work, not the quality of a project. Independent verification is still outstanding. Two local automated API-test results are re After: Assessment status describes OCC’s work, not the quality of a project. Independent verification is still outstanding. Assessment records: 2 pass, 1 partial, 3 no Words: 81 → 99.
- **modified / prose** — `assurance.html#assessment-programme::p#4`. Before: First wave: CaboLabs EHRServer · EHRbase · HAPI FHIR · OpenCR · Snowstorm · X-Road. 6 assessment records exist: 1 pass, 1 partial, 4 not tested. The first execu After: First wave: CaboLabs EHRServer · EHRbase · HAPI FHIR · OpenCR · Snowstorm · X-Road. 6 assessment records exist: 2 pass, 1 partial, 3 not tested. The first execu Words: 80 → 99.
- **modified / prose** — `assurance.html#a-requirement-should-lead-to-a-test::p#15`. Before: Veredictum is an independent openEHR testing instrument. Its reports are not official openEHR certification; assess tool version, test independence, scope and r After: Veredictum is an independent openEHR testing instrument. Its reports are not official openEHR certification; assess tool version, test independence, scope and r Words: 49 → 49.
- **modified / prose** — `assurance.html#assessment-starter-pack::p#1`. Before: 6 assessment records are shown here: 1 pass, 1 partial, 4 not tested. The pass and partial records are local automated API tests, not independent verification.  After: 6 assessment records are shown here: 2 pass, 1 partial, 3 not tested. The pass and partial records are local automated API tests, not independent verification.  Words: 65 → 65.
- **modified / prose** — `assurance.html#assessment-starter-pack::p#20`. Before: Assessment record · Open the test kit After: Assessment record · Open the LHR test kit Words: 6 → 7.
- **modified / prose** — `assurance.html#assessment-starter-pack::p#41`. Before: Assessment record · Open the test kit After: Assessment record · Open the LHR test kit Words: 6 → 7.
- **modified / prose** — `assurance.html#assessment-starter-pack::p#56`. Before: proposed testnot tested After: API testresult: pass Words: 3 → 3.
- **modified / prose** — `assurance.html#assessment-starter-pack::p#60`. Before: Proposed method: Exchange a synthetic FHIR bundle against a declared profile and record validation results, mapping limitations and any rejected resources. After: Method: Exchange a synthetic FHIR bundle against a declared profile and record validation results, mapping limitations and any rejected resources. Words: 21 → 20.
- **modified / prose** — `assurance.html#assessment-starter-pack::p#65`. Before: No result. No assessor, environment or acceptance date is assigned. After: Assessment date: 2026-12-21 · Assessor: OCC exchange assessment kit (automated local run) · Assessor independence: none · Evidence type: automated-test Words: 10 → 17.
- **modified / prose** — `assurance.html#assessment-starter-pack::li#67`. Before: No versioned profile, synthetic bundle or receiving organisation has been agreed. After: Local automated API test only; no independent assessor or external reproduction. Words: 11 → 11.
- **modified / prose** — `assurance.html#assessment-starter-pack::li#68`. Before: No OCC test has been executed and no conformance claim is made. After: Scoped to OCC-EXCHANGE-R001, one synthetic blood-pressure Bundle, HAPI FHIR 9.0.0 (image v9.0.0-1) and the R4 blood pressure profile version 4.0.1. It is not a  Words: 12 → 41.
- **modified / prose** — `assurance.html#assessment-starter-pack::p#69`. Before: Assessment record After: The profile is a draft standard profile, not a national or OCC conformance profile. Validation reported unknown LOINC code-system warnings because no terminolog Words: 2 → 26.
- **modified / prose** — `assurance.html#evidence-strength::p#3`. Before: 6 assessment records exist: 1 pass, 1 partial, 4 not tested. The recorded pass and partial results are local automated API tests, not independent verification o After: 6 assessment records exist: 2 pass, 1 partial, 3 not tested. The recorded pass and partial results are local automated API tests, not independent verification o Words: 28 → 28.
- **modified / prose** — `software.html#open-software-catalogue::li#1415`. Before: OCC assessment record: OCC-EXCHANGE-R001 — not tested. After: OCC assessment record: OCC-EXCHANGE-R001 — pass. Words: 6 → 5.
- **modified / prose** — `software.html#how-records-are-classified::p#7`. Before: OCC assessment is tracked separately from these catalogue labels. Independent verification is still outstanding; two local automated API-test results are record After: OCC assessment is tracked separately from these catalogue labels. Independent verification is still outstanding; assessment records: 2 pass, 1 partial, 3 not te Words: 51 → 48.
- **added / prose** — `assurance.html#assessment-starter-pack::h4::314ae71b8c8d`. After: Artifacts
- **added / prose** — `assurance.html#assessment-starter-pack::li::f16428bfc729`. After: demo/exchange-assessment/evidence/hapi-run.json
- **added / prose** — `assurance.html#assessment-starter-pack::li::dd143b189e51`. After: demo/exchange-assessment/protocol.json
- **added / prose** — `assurance.html#assessment-starter-pack::li::5c746d473a2f`. After: demo/exchange-assessment/fixtures/bundle-valid.json
- **added / prose** — `assurance.html#assessment-starter-pack::li::1478fe84e3d3`. After: demo/exchange-assessment/fixtures/bundle-invalid.json
- **added / prose** — `assurance.html#assessment-starter-pack::li::d8ebda68961a`. After: demo/exchange-assessment/fixtures/observation-bp.profile.json
- **added / prose** — `assurance.html#assessment-starter-pack::li::b5df347c66d7`. After: tools/exchange_assessment.py
- **added / prose** — `assurance.html#assessment-starter-pack::li::d01ddc3fd161`. After: The mapping is a one-way partial projection. It does not carry the openEHR template, version or audit trail and is not a lossless or inverse mapping claim.
- **added / prose** — `assurance.html#assessment-starter-pack::p::15ca8d5ada82`. After: Assessment record · Open the exchange test kit
- **added / linked-resource** — `demo/exchange-assessment/evidence/hapi-run.json`.
- **added / linked-resource** — `demo/exchange-assessment/fixtures/bundle-invalid.json`.
- **added / linked-resource** — `demo/exchange-assessment/fixtures/bundle-valid.json`.
- **added / linked-resource** — `demo/exchange-assessment/fixtures/observation-bp.profile.json`.
- **added / linked-resource** — `demo/exchange-assessment/protocol.json`.
- **added / linked-resource** — `docs/assurance/occ-exchange-r001-test-kit.md`.
- **added / linked-resource** — `tools/exchange_assessment.py`.
- **modified / linked-resource** — `api/summary.json`.
- **modified / linked-resource** — `data/assessments.json`.
- **modified / linked-resource** — `data/catalogue.json`.
- **modified / linked-resource** — `docs/assurance/assessment-programme.md`.
- **modified / linked-resource** — `llms.txt`.
- **modified / linked-resource** — `pagefind/pagefind-entry.json`.
- **modified / public-json-hash** — `api/knowledge.json`.
- **modified / public-json-hash** — `api/summary.json`.
- **modified / public-json-hash** — `data/assessments.json`.
- **modified / public-json-hash** — `data/catalogue.json`.
- **removed / page-link** — `assurance.html::assessment-starter-pack::1: Open the test kit -> docs/assurance/occ-lhr-r001-test-kit.md`. Before: docs/assurance/occ-lhr-r001-test-kit.md
- **removed / page-link** — `assurance.html::assessment-starter-pack::2: Open the test kit -> docs/assurance/occ-lhr-r001-test-kit.md`. Before: docs/assurance/occ-lhr-r001-test-kit.md
- **added / page-link** — `assurance.html::assessment-programme::1: HAPI FHIR exchange run -> demo/exchange-assessment/evidence/hapi-run.json`. After: demo/exchange-assessment/evidence/hapi-run.json
- **added / page-link** — `assurance.html::assessment-programme::1: OCC-EXCHANGE-R001 exchange test kit -> docs/assurance/occ-exchange-r001-test-kit.md`. After: docs/assurance/occ-exchange-r001-test-kit.md
- **added / page-link** — `assurance.html::assessment-starter-pack::1: Open the LHR test kit -> docs/assurance/occ-lhr-r001-test-kit.md`. After: docs/assurance/occ-lhr-r001-test-kit.md
- **added / page-link** — `assurance.html::assessment-starter-pack::1: Open the exchange test kit -> docs/assurance/occ-exchange-r001-test-kit.md`. After: docs/assurance/occ-exchange-r001-test-kit.md
- **added / page-link** — `assurance.html::assessment-starter-pack::1: demo/exchange-assessment/evidence/hapi-run.json -> demo/exchange-assessment/evidence/hapi-run.json`. After: demo/exchange-assessment/evidence/hapi-run.json
- **added / page-link** — `assurance.html::assessment-starter-pack::1: demo/exchange-assessment/fixtures/bundle-invalid.json -> demo/exchange-assessment/fixtures/bundle-invalid.json`. After: demo/exchange-assessment/fixtures/bundle-invalid.json
- **added / page-link** — `assurance.html::assessment-starter-pack::1: demo/exchange-assessment/fixtures/bundle-valid.json -> demo/exchange-assessment/fixtures/bundle-valid.json`. After: demo/exchange-assessment/fixtures/bundle-valid.json
- **added / page-link** — `assurance.html::assessment-starter-pack::1: demo/exchange-assessment/fixtures/observation-bp.profile.json -> demo/exchange-assessment/fixtures/observation-bp.profile.json`. After: demo/exchange-assessment/fixtures/observation-bp.profile.json
- **added / page-link** — `assurance.html::assessment-starter-pack::1: demo/exchange-assessment/protocol.json -> demo/exchange-assessment/protocol.json`. After: demo/exchange-assessment/protocol.json
- **added / page-link** — `assurance.html::assessment-starter-pack::1: tools/exchange_assessment.py -> tools/exchange_assessment.py`. After: tools/exchange_assessment.py
- **added / page-link** — `assurance.html::assessment-starter-pack::2: Open the LHR test kit -> docs/assurance/occ-lhr-r001-test-kit.md`. After: docs/assurance/occ-lhr-r001-test-kit.md

