# Evidence fixture matrix

Status: 2026-12-08. The evidence suite is standard-library `unittest`; fixtures are committed JSON.
Run:

```sh
/usr/bin/python3 -m unittest discover -s tests/evidence -p 'test_*.py'
```

## Repository identity

- HTTPS GitHub URLs with trailing slash, `.git`, query, fragment and subpath.
- Rejection of credentials, ports, non-repository routes and unsupported forges.
- Group and component repositories that share a record without sharing identity.

## HTTP and collection states

- 200 measured; 304 cached; 202 pending; 403 permission/rate limit; 404 not found; 422 unprocessable;
  429 rate limit; 5xx collection error; timeout; invalid JSON.
- Retry/backoff and `Retry-After`; pagination `Link` handling; capped samples labelled partial.
- Archived repositories are read-only.

## Retention and merging

- A failed refresh retains a previous measured value and records `last_attempt`.
- A failed refresh does not turn a value into zero; measured `0` and `False` remain values.
- A partial observation survives failure.
- A repository identity change invalidates the previous observation.
- Atlas imports cannot overwrite newer/measured local evidence; failed imports and identity changes are
  rejected; accepted imports carry provenance.

## Community Health

- Language/release/commit/participation/contributor statistics.
- Issue sample: author and bot exclusion, response median, response/closure proportion, capped sample.
- PR sample: author/bot review exclusion, first-review median, reviewed/merged proportion.
- External tracker and external release channel are `not-measured`, not zero.
- 12-month filtering for commits/contributors.

## Published contracts

- Technical records reconcile with `api/collection-status.json`.
- Every Technical Profile id exists in the catalogue.
- Technology index memberships resolve to catalogue ids.
- Observation states are from the declared state set.
- Worker card advertises 19 tools; technical tools are present in the legacy server.
- OpenAPI lists technical and collection-status endpoints.
- The v2 preview contains no composite score and is explicitly `preview-not-scored`.
- The v2 dry-run calculator covers full evidence, sparse evidence, measured zero, renormalization,
hour thresholds and adoption exclusion.
- Schemas parse as JSON objects.

## Kafka regression fixture

The Apache Kafka fixture covers repository metadata, contributors, languages, releases, participation,
contributor statistics, root files, community profile and issue/PR samples. Kafka also verifies:

- Apache Jira is external and not substituted with GitHub Issues;
- Apache mirrors are the release channel, not GitHub release assets;
- the legacy score stays unchanged when new evidence is added.
