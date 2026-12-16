# Synthetic authorization-continuity experiment

Status: executed synthetic experiment, 2026-12-16. This is not a clinical or production system.

- Synthetic only: **true**
- Clinical validation claimed: **false**
- Production readiness: **not_assessed**
- Fixture SHA-256: `b921680863ff4f2e7d4fc900e51be78352f41e7eef32419ac929dd58c57d1a50`
- Policy engine version: `1.0.0`

## What was tested

A deterministic local policy evaluator processed synthetic patient, institution, record, grant, token,
subscription and delegation fixtures. The intended sequence was: A creates information; B establishes a
care relationship and retrieves history; B creates new information; A's previous authorization ends;
A is denied new information; C receives narrow specialist access; C's access expires; the patient
reviews available grants and access history.

Summary: 20 requests, 3 permitted and
17 denied. Negative cases passed: 15 of
15.

## Sequence results

| Request | Date | Requester | Decision | Reasons |
| --- | --- | --- | --- | --- |
| seq-1-b-retrieves-history | 2026-07-16 | institution-b | permit | — |
| seq-3-a-attempts-new-record | 2026-08-01 | institution-a | deny | expired-authorization, no-active-care-relationship, no-matching-authorization, revoked-access-token, revoked-authorization |
| seq-4-a-retains-own-history | 2026-08-01 | institution-a | permit | — |
| seq-5-c-specialist-access | 2026-09-15 | institution-c | permit | — |
| seq-6-c-access-expired | 2026-10-05 | institution-c | deny | expired-access-token, expired-authorization, no-active-care-relationship, no-matching-authorization |

## Negative cases

| Case | Decision | Reasons | Passed |
| --- | --- | --- | --- |
| expired-authorization | deny | expired-access-token | yes |
| revoked-authorization | deny | expired-authorization, no-active-care-relationship, no-matching-authorization, revoked-access-token, revoked-authorization | yes |
| incorrect-patient-identity | deny | no-active-care-relationship, no-matching-authorization, wrong-patient-identity | yes |
| unrelated-care-provider | deny | no-active-care-relationship, no-matching-authorization | yes |
| excessively-broad-request | deny | excessively-broad-request, no-matching-authorization | yes |
| unauthorised-onward-disclosure | deny | no-matching-authorization, unauthorised-onward-disclosure | yes |
| stale-access-token | deny | expired-authorization, no-active-care-relationship, no-matching-authorization, revoked-authorization, stale-access-token | yes |
| terminated-subscription | deny | terminated-subscription | yes |
| compromised-credentials | deny | compromised-credentials | yes |
| unauthorised-delegation | deny | unauthorised-delegation | yes |
| conflicting-authorization-policies | deny | conflicting-authorization-policies | yes |
| unavailable-policy-service | deny | policy-service-unavailable | yes |
| offline-sync-following-revocation | deny | expired-authorization, no-active-care-relationship, no-matching-authorization, offline-revocation-window-expired, revoked-authorization, stale-access-token | yes |
| emergency-access-outside-conditions | deny | emergency-outside-permitted-conditions | yes |
| secondary-use-not-authorized | deny | explicit-deny | yes |

## What is not demonstrated

- Clinical validation or clinical safety
- Production readiness or scale
- FHIR, SMART, openEHR or IHE conformance
- Real identity or patient matching
- Cross-organisation deployment or live policy propagation
- Accessibility of any real patient-facing interface

## Limitations

- Synthetic fixture and local policy evaluator only; no identity provider, FHIR server, openEHR repository, network or clinical workflow was exercised.
- The evaluator is a demonstration of separable decisions, not a reference consent or authorization standard.
- Revocation and offline bounds are proposed targets; no production guarantee is claimed.
- A missing care relationship and a revoked token are distinct reasons but both can be present; the evaluator reports all reasons it finds.
- Previously disclosed copies, backups and derived datasets cannot be recalled by this model.
- Legal authority, guardianship, capacity and cross-border agreements were not reviewed.
- No patient, caregiver or clinician was involved in designing or evaluating this experiment.

The machine-readable result is `authorization-report.json`; the specification is `../README.md`.
