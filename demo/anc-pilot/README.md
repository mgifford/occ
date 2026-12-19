# ANC blood-pressure pilot: candidate mapping and synthetic check

Status: source-backed candidate mapping and executed synthetic check, 2026-12-19. This is not an
openEHR CDR run, an AQL execution, a clinical assessment or a WHO conformance claim. No real patient
information is included.

## Scope

- One bounded slice of the WHO Antenatal Care Digital Adaptation Kit (DAK): blood pressure in
  activity ANC.B8, Conduct physical exam.
- A candidate mapping to `openEHR-EHR-OBSERVATION.blood_pressure.v2` (CKM mirror revision 2.0.17).
- One proposed indicator, ANC.IND.7, with the source definitions and a draft AQL shape.
- A deterministic synthetic check of the mapping: range validation, repeat readings, the not-taken
  case, missing data, and the reporting-period denominator.

The wider ANC pathway, decision support logic, all other data elements, a real template build and a
CDR import are out of scope.

## Sources read

The ANC DAK workbooks were retrieved through the IRIS DSpace API on 2026-12-19. The legacy
`apps.who.int` links from the WHO publication page returned an application shell; the IRIS API path
worked.

| Annex | Role | File / handle | Read | SHA-256 |
| --- | --- | --- | --- | --- |
| A | Core data dictionary | `WHO-SRH-21.1-eng.xlsx` · [10665/339740](https://iris.who.int/handle/10665/339740) | yes | `eceb5d3594536c7010bfc7cc3894265701638f23f6dd27fca606bf1cbbe0d95f` |
| C | Indicators table | `WHO-SRH-21.3-eng.xlsx` · [10665/339742](https://iris.who.int/handle/10665/339742) | yes | `c0e4de9ee0c593b641e7b1b6933322a70e6ad83cf22ce067aa3e35798ca5a96a` |
| B | Decision support logic | `WHO-SRH-21.2-eng.xlsx` · [10665/339741](https://iris.who.int/handle/10665/339741) | no | `741fc1502daf00ecdea4053dba27c4230c31fa278a24f01c164412c9d6f5b493` |
| D | Functional and non-functional requirements | `WHO-SRH-21.4-eng.xlsx` · [10665/339744](https://iris.who.int/handle/10665/339744) | no | `8bca30aff68a07e343ab3ff4c143d08f1f7993e7ffec3810933695bf98fdf5a1` |

- DAK edition: 18 February 2021. Publisher: World Health Organization. Licence: CC BY-NC-SA 3.0 IGO.
  The workbooks are not redistributed; only short paraphrases, identifiers and mappings are recorded.
- FHIR IG: WHO Antenatal Care Guideline Implementation Guide (smart-anc), version 0.3.0, FHIR 4.0.1,
  licence CC0-1.0, commit `30ed873` (2026-11-19).
- Archetype source: [openEHR CKM mirror](https://github.com/openEHR/CKM-mirror) commit `c93bac96`
  (2026-12-15), licence CC BY-SA 4.0. The mirror tracks the CKM authoring trunk and may include
  unpublished revisions; the CKM publication status of revision 2.0.17 was not checked.

## Candidate mapping

| DAK row | Label | Required | LOINC (DAK v2.68) | FHIR profile | openEHR target | Status |
| --- | --- | --- | --- | --- | --- | --- |
| ANC.B8.DE17 | Systolic blood pressure | C | 8480-6 | `anc-b8-de17` | `.../items[at0004]/value`, mm[Hg] | proposed |
| ANC.B8.DE19 | Diastolic blood pressure | C | 8462-4 | `anc-b8-de19` | `.../items[at0005]/value`, mm[Hg] | proposed |
| ANC.B8.DE20 | Repeat systolic blood pressure | R | 8480-6 | `anc-b8-de20` | same systolic path, second event | proposed |
| ANC.B8.DE21 | Repeat diastolic blood pressure | R | 8462-4 | `anc-b8-de21` | same diastolic path, second event | proposed |
| ANC.B8.DE22 | Blood pressure cannot be taken | C | not classifiable | `anc-b8-de22` | no target chosen | unresolved |
| ANC.B8.DE23–DE26 | Reason blood pressure cannot be taken | C | not classifiable | `anc-b8-de23`–`de26` | no target chosen | unresolved |

The full target paths are
`/data[at0001]/events[at0006]/data[at0003]/items[at0004]/value` (systolic) and
`/data[at0001]/events[at0006]/data[at0003]/items[at0005]/value` (diastolic). The machine-readable
version is [`mapping.json`](mapping.json); a candidate template data contract is
[`template-contract.json`](template-contract.json). Neither is an official openEHR operational
template or template.

The DAK gives the following details for the measured rows:

- Quantity, integer, mm[Hg]; DAK validation condition **60–260 mmHg** for all four rows (retained as
  written; the diastolic range and the wider openEHR archetype range need clinical review).
- `C` means conditional and `R` means required in the DAK READ ME. For DE17/DE19 the condition is
  linked to the not-taken flag; for the repeat rows the DAK says R.
- DE17 and DE19 link to indicators ANC.IND.7 and ANC.IND.8; the repeat rows link to no indicator.
- DE17 is LOINC 8480-6 (SNOMED CT 271649006); DE19 is LOINC 8462-4 (SNOMED CT 271650006). The
  smart-anc value sets use the ANC custom code system (`ANC.B8.DE17` / `ANC.B8.DE19`), not LOINC.
- DE22 is a boolean, required when both blood-pressure fields are empty. The DAK says LOINC cannot
  classify it ("LOINC classifies what is done, not what isn't").

## Indicator ANC.IND.7

From the WHO-SRH-21.3-eng.xlsx "Indicator table" sheet, row ANC.IND.7:

- **Name:** Percentage of pregnant women with at least one blood pressure measure during ANC.
- **Numerator definition:** Number of antenatal clients with blood pressure measured.
- **Numerator computation:** COUNT of all women who had their blood pressure measured at least once
  during pregnancy.
- **Denominator definition:** Total number of antenatal clients with a first contact.
- **Denominator computation:** COUNT of all women whose records were closed (ANC close form) in the
  last reporting period due to any of the reasons below: live birth; stillbirth; miscarriage;
  abortion; woman died; lost to follow-up; moved away.
- **Disaggregation:** age; education level; trimester categories.

The denominator **definition and computation disagree**. Both are recorded in
[`mapping.json`](mapping.json); the synthetic check uses the computation. A reviewer must settle this
before the indicator is computed on any real data.

[`indicator-ind7.aql`](indicator-ind7.aql) is the numerator query for the preflight. It was
syntax-checked and executed against EHRbase 2.39.0 on 2026-12-19; an earlier `IS NOT NULL` form was
rejected by that version's AQL parser and was removed.

## Synthetic check

[`fixtures/synthetic-cases.json`](fixtures/synthetic-cases.json) contains six fictional women and eight
contacts. Run:

```zsh
python3 tools/anc_pilot.py
python3 -m unittest tests.evidence.test_anc_pilot
```

Result on 2026-12-19 (committed in [`evidence/report.json`](evidence/report.json) and
[`evidence/illustrative-compositions.json`](evidence/illustrative-compositions.json)):

- 6 women, 8 contacts.
- 5 contacts with a valid measurement covering 6 measurement events (one contact has initial and
  repeat readings).
- 1 not-measured contact (cuff unavailable); 2 rejected contacts (systolic 300 outside 60–260; a
  contact with neither a measurement nor a not-taken flag).
- 5 women in the synthetic denominator (closed in the reporting period); 2 in the numerator;
  **2/5 = 40.0%** synthetic fixture proportion. This is not an ANC.IND.7 estimate.
- `SYN-ANC-05` (still open) has a valid measurement but is excluded from the denominator;
  `SYN-ANC-03` (not measured) is in the denominator but not the numerator.
- 5 illustrative openEHR-shaped compositions were exported, one per valid-measurement contact. They
  are illustrative, not openEHR-validated.

## What was not done

- No ANC-specific openEHR operational template was generated; the template contract is hand-authored
  and illustrative only. The executed preflight uses a derived vital-signs OPT (see
  [`ehrbase/`](ehrbase/README.md)), not the ANC-specific contract.
- The synthetic check itself does not use a CDR. The separate EHRbase preflight was executed on
  2026-12-19 and passed; see [`ehrbase/README.md`](ehrbase/README.md) and
  [`evidence/ehrbase-run.json`](evidence/ehrbase-run.json).
- No FHIR validation or terminology-server validation was run.
- No clinical review, terminology review or data-protection review was performed.
- No WHO conformance, equivalence or endorsement claim is made.

## Open questions before building a template

1. How should ANC.B8.DE22–DE26 be represented so "not measured" is distinct from missing data, and
   which archetype should carry it?
2. Should the DAK's 60–260 mmHg validation be adopted for systolic and diastolic alike, or should
   the wider archetype range be constrained differently after clinical review?
3. How should the DAK LOINC codes be bound at the openEHR element level, given the FHIR IG value sets
   use the ANC custom code system?
4. How are the ANC contact, pregnancy episode and woman identity represented, and which record
   closure data supplies the ANC.IND.7 denominator?
5. Do repeat readings affect ANC.IND.7 ("at least one blood pressure measure") or only ANC.IND.8?

## EHRbase preflight (executed 2026-12-19)

The preflight passed in EHRbase 2.39.0: 6 EHRs, 5 flat compositions, a row query with 5 rows over 3
distinct EHRs, and draft ANC.IND.7 numerator count 3. The template is a trimmed MIT-licensed
vital-signs OPT with the encounter and `blood_pressure.v2` archetypes, not the final ANC template;
the run tests only the measured-pair happy path. It does not change the clinical or conformance
limits above. Details, gotchas and the runbook are in [`ehrbase/README.md`](ehrbase/README.md); the
raw result is [`evidence/ehrbase-run.json`](evidence/ehrbase-run.json).

## Related records

- [ANC logical-model pilot scoping](../../docs/reviews/2026-12-19-anc-logical-model-scoping.md)
- [ADR 0010: requirements provenance](../../docs/adr/0010-requirements-provenance.md)
- [Requirements provenance handover](../../docs/handover/2026-12-19-requirements-provenance.md)
- [Issue #139](https://github.com/mgifford/occ/issues/139)
