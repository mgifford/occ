# OCC-EXCHANGE-R001 test kit: accept valid FHIR, reject invalid FHIR

Status: method with a local automated run on 2026-12-21. The result is **pass** for the scoped
OCC-EXCHANGE-R001 method. It is not independent verification or a product-wide conformance result.

This kit tests a narrow part of [OCC-EXCHANGE-R001](../../data/requirements.json): a synthetic FHIR
R4 transaction Bundle is accepted when it validates against a declared versioned profile, a
profile-invalid Bundle is rejected with an identifiable resource and path, and the rejected
resource is not persisted. It also records the mapping's limits rather than claiming equivalence.

## Files and provenance

- [Protocol and mapping manifest](../../demo/exchange-assessment/protocol.json) — requirement,
  declared profile, fixture digests, expected error and five mapping limitations.
- [HL7 R4 blood-pressure profile source](https://hl7.org/fhir/R4/bp.profile.json) and its
  [local copy](../../demo/exchange-assessment/fixtures/observation-bp.profile.json) — canonical
  `http://hl7.org/fhir/StructureDefinition/bp`, version `4.0.1`, status `draft`, retrieved 2026-12-21.
- [Valid transaction Bundle](../../demo/exchange-assessment/fixtures/bundle-valid.json) and
  [invalid transaction Bundle](../../demo/exchange-assessment/fixtures/bundle-invalid.json) —
  synthetic Patient and blood-pressure Observation. The invalid copy removes `effectiveDateTime`.
- [Runner](../../tools/exchange_assessment.py) — standard-library Python.
- [Run report](../../demo/exchange-assessment/evidence/hapi-run.json) — 14 checks passed on
  2026-12-21, including the six terminology warnings and the exact invalid response.
- [Runbook](../../demo/exchange-assessment/README.md).

The values come from the same synthetic ANC blood-pressure contact used by the LHR kit:
systolic 118 mm[Hg], diastolic 76 mm[Hg], effective 2026-01-12T09:00:00Z. The FHIR profile fixture
is an HL7 R4 draft standard profile, not a national or OCC conformance profile.

## What the run does

1. Confirm the profile, valid Bundle and invalid Bundle SHA-256 digests.
2. Read `/metadata` and require FHIR version 4.0.1 and HAPI FHIR software version 9.0.0.
3. Run `POST /Bundle/$validate` on the valid Bundle. It returned 200 with zero errors and six
   warnings: three LOINC code-system warnings reported twice. No external terminology server was
   configured, so code meaning was not validated.
4. Post the valid transaction Bundle. It returned 200 with two `201 Created` entry responses. A
   GET returns the Observation with systolic 118, diastolic 76 and the declared profile in
   `meta.profile`.
5. Run `POST /Bundle/$validate` on the invalid Bundle. It returned 422 with one error:
   `Observation.effective[x]: minimum required = 1, but only found 0 (from ...bp|4.0.1)`.
   The operation outcome's expression names the Observation inside `Bundle.entry[1]`.
6. Post the invalid transaction Bundle. It returned 422 with the same error. GET of the invalid
   Observation returns 404, so the rejected resource was not persisted.
7. Copy the five mapping limitations into the report and record the rejected resource, its error
   path and that it was not persisted.

## Declared mapping limits

The manifest is explicit that this is one-way, partial and not an equivalence claim:

- The FHIR Observation does not carry the openEHR template or archetype identifiers, composition
  name, versioned composition UID, audit trail, language, territory or setting.
- No inverse or round-trip mapping was tested. Successful validation does not establish semantic
  equivalence or clinical correctness.
- The mapping is an exchange view, not a replacement for the authoritative longitudinal record.
- The standard profile is an HL7 R4 draft. LOINC terminology warnings remain, and no national
  profile, security, consent, accessibility or production behaviour was assessed.

## Run it

Start a clean local HAPI FHIR R4 server with request validation enabled. The pinned image is
`hapiproject/hapi:v9.0.0-1`
(`sha256:08afec00897a5813b165ff2e8b03ca075986493518bd7a279b9f7c0b89de152f`).

```zsh
docker rm -f occ-hapi
docker run -d --name occ-hapi -p 127.0.0.1:8081:8080 \
  -e HAPI_FHIR_VERSION=R4 \
  -e HAPI_FHIR_VALIDATION_REQUESTS_ENABLED=true \
  -e HAPI_FHIR_VALIDATION_RESPONSES_ENABLED=false \
  hapiproject/hapi:v9.0.0-1
python3 tools/exchange_assessment.py --wait 120 \
  --out demo/exchange-assessment/evidence/hapi-run.json
docker rm -f occ-hapi
```

Use `python3 tools/exchange_assessment.py --dry-run` for the manifest check without a server.
The server emits validation warnings for the unknown LOINC code system because no external
terminology server is configured.

## Acceptance checks and limits

This pass applies to one requirement, one declared profile, one software version and two synthetic
Bundles on one local server. It does not establish cross-organisation deployment, a national FHIR
profile, consent, identity, security, accessibility, clinical safety, production readiness,
other resource types or product-wide conformance. See the
[assessment programme](assessment-programme.md) for how results are recorded.
