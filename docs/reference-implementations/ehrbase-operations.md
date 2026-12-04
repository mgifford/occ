# EHRbase operations: deployment, backup and recovery

Applies to the OCC demonstrator, EHRbase 2.39.0 with `ehrbase/ehrbase-v2-postgres:16.2`.
Status: the install and clinical flow were executed; **backup, restore, upgrade and recovery were not**.
Treat those sections as reviewable procedure, not evidence.

## Verified baseline

- Containers: `ehrbase/ehrbase:2.39.0`, `ehrbase/ehrbase-v2-postgres:16.2`.
- Configuration: database URL, admin and restricted users, basic-auth demo credentials.
- Clinical flow: template upload 201, EHR 201, composition 201, AQL 200, correction to version 2,
  both versions retrievable. Evidence: `demo/ehrbase-dhis2/evidence/run.json`.
- Demo credentials are published in `demo/ehrbase-dhis2/compose.yaml`; they must never be used outside
  a local demonstration.

## Install

```zsh
cd demo/ehrbase-dhis2
docker compose up -d ehrdb ehrbase
curl -u ehrbase-user:SuperSecretPassword http://127.0.0.1:8080/ehrbase/rest/openehr/v1/definition/template/adl1.4
```

The server is ready when the template endpoint returns 200. For anything beyond a demo: generate
secrets, place them in a secret manager, restrict network access and enable TLS at a proxy.

## Backup

Logical backup (recommended starting point, **not executed**):

```zsh
docker exec occ-ehrdb pg_dump -U postgres -Fc ehrbase > ehrbase-$(date +%F).dump
```

Also back up:

- template and OPT artefacts, with the versions in use;
- terminology bindings and licensed content references (not the licensed content itself unless rights allow);
- application configuration and secrets references;
- the evidence and audit exports required by local policy.

A backup is not evidence until a restore has been tested in a separate environment.

## Restore

```zsh
createdb -U postgres ehrbase_restore
pg_restore -U postgres -d ehrbase_restore ehrbase-YYYY-MM-DD.dump
```

Then point a staging EHRbase at the restored database and verify template listing, EHR retrieval,
version history and AQL results before any production cutover. **Not executed.**

## Upgrade and rollback

1. Pin the target image and read the upstream changelog.
2. Take a verified backup and record the current image digest.
3. Run the new version against a restored copy in staging.
4. Verify templates, compositions, versions, AQL and authentication.
5. Schedule a window, upgrade, monitor, and keep the previous image and dump for rollback.
6. Rollback means restoring the previous image **and** the matching database state; schema changes may
   not be reversible.

**Not executed.** No schema migration has been tested.

## Monitoring

- Health endpoint: `/management/health` (exposed in the upstream configuration).
- Watch database size, connection count, disk and error logs.
- Alert on failed template uploads, composition writes and AQL errors.
- Retain audit records according to local policy.

## Data export

- Individual compositions via the openEHR REST API, including versioned identifiers.
- AQL for structured extraction.
- A complete, restorable export has **not** been implemented or tested; this is the main portability gap.

## Known limitations

- No high-availability, failover, performance or load test.
- No tested full-record export or migration path between repository products.
- OAuth2/Keycloak is available upstream but not exercised by OCC.
- Backup and restore procedures are documented but unverified.
- No FHIR clinical resource API in 2.39.0; exchange requires a facade.

## Questions for EHRbase

- What is the supported backup/restore procedure for a production deployment?
- Which schema migrations are reversible, and what is the rollback contract?
- Is there a supported full-record export format that preserves versions and provenance?
