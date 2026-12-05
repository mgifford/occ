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

## How OCC records it

`data/software.json` for `diia-engine` now has:

- `external_registries`: registry, type, status, assessment date, assessor, spec version, URL, blocks,
  result and limitations;
- `standards`: GovStack BB specifications, version 0.9, marked candidate/not current;
- block mappings for `govstack-registries`, `govstack-registration` and `govstack-workflow`, with
  coverage `documented-partial` and evidence ID `govstack-fga-2023`;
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
