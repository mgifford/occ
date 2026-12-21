# OCC-TERMINOLOGY-R002 assessment kit

This directory holds the protocol and Snowstorm run for the terminology qualification lookup. The
method and limits are in
[`docs/assurance/occ-terminology-r002-test-kit.md`](../../docs/assurance/occ-terminology-r002-test-kit.md).

The 2026-12-21 run against Snowstorm 12.0.1 passed all 10 checks: it returned system
`http://snomed.info/sct`, version
`http://snomed.info/sct/900000000000207008/version/20251219`, display `Clinical finding`, and an
explicit 404 not-found OperationOutcome for unknown code `999999999999`.

The fixture is the 27 KB
`SnomedCT_InternationalRF2_MICROTEST_20250301T120000Z.zip` shipped in Snowstorm v12.0.1 test
resources (SHA-256 `4eff3f06…`). It is a microtest subset, not the full SNOMED CT edition. Its
README says it remains subject to the SNOMED CT Affiliate License. Do **not** copy the zip into this
repository or redistribute it. The server reports release 2025-12-19, despite the `20250301` in
the filename. This is a scoped lookup test; it does not verify release history.

## Runbook

A pinned Compose file is included as [`snowstorm-compose.yml`](snowstorm-compose.yml). It uses the
arm64 Snowstorm 12.0.1 and Elasticsearch 9.5.5 images by digest and reduced heaps for the tiny
fixture. Use a clean volume and the local ports 8081 (Snowstorm) and 9205 (Elasticsearch).

```zsh
docker compose -f snowstorm-compose.yml -p occ-snowstorm up -d es
docker compose -f snowstorm-compose.yml -p occ-snowstorm up -d snowstorm
```

Wait for `http://127.0.0.1:8081/fhir/metadata` to return 200. Create an import job:

```zsh
curl -sS -D - -o /dev/null -X POST http://127.0.0.1:8081/imports \
  -H 'Content-Type: application/json' \
  --data '{"branchPath":"MAIN","createCodeSystemVersion":true,"type":"SNAPSHOT"}'
```

Copy the import id from the `Location` response header. Fetch Snowstorm's 12.0.1 test zip from its
source checkout, upload it to that job, and poll the job until status `COMPLETED`:

```zsh
git clone --branch 12.0.1 https://github.com/IHTSDO/snowstorm.git /tmp/snowstorm
curl -sS -X POST "http://127.0.0.1:8081/imports/$IMPORT_ID/archive" \
  -F "file=@/tmp/snowstorm/src/test/resources/syndication/releasePackages/SnomedCT_InternationalRF2_MICROTEST_20250301T120000Z.zip"
curl -sS "http://127.0.0.1:8081/imports/$IMPORT_ID"
```

Then run the runner and remove the disposable stack:

```zsh
python3 tools/terminology_assessment.py --wait 120 \
  --out demo/terminology-assessment/evidence/snowstorm-run.json
docker compose -f snowstorm-compose.yml -p occ-snowstorm down -v
```

The imported CodeSystem is the durable evidence: a later lookup of the completed import job
returned HTTP 500 while the CodeSystem remained loaded and the FHIR checks passed. The captured
completion is in
[`evidence/snowstorm-import-status.json`](evidence/snowstorm-import-status.json). The zip remains
subject to the SNOMED CT Affiliate License; do not copy it into this repository.

## Files

- [`protocol.json`](protocol.json): requirement, server/fixture digests, expected lookup and limits.
- [`snowstorm-compose.yml`](snowstorm-compose.yml): pinned 12.0.1 stack used for the run.
- [`evidence/snowstorm-run.json`](evidence/snowstorm-run.json): 10 checks and the full selected FHIR
  responses and Parameter values.
- [`evidence/snowstorm-import-status.json`](evidence/snowstorm-import-status.json): captured import
  completion.
- [`tools/terminology_assessment.py`](../../tools/terminology_assessment.py): standard-library runner.
- [`tests/evidence/test_terminology_assessment.py`](../../tests/evidence/test_terminology_assessment.py):
  offline report/protocol tests.
