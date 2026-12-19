# Architecture decision records

Short records of decisions that constrain the OCC architecture. They describe intent and trade-offs; they are not conformance evidence.

Last reviewed: 2026-12-19. Review the index at an architecture change and at a session wrap-up. Add a new ADR for a changed decision and mark an accepted ADR `superseded` with its replacement; do not silently rewrite the record of the original decision.

| ADR | Decision | Status |
| --- | --- | --- |
| [0001](0001-openehr-foundation.md) | openEHR is the required clinical foundation | Accepted |
| [0002](0002-fhir-boundary.md) | FHIR is complementary, not the clinical record | Accepted |
| [0003](0003-govstack-dependency.md) | GovStack is an upstream dependency, not an endorser | Accepted |
| [0004](0004-block-classification.md) | Every block declares its relationship to GovStack | Accepted |
| [0005](0005-dark-mode.md) | Dark mode is a first-class theme, including SVG assets | Accepted |
| [0006](0006-multilingual.md) | Static locale subpaths with a reviewed message catalogue | Accepted |
| [0007](0007-authorization-separate-from-record-continuity.md) | Authorization is separate from record continuity and authentication | Accepted |
| [0008](0008-research-programme-is-not-an-evidence-register.md) | The research programme is a proposed agenda layer, not the empirical evidence register | Accepted |
| [0009](0009-mcp-is-one-read-only-contract.md) | OCC MCP is read-only and shared by both transports | Accepted |
| [0010](0010-requirements-provenance.md) | Patient journeys lead and upstream requirements are traced, not adopted as a baseline | Accepted |
