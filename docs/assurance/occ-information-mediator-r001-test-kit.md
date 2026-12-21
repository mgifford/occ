# OCC-GOVSTACK-INFORMATION-MEDIATOR-R001 test kit: X-Road exchange and control gaps

Status: method with one local automated run on 2026-12-21. X-Road 7.8.1 recorded **partial**: 21 of
23 checks passed. The test does not establish independent verification, production readiness or
clinical safety.

The requirement says: *Clinical exchange through an information mediator shall validate purpose,
clinical profile and provenance, not transport alone.* This test covers an authorized synthetic
FHIR exchange, an ungranted endpoint request, an invalid clinical payload and the resulting signed
message-log and operational-monitor records.

## What was run

- Official X-Road dev stack at `Docker/xrd-dev-stack` with central server, SS0 (producer),
  SS1 (consumer), test CA, test services and one management subsystem.
- Installed X-Road version **7.8.1-0.ubuntu22.04**. The image digests are in the
  [protocol](../../demo/xroad-assessment/protocol.json). The dev-stack/Hurl scenario files are
  byte-identical at tags 7.8.0 and 7.8.1; the local scenario was patched for Hurl 8.1.
- Client `DEV/COM/4321/TestClient` at SS1. Producer `DEV/COM/1234/TestService` is on SS0.
- The authorized route is the WireMock `mock1` service. The ungranted route is the OpenAPI
  service's `POST /api/members` endpoint; the TestClient was granted only GET `/api/members`.
- Inputs are [a synthetic FHIR Observation](../../demo/xroad-assessment/fixtures/synthetic-observation.json)
  (118/76 mm[Hg]) and the [profile-invalid Observation](../../demo/xroad-assessment/fixtures/clinically-invalid-observation.json)
  with `effectiveDateTime` removed. HAPI rejected that same Observation shape in the
  [OCC-EXCHANGE-R001 run](../../demo/exchange-assessment/evidence/hapi-run.json); it is not
  patient data.
- 23 checks are recorded in the [run report](../../demo/xroad-assessment/evidence/xroad-run.json).
  Method and reproduction steps are in the [X-Road runbook](../../demo/xroad-assessment/README.md).

## What passed

- The authorized synthetic Observation returned HTTP 200 and the mock echoed the identical JSON
  in `requestBody`. The response carried `x-road-client: DEV/COM/4321/TestClient`,
  `x-road-service: DEV/COM/1234/TestService/mock1`, a `DEV-…` X-Road id, a request id and a
  request hash.
- Message-log rows exist for request and response, with a signature and hash-chain length on
  both. They contain the client identifier and request id. The unique payload marker is absent,
  and the log text has no `Authorization`, `Cookie` or password word.
- The operational-monitor row records success, status 200, service `mock1`, client subsystem
  `TestClient`; it has no payload field.
- `POST /r1/DEV/COM/1234/TestService/restapi/api/members` returned HTTP 500 with
  `X-Road-Error: server.serverproxy.access_denied`. The operational-monitor row records
  `succeeded=false`, the same fault code and `Request is not allowed: SERVICE:DEV/COM/1234/TestService/restapi`.
  The denied request's message-log row is signed and contains no payload marker.
- Thus provenance and audit metadata were present in this run, and neither clinical payload nor
  credential text was inspected in those audit records.

## The two failed checks

1. **Purpose validation was not present.** X-Road's REST protocol uses `X-Road-Client`,
   `X-Road-Request-Id`, `X-Road-UserId` and `X-Road-Represented-Party`; it has no purpose claim
   field. Its security architecture describes purpose limitation as a member-specific policy
   principle, not an enforced wire-level control. The 500 was endpoint access control
   (`access_denied`), not an out-of-purpose decision. It is auditable, but it does not show that
   an "out-of-purpose request" was rejected for its purpose.
2. **Clinical-profile validation was not present.** The profile-invalid Observation was routed
   to `mock1` and returned HTTP 200 with an echo. X-Road forwarded the payload; the mock service
   is not a validator. A receiving service could reject it, but that was not tested here.

So acceptance criterion 1 (authorized exchange and provenance) passes; criterion 2 is only
partial (access-denied reason is audited, but purpose is not a protocol concept); criterion 3
passes for the inspected records. The mediator requirement as a whole is **partial**.

## Limits

Scope is one client, one producer, one mock service, one local dev-stack and day. X-Road's
message log does not include the body in this run, but it does include HTTP headers and client
identifiers. No cryptographic verification of the signature, hash chain, timestamp or archive was
attempted. The test sent no credential; "no credential exposed" is not a comprehensive
credential-leak test. The mock service is not a clinical system or profile validator. Performance,
availability, security hardening, other API styles, other recipients and other purposes were not
tested.

The dev stack is multi-member on one host, not a real multi-organisation deployment. The Hurl
scenario needed two JSONPath compatibility edits for Hurl 8.1, and its final access-grant/enable
step was completed through the SS0 admin API. The exact provenance, images, patch and manual step
are in the protocol and runbook.
