# Health-community intake from the DPI map

Reviewed: 2026-12-19. Source: the 2026-12-07 `dpg-dpi-govstack-map` snapshot (`data/processed/atlas.json`, 288 projects) and the current OCC software catalogue (80 records, 100-repository inventory).

This is a triage note, not a software review or an endorsement. The map supplies leads; each candidate needs its primary sources checked before an OCC software record is added.

## What the map adds

The map's `dpi_domains: health` field contains 12 projects. OCC already has DHIS2, openIMIS and OpenLMIS. Nine are absent from the OCC catalogue:

- OpenMRS
- OpenELIS Global
- Bahmni
- CommCare
- OpenSRP
- ODK
- GNU Health
- OpenFn
- RapidPro

The health-domain label is incomplete. Community Health Toolkit, SORMAS, iHRIS, GOFR and Synthea are health projects already in OCC but are not marked `health` in the map. A broader keyword/category scan found 77 health-related map projects, so this tag cannot be used as a complete filter.

## Preferred first five

| Candidate | Map lead | What was checked on 2026-12-19 | Suggested OCC investigation |
| --- | --- | --- | --- |
| **OpenMRS** | `openmrs/openmrs-core` | GitHub: active, 2,029 stars, pushed 2026-12-19; the `LICENSE` file states MPL 2.0. Map records FHIR and HL7 alignment. | Longitudinal clinical application and FHIR boundary; compare its record model with OCC's openEHR requirement. OCC's transition handover already names it as an unverified investigation. |
| **OpenELIS Global** | Map points to `Bahmni/OpenElis`; a more recent lead is `DIGI-UW/OpenELIS-Global-2` | GitHub: active, MPL-2.0, 313 stars, pushed 2026-12-19; description says FHIR R4 native. The map URL is a fork/variant, not the clearest primary lead. | Laboratory information system: lab result provenance, terminology, exchange and the record boundary. |
| **Bahmni** | Map URL `bahmni/bahmni-standard` returned 404 | The Bahmni GitHub organization is active, with many recently updated repositories. The map's repository link is stale. | Hospital and clinical workflows on OpenMRS; examine an active distribution repository, not the dead link. |
| **CommCare** | `dimagi/commcare-hq` | GitHub: active, BSD-3-Clause, 528 stars, pushed 2026-12-18; offline-first frontline applications. | Offline and community workflow, case management, notifications and structured capture. |
| **OpenSRP** | Map points to `opensrp/opensrp-client-core`, last pushed 2024 | `opensrp/fhircore` describes FHIR Core / OpenSRP 2 as the current FHIR/SMART Guidelines Android direction. The map anchor is old. | Compare the older client-core record with FHIR Core; verify which project is the canonical current community before scoring. |

## Secondary leads

These were not checked in this pass: Go.Data, CIEL terminology, Health Claims Data Exchange (HCX), OpenHexa, SanteSuite, Ozone, SMILE, VaccineLedger, Quantification Analytics Tool, OpenRIMS, OpenEyes, Orthanc and OpenTeleRehab. They may fit population health, terminology, supply chain, laboratory, eye care or rehabilitation gaps better than the first five.

## Limits and next steps

- A map repository URL is a lead, not evidence. Two of the five first leads were stale or secondary; check the canonical repository and primary documentation first.
- The map's scores and maturity levels are not OCC Community Health values and were not copied into OCC.
- Only OpenMRS has been followed through as a pending OCC software record. The other eight candidates have no OCC software record; no conformance claim was added.
- Suggested next step: choose one candidate and create a pending software record only after reading its primary documentation and confirming its repository, license and block fit. Then refresh its Community Health evidence through the normal snapshot process.

Related gap: G33 tracks the remaining unrepresented health-platform communities.

## Follow-through: OpenMRS

OpenMRS was selected first because its repository is active and OCC's transition material already names it as an unverified investigation.

- Added `openmrs` to `data/software.json` with `review.status: pending` and a `workspace` candidate mapping at `coverage: unknown`.
- A token-backed Community Health collection on 2026-12-19 measured 12 observation types and produced score 75; this is a Community Health snapshot, not an OCC assessment.
- A technical snapshot on 2026-12-19 is `partial`: Java runtime, Maven build, Docker, Docker Compose and GitHub Actions were observed from repository files. It is not a security or conformance review.
- The legal record reads MPL-2.0 from the repository's `LICENSE` file because GitHub's licence detector reports NOASSERTION.
- Added one source-backed standard: HL7 FHIR R4, based on OpenMRS's documentation of its two-way FHIR2 module (also describes DSTU3). OCC has not verified resource coverage, terminology binding or exchange conformance.
- The record remains pending. Block fit, interoperability, accessibility, security and conformance have not been reviewed.
