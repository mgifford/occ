# Assurance designs and manual review plans

This folder holds proposed methods for checking whether OCC claims hold up. It does not contain evidence that those methods were executed.

- [Manual review plan](manual-review-plan.md): accessibility, visual and patient-reading review method.
- [Handover test design](handover-test-design.md): synthetic handover and data-quality test scenarios.

At 2026-12-18, `data/assessments.json` contains five proposed test plans and no executed OCC assessment result. Record an assessment result only with the software version, specification version, method, date, assessor independence and limitations. Dated review findings belong in [docs/reviews/](../reviews/); durable lessons belong in [docs/lessons/](../lessons/).

This distinction is deliberate: a plan can exist without a review, and a review can exist without a completed assurance assessment.
