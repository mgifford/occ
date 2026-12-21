# OCC-EXCHANGE-R001 assessment kit

This directory holds the manifest, FHIR fixtures and local HAPI FHIR run for the second shared
software assessment kit. The method is described in
[`docs/assurance/occ-exchange-r001-test-kit.md`](../../docs/assurance/occ-exchange-r001-test-kit.md).

The kit sends a synthetic FHIR R4 transaction Bundle for a Patient and a blood-pressure
Observation. The Observation declares the HL7 R4 blood-pressure profile
(`http://hl7.org/fhir/StructureDefinition/bp`, version `4.0.1`).

The clean 2026-12-21 run against HAPI FHIR 9.0.0 passed all 14 checks:

- valid Bundle validation: HTTP 200, 0 errors, 6 LOINC terminology warnings;
- valid transaction: HTTP 200, two `201 Created` entries, values persisted as 118/76 mm[Hg];
- invalid Bundle validation: HTTP 422, one error at `Observation.effective[x]`, with a Bundle
  entry expression;
- invalid transaction: HTTP 422, and GET of the invalid Observation returned 404;
- five mapping limitations and the rejected resource were recorded.

This is a bounded, local automated API test. It is not independent verification, clinical
validation, security or accessibility review, or product-wide conformance.

## Runbook

Use the pinned HAPI FHIR image and request validation:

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

The image digest recorded in the run is
`sha256:08afec00897a5813b165ff2e8b03ca075986493518bd7a279b9f7c0b89de152f` for arm64. A different
platform may have a different image digest; record it if you reproduce this on another platform.
Run `python3 tools/exchange_assessment.py --dry-run` to verify the fixture digests without a
server.

No external terminology server was configured, so validation emitted unknown-LOINC-code-system
warnings. Warnings did not make the valid Bundle fail. They are recorded in the report; they are
not evidence that the codes are correct or current.

## Files

- [`protocol.json`](protocol.json): requirement, profile, fixture digests, expected error and
  mapping limitations.
- [`fixtures/bundle-valid.json`](fixtures/bundle-valid.json) and
  [`fixtures/bundle-invalid.json`](fixtures/bundle-invalid.json): synthetic transaction Bundles.
- [`fixtures/observation-bp.profile.json`](fixtures/observation-bp.profile.json): the HL7 R4
  blood-pressure StructureDefinition used for provenance.
- [`evidence/hapi-run.json`](evidence/hapi-run.json): full check list, selected HAPI responses,
  warnings, rejected resource and mapping limitations.
- [`tools/exchange_assessment.py`](../../tools/exchange_assessment.py): standard-library runner.
- [`tests/evidence/test_exchange_assessment.py`](../../tests/evidence/test_exchange_assessment.py):
  offline fixture and report tests.

The synthetic values come from the ANC blood-pressure fixture. The HL7 profile source URL and
retrieval date are recorded in the protocol; its local copy is for provenance, not a claim that
it is a national profile.
