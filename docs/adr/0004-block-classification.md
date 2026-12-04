# 0004 — Every building block declares its GovStack relationship

Status: accepted (2026-12-04).

## Context

OCC mixes reusable public infrastructure, healthcare-specific capabilities and proposals. Without a consistent classification, reuse and new specification work blur together.

## Decision

Every block carries exactly one classification:

- `direct-reuse` — a GovStack block usable without healthcare changes.
- `healthcare-profile` — a GovStack block requiring healthcare configuration or constraints.
- `extension` — additional healthcare capability beyond the upstream block.
- `healthcare-native` — an existing healthcare standard is the primary specification.
- `cross-cutting` — requirements spanning blocks, not a deployable block.
- `research` — insufficient evidence to classify further.

## Consequences

- The validator rejects unknown classifications.
- A healthcare profile does not become a new specification without a demonstrated need.
- Gaps and evidence can be filtered by classification.
