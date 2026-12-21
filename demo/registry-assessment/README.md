# OCC-REGISTRY-R001 assessment kit

This directory holds the manifest, five synthetic patient fixtures and local OpenCR run for the
third shared software assessment kit. The method and finding are described in
[`docs/assurance/occ-registry-r001-test-kit.md`](../../docs/assurance/occ-registry-r001-test-kit.md).

The 2026-12-21 run against OpenCR's latest published Docker image passed **41 of 42 checks** and
recorded **partial**:

- near duplicates scored 5 and were flagged `potentialMatches`;
- `resolve-match-issue` merged them and cleared the flag;
- `break-match` split them, wrote a `brokenMatch` extension and an AuditEvent;
- exact duplicates scored 6 and auto-linked; break and `unbreak-match` restored the original link;
- a third similar client after splitting the golden group produced `conflictMatches` with an audit
  detail naming one auto and one distinct conflict candidate;
- identifiers survived every operation and prior links remained in resource history;
- **failed check:** `resolve-match-issue` did not write a new AuditEvent. The merge is traceable
  only through Patient/golden version history and the `humanAdjudication` tag, without an actor.

All cases are synthetic. This is a local automated API test, not independent verification, a
security assessment or product-wide conformance.

## Runbook

Start HAPI and OpenSearch before OpenCR so its 60-second dependency wait does not race a cold HAPI
boot:

```zsh
git clone https://github.com/intrahealth/client-registry /tmp/occ-opencr
cd /tmp/occ-opencr
git checkout 7569452055dc6de2719e1e362e78a7d7973856d4
docker compose -f docker-compose.cicd.yml up -d fhir opensearch
# Wait until http://127.0.0.1:8080/fhir/metadata and http://127.0.0.1:9200/ return 200.
docker compose -f docker-compose.cicd.yml up -d opencr
python3 tools/registry_assessment.py \
  --cert /tmp/occ-opencr/server/clientCertificates/openmrs_cert.pem \
  --key /tmp/occ-opencr/server/clientCertificates/openmrs_key.pem \
  --wait 180 --out demo/registry-assessment/evidence/opencr-run.json
docker compose -f docker-compose.cicd.yml down -v
```

The run uses `https://localhost:3000/fhir` with OpenCR's documented local admin login and the
repository test client certificate. The server and client test certificates expired on 2024-05-29,
so local TLS verification is disabled. The exact image digests, source commits, rule hash and
limits are in [`protocol.json`](protocol.json). The Compose file uses mutable image names; inspect
and record the digests on any rerun. OpenCR's `/fhir` gateway returns 404 for `_history`; the
runner reads the version history from the local HAPI admin API at `http://127.0.0.1:8080/fhir`.

## Files

- [`protocol.json`](protocol.json): requirement, fixtures, thresholds, provenance and limits.
- [`fixtures/patient-a.json`](fixtures/patient-a.json) through
  [`patient-e.json`](fixtures/patient-e.json): five synthetic clients.
- [`evidence/opencr-run.json`](evidence/opencr-run.json): full checks, observed states, decoded
  match details, AuditEvent summaries and Patient history.
- [`tools/registry_assessment.py`](../../tools/registry_assessment.py): standard-library runner.
- [`tests/evidence/test_registry_assessment.py`](../../tests/evidence/test_registry_assessment.py):
  offline fixture and report tests.
