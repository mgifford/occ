# Evidence exchange with the DPI Ecosystem Atlas

Status: **import/merge foundation**, 2026-12-08. No Atlas data is imported into the published catalogue yet.

OCC and the DPI Ecosystem Atlas both collect repository-level evidence. OCC keeps its own observation
model and published score; the Atlas may share measurements, but an Atlas value never silently replaces
local evidence.

## Canonical identity

Every observation is keyed by the canonical forge identity, for example:

```text
github:apache/kafka
github:hapifhir/hapi-fhir
```

Display names, repository aliases and URLs are not identities. An import whose `repository_id` differs
from the local record is rejected.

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
2. An imported observation never overwrites a local observation from the same or a later date.
3. A failed or unmeasured import never replaces a measured local value.
4. An import may fill an absent metric or replace a local failed/not-measured observation.
5. A newer imported measurement is accepted and carries `imported_from` provenance:
   source, methodology and import date.
6. Rejected observations are reported in diagnostics with a reason. They do not alter the local record.
7. Imported values are not added to the legacy score automatically.

## What this does not do

- It does not publish Atlas weights or composite scores.
- It does not treat an Atlas value as authoritative over a newer local measurement.
- It does not import an observation for a renamed repository without resolving identity first.
- It does not convert a missing value to zero.

## Tests

`tests/evidence/test_atlas.py` covers valid payloads, invalid states, identity changes, newer and older
imports, failed imports, filling a failed local metric and provenance.

## Next

- Agree the shared measurement vocabulary and methodology version with the Atlas.
- Add an import command and a review report once a real Atlas export is available.
- Compare a sample of shared observations and publish disagreements rather than hiding them.
