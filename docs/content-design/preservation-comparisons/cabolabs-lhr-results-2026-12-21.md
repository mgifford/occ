# Preservation comparison

- Baseline: `occ-preservation-2026-12-21-assessment-programme`
- Observation: `a9207a964c09c0b761eb836658a7a6c190a7cab6056cdb84920661412d942201`
- Baseline observation digest: `2dc87a716c9ffb1cd3ae1d6895c4b4d9c9b41c9494d6869b49ba5b10a66b725a`

This is a change report for review, not an automatic statement that the
change was approved. Removals, modifications and relocations need a
review decision; additions do not.

| Change | Count |
| --- | ---: |
| Added | 50 |
| Removed | 5 |
| Modified | 66 |
| Relocated | 0 |
| Needs review | 71 |

## By category

| Category | Added | Removed | Modified | Relocated |
| --- | ---: | ---: | ---: | ---: |
| assessment-result | 0 | 0 | 2 | 0 |
| fragment-reference | 1 | 0 | 0 | 0 |
| linked-json | 3 | 0 | 0 | 0 |
| linked-resource | 7 | 0 | 6 | 0 |
| page-link | 14 | 3 | 0 | 0 |
| prose | 12 | 0 | 20 | 0 |
| public-json-hash | 0 | 0 | 4 | 0 |
| qualification | 3 | 0 | 16 | 0 |
| structured-field | 10 | 2 | 18 | 0 |

## Changes

