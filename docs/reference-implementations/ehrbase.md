# EHRbase as the initial openEHR reference implementation

Status: research + live smoke test, 2026-12-04. Not a conformance assessment and not an OCC endorsement.

## Identity and licensing

| Field | Value |
| --- | --- |
| Software | EHRbase 2.39.0 |
| Repository | https://github.com/ehrbase/ehrbase |
| Licence | Apache-2.0 (verified from the repository licence) |
| Governance | EHRbase community; contribution via GitHub issues and pull requests |
| Runtime | Java 25; PostgreSQL 15+ (16 recommended) |
| Container | `ehrbase/ehrbase:2.39.0`, digest `sha256:ffc2c879b9c770f0b49357881a07778a37ae3fb2c6c4e1c9c58a2212f7427976` |

## Supported specifications

- openEHR Reference Model **1.1.0**.
- Archetype Definition Language **1.4** (ADL 1.4), as stated in the upstream README.
- The latest published openEHR **REST API** (ITS-REST).
- AQL through EHRbase's own AQL engine.
- Exact conformance levels against ITS-REST, RM and AQL have **not** been verified against `developer.openehr.org/conformance`.

## Clinical models and templates

Templates are uploaded through `POST /definition/template/adl1.4`. Tested with the upstream
`obs_act.opt` fixture (OBSERVATION + ACTION); upload returned 201 and the template was usable
immediately. Model governance remains an OCC responsibility: EHRbase stores and serves templates,
it does not approve clinical content.

## REST API and AQL

- Standard openEHR endpoints: EHR, composition, directory, contribution, query, definition.
- AQL queries run through `POST /query/aql`; a scoped `COUNT` against the synthetic EHR returned 1.
- Versioned composition retrieval and `If-Match` updates work; the update path requires the
  **object UUID** (not the full versioned UID) and the preceding version in `If-Match`.
- AQL feature coverage beyond the fixtures used here is unverified.

## Versioning and provenance

A correction created version 2 while version 1 remained retrievable:

```
v1  …::local.ehrbase.org::1  (original fixture value)
v2  …::local.ehrbase.org::2  (synthetic correction)
```

Both returned 200. The `versioned_composition` endpoint returned only object metadata in this
release, so the evidence uses explicit versioned composition GETs.

## Authentication and authorisation

- Basic authentication is supported for all resources; the official compose also runs Keycloak
  for OAuth2.
- OCC used basic auth with a dedicated non-admin user for the smoke test.
- Clinical authorisation (purpose, consent, role) is not provided by EHRbase; it must be built
  around the API and is out of scope for this demonstrator.

## Data import, export and operations

- Compositions can be posted as canonical XML or JSON; the test used canonical XML.
- Full-record export, bulk import and migration tooling were **not** exercised.
- Deployment: official compose with preconfigured Postgres; Keycloak optional for OAuth2.
- Operational concerns (backup, HA, retention, audit export) remain to be documented.

## Tests and conformance

- Upstream integration tests use Robot Framework against a running EHRbase
  (`ehrbase/integration-tests`, pinned `cef54d6b…`); 90 OPT fixtures are present.
- OCC reused the upstream fixtures instead of creating a competing suite.
- No formal conformance, performance or security assessment was executed.

## FHIR

EHRbase 2.39.0 does **not** expose a FHIR clinical resource API. Search of the repository found
FHIR terminology validation only. Any FHIR exchange therefore needs an external facade or mapping;
OCC generated a minimal `Observation` mapping as an example, not server output.

## Upstream contribution opportunities

- Add a reproducible Docker Compose + Robot profile for the minimal OBSERVATION/ACTION fixture.
- Contribute the openEHR→FHIR `Observation` mapping as an example or test fixture.
- Document the object-UUID/`If-Match` update contract more prominently.
- Add export/migration examples that preserve version history and provenance.

## Unknowns

Conformance levels, AQL coverage, bulk export, migration tooling, performance and security posture
are unverified and must not be inferred from the smoke test.
