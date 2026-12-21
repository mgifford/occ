# OCC-TERMINOLOGY-R002 test kit: preserve system, version and display

Status: method with one local automated run on 2026-12-21. Snowstorm 12.0.1 passed all 10 checks.
This is a scoped pass, not independent verification or a statement that a full SNOMED CT edition was
licensed or tested.

The test covers the lookup portion of [OCC-TERMINOLOGY-R002](../../data/requirements.json): a code
lookup must retain its code system, edition or version and display term, and an unknown concept
must produce an explicit not-found response rather than a fabricated concept. Read the
[run report](../../demo/terminology-assessment/evidence/snowstorm-run.json).

## Fixture and provenance

The run uses the SNOMED CT International Edition **microtest** RF2 zip shipped with Snowstorm
12.0.1 at `src/test/resources/syndication/releasePackages/`:

- `SnomedCT_InternationalRF2_MICROTEST_20250301T120000Z.zip`, 27 KB,
  SHA-256 `4eff3f06f12233e82e7ed786fa1fdc34fa9c60c9fba1a358224351105e4878fe`.
- The zip's `RF2/Readme.txt` says it is a SNOMED CT subset and remains subject to the SNOMED CT
  Affiliate License. It is not the full International Edition. OCC does not redistribute the zip;
  the digest and fetch path identify it.
- The fixture filename says `20250301`, but the loaded files have effective dates in 2025-12-19 and
  the CodeSystem resource title/date declares **SNOMED CT release 2025-12-19**. The report records
  both and uses the server-reported version URI.
- Server: `snomedinternational/snowstorm@sha256:9a277da6…` version 12.0.1 (software release
  2026-12-10), FHIR 4.0.1, arm64; Elasticsearch 9.5.5 at
  `docker.elastic.co/elasticsearch/elasticsearch@sha256:13b4a40b…`.
- The import was `POST /imports` with `{branchPath: MAIN, createCodeSystemVersion: true, type:
  SNAPSHOT}` followed by multipart upload to `/imports/{id}/archive`. It reached COMPLETED. A later
  GET of that job returned HTTP 500 although the loaded CodeSystem remained available; the captured
  completion is in [the import status evidence](../../demo/terminology-assessment/evidence/snowstorm-import-status.json).

## Observed result

- `GET /fhir/CodeSystem?url=http://snomed.info/sct` returns one active SNOMED_CT CodeSystem:
  - URL `http://snomed.info/sct`
  - version `http://snomed.info/sct/900000000000207008/version/20251219`
  - title `SNOMED CT release 2025-12-19`, date 2025-12-19.
- `$lookup` for `404684003` returns 200 Parameters with code `404684003`, display `Clinical finding`,
  fully specified name `Clinical finding (finding)`, system `http://snomed.info/sct` and the same
  version URI.
- The same lookup with the exact version parameter also returns 200 and preserves the values.
- `$lookup` for `999999999999` returns HTTP 404 OperationOutcome with severity `error`, code
  `not-found` and a diagnostic naming the unknown code. It does not contain a Parameters response
  or a fabricated display.

These are the ten checks in the report. It does **not** test a later release or whether historical
meaning is rewritten: only one imported microtest release and lookup are covered. It does not test
$validate-code, expansion, subsumption, mapping, content validity, performance or security. The
CodeSystem says `content=complete` even though this fixture is a test subset; do not infer full
edition coverage from that field.

## Runbook

The full commands are in the [runbook](../../demo/terminology-assessment/README.md). In outline:
start Snowstorm 12.0.1 with Elasticsearch 9.5.5, create the import job, upload the zip and wait for
COMPLETED, then run:

```zsh
python3 tools/terminology_assessment.py --wait 120 \
  --out demo/terminology-assessment/evidence/snowstorm-run.json
```

The runner uses the live FHIR API and checks the CodeSystem metadata and three lookups. It does not
download or redistribute the SNOMED fixture.
