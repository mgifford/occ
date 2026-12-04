# Patient demonstration plan: PROM and correction

Status: scoped, 2026-12-04. Not started. Requires Docker, a licensed instrument and clinical review.

## Patient-reported outcome demonstration

1. Select an existing validated instrument with a clear licence, approved translations and scoring rules.
2. Identify governed openEHR archetypes/templates; do not invent a questionnaire or score.
3. Provide two interfaces over the same model: self-report and assisted interview.
4. Add an offline community-collection variant where feasible.
5. Store collection method, language, author, time and instrument version.
6. Retrieve through AQL; present longitudinally in an independent clinical interface.
7. Derive an approved aggregate and investigate DHIS2 reporting.
8. Evaluate burden and comprehension, not only storage.

Channel equivalence is an open question: do not assume self-report, assisted and offline responses are
psychometrically equivalent without evidence. Use synthetic data only.

## Correction demonstration

1. Synthetic patient identifies an apparent error.
2. Accessible correction request is submitted.
3. An accountable clinician reviews it.
4. Accepted, declined or escalated, with an explanation.
5. Where accepted, a new openEHR composition version is created; history remains.
6. Downstream summaries and recipients are reconciled where appropriate.
7. The patient receives an understandable resolution; unresolved disagreement is recorded.

Tests: unauthorised correction, concurrent update, duplicate request, wrong-patient match, delayed
downstream sync, failed notification, historical-version access.

Patients do not overwrite clinically verified records; institutions remain accountable for the record.

## Prerequisites

- Working Docker and an EHRbase environment.
- Licensed instrument and approved translations.
- Clinical and terminology review.
- Synthetic fixtures and an isolated environment.
- Ethics/participation review before any human subject work.

## Evidence

No result is claimed. When executed, record software, specification and instrument versions, fixtures,
commands, sanitized requests and responses, expected/actual results and limitations in
`data/assessments.json`.
