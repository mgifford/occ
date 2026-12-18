# 0007 — Authorization is separate from record continuity and authentication

Status: accepted (2026-12-16).

## Context

OCC requires a longitudinal openEHR record that survives changes of application, repository and institution. Record continuity must not become permanent access: a former caregiver or institution should not keep reading information created after the care relationship ends. Authentication, consent and retention obligations each answer only part of the question. The 2026-12-16 governance evidence map and synthetic authorization-continuity experiment needed an explicit architectural boundary.

## Decision

Authorization is a cross-cutting decision layer, separate from identity authentication, record persistence and consent representation. A decision evaluates the current care relationship, requester role, purpose, requested operation and information, time and applicable law, using the proposed model recorded in `data/governance.json`.

Record continuity does not create authorization continuity. A retention duty does not create a right to future access. A login, a credential or a consent record alone is not an authorization decision. OCC does not present this model as a universal consent standard, legal advice or a production authorization service.

## Consequences

- Access decisions need current context, not a role or affiliation fixed at login.
- Cached decisions, tokens, offline paths and emergency access need bounded revocation, fallback and evidence; OCC's proposed numeric targets remain proposals.
- Identity, consent, authorization and audit remain distinct building blocks and evidence claims.
- The synthetic experiment in `demo/authorization/` tests only a local policy model; legal, clinical and independent review remain outstanding.

## Related records

- `data/governance.json`
- [Governance handover](../handover/2026-12-16-patient-governance.md)
- [Continuity without permanent access](../research/continuity-without-permanent-access.md)
- [Authorization evidence](../../demo/authorization/README.md)
