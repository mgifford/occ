# Preservation comparison

- Baseline: `occ-preservation-2026-12-21-hapi-fhir-exchange`
- Observation: `51ef5ff96610d9d54677123d4e869f5090d4598e61024daadbf9a2088bb5b0e3`
- Baseline observation digest: `6c15307832bcc4bfc65589631c853cfa21ae2bda44ba58497be57cdc3f5cec13`

This is a change report for review, not an automatic statement that the
change was approved. Removals, modifications and relocations need a
review decision; additions do not.

| Change | Count |
| --- | ---: |
| Added | 94 |
| Removed | 1 |
| Modified | 29 |
| Relocated | 0 |
| Needs review | 30 |

## By category

| Category | Added | Removed | Modified | Relocated |
| --- | ---: | ---: | ---: | ---: |
| anchor | 2 | 0 | 0 | 0 |
| assessment-result | 0 | 0 | 1 | 0 |
| fragment-reference | 4 | 0 | 0 | 0 |
| linked-json | 2 | 0 | 0 | 0 |
| linked-resource | 2 | 0 | 11 | 0 |
| page-link | 13 | 1 | 0 | 0 |
| prose | 23 | 0 | 10 | 0 |
| public-json-hash | 0 | 0 | 6 | 0 |
| qualification | 17 | 0 | 0 | 0 |
| search-contract | 0 | 0 | 1 | 0 |
| source-reference | 1 | 0 | 0 | 0 |
| structured-field | 30 | 0 | 0 | 0 |

## Changes

