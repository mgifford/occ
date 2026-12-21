# Evidence exchange with the DPI Ecosystem Atlas

Status: **import/merge foundation; repository-scoped imports**, 2026-12-20. No
Atlas data is imported into the published catalogue yet. Issue
[#162](https://github.com/mgifford/occ/issues/162) was found by inspecting the
importer code path; no production import is known to have hit it.

OCC and the DPI Ecosystem Atlas both collect repository-level evidence. OCC keeps its own observation
model and published score; the Atlas may share measurements, but an Atlas value never silently replaces
local evidence.

## Canonical identity

Every observation is keyed by the canonical forge identity, for example:

```text
github:apache/kafka
github:hapifhir/hapi-fhir
```

Display names, repository aliases and URLs are not identities. Repository identity
and metric together are the observation boundary: two repositories may both
publish `commits_12m`, and those observations are unrelated.

`merge_import(local_observations, payload)` keeps the original flat
single-repository interface. It accepts a payload for exactly one repository and
raises a `ValueError` for a multi-repository payload rather than risking a
metric-name collision. Existing callers that hold one repository's metric-keyed
map do not need to reshape it.

For multiple repositories, use `merge_import_batch(local_by_repository, payload)`.
It holds one metric map per canonical repository ID and delegates each
repository group to `merge_import`:

```text
{
  "github:example/alpha": {"commits_12m": { ...observation... }},
  "github:example/beta":  {"commits_12m": { ...observation... }}
}
```

The return value has the same repository-scoped shape. Existing repositories
not present in an import are preserved; a repo is not created for a sole failed
observation. An import whose observation `repository_id` differs from the local
record is still rejected.

## Payload

[`schemas/atlas-import.schema.json`](../../schemas/atlas-import.schema.json) defines the import. The
minimum is:

```json
{
  "schema_version": "1.0",
  "source": "dpi-ecosystem-atlas",
  "methodology": "atlas-community-health-0.1",
  "observations": [
    {
      "repository_id": "github:apache/kafka",
      "metric": "commits_12m",
      "value": 2157,
      "state": "measured",
      "observed_at": "2026-12-08",
      "source_url": "https://api.github.com/repos/apache/kafka/stats/participation",
      "method": "GitHub participation statistics"
    }
  ]
}
```

## Merge rules

Implemented in [`tools/evidence/atlas.py`](../../tools/evidence/atlas.py):

1. The payload must validate structurally. Unknown schema versions and non-forge identities are rejected.
2. Repository and metric together identify an observation. Use
   `merge_import_batch` for multiple repositories; a repository's equal metric
   name never collides with another repository's observation.
3. An imported observation never overwrites a local observation from the same or a later date.
4. A failed or unmeasured import never replaces a measured local value,
   including when there is no previous observation (a failed first observation
   is rejected and recorded only in diagnostics).
5. An import may fill an absent metric or replace a local failed/not-measured observation.
6. A newer imported measurement is accepted and carries `imported_from` provenance:
   source, methodology and import date.
7. Accepted and rejected diagnostics identify both `repository_id` and `metric`.
   Rejections also carry the incoming state and observation date and a reason.
   Rejected observations do not alter the local record.
8. Imported values are not added to the legacy score automatically.

## What this does not do

- It does not publish Atlas weights or composite scores.
- It does not treat an Atlas value as authoritative over a newer local measurement.
- It does not import an observation for a renamed repository without resolving identity first.
- It does not convert a missing value to zero.

## Tests

`tests/evidence/test_atlas.py` covers valid and malformed payloads, canonical
identity, two repositories sharing one metric in a batch, newer and older
observations, failed refreshes and failed first observations, one-repository
failures that leave another repository untouched, source/methodology/date and
provenance, and unmodified input collections. It uses synthetic repositories
and values only; no production import or live score is touched.

## Next

- Agree the shared measurement vocabulary and methodology version with the Atlas.
- Add an import command and a review report once a real Atlas export is available.
- Compare a sample of shared observations and publish disagreements rather than hiding them.
