# OCC-GOVSTACK-INFORMATION-MEDIATOR-R001 assessment kit

This directory holds the X-Road protocol, synthetic clinical payloads and local run report for
the information-mediator assessment. The method and finding are described in
[`docs/assurance/occ-information-mediator-r001-test-kit.md`](../../docs/assurance/occ-information-mediator-r001-test-kit.md).

The 2026-12-21 run on the official X-Road 7.8.1 local dev stack passed 21 of 23 checks and recorded
**partial**. The authorized synthetic FHIR Observation was delivered and echoed with provenance
headers, signed message-log rows and operational-monitor success. The ungranted endpoint was
denied with a logged `server.serverproxy.access_denied` reason. However X-Road has no purpose
claim in its REST protocol, and the profile-invalid Observation was still delivered with HTTP 200.

## Files

- [`protocol.json`](protocol.json): source/image digests, dev-stack identity, routes, fixture hashes
  and limits.
- [`fixtures/synthetic-observation.json`](fixtures/synthetic-observation.json): synthetic 118/76
  mm[Hg] FHIR Observation.
- [`fixtures/clinically-invalid-observation.json`](fixtures/clinically-invalid-observation.json):
  the same shape without `effectiveDateTime`; the OCC-EXCHANGE-R001 HAPI run rejected this shape.
- [`evidence/xroad-run.json`](evidence/xroad-run.json): all 23 checks, responses, message-log fields
  and operational-monitor summaries.
- [`tools/xroad_assessment.py`](../../tools/xroad_assessment.py): standard-library runner; uses the
  Docker CLI only to read the local SS1 message-log and operational-monitor databases.
- [`tests/evidence/test_xroad_assessment.py`](../../tests/evidence/test_xroad_assessment.py):
  offline report/protocol tests.

## Runbook

The official `Docker/xrd-dev-stack` at X-Road tag 7.8.1 provides CS, SS0, SS1, test CA, example
services and the setup Hurl scenarios. A full setup is CPU and memory intensive; it is a
development-only stack. The tested images were `ghcr.io/nordic-institute/xrddev-*:latest` at the
digests in the protocol; the installed server reported 7.8.1-0.ubuntu22.04.

1. Clone X-Road tag 7.8.1 and change to `Docker/xrd-dev-stack`.
2. Hurl 8.1 cannot parse the original two `jsonpath ... nth 0` captures. Remove the trailing
   ` nth 0` from `development/hurl/scenarios/setup.hurl` at the `ss1_token_id` capture (line 667
   in the 7.8.0 file) and at the `ss0_test_rest_openapi_service_get_members_endpoint_id` capture
   (line 1116). No request bodies or assertions are changed. The original and patched SHA-256 are
   in the protocol.
3. Run `DOCKER_BUILDKIT=0 XROAD_HOME=/tmp/xroad-src ./local-dev-run.sh --initialize`. If Compose
   gives up while CS/SS services are still becoming healthy, wait until all three report healthy
   and rerun the command. The first Hurl attempt then proceeds through setup.
4. After the patched Hurl run reaches step 91, its endpoint filter returns both `/api/members`
   endpoints (ids 67 GET and 68 POST). Do not grant both. Log in to the SS0 admin API on
   `https://localhost:4200` (dev account `xrd` / `secret`), grant only endpoint 67 to
   `DEV/COM/4321/TestClient`, then enable service description 61 with
   `PUT /api/v1/service-descriptions/61/enable`. These were the numeric ids in this run; read them
   from the SS0 service response rather than assuming them.
5. From the OCC worktree run:

```zsh
python3 tools/xroad_assessment.py --wait 120 \
  --out demo/xroad-assessment/evidence/xroad-run.json
```

The runner expects the local `ss1` container and default ports 4310 (SS1 HTTP proxy) and 4200 (SS0
admin). It reads the SS1 databases through `docker exec psql`, taking the password from
`/etc/xroad/db.properties` inside the container; the report contains summary fields only, not
credentials or raw message payloads. Stop and remove the dev stack with
`docker compose -f compose.yaml -f compose.dev.yaml down -v` after the run.

This is a development-only local stack. It is not a real multi-organisation deployment,
independent verification, a security assessment or clinical validation.