- **added / linked-json** — `json-link:demo/lhr-assessment/evidence/ferroehr-run.json`.
- **added / linked-json** — `json-link:demo/lhr-assessment/fixtures/composition-v1.ferroehr.flat.json`.
- **added / fragment-reference** — `reference:assurance.html -> assurance.html#ferroehr-with-lifelong-health-record`.
- **added / fragment-reference** — `reference:assurance.html -> software.html#ferroehr`.
- **added / fragment-reference** — `reference:software.html -> assurance.html#assessment-extended-ferroehr-lhr`.
- **added / fragment-reference** — `reference:who-dpi-h.html -> assurance.html#assessment-extended-ferroehr-lhr`.
- **added / anchor** — `assurance.html:assessment-extended-ferroehr-lhr`.
- **added / anchor** — `assurance.html:ferroehr-with-lifelong-health-record`.
- **added / structured-field** — `assessment:extended-ferroehr-lhr:acceptance_criteria[0]`. Words: None → 11.
- **added / structured-field** — `assessment:extended-ferroehr-lhr:acceptance_criteria[1]`. Words: None → 7.
- **added / structured-field** — `assessment:extended-ferroehr-lhr:acceptance_criteria[2]`. Words: None → 12.
- **added / structured-field** — `assessment:extended-ferroehr-lhr:artifacts[0]`. Words: None → 5.
- **added / structured-field** — `assessment:extended-ferroehr-lhr:artifacts[1]`. Words: None → 4.
- **added / structured-field** — `assessment:extended-ferroehr-lhr:artifacts[2]`. Words: None → 7.
- **added / structured-field** — `assessment:extended-ferroehr-lhr:artifacts[3]`. Words: None → 4.
- **added / structured-field** — `assessment:extended-ferroehr-lhr:assessment_date`. Words: None → 1.
- **added / structured-field** — `assessment:extended-ferroehr-lhr:assessment_type`. Words: None → 1.
- **added / structured-field** — `assessment:extended-ferroehr-lhr:assessor`. Words: None → 7.
- **added / structured-field** — `assessment:extended-ferroehr-lhr:assessor_independence`. Words: None → 1.
- **added / structured-field** — `assessment:extended-ferroehr-lhr:block_id`. Words: None → 1.
- **added / structured-field** — `assessment:extended-ferroehr-lhr:evidence_type`. Words: None → 1.
- **added / structured-field** — `assessment:extended-ferroehr-lhr:id`. Words: None → 1.
- **added / structured-field** — `assessment:extended-ferroehr-lhr:kit_id`. Words: None → 1.
- **added / structured-field** — `assessment:extended-ferroehr-lhr:limitations[0]`. Words: None → 11.
- **added / structured-field** — `assessment:extended-ferroehr-lhr:limitations[1]`. Words: None → 22.
- **added / structured-field** — `assessment:extended-ferroehr-lhr:limitations[2]`. Words: None → 18.
- **added / structured-field** — `assessment:extended-ferroehr-lhr:limitations[3]`. Words: None → 34.
- **added / structured-field** — `assessment:extended-ferroehr-lhr:limitations[4]`. Words: None → 18.
- **added / structured-field** — `assessment:extended-ferroehr-lhr:requirement_ids[0]`. Words: None → 1.
- **added / structured-field** — `assessment:extended-ferroehr-lhr:requirements`.
- **added / structured-field** — `assessment:extended-ferroehr-lhr:result`. Words: None → 1.
- **added / structured-field** — `assessment:extended-ferroehr-lhr:software_id`. Words: None → 1.
- **added / structured-field** — `assessment:extended-ferroehr-lhr:software_version`. Words: None → 3.
- **added / structured-field** — `assessment:extended-ferroehr-lhr:source_report_url`.
- **added / structured-field** — `assessment:extended-ferroehr-lhr:specification.name`. Words: None → 3.
- **added / structured-field** — `assessment:extended-ferroehr-lhr:specification.url`. Words: None → 7.
- **added / structured-field** — `assessment:extended-ferroehr-lhr:specification.version`. Words: None → 3.
- **added / structured-field** — `assessment:extended-ferroehr-lhr:test_method`. Words: None → 27.
- **added / qualification** — `assessment:extended-ferroehr-lhr:acceptance_criteria[0]`. After: The stored composition can be read back with the same content. Words: None → 11.
- **added / qualification** — `assessment:extended-ferroehr-lhr:acceptance_criteria[1]`. After: Version and provenance are present and retrievable. Words: None → 7.
- **added / qualification** — `assessment:extended-ferroehr-lhr:acceptance_criteria[2]`. After: A correction creates a new version while the prior version remains retrievable. Words: None → 12.
- **added / qualification** — `assessment:extended-ferroehr-lhr:assessment_date`. After: 2026-12-21 Words: None → 1.
- **added / qualification** — `assessment:extended-ferroehr-lhr:assessment_type`. After: api-test Words: None → 1.
- **added / qualification** — `assessment:extended-ferroehr-lhr:assessor`. After: OCC LHR assessment kit (automated local run) Words: None → 7.
- **added / qualification** — `assessment:extended-ferroehr-lhr:assessor_independence`. After: none Words: None → 1.
- **added / qualification** — `assessment:extended-ferroehr-lhr:evidence_type`. After: automated-test Words: None → 1.
- **added / qualification** — `assessment:extended-ferroehr-lhr:limitations[0]`. After: Local automated API test only; no independent assessor or external reproduction. Words: None → 11.
- **added / qualification** — `assessment:extended-ferroehr-lhr:limitations[1]`. After: Scoped to OCC-LHR-R001 and one synthetic composition on FerroEHR 5.7.0; not clinical safety, security, accessibility, production readiness or product-wide confo Words: None → 22.
- **added / qualification** — `assessment:extended-ferroehr-lhr:limitations[2]`. After: FerroEHR is source-available under BUSL-1.1, not unrestricted open source. The local quickstart allowed an evaluation deployment only. Words: None → 18.
- **added / qualification** — `assessment:extended-ferroehr-lhr:limitations[3]`. After: The fixture omits the shared blood_pressure/time FLAT key because FerroEHR 5.7.0 generates no such WebTemplate node; it derives history_origin from context/star Words: None → 34.
- **added / qualification** — `assessment:extended-ferroehr-lhr:limitations[4]`. After: The run used the local-index posture; the quickstart identity services were present but not used for this check. Words: None → 18.
- **added / qualification** — `assessment:extended-ferroehr-lhr:requirement_ids[0]`. After: OCC-LHR-R001 Words: None → 1.
- **added / qualification** — `assessment:extended-ferroehr-lhr:requirements`. After: []
- **added / qualification** — `assessment:extended-ferroehr-lhr:result`. After: pass Words: None → 1.
- **added / qualification** — `assessment:extended-ferroehr-lhr:source_report_url`. After: null
- **modified / assessment-result** — `extended-ferroehr-lhr`. After: {'assessment_type': 'api-test', 'result': 'pass', 'evidence_type': 'automated-test', 'assessor': 'OCC LHR assessment kit (automated local run)', 'assessment_dat
- **added / source-reference** — `assessment:extended-ferroehr-lhr:https://specifications.openehr.org/releases/RM/latest/`.
- **modified / prose** — `assurance.html#assessment-programme::p#2`. Before: Assessment status describes OCC’s work, not the quality of a project. Independent verification is still outstanding. Assessment records: 2 pass, 1 partial, 3 no After: Assessment status describes OCC’s work, not the quality of a project. Independent verification is still outstanding. Assessment records: 3 pass, 1 partial, 3 no Words: 99 → 111.
- **modified / prose** — `assurance.html#assessment-programme::p#4`. Before: First wave: CaboLabs EHRServer · EHRbase · HAPI FHIR · OpenCR · Snowstorm · X-Road. 6 assessment records exist: 2 pass, 1 partial, 3 not tested. The first execu After: First wave: CaboLabs EHRServer · EHRbase · FerroEHR · HAPI FHIR · OpenCR · Snowstorm · X-Road. 7 assessment records exist: 3 pass, 1 partial, 3 not tested. The  Words: 99 → 110.
- **modified / prose** — `assurance.html#assessment-programme::p#5`. Before: Queue: 6 in the first wave, 71 queued and 5 waiting on an OCC requirement. Queue order is not a quality ranking. After: Queue: 7 in the first wave, 70 queued and 5 waiting on an OCC requirement. Queue order is not a quality ranking. Words: 22 → 22.
- **modified / prose** — `assurance.html#a-requirement-should-lead-to-a-test::p#15`. Before: Veredictum is an independent openEHR testing instrument. Its reports are not official openEHR certification; assess tool version, test independence, scope and r After: Veredictum is an independent openEHR testing instrument. Its reports are not official openEHR certification; assess tool version, test independence, scope and r Words: 49 → 52.
- **modified / prose** — `assurance.html#assessment-starter-pack::p#1`. Before: 6 assessment records are shown here: 2 pass, 1 partial, 3 not tested. The pass and partial records are local automated API tests, not independent verification.  After: 7 assessment records are shown here: 3 pass, 1 partial, 3 not tested. The pass and partial records are local automated API tests, not independent verification.  Words: 65 → 65.
- **modified / prose** — `assurance.html#evidence-strength::p#3`. Before: 6 assessment records exist: 2 pass, 1 partial, 3 not tested. The recorded pass and partial results are local automated API tests, not independent verification o After: 7 assessment records exist: 3 pass, 1 partial, 3 not tested. The recorded pass and partial results are local automated API tests, not independent verification o Words: 28 → 28.
- **modified / prose** — `software.html#open-software-catalogue::p#975`. Before: OCC assessment: No requirement-level assessment is recorded yet. This is OCC work still to do, not a finding about this project. How the assessment programme wo After: OCC assessment records: Words: 26 → 3.
- **modified / prose** — `software.html#open-software-catalogue::p#976`. Before: Assessment route: Requirement test · queued. After: OCC assessment record: OCC-LHR-R001 — pass. Words: 5 → 5.
- **modified / prose** — `software.html#how-records-are-classified::p#7`. Before: OCC assessment is tracked separately from these catalogue labels. Independent verification is still outstanding; assessment records: 2 pass, 1 partial, 3 not te After: OCC assessment is tracked separately from these catalogue labels. Independent verification is still outstanding; assessment records: 3 pass, 1 partial, 3 not te Words: 48 → 48.
- **modified / prose** — `who-dpi-h.html#components::p#73`. Before: Proposed assessments involving a mapped requirement: starter-ehrbase-lhr (pass) · starter-cabolabs-ehrserver-lhr (partial) After: Proposed assessments involving a mapped requirement: starter-ehrbase-lhr (pass) · starter-cabolabs-ehrserver-lhr (partial) · extended-ferroehr-lhr (pass) Words: 10 → 12.
- **added / prose** — `assurance.html#assessment-starter-pack::p::89a4632d1e6a`. After: API testresult: pass
- **added / prose** — `assurance.html#assessment-starter-pack::h3::3529693975eb`. After: FerroEHR with Lifelong health record
- **added / prose** — `assurance.html#assessment-starter-pack::p::7df4a6a61c89`. After: Requirement: OCC-LHR-R001
- **added / prose** — `assurance.html#assessment-starter-pack::p::c6413f37d3c8`. After: Specification: openEHR Reference Model 1.1.0
- **added / prose** — `assurance.html#assessment-starter-pack::p::3b9eec2a9400`. After: Method: Run the shared OCC-LHR-R001 synthetic composition kit with the FerroEHR fixture against a clean repository: store, read back, check version/provenance/a
- **added / prose** — `assurance.html#assessment-starter-pack::h4::b31c97d175ce`. After: Acceptance evidence
- **added / prose** — `assurance.html#assessment-starter-pack::li::7b243f5d57a9`. After: The stored composition can be read back with the same content.
- **added / prose** — `assurance.html#assessment-starter-pack::li::dbde72d07e78`. After: Version and provenance are present and retrievable.
- **added / prose** — `assurance.html#assessment-starter-pack::li::3bca6370345e`. After: A correction creates a new version while the prior version remains retrievable.
- **added / prose** — `assurance.html#assessment-starter-pack::p::29d39b60d465`. After: Assessment date: 2026-12-21 · Assessor: OCC LHR assessment kit (automated local run) · Assessor independence: none · Evidence type: automated-test
- **added / prose** — `assurance.html#assessment-starter-pack::h4::314ae71b8c8d`. After: Artifacts
- **added / prose** — `assurance.html#assessment-starter-pack::li::a18a93652b03`. After: demo/lhr-assessment/evidence/ferroehr-run.json
- **added / prose** — `assurance.html#assessment-starter-pack::li::78af67a0c5f2`. After: demo/lhr-assessment/protocol.json
- **added / prose** — `assurance.html#assessment-starter-pack::li::bd88a5e1e303`. After: demo/lhr-assessment/fixtures/composition-v1.ferroehr.flat.json
- **added / prose** — `assurance.html#assessment-starter-pack::li::fb9aabd6f280`. After: tools/lhr_assessment.py
- **added / prose** — `assurance.html#assessment-starter-pack::h4::69b1b67de5ef`. After: Limitations
- **added / prose** — `assurance.html#assessment-starter-pack::li::e17087dba52e`. After: Local automated API test only; no independent assessor or external reproduction.
- **added / prose** — `assurance.html#assessment-starter-pack::li::a622f8ad685a`. After: Scoped to OCC-LHR-R001 and one synthetic composition on FerroEHR 5.7.0; not clinical safety, security, accessibility, production readiness or product-wide confo
- **added / prose** — `assurance.html#assessment-starter-pack::li::3601611ca9fa`. After: FerroEHR is source-available under BUSL-1.1, not unrestricted open source. The local quickstart allowed an evaluation deployment only.
- **added / prose** — `assurance.html#assessment-starter-pack::li::92b3332938db`. After: The fixture omits the shared blood_pressure/time FLAT key because FerroEHR 5.7.0 generates no such WebTemplate node; it derives history_origin from context/star
- **added / prose** — `assurance.html#assessment-starter-pack::li::47d5825ecf86`. After: The run used the local-index posture; the quickstart identity services were present but not used for this check.
- **added / prose** — `assurance.html#assessment-starter-pack::p::9364bedf916d`. After: Assessment record · Open the LHR test kit
- **added / prose** — `software.html#open-software-catalogue::p::1d19f0b302c1`. After: Assessment route: Requirement test · in the first wave.
- **added / linked-resource** — `demo/lhr-assessment/evidence/ferroehr-run.json`.
- **added / linked-resource** — `demo/lhr-assessment/fixtures/composition-v1.ferroehr.flat.json`.
- **modified / linked-resource** — `api/search-index.json`.
- **modified / linked-resource** — `api/summary.json`.
- **modified / linked-resource** — `data/assessment-triage.json`.
- **modified / linked-resource** — `data/assessments.json`.
- **modified / linked-resource** — `data/catalogue.json`.
- **modified / linked-resource** — `demo/lhr-assessment/protocol.json`.
- **modified / linked-resource** — `docs/assurance/assessment-programme.md`.
- **modified / linked-resource** — `docs/assurance/occ-lhr-r001-test-kit.md`.
- **modified / linked-resource** — `llms.txt`.
- **modified / linked-resource** — `pagefind/pagefind-entry.json`.
- **modified / linked-resource** — `tools/lhr_assessment.py`.
- **modified / public-json-hash** — `api/knowledge.json`.
- **modified / public-json-hash** — `api/search-index.json`.
- **modified / public-json-hash** — `api/summary.json`.
- **modified / public-json-hash** — `data/assessment-triage.json`.
- **modified / public-json-hash** — `data/assessments.json`.
- **modified / public-json-hash** — `data/catalogue.json`.
- **modified / search-contract** — `search-index-metadata`. Before: {'counts': {'assessments': 6, 'blocks': 30, 'gaps': 33, 'governance': 62, 'governance-questions': 13, 'journeys': 16, 'migration-questions': 12, 'organizations' After: {'schema_version': '1.0', 'snapshot': '2026-12-21', 'counts': {'assessments': 7, 'blocks': 30, 'journeys': 16, 'research': 14, 'requirements': 67, 'gaps': 33, '
- **removed / page-link** — `software.html::open-software-catalogue::76: How the assessment programme works -> assurance.html#assessment-programme`. Before: assurance.html#assessment-programme
- **added / page-link** — `assurance.html::assessment-programme::1: FerroEHR -> software.html#ferroehr`. After: software.html#ferroehr
- **added / page-link** — `assurance.html::assessment-programme::1: FerroEHR run -> demo/lhr-assessment/evidence/ferroehr-run.json`. After: demo/lhr-assessment/evidence/ferroehr-run.json
- **added / page-link** — `assurance.html::assessment-starter-pack::1: demo/lhr-assessment/evidence/ferroehr-run.json -> demo/lhr-assessment/evidence/ferroehr-run.json`. After: demo/lhr-assessment/evidence/ferroehr-run.json
- **added / page-link** — `assurance.html::assessment-starter-pack::1: demo/lhr-assessment/fixtures/composition-v1.ferroehr.flat.json -> demo/lhr-assessment/fixtures/composition-v1.ferroehr.flat.json`. After: demo/lhr-assessment/fixtures/composition-v1.ferroehr.flat.json
- **added / page-link** — `assurance.html::assessment-starter-pack::2: demo/lhr-assessment/protocol.json -> demo/lhr-assessment/protocol.json`. After: demo/lhr-assessment/protocol.json
- **added / page-link** — `assurance.html::assessment-starter-pack::2: tools/lhr_assessment.py -> tools/lhr_assessment.py`. After: tools/lhr_assessment.py
- **added / page-link** — `assurance.html::assessment-starter-pack::3: OCC-LHR-R001 -> requirements.html#OCC-LHR-R001`. After: requirements.html#OCC-LHR-R001
- **added / page-link** — `assurance.html::assessment-starter-pack::3: Open the LHR test kit -> docs/assurance/occ-lhr-r001-test-kit.md`. After: docs/assurance/occ-lhr-r001-test-kit.md
- **added / page-link** — `assurance.html::assessment-starter-pack::3: openEHR Reference Model -> https://specifications.openehr.org/releases/RM/latest/`. After: https://specifications.openehr.org/releases/RM/latest/
- **added / page-link** — `assurance.html::assessment-starter-pack::7: Assessment record -> data/assessments.json`. After: data/assessments.json
- **added / page-link** — `software.html::open-software-catalogue::1: OCC assessment record -> assurance.html#assessment-extended-ferroehr-lhr`. After: assurance.html#assessment-extended-ferroehr-lhr
- **added / page-link** — `software.html::open-software-catalogue::3: OCC-LHR-R001 -> requirements.html#OCC-LHR-R001`. After: requirements.html#OCC-LHR-R001
- **added / page-link** — `who-dpi-h.html::components::1: extended-ferroehr-lhr -> assurance.html#assessment-extended-ferroehr-lhr`. After: assurance.html#assessment-extended-ferroehr-lhr

