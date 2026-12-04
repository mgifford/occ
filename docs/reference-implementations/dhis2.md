# DHIS2 as the initial public-health reporting reference implementation

Status: research and integration design, 2026-12-04. **Not executed** in the OCC environment.

## Identity and licensing

| Field | Value |
| --- | --- |
| Software | DHIS2 2.41.11 |
| Repository | https://github.com/dhis2/dhis2-core |
| Licence | BSD-3-Clause (verified from the repository licence) |
| Runtime | Java; PostgreSQL |
| Container | `dhis2/core:2.41.11` |
| Role in OCC | Aggregate public-health and programme reporting |

## Why DHIS2

DHIS2 is the established open-source platform for aggregate health information, programme reporting,
indicators and validation rules. It is a reporting system, **not** a clinical record: it must not
hold identifiable clinical information in this demonstrator.

## Integration model

1. Clinical observations stay in EHRbase.
2. AQL produces an aggregate (for example, a count of postpartum contacts for a period).
3. The aggregate is transformed into a DHIS2 data value set.
4. DHIS2 validates and stores the aggregate against its metadata.
5. Re-submission corrects the period value; DHIS2 audit history retains the change.
6. Provenance is carried at the aggregate level (period, organisation unit, data element) and in
   the accompanying evidence record — not by linking patient identifiers into DHIS2.

## API surface relevant to the demonstrator

- `POST /api/dataValueSets` — submit aggregate values.
- `/api/dataElements`, `/api/organisationUnits`, `/api/dataSets` — required metadata.
- `/api/indicators`, `/api/validationRules` — derived indicators and validation.
- Periods such as `YYYYMM`; organisation units define reporting scope.

## Execution status

The DHIS2 half was **not executed**. The container image alone is ~448 MB and the environment had
under 1 GB free during the attempt; pulling it risked exhausting the machine's disk. No DHIS2
validation result, audit entry or correction is claimed.

The runnable path is in [`demo/ehrbase-dhis2/`](../../demo/ehrbase-dhis2/): a Docker Compose profile,
a DHIS2 configuration file, and a script that submits a generated data value set when
`--dhis2` is supplied. It does not create metadata yet; a complete run must create the data element,
organisation unit and data set first.

## Open issues

- Metadata bootstrap must be scripted and idempotent before a submission can be reproduced.
- Mapping clinical aggregates to approved indicators needs a governed indicator definition, not an
  OCC invention.
- DHIS2 validation rules must exist for a meaningful "validation" step.
- Provenance and correction behaviour need verification against a live instance.
- DHIS2 is not a FHIR or openEHR system; no semantic mapping is implied beyond the aggregate contract.
