# Handover and data-quality test design

Status: design, 2026-12-05. No test has been executed. Synthetic data only.

## Purpose

Test whether the information a clinician records is sufficient and safe for the next clinician, and
whether public-health indicators can be traced back to those clinical records. This turns
`OCC-CLINICAL-R001` and `R002` into observable checks without claiming a clinical trial.

## Scenarios

`demo/handover/scenarios.json` defines four synthetic handovers:

1. Community clinic → specialist referral.
2. Hospital discharge → primary/community care.
3. Medication reconciliation across two services.
4. Laboratory result → follow-up and patient communication.

Each scenario lists the information a safe handover needs, simulated omissions, the expected safe
response, and the quality dimensions to assess.

## Method

### A. Handover simulation

- 3–5 clinicians per session, in separate sender/receiver roles; no real patient data.
- The sender records the synthetic case in the system under test.
- The receiver, who has not seen the source material, must state: the problem, red flags, medicines,
  allergies, results, plan, next action, owner and escalation route.
- An observer records omissions, wrong facts, unresolved unknowns and whether the receiver had to ask
  the patient to repeat information.
- Repeat with a structured handover template and compare.

### B. Data-quality audit

For a sample of synthetic or consented records, compare the record to the scenario source:

| Dimension | Question |
| --- | --- |
| Completeness | Are required fields present, or explicitly unknown? |
| Accuracy | Do values match the source (including units and dates)? |
| Timeliness | Was the information available at the handover? |
| Consistency | Do medication and problem lists agree across views? |
| Provenance | Can the receiver tell who recorded what, when and from where? |
| Fitness for purpose | Can the receiver act without guessing? |

Distinguish **missing**, **unknown**, **not applicable** and **withheld**. A blank is not an unknown.

### C. Duplicate-entry measure

Count forms, fields, clicks and minutes spent entering the same information for care and for a report.
Record who performs the work. A reporting change that reduces institutional effort but increases
clinician or patient work is not an improvement.

### D. Indicator reconciliation

Choose one approved aggregate. Trace its numerator and denominator to clinical records; record
exclusions, unknowns, reporting period and organisation unit. Publish missingness and coverage with the
indicator. If the indicator cannot be reconstructed from clinical definitions, it is not ready.

## Measures

- Unsafe omissions per handover (primary safety signal).
- Total omissions and wrong facts.
- Explicit-unknown handling.
- Time to a correct next action and named owner.
- Duplicate fields/minutes.
- Indicator traceability (fully / partly / not traceable).
- Clinician-reported usability and confidence (not a patient outcome).
- Accessibility barriers encountered by participants.

## Pass, fail and response

- Any unsafe omission is a failure of the handover design, not a participant error.
- Repeated workarounds indicate the data model or workflow is wrong.
- An untraceable indicator blocks public reporting until the definition is fixed.
- Record findings with severity and owner; do not average them into a score.

## Limits

- Simulation does not establish real-world safety or effectiveness.
- Small samples and observer bias; clinicians are not patients.
- Synthetic cases may be cleaner than real records.
- No ethical approval is needed for synthetic tabletop work, but real clinical data requires governance.
