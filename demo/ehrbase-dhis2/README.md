# EHRbase + DHIS2 demonstrator

**Execution status (2026-12-04): EHRbase half executed; DHIS2 half not executed.**

| Half | Status | Evidence |
| --- | --- | --- |
| EHRbase 2.39.0: template, EHR, composition, AQL, correction, versions | Executed | [`evidence/run.json`](evidence/run.json) |
| openEHR → FHIR Observation mapping | Produced | `fhir_observation` in the same file |
| DHIS2 2.41.11 submission and validation | **Not executed** | Payload produced; no server run (disk constrained) |

## What was run

- `ehrbase/ehrbase:2.39.0` (digest `sha256:ffc2c879…`) with `ehrbase/ehrbase-v2-postgres:16.2`.
- Fixtures from `ehrbase/integration-tests` pinned at `cef54d6b5eab17c619f6d95adacd158c94fa0fd7`: `obs_act.opt` and `obs_act.composition.xml`.
- Steps and HTTP results: template upload 201, EHR 201, composition 201, AQL count 1, correction 200 → version 2, version 1 and 2 retrievable 200.

## Reproduce

```zsh
docker compose up -d ehrdb ehrbase
python3 scripts/run_demo.py --out evidence/run.json
docker compose down -v
```

The script downloads the pinned fixtures; they are not vendored. It is standard-library only.

For DHIS2, after a machine with enough disk:

```zsh
docker compose --profile dhis2 up -d
# wait for http://127.0.0.1:8090/api/ping, then:
python3 scripts/run_demo.py --dhis2 http://127.0.0.1:8090 --dhis2-auth admin:district
```

That path creates no metadata yet: the payload uses illustrative identifiers. A complete run must create a data element, organisation unit and data set first, and validate the submission. This is deliberately **not** claimed as done.

## Limitations

- The upstream `obs_act` template is a minimal test fixture, not a postpartum clinical model or a WHO SMART Guidelines artefact.
- No formal openEHR conformance assessment was executed; `developer.openehr.org/conformance` was not run.
- EHRbase has no FHIR resource API in this release; the FHIR `Observation` is an OCC-owned mapping, not server output. It has not been validated with an official FHIR validator.
- DHIS2 was selected and documented but not executed; no DHIS2 validation result is claimed.
- The AQL count is scoped to the synthetic EHR created in the run.

## Files

- `scripts/run_demo.py` — reproducible flow.
- `compose.yaml` — EHRbase always; DHIS2 behind the `dhis2` profile.
- `dhis.conf` — DHIS2 database configuration for the profile.
- `evidence/run.json` — captured run, including FHIR and DHIS2 payloads.
