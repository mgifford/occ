# 0002 — FHIR is complementary, with an explicit boundary

Status: accepted (2026-12-04).

## Context

FHIR is widely used for exchange and application APIs. It can also persist data, which creates ambiguity about the authoritative record.

## Decision

FHIR is the OCC exchange and application-integration layer. The authoritative longitudinal record remains openEHR. Where both model the same information, the responsibility of each is documented and mappings are treated as lossy unless proven otherwise.

## Consequences

- Mappings require validation fixtures and declared limitations.
- FHIR-only systems participate at the boundary without becoming the OCC record.
- OCC does not claim round-trip equivalence without evidence.
