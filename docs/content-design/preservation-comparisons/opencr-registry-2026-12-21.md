# Preservation comparison

- Baseline: `occ-preservation-2026-12-21-phase-1c-navigation`
- Observation: `ca55ecbdd157469caec8309733d1e6cf5980301b960f57b0af250e84a286403b`
- Baseline observation digest: `0e285fdd2872bab346552428b12269b87bf93f8bb44d707074592bb1bdccefec`

This is a change report for review, not an automatic statement that the
change was approved. Removals, modifications and relocations need a
review decision; additions do not.

| Change | Count |
| --- | ---: |
| Added | 55 |
| Removed | 9 |
| Modified | 64 |
| Relocated | 0 |
| Needs review | 73 |

## By category

| Category | Added | Removed | Modified | Relocated |
| --- | ---: | ---: | ---: | ---: |
| anchor | 1 | 1 | 0 | 0 |
| assessment-result | 0 | 0 | 1 | 0 |
| fragment-reference | 1 | 2 | 0 | 0 |
| licensing | 0 | 0 | 1 | 0 |
| linked-json | 7 | 0 | 0 | 0 |
| linked-resource | 8 | 0 | 9 | 0 |
| page-link | 10 | 2 | 0 | 0 |
| prose | 12 | 1 | 20 | 0 |
| public-json-hash | 0 | 0 | 10 | 0 |
| qualification | 3 | 0 | 10 | 0 |
| relationship | 0 | 2 | 0 | 0 |
| source-reference | 1 | 0 | 0 | 0 |
| structured-field | 12 | 1 | 13 | 0 |

## Changes

