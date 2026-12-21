# OCC-REGISTRY-R001 test kit: duplicate, conflict, merge, break and revert clients

Status: method with one local automated run on 2026-12-21. OpenCR's latest published Docker image
result is **partial**: 41 of 42 checks passed. The missing piece is an audit event for the manual merge. This is not independent verification or
a product-wide conformance result.

This kit tests [OCC-REGISTRY-R001](../../data/requirements.json): a client registry must handle
duplicate and unresolved matches, and merges must be auditable and reversible. The test uses five
synthetic clients on a local OpenCR stack with its default deterministic matching rule.

## Files and provenance

- [Protocol and fixtures](../../demo/registry-assessment/protocol.json) — five patient fixtures,
  expected outcomes, matching thresholds 4 (potential) and 6 (auto), fixture hashes, deployment
  provenance and limits.
- [Runbook](../../demo/registry-assessment/README.md).
- [Runner](../../tools/registry_assessment.py) — standard-library Python over OpenCR's HTTPS API.
- [Run report](../../demo/registry-assessment/evidence/opencr-run.json) — 42 checks, 41 pass and
  one fail, with the observed state, audit-event summaries and FHIR resource histories.
- Source: `intrahealth/client-registry` at repository HEAD `7569452` (2025-04-01). The Docker Hub
  image `intrahealth/opencr` at digest `sha256:cd0d0f09…` contains source commit `bb06e1a9`
  (2024-05-28), older than HEAD. The run tested the latest published image, not HEAD.
- Stack: HAPI FHIR 5.1.0 (`sha256:17c77ddd…`) and OpenSearch 2.1.0 with the matching plugins
  (`intrahealth/opensearch@sha256:7810a95f…`), from `docker-compose.cicd.yml`. The three images
  are linux/amd64 and ran through emulation on an arm64 Docker host.
- The MIT licence is in the repository `LICENSE` at commit `7569452`.

## Scenario

The default deterministic rule counts matches on given name, family name, birth date, phone,
national id and ART number. The rule's potential threshold is 4; automatic threshold is 6.

| Step | Synthetic clients | Expected observation |
| --- | --- | --- |
| Potential match | A and B share five fields; each has a different source identifier and neither has an ART number. | Each scores 5 against the other; both get separate golden records; B gets `potentialMatches`. |
| Manual merge | Post `resolve-match-issue` with both potential rows re-pointed to B's golden record. | A and B link to the chosen golden; the old golden is `replaced-by`; B gets `humanAdjudication`; the flag clears. |
| Break the merge | `break-match` for A. | A gets a new golden; both records get a `brokenMatch` extension; identifier values and the prior link in history remain. |
| Automatic duplicate | C and D share all six fields and have different source identifiers. | Both link to the same golden; D gets `autoMatches` (score 6). |
| Break/revert | Break D, then `unbreak-match` with D and C as a pair. | D gets a new golden and `brokenMatch`; unbreak restores both links to the original golden and removes the extension. |
| Conflict | Break D again, then submit E with C/D's six matching fields. | E gets `autoMatches` and `conflictMatches`; its submission AuditEvent records one auto candidate and one distinct conflict candidate. |

The report records the observed golden-record ids, links, tags, extensions and `LocationCRUID`
headers. It also records `AuditEvent` summaries, including decoded match details, and Patient
resource histories read from the HAPI admin API on loopback (the OpenCR `/fhir` gateway returns
404 for `_history`). All five identifiers remained unchanged after the operations.

## Finding: the manual merge has history but no audit event

The unresolved potential match is audited in the submission AuditEvent's base64 `match` detail.
Break and unbreak write AuditEvents naming the affected patient, old CRUID and counterpart. They
passed.

The `resolve-match-issue` request does **not** write a new AuditEvent in this OpenCR image. The
AuditEvent total stayed at 2 after the merge (it became 3 after the following break). The merge is
still traceable: the Patient and golden-record histories keep the old and new links, and the
`humanAdjudication` tag records that the match was adjudicated. That is weaker than a dedicated
event and does not identify an actor. Because the acceptance criterion asks that merges be
auditable, the recorded result is **partial**, not pass.

A related observation: all 11 AuditEvents had a `recorded` timestamp exactly 12 hours earlier than
HAPI's `meta.lastUpdated`. Treat event times with care. This was not separately scored.

## Runbook

Use a clean loopback stack and OpenCR's documented local development credentials. Start HAPI and
OpenSearch first: a cold all-at-once startup can exceed OpenCR's 60-second dependency wait under
emulation.

```zsh
git clone https://github.com/intrahealth/client-registry /tmp/occ-opencr
cd /tmp/occ-opencr
git checkout 7569452055dc6de2719e1e362e78a7d7973856d4
docker compose -f docker-compose.cicd.yml up -d fhir opensearch
# Wait until http://127.0.0.1:8080/fhir/metadata and http://127.0.0.1:9200/ return 200.
docker compose -f docker-compose.cicd.yml up -d opencr
# From the OCC worktree:
python3 tools/registry_assessment.py \
  --cert /tmp/occ-opencr/server/clientCertificates/openmrs_cert.pem \
  --key /tmp/occ-opencr/server/clientCertificates/openmrs_key.pem \
  --wait 180 --out demo/registry-assessment/evidence/opencr-run.json
docker compose -f docker-compose.cicd.yml down -v
```

The Compose file uses mutable image names; the exact resolved digests from the recorded run are in
the protocol. The repository's bundled HTTPS server certificate expired on 2024-05-29 and its
client certificate expired on 2024-05-29. The runner disables TLS verification for localhost and
first uses the documented local admin account (`root@intrahealth.org`) to authenticate. This is a
development test, not a security result. Do not reuse these credentials or this deployment in
production.

The run uses OpenCR's `/fhir` API through `https://localhost:3000`, the `/match` endpoints, and the
HAPI admin API at `http://127.0.0.1:8080/fhir` for version history. The evaluation is scoped to one
rule, five synthetic records and one local deployment. It does not establish demographic fairness,
performance, security, accessibility, production readiness or product-wide conformance.
