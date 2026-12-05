# GovStack compliance evidence

Status: source review, 2026-12-05. This is third-party evidence, not an OCC assessment.

## Source

- Title: **Compliance Evaluation: Platform of Registries (Diia.engine)**
- Page: <https://govstack-global.atlassian.net/wiki/spaces/GH/pages/235536385/Compliance+Evaluation+Platform+of+Registries+Diia.engine>
- Status: **candidate**
- Assessment date: **2023-04-18**
- Reviewer: **EPAM**
- GovStack BB specification version: **0.9**
- Blocks: Digital Registries, Registration, Workflow
- Page version reviewed: 5 (last modified 2024-04-30)

The page is a GovStack candidate fit-gap evaluation. It is not an OCC test, a clinical assessment or
evidence that the current software version is compliant.

## Not the Diia app

`diia-open-source` is the **Diia mobile/backend application**, not the Platform of Registries. Its
public repositories are predominantly **EUPL-1.2** (46 of 49 at the 2026-12-05 check; three repositories
had no detected licence). Its README describes the repositories as snapshots of particular versions, not
a complete as-is internal codebase.

`diia-engine` is the separate **Platform of Registries / Diia.engine** organisation. The checked sample
of its repositories is predominantly **Apache-2.0**, with some BSD-2-Clause components and repositories
without a detected licence. Do not apply the app's EUPL-1.2 licence to the engine, or vice versa.

## What the fit-gap pages record

| Area | Recorded finding |
| --- | --- |
| Architecture | Cloud/open-source components; no global service registry; each registry instance is independent but depends on common core components |
| Digital Registries | Relational database focus; multiple root entities; schema-versioning and REST mapping differences; some functions implemented, others only “could be implemented” |
| Registration | Low-code rather than fully no-code; no consent management, QR generation, SMS/voice or granular form-role mapping; integration through business processes/Trembita |
| Security | OWASP ASVS and SAMM baseline; no self-developed authentication; DDoS and organisational security remain owner responsibilities |
| Workflow | BPMN/Camunda; no personal-data management, timer-based scheduling only, no batch queue management |

Public GovStack material also describes approximately 70% specification coverage and a compliance
level. Treat those as claims tied to their assessment scope and date, not as current OCC evidence.

## Other public listings

- [Interoperable Europe](https://interoperable-europe.ec.europa.eu/collection/egovernment/solution/diiaengine-open-source-low-code-platform): describes Diia.Engine as an open-source low-code platform owned by Ukraine's Ministry of Digital Transformation; reports a GovStack fit-gap above 70% and a completed status. The page is marked archived/completed and does not pin a software version.
- [OECD OPSI](https://oecd-opsi.org/innovations/diia-engine/): public-sector innovation case study reporting 20 ministries/agencies, 50+ registers and 100+ services. Self-reported; not independently verified by OCC.
- [Open Government Partnership](https://www.opengovpartnership.org/the-open-gov-challenge/ukraine-institutionalize-the-diia-engine-platform-for-digital-public-ser/): challenge entry describing Diia.Engine as “fully open-source, auditable” with every component published; proposes institutionalisation and an international replication toolkit. Targets and savings are commitments, not verified outcomes.
- The separate [Diia app](https://eufordigital.eu/ukraines-diia-state-app-is-now-available-worldwide-as-open-source-code/) is EUPL-1.2; it is not Diia.Engine. The EU for Digital article (dated 11/04/24) reports that the Diia app is available as open source on GitHub and describes its 20 million users and Ministry of Digital Transformation ownership. It does not name a licence or assess Diia.Engine.

These are recorded as **external listings**, not OCC assessments.

## How OCC records it

`data/software.json` for `diia-engine` now has:

- `external_registries`: registry, type, status, assessment date, assessor, spec version, URL, blocks,
  result and limitations;
- `standards`: GovStack BB specifications, version 0.9, marked candidate/not current;
- block mappings for `govstack-registries`, `govstack-registration` and `govstack-workflow`, with
  coverage `documented-partial` and evidence ID `govstack-fga-2023`;
- `licensing`: open source, `Apache-2.0`, scoped to the public component/documentation repositories, with the complete distribution and dependency licences still unverified;
- external listings from Interoperable Europe, OECD OPSI and OGP, each with status/date/limits;
- review limitations separating third-party evidence from OCC verification.

The software card shows the external assessment but does **not** add it to the health score or DPG
status.

## Limits and update rules

- Candidate status and 2023 spec 0.9 are not current. Re-verify before relying on the result.
- EPAM’s review is not an independent OCC assessment. It may reflect the vendor/partner relationship.
- GovStack compliance is not clinical safety, accessibility, privacy or openEHR conformance.
- Diia.engine is a registries/registration/workflow platform, not the OCC clinical record.
- The complete official engine distribution and dependency licences remain unverified.
- Record a new assessment date and spec version when GovStack publishes an update; do not overwrite
  the historical assessment.

## Official links

- [GovStack software catalogue](https://govstack.global/software/)
- [Diia.engine documentation](https://diia-engine.github.io/diia-engine-documentation/)
- [Architecture repository](https://github.com/diia-engine/edp-ddm-architecture)
- [Diia app source (EUPL-1.2, separate)](https://github.com/diia-open-source)
- [Diia.engine organisation (Apache-2.0 components)](https://github.com/diia-engine)