- **removed / relationship** — `edge:limitation:opencr:3|limitation.of_software|software:opencr`.
- **removed / relationship** — `edge:software:opencr|software.has_limitation|limitation:opencr:3`.
- **added / linked-json** — `json-link:demo/registry-assessment/evidence/opencr-run.json`.
- **added / linked-json** — `json-link:demo/registry-assessment/fixtures/patient-a.json`.
- **added / linked-json** — `json-link:demo/registry-assessment/fixtures/patient-b.json`.
- **added / linked-json** — `json-link:demo/registry-assessment/fixtures/patient-c.json`.
- **added / linked-json** — `json-link:demo/registry-assessment/fixtures/patient-d.json`.
- **added / linked-json** — `json-link:demo/registry-assessment/fixtures/patient-e.json`.
- **added / linked-json** — `json-link:demo/registry-assessment/protocol.json`.
- **removed / fragment-reference** — `reference:gaps.html -> gaps.html#unresolved-licensing-evidence-parked-for-16-records`.
- **removed / fragment-reference** — `reference:gaps.html -> software.html#opencr`.
- **added / fragment-reference** — `reference:gaps.html -> gaps.html#unresolved-licensing-evidence-parked-for-15-records`.
- **removed / anchor** — `gaps.html:unresolved-licensing-evidence-parked-for-16-records`.
- **added / anchor** — `gaps.html:unresolved-licensing-evidence-parked-for-15-records`.
- **removed / structured-field** — `assessment:starter-opencr-registry:artifacts`.
- **added / structured-field** — `assessment:starter-opencr-registry:artifacts[0]`. Words: None → 5.
- **added / structured-field** — `assessment:starter-opencr-registry:artifacts[1]`. Words: None → 4.
- **added / structured-field** — `assessment:starter-opencr-registry:artifacts[2]`. Words: None → 5.
- **added / structured-field** — `assessment:starter-opencr-registry:artifacts[3]`. Words: None → 5.
- **added / structured-field** — `assessment:starter-opencr-registry:artifacts[4]`. Words: None → 5.
- **added / structured-field** — `assessment:starter-opencr-registry:artifacts[5]`. Words: None → 5.
- **added / structured-field** — `assessment:starter-opencr-registry:artifacts[6]`. Words: None → 5.
- **added / structured-field** — `assessment:starter-opencr-registry:artifacts[7]`. Words: None → 4.
- **added / structured-field** — `assessment:starter-opencr-registry:kit_id`. Words: None → 1.
- **added / structured-field** — `assessment:starter-opencr-registry:limitations[2]`. Words: None → 39.
- **added / structured-field** — `assessment:starter-opencr-registry:limitations[3]`. Words: None → 26.
- **added / structured-field** — `assessment:starter-opencr-registry:limitations[4]`. Words: None → 39.
- **modified / structured-field** — `assessment:starter-opencr-registry:assessment_date`. Words: None → 1.
- **modified / structured-field** — `assessment:starter-opencr-registry:assessment_type`. Words: 1 → 1.
- **modified / structured-field** — `assessment:starter-opencr-registry:assessor`. Words: None → 7.
- **modified / structured-field** — `assessment:starter-opencr-registry:assessor_independence`. Words: 1 → 1.
- **modified / structured-field** — `assessment:starter-opencr-registry:evidence_type`. Words: 1 → 1.
- **modified / structured-field** — `assessment:starter-opencr-registry:limitations[0]`. Words: 11 → 11.
- **modified / structured-field** — `assessment:starter-opencr-registry:limitations[1]`. Words: 12 → 23.
- **modified / structured-field** — `assessment:starter-opencr-registry:result`. Words: 1 → 1.
- **modified / structured-field** — `assessment:starter-opencr-registry:software_version`. Words: None → 4.
- **modified / structured-field** — `assessment:starter-opencr-registry:test_method`. Words: 17 → 22.
- **modified / structured-field** — `gaps:G14:title`. Words: 7 → 7.
- **modified / structured-field** — `software:opencr:fields.licensing`. Words: 11 → 35.
- **modified / structured-field** — `software:opencr:fields.limitations`. Words: 27 → 42.
- **added / qualification** — `assessment:starter-opencr-registry:limitations[2]`. After: The manual merge is traceable through Patient and golden-record version history and a humanAdjudication tag, but it produced no new AuditEvent (audit count stay Words: None → 39.
- **added / qualification** — `assessment:starter-opencr-registry:limitations[3]`. After: The run used OpenCR's latest published Docker image, whose source commit bb06e1a9 (2024-05-28) is older than repository HEAD 7569452 (2025-04-01). No newer publ Words: None → 26.
- **added / qualification** — `assessment:starter-opencr-registry:limitations[4]`. After: The images were linux/amd64 running through emulation on macos arm64. The OpenCR https test certificate expired on 2024-05-29, so TLS verification was disabled  Words: None → 39.
- **modified / qualification** — `assessment:starter-opencr-registry:assessment_date`. Before: null After: 2026-12-21 Words: None → 1.
- **modified / qualification** — `assessment:starter-opencr-registry:assessment_type`. Before: proposed-test After: api-test Words: 1 → 1.
- **modified / qualification** — `assessment:starter-opencr-registry:assessor`. Before: null After: OCC registry assessment kit (automated local run) Words: None → 7.
- **modified / qualification** — `assessment:starter-opencr-registry:assessor_independence`. Before: unknown After: none Words: 1 → 1.
- **modified / qualification** — `assessment:starter-opencr-registry:evidence_type`. Before: unknown After: automated-test Words: 1 → 1.
- **modified / qualification** — `assessment:starter-opencr-registry:limitations[0]`. Before: No synthetic client set, matching thresholds or assessor has been agreed. After: Local automated API test only; no independent assessor or external reproduction. Words: 11 → 11.
- **modified / qualification** — `assessment:starter-opencr-registry:limitations[1]`. Before: No OCC test has been executed and no conformance claim is made. After: Scoped to OCC-REGISTRY-R001, five synthetic clients and the default deterministic matching rule. Not demographic coverage, bias, performance, security, accessib Words: 12 → 23.
- **modified / qualification** — `assessment:starter-opencr-registry:result`. Before: not-tested After: partial Words: 1 → 1.
- **modified / qualification** — `software:opencr:fields.licensing`. Before: unknown Licence not verified from an upstream licence file at snapshot. After: open-source MIT https://github.com/intrahealth/client-registry/blob/7569452055dc6de2719e1e362e78a7d7973856d4/LICENSE upstream project 2026-12-21 The repository  Words: 11 → 35.
- **modified / qualification** — `software:opencr:fields.limitations`. Before: Licence not verified from an upstream licence file at snapshot. No authoritative repository was identified on 2026-12-04. Parked with dated evidence in docs/sof After: Licence verified from the repository LICENSE file (MIT) at commit 7569452 on 2026-12-21; separate dependency licences were not reviewed. The latest published Do Words: 27 → 42.
- **modified / licensing** — `opencr`. Before: {'applies_to': None, 'classification': 'unknown', 'licence_url': None, 'limitations': ['Licence not verified from an upstream licence file at snapshot.'], 'spdx After: {'classification': 'open-source', 'spdx_expression': 'MIT', 'licence_url': 'https://github.com/intrahealth/client-registry/blob/7569452055dc6de2719e1e362e78a7d7
- **modified / assessment-result** — `starter-opencr-registry`. Before: {'acceptance_criteria': ['Duplicate and conflicting synthetic clients produce distinguishable outcomes.', 'Unresolved matches, merges and corrections are audita After: {'assessment_type': 'api-test', 'result': 'partial', 'evidence_type': 'automated-test', 'assessor': 'OCC registry assessment kit (automated local run)', 'assess
- **added / source-reference** — `software:opencr:https://github.com/intrahealth/client-registry/blob/7569452055dc6de2719e1e362e78a7d7973856d4/LICENSE`.
- **modified / prose** — `assurance.html#assessment-programme::p#2`. Before: Assessment status describes OCC’s work, not the quality of a project. Independent verification is still outstanding. Assessment records: 3 pass, 1 partial, 3 no After: Assessment status describes OCC’s work, not the quality of a project. Independent verification is still outstanding. Assessment records: 3 pass, 2 partial, 2 no Words: 111 → 132.
- **modified / prose** — `assurance.html#assessment-programme::p#4`. Before: First wave: CaboLabs EHRServer · EHRbase · FerroEHR · HAPI FHIR · OpenCR · Snowstorm · X-Road. 7 assessment records exist: 3 pass, 1 partial, 3 not tested. The  After: First wave: CaboLabs EHRServer · EHRbase · FerroEHR · HAPI FHIR · OpenCR · Snowstorm · X-Road. 7 assessment records exist: 3 pass, 2 partial, 2 not tested. The  Words: 110 → 122.
- **modified / prose** — `assurance.html#a-requirement-should-lead-to-a-test::p#15`. Before: Veredictum is an independent openEHR testing instrument. Its reports are not official openEHR certification; assess tool version, test independence, scope and r After: Veredictum is an independent openEHR testing instrument. Its reports are not official openEHR certification; assess tool version, test independence, scope and r Words: 52 → 55.
- **modified / prose** — `assurance.html#assessment-starter-pack::p#1`. Before: 7 assessment records are shown here: 3 pass, 1 partial, 3 not tested. The pass and partial records are local automated API tests, not independent verification.  After: 7 assessment records are shown here: 3 pass, 2 partial, 2 not tested. The pass and partial records are local automated API tests, not independent verification.  Words: 65 → 65.
- **modified / prose** — `assurance.html#assessment-starter-pack::p#79`. Before: proposed testnot tested After: API testresult: partial Words: 3 → 3.
- **modified / prose** — `assurance.html#assessment-starter-pack::p#83`. Before: Proposed method: Submit synthetic duplicate and conflicting clients, then verify unresolved matches, merges and corrections are auditable and reversible. After: Method: Submit synthetic clients through OpenCR's FHIR API; verify potential, automatic and conflict outcomes; merge, break and unbreak; inspect AuditEvents and Words: 19 → 23.
- **modified / prose** — `assurance.html#assessment-starter-pack::p#88`. Before: No result. No assessor, environment or acceptance date is assigned. After: Assessment date: 2026-12-21 · Assessor: OCC registry assessment kit (automated local run) · Assessor independence: none · Evidence type: automated-test Words: 10 → 17.
- **modified / prose** — `assurance.html#assessment-starter-pack::li#90`. Before: No synthetic client set, matching thresholds or assessor has been agreed. After: Local automated API test only; no independent assessor or external reproduction. Words: 11 → 11.
- **modified / prose** — `assurance.html#assessment-starter-pack::li#91`. Before: No OCC test has been executed and no conformance claim is made. After: Scoped to OCC-REGISTRY-R001, five synthetic clients and the default deterministic matching rule. Not demographic coverage, bias, performance, security, accessib Words: 12 → 23.
- **modified / prose** — `assurance.html#evidence-strength::p#3`. Before: 7 assessment records exist: 3 pass, 1 partial, 3 not tested. The recorded pass and partial results are local automated API tests, not independent verification o After: 7 assessment records exist: 3 pass, 2 partial, 2 not tested. The recorded pass and partial results are local automated API tests, not independent verification o Words: 28 → 28.
- **modified / prose** — `building-blocks.html#capability-catalogue::li#263`. Before: OpenCR unknown After: OpenCR open-source Words: 2 → 2.
- **modified / prose** — `gaps.html#open-gap-register::h3#272`. Before: Unresolved licensing evidence parked for 16 records After: Unresolved licensing evidence parked for 15 records Words: 7 → 7.
- **modified / prose** — `gaps.html#open-gap-register::dd#279`. Before: Lifelong health record · Health information exchange · Terminology services · Public health and secondary use · Health benefits and financing · Products, suppli After: Lifelong health record · Health information exchange · Terminology services · Public health and secondary use · Health benefits and financing · Products, suppli Words: 66 → 65.
- **modified / prose** — `software.html#open-software-catalogue::p#2735`. Before: Licence: licence not verified · Review: pending After: Licence: MIT · Review: pending Words: 6 → 4.
- **modified / prose** — `software.html#open-software-catalogue::li#2737`. Before: OCC assessment record: OCC-REGISTRY-R001 — not tested. After: OCC assessment record: OCC-REGISTRY-R001 — partial. Words: 6 → 5.
- **modified / prose** — `software.html#open-software-catalogue::li#2759`. Before: Licence not verified from an upstream licence file at snapshot. After: Licence verified from the repository LICENSE file (MIT) at commit 7569452 on 2026-12-21; separate dependency licences were not reviewed. Words: 10 → 19.
- **modified / prose** — `software.html#open-software-catalogue::li#2760`. Before: No authoritative repository was identified on 2026-12-04. After: The latest published Docker Hub image contains an older source commit (bb06e1a9, 2024-05-28) than repository HEAD; the OCC run targets the published image. Words: 7 → 23.
- **modified / prose** — `software.html#how-records-are-classified::p#7`. Before: OCC assessment is tracked separately from these catalogue labels. Independent verification is still outstanding; assessment records: 3 pass, 1 partial, 3 not te After: OCC assessment is tracked separately from these catalogue labels. Independent verification is still outstanding; assessment records: 3 pass, 2 partial, 2 not te Words: 48 → 48.
- **modified / prose** — `who-dpi-h.html#goals::p#44`. Before: Gaps: G14 — Unresolved licensing evidence parked for 16 records After: Gaps: G14 — Unresolved licensing evidence parked for 15 records Words: 9 → 9.
- **modified / prose** — `who-dpi-h.html#components::p#17`. Before: Proposed assessments involving a mapped requirement: starter-opencr-registry (not tested) After: Proposed assessments involving a mapped requirement: starter-opencr-registry (partial) Words: 9 → 8.
- **removed / prose** — `software.html#open-software-catalogue::li::2093b3ed44bf`. Before: Parked with dated evidence in docs/software/licence-backlog.md (2026-12-04).
- **added / prose** — `assurance.html#assessment-starter-pack::h4::314ae71b8c8d`. After: Artifacts
- **added / prose** — `assurance.html#assessment-starter-pack::li::d401c440ca44`. After: demo/registry-assessment/evidence/opencr-run.json
- **added / prose** — `assurance.html#assessment-starter-pack::li::5f72e5bd9948`. After: demo/registry-assessment/protocol.json
- **added / prose** — `assurance.html#assessment-starter-pack::li::292c83b3f625`. After: demo/registry-assessment/fixtures/patient-a.json
- **added / prose** — `assurance.html#assessment-starter-pack::li::8f23099d0f0f`. After: demo/registry-assessment/fixtures/patient-b.json
- **added / prose** — `assurance.html#assessment-starter-pack::li::63c13a58b71c`. After: demo/registry-assessment/fixtures/patient-c.json
- **added / prose** — `assurance.html#assessment-starter-pack::li::0172c4cdc02a`. After: demo/registry-assessment/fixtures/patient-d.json
- **added / prose** — `assurance.html#assessment-starter-pack::li::07255f8044ad`. After: demo/registry-assessment/fixtures/patient-e.json
- **added / prose** — `assurance.html#assessment-starter-pack::li::2c27c8ba5611`. After: tools/registry_assessment.py
- **added / prose** — `assurance.html#assessment-starter-pack::li::260da2626522`. After: The manual merge is traceable through Patient and golden-record version history and a humanAdjudication tag, but it produced no new AuditEvent (audit count stay
- **added / prose** — `assurance.html#assessment-starter-pack::li::775094cd7aaa`. After: The run used OpenCR's latest published Docker image, whose source commit bb06e1a9 (2024-05-28) is older than repository HEAD 7569452 (2025-04-01). No newer publ
- **added / prose** — `assurance.html#assessment-starter-pack::li::695fa1605fe5`. After: The images were linux/amd64 running through emulation on macos arm64. The OpenCR https test certificate expired on 2024-05-29, so TLS verification was disabled
- **added / linked-resource** — `demo/registry-assessment/evidence/opencr-run.json`.
- **added / linked-resource** — `demo/registry-assessment/fixtures/patient-a.json`.
- **added / linked-resource** — `demo/registry-assessment/fixtures/patient-b.json`.
- **added / linked-resource** — `demo/registry-assessment/fixtures/patient-c.json`.
- **added / linked-resource** — `demo/registry-assessment/fixtures/patient-d.json`.
- **added / linked-resource** — `demo/registry-assessment/fixtures/patient-e.json`.
- **added / linked-resource** — `demo/registry-assessment/protocol.json`.
- **added / linked-resource** — `tools/registry_assessment.py`.
- **modified / linked-resource** — `api/search-index.json`.
- **modified / linked-resource** — `api/summary.json`.
- **modified / linked-resource** — `data/assessments.json`.
- **modified / linked-resource** — `data/catalogue.json`.
- **modified / linked-resource** — `data/gaps.json`.
- **modified / linked-resource** — `data/software.json`.
- **modified / linked-resource** — `docs/assurance/assessment-programme.md`.
- **modified / linked-resource** — `llms.txt`.
- **modified / linked-resource** — `pagefind/pagefind-entry.json`.
- **modified / public-json-hash** — `api/gaps.json`.
- **modified / public-json-hash** — `api/knowledge.json`.
- **modified / public-json-hash** — `api/related.json`.
- **modified / public-json-hash** — `api/search-index.json`.
- **modified / public-json-hash** — `api/software.json`.
- **modified / public-json-hash** — `api/summary.json`.
- **modified / public-json-hash** — `data/assessments.json`.
- **modified / public-json-hash** — `data/catalogue.json`.
- **modified / public-json-hash** — `data/gaps.json`.
- **modified / public-json-hash** — `data/software.json`.
- **removed / page-link** — `gaps.html::open-gap-register::1: OpenCR -> software.html#opencr`. Before: software.html#opencr
- **removed / page-link** — `who-dpi-h.html::goals::1: G14 — Unresolved licensing evidence parked for 16 records -> gaps.html#G14`. Before: gaps.html#G14
- **added / page-link** — `assurance.html::assessment-programme::1: OpenCR registry run -> demo/registry-assessment/evidence/opencr-run.json`. After: demo/registry-assessment/evidence/opencr-run.json
- **added / page-link** — `assurance.html::assessment-starter-pack::1: demo/registry-assessment/evidence/opencr-run.json -> demo/registry-assessment/evidence/opencr-run.json`. After: demo/registry-assessment/evidence/opencr-run.json
- **added / page-link** — `assurance.html::assessment-starter-pack::1: demo/registry-assessment/fixtures/patient-a.json -> demo/registry-assessment/fixtures/patient-a.json`. After: demo/registry-assessment/fixtures/patient-a.json
- **added / page-link** — `assurance.html::assessment-starter-pack::1: demo/registry-assessment/fixtures/patient-b.json -> demo/registry-assessment/fixtures/patient-b.json`. After: demo/registry-assessment/fixtures/patient-b.json
- **added / page-link** — `assurance.html::assessment-starter-pack::1: demo/registry-assessment/fixtures/patient-c.json -> demo/registry-assessment/fixtures/patient-c.json`. After: demo/registry-assessment/fixtures/patient-c.json
- **added / page-link** — `assurance.html::assessment-starter-pack::1: demo/registry-assessment/fixtures/patient-d.json -> demo/registry-assessment/fixtures/patient-d.json`. After: demo/registry-assessment/fixtures/patient-d.json
- **added / page-link** — `assurance.html::assessment-starter-pack::1: demo/registry-assessment/fixtures/patient-e.json -> demo/registry-assessment/fixtures/patient-e.json`. After: demo/registry-assessment/fixtures/patient-e.json
- **added / page-link** — `assurance.html::assessment-starter-pack::1: demo/registry-assessment/protocol.json -> demo/registry-assessment/protocol.json`. After: demo/registry-assessment/protocol.json
- **added / page-link** — `assurance.html::assessment-starter-pack::1: tools/registry_assessment.py -> tools/registry_assessment.py`. After: tools/registry_assessment.py
- **added / page-link** — `who-dpi-h.html::goals::1: G14 — Unresolved licensing evidence parked for 15 records -> gaps.html#G14`. After: gaps.html#G14

