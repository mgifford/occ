# ANC logical-model pilot scoping

Reviewed: 2026-12-19. Scope: the source check needed before the bounded antenatal care (ANC)
logical-model to openEHR template experiment proposed in issue #139 and allowed by
[ADR 0010](../adr/0010-requirements-provenance.md). This is a scoping note. It is not a mapping, a
template, an executed test or a clinical review.

## What is available

| Source | What it provides | Limits found |
| --- | --- | --- |
| [WHO SMART Guidelines publications](https://smart.who.int/) (last updated November 2025; retrieved 2026-12-19) | ANC is listed with a February 2021 Digital Adaptation Kit (DAK). Links cover the DAK PDF, core data dictionary, decision support logic, indicator table, functional and non-functional requirements (XLSX) and the FHIR Implementation Guide. | The legacy `apps.who.int` XLSX links returned a DSpace application shell in this session, not a workbook. The data dictionary and indicator table content were not read. Newer DAKs (postnatal care and self-monitoring of blood pressure, July 2025; immunisation, January 2025) are listed without an FHIR IG. |
| [WHO Antenatal Care Guideline IG](https://github.com/WorldHealthOrganization/smart-anc) (`smart-anc`) | At commit `30ed873` (2026-11-19): release v0.3.0 (2025-07-10), v0.2.0 and v0.1.0 (2021-02-15). The README says v0.3.0 is a release candidate, v1.0.0 is planned, and the 8-visit contact schedule, routine contact, decision support and reporting indicators are complete for trial use. `LICENSE.md` is CC0. | The checked `input/fsh` tree has 346 profiles, 9 Questionnaire instances, 36 PlanDefinition resources, 47 Library resources and 623 value-set/code-system files. No `LogicalModel` definition was found. Profiles are FHIR Observation profiles, for example `Systolicbloodpressure` (`anc-b8-de17`) and `Diastolicbloodpressure` (`anc-b8-de19`) under activity ANC.B8, Physical exam, both Quantity in mmHg. The IG is the implementable artefact; it is not a source of WHO logical models. |
| [WHO/ITU DPI-H Draft V1.0 folio](https://worldhealthorganization.github.io/smart-ra/en/dpi-h-ra/) | The LIMR is described as a shared component with 17 functional requirements. The requirements draw on HL7 FHIR R5/R6 StructureDefinition, ImplementationGuide, Library and PlanDefinition resources; openEHR archetype and template specifications; and the WHO SMART Guidelines L3 framework. | The reviewed folio does not link to a WHO-hosted LIMR instance or an ANC logical-model catalogue. It records that the architecture working group noted that standard interaction models for LIMR-equivalent capabilities remain an active area of standards development. Treat the LIMR as a component requirement set, not a repository to download. |
| [WHO SMART Base 1.0.0 SGLogicalModel](https://smart.who.int/base/1.0.0/StructureDefinition-SGLogicalModel.xml) | A FHIR StructureDefinition profile for logical models (`kind: logical`), with slices for SMART, LOINC and SNOMED codes. | A representation convention, not ANC content. No ANC logical model using it was found in the checked `smart-anc` FSH input. |
| [openEHR CKM mirror](https://github.com/openEHR/CKM-mirror) | At commit `c93bac96` (2026-12-15), licensed CC BY-SA 4.0: a mirror of the CKM authoring trunk. It contains `openEHR-EHR-OBSERVATION.blood_pressure.v2` (revision 2.0.17). Systolic is at `/data[at0001]/events[at0006]/data[at0003]/items[at0004]`, diastolic at `.../items[at0005]`, both in `mm[Hg]`. | The mirror may include unpublished or unstable trunk versions; publication status still needs checking in CKM. No template has been chosen or built. |

## What this means for the first slice

The issue's "ANC logical models held in the LIMR" cannot be taken as a downloadable WHO repository. No
such catalogue was found in the checked sources. The practical inputs are the ANC DAK (L2 spreadsheets
and indicator table) and the `smart-anc` FHIR IG (L3 profiles, decision logic and Questionnaires), with
the SMART Base `SGLogicalModel` profile as one possible representation convention.

A bounded candidate is the ANC physical-exam blood-pressure pair:

- `anc-b8-de17` systolic blood pressure and `anc-b8-de19` diastolic blood pressure (Quantity, mmHg),
  in activity ANC.B8, with `anc-b8-de22` "blood pressure cannot be taken" as a separate boolean.
- Target: `openEHR-EHR-OBSERVATION.blood_pressure.v2` constrained by one candidate template.
- Mapping questions still open include the value-set binding (the ANC value set uses the ANC custom
  code system `ANC.B8.DE17`/`ANC.B8.DE19`, not LOINC), encounter/context linkage, event and state
  fields, method and body position, and how "not taken" is represented without inventing a
  measurement.

## Suggested order for the experiment

1. Retrieve the ANC DAK spreadsheets through a working IRIS/WHO route, record edition, retrieval date,
   digest and licence, and read the relevant core data dictionary rows and one indicator row.
2. Confirm the slice with a clinician or terminology reviewer; blood pressure is a candidate, not an
   agreed scope.
3. Build one candidate openEHR template from pinned CKM archetype revisions and write a versioned
   mapping artefact from the selected ANC rows to template paths, declaring loss and gaps.
4. With synthetic compositions only, run one small AQL query on EHRbase if the environment is
   available, and record the server version, template version, query, result and limits.
5. Keep the FHIR representation from the ANC IG alongside the openEHR mapping and record where they
   differ. Do not claim equivalence or WHO conformance.

## What was not done

- No DAK workbook, indicator table or PDF content was read in this pass; the legacy XLSX links did not
  return a workbook.
- No openEHR template, mapping artefact, AQL query or EHRbase run was created.
- No FHIR validation, clinical review or terminology review was performed.
- Licence statements above are summaries of the repository licence files, not legal advice.

## Update later on 2026-12-19

After this scoping pass, the DAK workbooks were retrieved through the IRIS DSpace API using the WHO
handles (for example [10665/339740](https://iris.who.int/handle/10665/339740) and
[10665/339742](https://iris.who.int/handle/10665/339742)) and the core data dictionary and indicator
table were read. The result is the bounded candidate mapping and synthetic check in
[demo/anc-pilot](../../demo/anc-pilot/README.md). This note's "not done" list describes the earlier
scoping pass only; the legacy `apps.who.int` links remain unreliable.

## Sources checked on 2026-12-19

- [WHO SMART Guidelines publications](https://smart.who.int/)
- [WHO Antenatal Care Guideline IG repository](https://github.com/WorldHealthOrganization/smart-anc) at
  `30ed87369075b7173810fd88188c0ef76bd282b0`; [releases](https://github.com/WorldHealthOrganization/smart-anc/releases);
  [`LICENSE.md`](https://github.com/WorldHealthOrganization/smart-anc/blob/master/LICENSE.md)
- [WHO/ITU DPI-H Draft V1.0 folio](https://worldhealthorganization.github.io/smart-ra/en/dpi-h-ra/)
- [WHO SMART Base SGLogicalModel](https://smart.who.int/base/1.0.0/StructureDefinition-SGLogicalModel.xml)
- [openEHR CKM mirror](https://github.com/openEHR/CKM-mirror) at
  `c93bac96e1176c2d63f7645e54d0ee0313d790bb`
