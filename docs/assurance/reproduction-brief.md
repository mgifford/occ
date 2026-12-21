# Independent reproduction brief: OCC assessment kits

Status: open request, 2026-12-21 ([issue #178](https://github.com/mgifford/occ/issues/178)).
No independent reproduction has been accepted. The seven results
below are local automated runs by OCC and are not independent verification.

OCC seeks people or organisations independent of the named software suppliers to repeat one or
more of these bounded tests. A reviewer should not be an employee or contractor of the supplier,
or have written or approved the original run. Disclose any other relationship that could look like
a conflict. This is a request for technical evidence, not an endorsement or a paid review.

## Results to reproduce

| Kit and requirement | Software result to repeat | Report |
| --- | --- | --- |
| OCC-LHR-R001 | EHRbase 2.39.0 — pass (11 checks) | [EHRbase run](../../demo/lhr-assessment/evidence/ehrbase-run.json) |
| OCC-LHR-R001 | CaboLabs EHRServer 2.3 at `ca4088c6` — partial (13 of 14) | [CaboLabs run](../../demo/lhr-assessment/evidence/cabolabs-run.json) |
| OCC-LHR-R001 | FerroEHR 5.7.0 — pass (11 checks) | [FerroEHR run](../../demo/lhr-assessment/evidence/ferroehr-run.json) |
| OCC-EXCHANGE-R001 | HAPI FHIR 9.0.0 — pass (14 checks) | [HAPI FHIR exchange run](../../demo/exchange-assessment/evidence/hapi-run.json) |
| OCC-REGISTRY-R001 | OpenCR published image (source.bb06e1a9) — partial (41 of 42) | [OpenCR registry run](../../demo/registry-assessment/evidence/opencr-run.json) |
| OCC-TERMINOLOGY-R002 | Snowstorm 12.0.1 — pass (10 checks) | [Snowstorm run](../../demo/terminology-assessment/evidence/snowstorm-run.json) |
| OCC-GOVSTACK-INFORMATION-MEDIATOR-R001 | X-Road 7.8.1 — partial (21 of 23) | [X-Road run](../../demo/xroad-assessment/evidence/xroad-run.json) |

Choose one. You do not need to repeat all seven.

## What to do

1. Read the kit method and the original report. Use one of the five requirement kits and its runbook: [OCC-LHR-R001](../assurance/occ-lhr-r001-test-kit.md),
   [OCC-EXCHANGE-R001](../assurance/occ-exchange-r001-test-kit.md),
   [OCC-REGISTRY-R001](../assurance/occ-registry-r001-test-kit.md),
   [OCC-TERMINOLOGY-R002](../assurance/occ-terminology-r002-test-kit.md) or
   [OCC-GOVSTACK-INFORMATION-MEDIATOR-R001](../assurance/occ-information-mediator-r001-test-kit.md).
2. Use the pinned software version, fixture, template and profile digests in the protocol. Start
   from a clean local deployment and loopback-only endpoints. Do not use patient data, real
   credentials or a production system.
3. Run the same acceptance checks. For OCC-LHR-R001 that includes creating version 1, reading back
   the content, checking provenance and audit, making a correction as version 2, and retrieving
   both versions. For OCC-EXCHANGE-R001 it includes the valid and invalid Bundles, validation path,
   rejection and non-persistence.
4. Keep the generated report JSON. Record the date, operator or organisation, software and image
   versions, host platform, any deviation from the method and what you did not test.
5. Submit the report and a short note through the
   [assessment evidence form](../../.github/ISSUE_TEMPLATE/assessment-evidence.yml) or a pull
   request. State that you are claiming an independent reproduction and describe your relationship
   to the supplier. Do not include secrets or real health data.

If a check fails, report the failure and attach the evidence. A different result is useful evidence,
not a request to make it pass. Do not change the acceptance criteria after seeing the result.

## What the evidence could establish

A completed reproduction could raise the assessment record from a local automated test to evidence
reproduced by an independent party for that exact scope. It would still not certify the product or
establish clinical safety, security, accessibility, production readiness or full OCC conformance.
An independent reviewer did not write these kits; read the protocol and report what you actually
observed.

For questions or to say which result you can review, use the repository issue tracker. Do not post
personal health information, access tokens or supplier-confidential material.
