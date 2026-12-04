# Reference configurations

Status: proposed, 2026-12-04. Implementation configurations, not mandatory distributions. Start with
one bounded capability and expand only with evidence.

## Clinical continuity

- openEHR repository and governed templates.
- Two independent clinical applications.
- Authorised information discovery and versioned correction.
- Access controls and audit.

Tests: move a synthetic patient between applications; confirm required information is available,
provenance is intact and corrections survive.

## Patient participation

- Clinical continuity foundation.
- Accessible patient-facing interface and assisted route.
- Patient-reported information, correction requests and caregiver delegation.
- Access history.

Tests: self-report and assisted collection preserve provenance; correction is reviewed; caregiver
scope and revocation work; essential tasks remain available without a smartphone.

## Care coordination

- Clinical continuity foundation.
- Validated FHIR exchange and referral/result status.
- Accountable owner, escalation and patient-visible status.
- Closed-loop actions, not just message delivery.

Tests: referral acknowledged, accepted, delayed and escalated; result reviewed, followed up and
corrected; patient can state what happens next.

## Community and offline

- Local clinical recording with safe offline capture.
- Versioned local terminology subset and provisional identity where necessary.
- Synchronisation, conflict reconciliation and paper fallback.
- Accessible, multilingual interfaces and shared-device protection.

Tests: record offline, synchronise, resolve a conflict, confirm no duplicate or lost record; care
continues without connectivity.

## Population health

- Governed clinical information and approved indicators.
- Data minimisation and disclosure controls.
- DHIS2 aggregate reporting, correction and audit.
- Small-number suppression where required.

Tests: aggregate derived without identifiers; correction re-submits the period value with audit;
patient-level data is excluded by default.

## Boundaries

- A configuration is not a certification or a product bundle.
- Configurations may share components; they are not sequential stages.
- Each needs clinical, privacy, accessibility and community review before real use.
- None has been implemented or tested by OCC.
