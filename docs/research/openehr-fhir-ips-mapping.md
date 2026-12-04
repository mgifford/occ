# openEHR to FHIR International Patient Summary: mapping assessment

Research note, 2026-12-04. No mapper has been implemented and no fixture has been validated.
This records what an IPS view can and cannot preserve from an openEHR record.

## Scope

- Source: an openEHR composition built from governed templates.
- Target: the **International Patient Summary (IPS)**, FHIR IG **v2.0.1 (STU 2, FHIR R4)**
  ([IG](https://hl7.org/fhir/uv/ips/)).
- Use case: patient-controlled sharing and check-in, including QR/SMART Health Link presentation
  (see `kill-the-clipboard.md`).
- The IPS is a **summary view**, not the record. openEHR remains authoritative.

## Required and optional sections

The IPS Composition profile requires three sections (`min = 1`):

1. Problems
2. Allergies and Intolerances
3. Medications

Optional sections include Immunizations, Results, Procedures, Medical Devices, Advance Directives,
Alerts, Functional Status, Past Problems, Pregnancy History, Patient Story, Plan of Care, Social
History and Vital Signs.

## Candidate mapping

| IPS section | openEHR source (typical) | What is likely lost |
| --- | --- | --- |
| Problems | `EVALUATION.problem_diagnosis` / problem list | Certainty, onset/resolution nuance, differential and clinical context |
| Allergies | `EVALUATION.adverse_reaction_risk` | Reaction detail, criticality mapping, evidence provenance |
| Medications | `INSTRUCTION.medication_order`, `ACTION.medication` | Dose form, timing, status transitions, rationale |
| Immunizations | `ACTION.procedure` (immunisation) | Schedule, lot, administering organisation |
| Results | `OBSERVATION.lab_test`, laboratory report | Panel structure, reference ranges, units and method |
| Procedures | `ACTION.procedure` | Body site, outcome, laterality |
| Vital signs | `OBSERVATION.vital_signs` series | Event series shape, device and measurement context |
| Alerts | `EVALUATION` / flag archetypes | Local semantics and severity conventions |
| Social history | `OBSERVATION.social` / smoking, alcohol | Cultural and local coding nuance |
| Plan of care | `INSTRUCTION` / care plan | Goals, review dates, team responsibilities |
| Advance directives | `EVALUATION` / consent-related | Legal jurisdiction and applicability |

These are candidate correspondences, not validated mappings. Terminology binding (SNOMED CT, LOINC,
UCUM) must be explicit per field.

## Loss taxonomy

1. **Structural** — openEHR compositions and archetype paths do not map one-to-one to FHIR resources and sections.
2. **Granularity** — an IPS summary omits much of a longitudinal record by design.
3. **Semantic** — archetype constraints, null flavours and clinical context have no direct FHIR equivalent.
4. **Terminology** — code systems, editions and local extensions may not align; mapping is not equivalence.
5. **Temporal** — event series, intervals and corrections flatten into current-state resources.
6. **Provenance** — IPS carries composition author/date, not the full openEHR version history and audit trail.
7. **Identifiers** — local patient and record identifiers need an explicit crosswalk; do not use them as FHIR identifiers blindly.
8. **Narrative** — human-readable summaries may diverge from structured content; one must be authoritative.

## Test plan (not executed)

1. Select two or three governed templates with problems, allergies and medications.
2. Map required sections first; mark optional sections explicitly absent.
3. Validate generated bundles with the HL7 FHIR validator against the IPS IG v2.0.1.
4. Record every loss in a mapping table with a fixture reference.
5. Test a corrected record: does the IPS reflect the correction, and is the prior version discoverable?
6. Test terminology-only, narrative-only and missing-data cases.
7. Do **not** claim round-trip fidelity; do not generate a reverse mapper from IPS to openEHR.

## Recommendations

- Use IPS only as a patient-facing or check-in **view**; never as the OCC record.
- Define which archetypes populate the three required sections before implementation.
- Carry a provenance note with the share token and the generated bundle; expire the view.
- Keep terminology binding explicit and licence-aware.
- Provide an assisted/printed path (see `kill-the-clipboard.md`).
- Record mapping loss in the evidence model; a validated bundle is a test result, not conformance.

## Open questions

- Which openEHR archetypes should be normative sources for each IPS section in OCC?
- How should null flavours and "unknown" be represented in IPS without implying absence?
- Which IPS sections are safe to omit for a check-in summary?
- How should corrections and revocations propagate to an already-exported IPS?
- Who governs the mapping table and its versions?

## Sources

- [International Patient Summary IG v2.0.1](https://hl7.org/fhir/uv/ips/)
- [IPS Composition profile](https://hl7.org/fhir/uv/ips/StructureDefinition-Composition-uv-ips.html)
- [SMART Health Cards and Links IG v1.0.0](https://hl7.org/fhir/uv/smart-health-cards-and-links/)
- [openEHR specifications](https://specifications.openehr.org/)
- `docs/research/kill-the-clipboard.md`
- `data/requirements.json` (`OCC-EXCHANGE-R001`, `OCC-PATIENT-SHARE-R001`, `OCC-PATIENT-SHARE-R002`)
