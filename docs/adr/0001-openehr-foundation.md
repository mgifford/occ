# 0001 — openEHR is the required clinical foundation

Status: accepted (2026-12-04).

## Context

OCC needs a longitudinal, versioned clinical record that is independent of any application or supplier. Candidate approaches include openEHR, FHIR-only persistence, and vendor records exposed through APIs.

## Decision

openEHR is the required clinical information foundation. Implementations may be replaced; the standard is not a substitution target. FHIR supports exchange and application integration around it.

## Consequences

- Repository products are replaceable; clinical models and terminology bindings must survive a change.
- Substitution evidence must cover semantics, versions, provenance and queries, not just API calls.
- OCC must not present FHIR-only persistence as equivalent to the clinical foundation.
