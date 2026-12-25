---
name: adoption-planning
description: Design an incremental OCC adoption pathway that retains existing systems, defines validation and rollback, and avoids claiming migration is inherently safe. Use for government or institutional migration and adoption planning.
---

# Adoption planning

Read [`skills/shared/occ-concepts.md`](../shared/occ-concepts.md) first. Resolve every path below
from the repository root (the directory containing `AGENTS.md`).

## Use when

- Planning a migration, pilot or incremental adoption pathway.
- Designing validation, reconciliation, fallback and rollback before go-live.
- Preparing procurement implications, exit terms and stage criteria.

## Other skills own

- Classifying a capability or writing a healthcare profile → `govstack-alignment`.
- Assessing a supplier, licence or software record → `software-evaluation`.
- Planning evidence or interpreting a test result → `conformance-evidence`.
- A repository architecture decision → `occ-architecture`.

## Minimum inputs

- The starting capability, system and the care or public-health need.
- The people, organisations, legal basis, identity, consent and accessibility constraints.
- What is already deployed, what can be retained and who must approve the change.
- The desired first increment and an accountable owner.

## Required references

- `skills/shared/occ-concepts.md`
- `docs/adoption/change-plan-template.md`
- `docs/roadmap.md`
- `adoption.html`
- `journeys.html`

## Optional references

- `docs/procurement/guidance.md`, `docs/profiles/wallet.md`
- `docs/profiles/document-management.md`
- `docs/adr/0007-authorization-separate-from-record-continuity.md`
- `data/transitions.json`, `data/governance.json`

## Procedure

1. Choose a starting pathway:
   - A: improve population-health reporting with DHIS2.
   - B: introduce an openEHR repository beside an existing system.
   - C: improve patient access through standards-based APIs.
   - D: establish shared registries, trust and exchange across organisations.
   - E: build a new service on openEHR plus reusable GovStack infrastructure.
2. State the starting conditions, retained systems and minimum prerequisites. Check the expected
   outcome against the relevant journey; do not duplicate the journey.
3. Identify clinical safety, legal basis, identity, consent and accessibility dependencies.
4. Define one bounded increment with measurable value and a named accountable owner.
5. Define validation, reconciliation, fallback and rollback before go-live. Name what would make
   you stop and who can decide.
6. Record procurement implications, costs, dependencies and exit terms. Do not make a smartphone,
   national identity or continuous internet a precondition for essential care.
7. Complete a readiness and change plan using `docs/adoption/change-plan-template.md`: readiness
   evidence (not a score), stakeholders and decision rights, clinical/community engagement,
   workforce and support, parallel run and tested fallback, adoption metrics.
8. State criteria for the next stage and what must be true to proceed.

## Expected output

A pathway note with prerequisites, retained components, validation, rollback, decision rights,
procurement implications, evidence gaps and next-stage criteria.

## Evidence limits

- Migration is not inherently safe. A plan is not validation or a procurement compliance result.
- A local demonstration does not establish clinical, accessibility or organisational readiness.
- Costs, benefits and timelines without a source are assumptions, not evidence.
- Do not claim stakeholder agreement or patient involvement that did not happen.

## Reviewer must decide

- Go/no-go for each stage and rollback authority.
- Legal, clinical, privacy, accessibility and workforce trade-offs.
- Any claim of readiness, compliance, endorsement or national applicability.
