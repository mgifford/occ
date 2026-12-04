# 0003 — GovStack is an upstream dependency, not an endorser

Status: accepted (2026-12-04).

## Context

OCC should reuse generic digital public infrastructure rather than recreate it. GovStack publishes specifications, a framework, software discovery and testing infrastructure.

## Decision

GovStack specifications are referenced upstream with identifiers and versions, not copied. OCC records the current unversioned page where a version could not be verified, and marks that as a gap. OCC is independent and does not claim GovStack endorsement, assessment or conformance.

## Consequences

- Every GovStack-derived block records its source URL and `checked_at`.
- Unverified version or maturity is `null`/`unknown`, never invented.
- Healthcare-specific requirements that go beyond GovStack are identified as OCC proposals.
