---
name: adoption-planning
description: Design an incremental OCC adoption pathway that retains existing systems, defines validation and rollback, and avoids claiming migration is inherently safe. Use for government or institutional planning.
---

# Adoption planning

## Procedure

1. Choose a starting pathway:
   - A: improve population-health reporting with DHIS2.
   - B: introduce an openEHR repository beside an existing system.
   - C: improve patient access through standards-based APIs.
   - D: establish shared registries, trust and exchange across organisations.
   - E: build a new service on openEHR plus reusable GovStack infrastructure.
2. Document starting conditions, retained systems and minimum prerequisites.
3. Identify clinical safety, legal basis, identity, consent and accessibility dependencies.
4. Define one bounded increment with measurable value.
5. Define validation, reconciliation, fallback and rollback before go-live.
6. Record procurement implications, costs, dependencies and exit terms.
7. Complete a readiness and change plan using `docs/adoption/change-plan-template.md`: readiness
   evidence (not a score), stakeholders and decision rights, clinical/community engagement, workforce
   and support, parallel run and tested fallback, adoption metrics.
8. State criteria for the next stage and what must be true to proceed.

## Guardrails

- Do not present migration as inherently safe.
- Do not make national identity, a smartphone or continuous internet a precondition for essential care.
- Do not claim clinical validation or procurement compliance.
- Include human oversight and rollback in every pathway.

## Outputs

A pathway note with prerequisites, retained components, validation, rollback and evidence gaps.

## References

- `adoption.html`
- `journeys.html`
- `docs/roadmap.md`
