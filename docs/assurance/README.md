# Assurance designs and manual review plans

This folder holds proposed methods for checking whether OCC claims hold up. A proposed method is not evidence that it was executed; the linked LHR run artifact is held in `demo/lhr-assessment/` and is explicitly scoped.

- [Manual review plan](manual-review-plan.md): accessibility, visual and patient-reading review method.
- [Handover test design](handover-test-design.md): synthetic handover and data-quality test scenarios.
- [Software assessment programme](assessment-programme.md): neutral assessment states, triage routes for every software record and the first wave.
- [OCC-LHR-R001 test kit](occ-lhr-r001-test-kit.md): the first shared requirement-test method, with a local EHRbase run.

At 2026-12-21, `data/assessments.json` contains six proposed test plans. One bounded automated test run is recorded for EHRbase; no independent OCC assessment result has been accepted. Record an assessment result only with the software version, specification version, method, date, assessor independence and limitations. Dated review findings belong in [docs/reviews/](../reviews/); durable lessons belong in [docs/lessons/](../lessons/).

This distinction is deliberate: a plan can exist without a review, and a review can exist without a completed assurance assessment.
