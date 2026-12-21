# Assurance designs and manual review plans

This folder holds assessment methods for checking whether OCC claims hold up. A proposed method is not evidence that it was executed; linked LHR run artifacts and recorded results are held in `demo/lhr-assessment/` and `data/assessments.json`. They are explicitly scoped.

- [Manual review plan](manual-review-plan.md): accessibility, visual and patient-reading review method.
- [Handover test design](handover-test-design.md): synthetic handover and data-quality test scenarios.
- [Software assessment programme](assessment-programme.md): neutral assessment states, triage routes for every software record and the first wave.
- [OCC-LHR-R001 test kit](occ-lhr-r001-test-kit.md): the first shared requirement-test method, with local EHRbase, CaboLabs and FerroEHR adapters and runs.
- [OCC-EXCHANGE-R001 test kit](occ-exchange-r001-test-kit.md): FHIR R4 profile validation, Bundle rejection and mapping limits on HAPI FHIR.
- [OCC-REGISTRY-R001 test kit](occ-registry-r001-test-kit.md): OpenCR duplicate, conflict, merge, break and audit-run checks.
- [OCC-TERMINOLOGY-R002 test kit](occ-terminology-r002-test-kit.md): Snowstorm system/version/display lookup and explicit not-found checks.
- [OCC-GOVSTACK-INFORMATION-MEDIATOR-R001 test kit](occ-information-mediator-r001-test-kit.md): X-Road authorized exchange, access denial, audit and purpose/profile gaps.
- [OCC-TERMINOLOGY-R002 test kit](occ-terminology-r002-test-kit.md): Snowstorm system/version/display lookup and unknown-code checks.
- [OCC-GOVSTACK-INFORMATION-MEDIATOR-R001 test kit](occ-information-mediator-r001-test-kit.md): X-Road exchange, access-denial, audit and purpose/profile gaps.
- [Independent reproduction brief](reproduction-brief.md): the seven local results, who can repeat one independently, what to record and how to submit it.

At 2026-12-21, `data/assessments.json` contains seven assessment records: seven record local automated API-test results (EHRbase pass; CaboLabs partial; HAPI FHIR pass; FerroEHR pass; OpenCR partial; Snowstorm pass; X-Road partial); none remains proposed. No independent verification has been completed. Record an assessment result only with the software version, specification version, method, date, assessor independence and limitations. Dated review findings belong in [docs/reviews/](../reviews/); durable lessons belong in [docs/lessons/](../lessons/).

This distinction is deliberate: a plan can exist without a review, and a review can exist without a completed assurance assessment.