- **added / linked-json** — `json-link:demo/lhr-assessment/evidence/cabolabs-run.json`.
- **added / linked-json** — `json-link:demo/lhr-assessment/fixtures/composition-content.canonical.json`.
- **added / linked-json** — `json-link:demo/lhr-assessment/protocol.json`.
- **added / fragment-reference** — `reference:assurance.html -> glossary.html#opt`.
- **removed / structured-field** — `assessment:starter-cabolabs-ehrserver-lhr:artifacts`.
- **added / structured-field** — `assessment:starter-cabolabs-ehrserver-lhr:artifacts[0]`. Words: None → 5.
- **added / structured-field** — `assessment:starter-cabolabs-ehrserver-lhr:artifacts[1]`. Words: None → 6.
- **added / structured-field** — `assessment:starter-cabolabs-ehrserver-lhr:artifacts[2]`. Words: None → 9.
- **added / structured-field** — `assessment:starter-cabolabs-ehrserver-lhr:artifacts[3]`. Words: None → 5.
- **added / structured-field** — `assessment:starter-cabolabs-ehrserver-lhr:limitations[2]`. Words: None → 55.
- **added / structured-field** — `assessment:starter-cabolabs-ehrserver-lhr:limitations[3]`. Words: None → 27.
- **modified / structured-field** — `assessment:starter-cabolabs-ehrserver-lhr:assessment_date`. Words: None → 1.
- **modified / structured-field** — `assessment:starter-cabolabs-ehrserver-lhr:assessment_type`. Words: 1 → 1.
- **modified / structured-field** — `assessment:starter-cabolabs-ehrserver-lhr:assessor`. Words: None → 7.
- **modified / structured-field** — `assessment:starter-cabolabs-ehrserver-lhr:assessor_independence`. Words: 1 → 1.
- **modified / structured-field** — `assessment:starter-cabolabs-ehrserver-lhr:evidence_type`. Words: 1 → 1.
- **modified / structured-field** — `assessment:starter-cabolabs-ehrserver-lhr:limitations[0]`. Words: 9 → 11.
- **modified / structured-field** — `assessment:starter-cabolabs-ehrserver-lhr:limitations[1]`. Words: 20 → 26.
- **modified / structured-field** — `assessment:starter-cabolabs-ehrserver-lhr:result`. Words: 1 → 1.
- **modified / structured-field** — `assessment:starter-cabolabs-ehrserver-lhr:software_version`. Words: None → 4.
- **removed / structured-field** — `assessment:starter-ehrbase-lhr:artifacts`.
- **added / structured-field** — `assessment:starter-ehrbase-lhr:artifacts[0]`. Words: None → 5.
- **added / structured-field** — `assessment:starter-ehrbase-lhr:artifacts[1]`. Words: None → 4.
- **added / structured-field** — `assessment:starter-ehrbase-lhr:artifacts[2]`. Words: None → 4.
- **added / structured-field** — `assessment:starter-ehrbase-lhr:limitations[2]`. Words: None → 22.
- **modified / structured-field** — `assessment:starter-ehrbase-lhr:assessment_date`. Words: None → 1.
- **modified / structured-field** — `assessment:starter-ehrbase-lhr:assessment_type`. Words: 1 → 1.
- **modified / structured-field** — `assessment:starter-ehrbase-lhr:assessor`. Words: None → 7.
- **modified / structured-field** — `assessment:starter-ehrbase-lhr:assessor_independence`. Words: 1 → 1.
- **modified / structured-field** — `assessment:starter-ehrbase-lhr:evidence_type`. Words: 1 → 1.
- **modified / structured-field** — `assessment:starter-ehrbase-lhr:limitations[0]`. Words: 9 → 11.
- **modified / structured-field** — `assessment:starter-ehrbase-lhr:limitations[1]`. Words: 19 → 22.
- **modified / structured-field** — `assessment:starter-ehrbase-lhr:result`. Words: 1 → 1.
- **modified / structured-field** — `assessment:starter-ehrbase-lhr:software_version`. Words: None → 3.
- **added / qualification** — `assessment:starter-cabolabs-ehrserver-lhr:limitations[2]`. After: The correction was accepted as version 2 and both versions exist in version storage, but GET /rest/v1/compositions/{composition_uid} returned version 1 (systoli Words: None → 55.
- **added / qualification** — `assessment:starter-cabolabs-ehrserver-lhr:limitations[3]`. After: The CaboLabs adapter used the same synthetic content and an OPT with one added xmlns:xs declaration required by its XSD validator; no model or value changed. Words: None → 27.
- **modified / qualification** — `assessment:starter-cabolabs-ehrserver-lhr:assessment_date`. Before: null After: 2026-12-21 Words: None → 1.
- **modified / qualification** — `assessment:starter-cabolabs-ehrserver-lhr:assessment_type`. Before: proposed-test After: api-test Words: 1 → 1.
- **modified / qualification** — `assessment:starter-cabolabs-ehrserver-lhr:assessor`. Before: null After: OCC LHR assessment kit (automated local run) Words: None → 7.
- **modified / qualification** — `assessment:starter-cabolabs-ehrserver-lhr:assessor_independence`. Before: unknown After: none Words: 1 → 1.
- **modified / qualification** — `assessment:starter-cabolabs-ehrserver-lhr:evidence_type`. Before: unknown After: automated-test Words: 1 → 1.
- **modified / qualification** — `assessment:starter-cabolabs-ehrserver-lhr:limitations[0]`. Before: No environment, assessor or acceptance date has been agreed. After: Local automated API test only; no independent assessor or external reproduction. Words: 9 → 11.
- **modified / qualification** — `assessment:starter-cabolabs-ehrserver-lhr:limitations[1]`. Before: The shared kit is specified but no OCC run against CaboLabs EHRServer has been executed; no conformance claim is made. After: Scoped to OCC-LHR-R001 and one synthetic composition on CaboLabs EHRServer 2.3 at source commit ca4088c6; not clinical safety, security, accessibility, producti Words: 20 → 26.
- **modified / qualification** — `assessment:starter-cabolabs-ehrserver-lhr:result`. Before: not-tested After: partial Words: 1 → 1.
- **added / qualification** — `assessment:starter-ehrbase-lhr:limitations[2]`. After: The run used a disposable local stack; the report records fixture and environment digests. This is a test result, not reviewer acceptance. Words: None → 22.
- **modified / qualification** — `assessment:starter-ehrbase-lhr:assessment_date`. Before: null After: 2026-12-21 Words: None → 1.
- **modified / qualification** — `assessment:starter-ehrbase-lhr:assessment_type`. Before: proposed-test After: api-test Words: 1 → 1.
- **modified / qualification** — `assessment:starter-ehrbase-lhr:assessor`. Before: null After: OCC LHR assessment kit (automated local run) Words: None → 7.
- **modified / qualification** — `assessment:starter-ehrbase-lhr:assessor_independence`. Before: unknown After: none Words: 1 → 1.
- **modified / qualification** — `assessment:starter-ehrbase-lhr:evidence_type`. Before: unknown After: automated-test Words: 1 → 1.
- **modified / qualification** — `assessment:starter-ehrbase-lhr:limitations[0]`. Before: No environment, assessor or acceptance date has been agreed. After: Local automated API test only; no independent assessor or external reproduction. Words: 9 → 11.
- **modified / qualification** — `assessment:starter-ehrbase-lhr:limitations[1]`. Before: The shared kit is specified but no OCC run against EHRbase has been executed; no conformance claim is made. After: Scoped to OCC-LHR-R001 and one synthetic composition on EHRbase 2.39.0; not clinical safety, security, accessibility, production readiness or product-wide confo Words: 19 → 22.
- **modified / qualification** — `assessment:starter-ehrbase-lhr:result`. Before: not-tested After: pass Words: 1 → 1.
- **modified / assessment-result** — `starter-cabolabs-ehrserver-lhr`. Before: {'acceptance_criteria': ['The stored composition can be read back with the same content.', 'Version and provenance are present and retrievable.', 'A correction  After: {'assessment_type': 'api-test', 'result': 'partial', 'evidence_type': 'automated-test', 'assessor': 'OCC LHR assessment kit (automated local run)', 'assessment_
- **modified / assessment-result** — `starter-ehrbase-lhr`. Before: {'acceptance_criteria': ['The stored composition can be read back with the same content.', 'Version and provenance are present and retrievable.', 'A correction  After: {'assessment_type': 'api-test', 'result': 'pass', 'evidence_type': 'automated-test', 'assessor': 'OCC LHR assessment kit (automated local run)', 'assessment_dat
- **modified / prose** — `assurance.html#assessment-programme::p#2`. Before: Assessment status describes OCC’s work, not the quality of a project. No record has an accepted OCC assessment result yet. A missing assessment is work OCC has  After: Assessment status describes OCC’s work, not the quality of a project. Independent verification is still outstanding. Two local automated API-test results are re Words: 49 → 81.
- **modified / prose** — `assurance.html#assessment-programme::p#4`. Before: First wave: CaboLabs EHRServer · EHRbase · HAPI FHIR · OpenCR · Snowstorm · X-Road. 6 proposed assessment records exist; all are not tested. The first executabl After: First wave: CaboLabs EHRServer · EHRbase · HAPI FHIR · OpenCR · Snowstorm · X-Road. 6 assessment records exist: 1 pass, 1 partial, 4 not tested. The first execu Words: 67 → 80.
- **modified / prose** — `assurance.html#a-requirement-should-lead-to-a-test::p#15`. Before: Veredictum is an independent openEHR testing instrument. Its reports are not official openEHR certification; assess tool version, test independence, scope and r After: Veredictum is an independent openEHR testing instrument. Its reports are not official openEHR certification; assess tool version, test independence, scope and r Words: 48 → 49.
- **modified / prose** — `assurance.html#assessment-starter-pack::p#1`. Before: 6 proposed tests make the evidence schema reviewable before anyone claims a result. They are schema-valid, marked not tested and name the missing environment, f After: 6 assessment records are shown here: 1 pass, 1 partial, 4 not tested. The pass and partial records are local automated API tests, not independent verification.  Words: 63 → 65.
- **modified / prose** — `assurance.html#assessment-starter-pack::p#2`. Before: proposed testnot tested After: API testresult: pass Words: 3 → 3.
- **modified / prose** — `assurance.html#assessment-starter-pack::p#6`. Before: Proposed method: Run the shared OCC-LHR-R001 synthetic composition kit against a clean repository: store a composition, read it back, verify version, provenance After: Method: Run the shared OCC-LHR-R001 synthetic composition kit against a clean repository: store a composition, read it back, verify version, provenance and audi Words: 33 → 32.
- **modified / prose** — `assurance.html#assessment-starter-pack::p#11`. Before: No result. No assessor, environment or acceptance date is assigned. After: Assessment date: 2026-12-21 · Assessor: OCC LHR assessment kit (automated local run) · Assessor independence: none · Evidence type: automated-test Words: 10 → 17.
- **modified / prose** — `assurance.html#assessment-starter-pack::li#13`. Before: No environment, assessor or acceptance date has been agreed. After: Local automated API test only; no independent assessor or external reproduction. Words: 9 → 11.
- **modified / prose** — `assurance.html#assessment-starter-pack::li#14`. Before: The shared kit is specified but no OCC run against EHRbase has been executed; no conformance claim is made. After: Scoped to OCC-LHR-R001 and one synthetic composition on EHRbase 2.39.0; not clinical safety, security, accessibility, production readiness or product-wide confo Words: 19 → 22.
- **modified / prose** — `assurance.html#assessment-starter-pack::p#16`. Before: proposed testnot tested After: API testresult: partial Words: 3 → 3.
- **modified / prose** — `assurance.html#assessment-starter-pack::p#20`. Before: Proposed method: Run the shared OCC-LHR-R001 synthetic composition kit against a clean repository: store a composition, read it back, verify version, provenance After: Method: Run the shared OCC-LHR-R001 synthetic composition kit against a clean repository: store a composition, read it back, verify version, provenance and audi Words: 33 → 32.
- **modified / prose** — `assurance.html#assessment-starter-pack::p#25`. Before: No result. No assessor, environment or acceptance date is assigned. After: Assessment date: 2026-12-21 · Assessor: OCC LHR assessment kit (automated local run) · Assessor independence: none · Evidence type: automated-test Words: 10 → 17.
- **modified / prose** — `assurance.html#assessment-starter-pack::li#27`. Before: No environment, assessor or acceptance date has been agreed. After: Local automated API test only; no independent assessor or external reproduction. Words: 9 → 11.
- **modified / prose** — `assurance.html#assessment-starter-pack::li#28`. Before: The shared kit is specified but no OCC run against CaboLabs EHRServer has been executed; no conformance claim is made. After: Scoped to OCC-LHR-R001 and one synthetic composition on CaboLabs EHRServer 2.3 at source commit ca4088c6; not clinical safety, security, accessibility, producti Words: 20 → 26.
- **modified / prose** — `assurance.html#evidence-strength::p#3`. Before: 6 assessment records exist. All are proposed test plans with result not tested; no OCC assessment result has been accepted and no conformance claim is made. One After: 6 assessment records exist: 1 pass, 1 partial, 4 not tested. The recorded pass and partial results are local automated API tests, not independent verification o Words: 38 → 28.
- **modified / prose** — `software.html#open-software-catalogue::p#3`. Before: No assessment recorded is not a negative finding. It means OCC has not done that work yet. Each record shows its assessment route and any proposed test. Read ho After: No assessment recorded is not a negative finding. It means OCC has not done that work yet. Each record shows its assessment route, any recorded result and its l Words: 35 → 37.
- **modified / prose** — `software.html#open-software-catalogue::li#432`. Before: OCC assessment record: OCC-LHR-R001 — not tested. After: OCC assessment record: OCC-LHR-R001 — partial. Words: 6 → 5.
- **modified / prose** — `software.html#open-software-catalogue::li#882`. Before: OCC assessment record: OCC-LHR-R001 — not tested. After: OCC assessment record: OCC-LHR-R001 — pass. Words: 6 → 5.
- **modified / prose** — `software.html#how-records-are-classified::p#7`. Before: OCC assessment is tracked separately from these catalogue labels. No OCC assessment result has been accepted yet. Every record shows its assessment route and an After: OCC assessment is tracked separately from these catalogue labels. Independent verification is still outstanding; two local automated API-test results are record Words: 46 → 51.
- **modified / prose** — `who-dpi-h.html#components::p#73`. Before: Proposed assessments involving a mapped requirement: starter-ehrbase-lhr (not tested) · starter-cabolabs-ehrserver-lhr (not tested) After: Proposed assessments involving a mapped requirement: starter-ehrbase-lhr (pass) · starter-cabolabs-ehrserver-lhr (partial) Words: 12 → 10.
- **added / prose** — `assurance.html#assessment-starter-pack::h4::314ae71b8c8d`. After: Artifacts
- **added / prose** — `assurance.html#assessment-starter-pack::h4::314ae71b8c8d`. After: Artifacts
- **added / prose** — `assurance.html#assessment-starter-pack::li::f0c2561784bd`. After: demo/lhr-assessment/evidence/ehrbase-run.json
- **added / prose** — `assurance.html#assessment-starter-pack::li::78af67a0c5f2`. After: demo/lhr-assessment/protocol.json
- **added / prose** — `assurance.html#assessment-starter-pack::li::fb9aabd6f280`. After: tools/lhr_assessment.py
- **added / prose** — `assurance.html#assessment-starter-pack::li::faf237f86085`. After: The run used a disposable local stack; the report records fixture and environment digests. This is a test result, not reviewer acceptance.
- **added / prose** — `assurance.html#assessment-starter-pack::li::32088d27967a`. After: demo/lhr-assessment/evidence/cabolabs-run.json
- **added / prose** — `assurance.html#assessment-starter-pack::li::dae79cc91473`. After: demo/lhr-assessment/fixtures/composition-content.canonical.json
- **added / prose** — `assurance.html#assessment-starter-pack::li::68774ac6d5ba`. After: demo/lhr-assessment/fixtures/occ-anc-blood-pressure.v0.1.0.cabolabs.opt
- **added / prose** — `assurance.html#assessment-starter-pack::li::8523daea1a7b`. After: tools/lhr_assessment_cabolabs.py
- **added / prose** — `assurance.html#assessment-starter-pack::li::5cd8ba0d0bef`. After: The correction was accepted as version 2 and both versions exist in version storage, but GET /rest/v1/compositions/{composition_uid} returned version 1 (systoli
- **added / prose** — `assurance.html#assessment-starter-pack::li::2a82ae6d1831`. After: The CaboLabs adapter used the same synthetic content and an Operational Template (OPT) with one added xmlns:xs declaration required by its XSD validator; no mod
- **added / linked-resource** — `demo/lhr-assessment/evidence/cabolabs-run.json`.
- **added / linked-resource** — `demo/lhr-assessment/fixtures/composition-content.canonical.json`.
- **added / linked-resource** — `demo/lhr-assessment/fixtures/occ-anc-blood-pressure.v0.1.0.cabolabs.opt`.
- **added / linked-resource** — `demo/lhr-assessment/protocol.json`.
- **added / linked-resource** — `docs/reviews/2026-12-21-cabolabs-lhr-retrieval.md`.
- **added / linked-resource** — `tools/lhr_assessment.py`.
- **added / linked-resource** — `tools/lhr_assessment_cabolabs.py`.
- **modified / linked-resource** — `api/summary.json`.
- **modified / linked-resource** — `data/assessments.json`.
- **modified / linked-resource** — `data/catalogue.json`.
- **modified / linked-resource** — `docs/assurance/assessment-programme.md`.
- **modified / linked-resource** — `docs/assurance/occ-lhr-r001-test-kit.md`.
- **modified / linked-resource** — `pagefind/pagefind-entry.json`.
- **modified / public-json-hash** — `api/knowledge.json`.
- **modified / public-json-hash** — `api/summary.json`.
- **modified / public-json-hash** — `data/assessments.json`.
- **modified / public-json-hash** — `data/catalogue.json`.
- **removed / page-link** — `assurance.html::a-requirement-should-lead-to-a-test::1: LHR -> glossary.html#lhr`. Before: glossary.html#lhr
- **removed / page-link** — `assurance.html::assessment-programme::1: read the automated run -> demo/lhr-assessment/evidence/ehrbase-run.json`. Before: demo/lhr-assessment/evidence/ehrbase-run.json
- **removed / page-link** — `assurance.html::assessment-starter-pack::1: Read the first local automated LHR run -> demo/lhr-assessment/evidence/ehrbase-run.json`. Before: demo/lhr-assessment/evidence/ehrbase-run.json
- **added / page-link** — `assurance.html::assessment-programme::1: CaboLabs finding -> docs/reviews/2026-12-21-cabolabs-lhr-retrieval.md`. After: docs/reviews/2026-12-21-cabolabs-lhr-retrieval.md
- **added / page-link** — `assurance.html::assessment-programme::1: CaboLabs run -> demo/lhr-assessment/evidence/cabolabs-run.json`. After: demo/lhr-assessment/evidence/cabolabs-run.json
- **added / page-link** — `assurance.html::assessment-programme::1: EHRbase run -> demo/lhr-assessment/evidence/ehrbase-run.json`. After: demo/lhr-assessment/evidence/ehrbase-run.json
- **added / page-link** — `assurance.html::assessment-programme::1: LHR -> glossary.html#lhr`. After: glossary.html#lhr
- **added / page-link** — `assurance.html::assessment-starter-pack::1: EHRbase LHR run -> demo/lhr-assessment/evidence/ehrbase-run.json`. After: demo/lhr-assessment/evidence/ehrbase-run.json
- **added / page-link** — `assurance.html::assessment-starter-pack::1: OPT -> glossary.html#opt`. After: glossary.html#opt
- **added / page-link** — `assurance.html::assessment-starter-pack::1: Read the CaboLabs LHR finding -> docs/reviews/2026-12-21-cabolabs-lhr-retrieval.md`. After: docs/reviews/2026-12-21-cabolabs-lhr-retrieval.md
- **added / page-link** — `assurance.html::assessment-starter-pack::1: demo/lhr-assessment/evidence/cabolabs-run.json -> demo/lhr-assessment/evidence/cabolabs-run.json`. After: demo/lhr-assessment/evidence/cabolabs-run.json
- **added / page-link** — `assurance.html::assessment-starter-pack::1: demo/lhr-assessment/evidence/ehrbase-run.json -> demo/lhr-assessment/evidence/ehrbase-run.json`. After: demo/lhr-assessment/evidence/ehrbase-run.json
- **added / page-link** — `assurance.html::assessment-starter-pack::1: demo/lhr-assessment/fixtures/composition-content.canonical.json -> demo/lhr-assessment/fixtures/composition-content.canonical.json`. After: demo/lhr-assessment/fixtures/composition-content.canonical.json
- **added / page-link** — `assurance.html::assessment-starter-pack::1: demo/lhr-assessment/fixtures/occ-anc-blood-pressure.v0.1.0.cabolabs.opt -> demo/lhr-assessment/fixtures/occ-anc-blood-pressure.v0.1.0.cabolabs.opt`. After: demo/lhr-assessment/fixtures/occ-anc-blood-pressure.v0.1.0.cabolabs.opt
- **added / page-link** — `assurance.html::assessment-starter-pack::1: demo/lhr-assessment/protocol.json -> demo/lhr-assessment/protocol.json`. After: demo/lhr-assessment/protocol.json
- **added / page-link** — `assurance.html::assessment-starter-pack::1: tools/lhr_assessment.py -> tools/lhr_assessment.py`. After: tools/lhr_assessment.py
- **added / page-link** — `assurance.html::assessment-starter-pack::1: tools/lhr_assessment_cabolabs.py -> tools/lhr_assessment_cabolabs.py`. After: tools/lhr_assessment_cabolabs.py

