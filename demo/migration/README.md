# Synthetic legacy migration experiment

Status: executed synthetic experiment, 2026-12-15. This is a bounded design and evidence
experiment. It is not clinical validation, a production deployment, a full openEHR clinical data
repository, or a reproduction of openEHR on SQL.

## Scope

- One bounded clinical domain: blood pressure / vital signs.
- Synthetic data only. No real patient information.
- Python standard library only: SQLite, JSON, no network service and no external AI.
- Extends the existing synthetic demonstrators in `demo/handover/` and the repository's reference
  implementation notes. No separate migration laboratory platform was introduced.

## What was implemented

1. A synthetic legacy SQL schema and fixture database (`fixtures/legacy_schema.sql`,
   `fixtures/fixtures.json`).
2. Read-only schema discovery through a read-only SQLite connection and `PRAGMA table_info`.
3. A hand-authored, bounded clinical template and data contract
   (`contract/bp_template.json`, `contract/contract.json`). These are illustrative and are **not**
   official openEHR templates or claimed ODCS-conforming contracts.
4. Deterministic mapping and validation with explicit accepted, transformed, rejected, quarantined
   and unsupported outcomes.
5. Retention of every rejected, quarantined and unsupported source record with reasons.
6. Illustrative openEHR-shaped composition export and FHIR-shaped Observation export.
7. A machine-readable and human-readable source-to-target reconciliation report.

## What was not implemented or demonstrated

- Import into the existing EHRbase demonstrator. The Docker daemon was unavailable on 2026-12-15,
  so this remains a documented blocker.
- Use or reproduction of the upstream `ehrsql` implementation. See `docs/research/openehr-on-sql.md`.
- Full openEHR versioning, audit, contributions, access control or repository APIs. Those are not
  provided by the illustrative template or contract.
- FHIR profile conformance, terminology server validation or accessible interface delivery.
- Independent reproduction, clinical review or production deployment.
- Production dual-write behaviour, streaming change capture or orchestration services.

## Fixtures and expected outcomes

| Fixture | Case | Expected handling |
| --- | --- | --- |
| F01 | Valid blood pressure observation | Accepted |
| F02 | Missing timestamp | Rejected |
| F03 | Inconsistent units (kPa) | Transformed to mm[Hg] |
| F04 | Duplicate identifiers | First accepted; duplicate quarantined |
| F05 | Local terminology codes | Transformed with explicit mapping |
| F06 | Missing optional values | Accepted |
| F07 | Missing required values | Rejected |
| F08 | Invalid quantities | Rejected |
| F09 | Historical corrections | Accepted and transformed with correction link |
| F10 | Repeated measurements | Accepted |
| F11 | Conflicting observations | Both quarantined for review |
| F12 | Unsupported clinical construct | Unsupported; preserved in quarantine |
| F13 | Incomplete provenance | Quarantined |

Expected outcomes are stored in `fixtures/fixtures.json` and checked by the experiment. A successful
structural comparison is not clinical correctness.

## Actual results

Run `python3 tools/migration_experiment.py` from the repository root. The executed result on
2026-12-15 was:

- 17 source records: 6 accepted, 3 transformed, 3 rejected, 4 quarantined, 1 unsupported.
- All fixture expectations met.
- No record was silently discarded; non-exported records retain their source values and reasons.
- Outputs:
  - `evidence/reconciliation-report.json` (machine-readable)
  - `evidence/reconciliation-report.md` (human-readable)
  - `evidence/exported-compositions.json` (illustrative openEHR-shaped)
  - `evidence/exported-fhir-observations.json` (illustrative FHIR-shaped)
  - `evidence/quarantine-records.json` (preserved rejected, quarantined and unsupported records)

The report records fixture and source identifiers, source schema version, template and contract
versions, transformation version, target identifier, validation outcome, preserved/transformed/lost/
unsupported fields, provenance status, required clinical review, and tool and dependency versions.

## Proposed reference architecture

The proposed architecture is illustrated in `assets/diagrams/17-migration-architecture.svg`. It
shows synthetic legacy SQL database -> read-only extraction and profiling -> clinical mapping and
data contracts -> validation and reconciliation -> FHIR facade / openEHR repository -> accessible
clinical interface and OCC assurance evidence. Each box is labelled with what was implemented,
what is illustrative and what remains untested. The diagram is a proposal, not a demonstrated
end-to-end integration.

## Reproduce

```zsh
cd /Users/mgifford/occ
python3 tools/migration_experiment.py
python3 -m unittest tests.evidence.test_migration_experiment -v
```

The experiment rewrites `demo/migration/evidence/`. It is deterministic and uses only the Python
standard library.
