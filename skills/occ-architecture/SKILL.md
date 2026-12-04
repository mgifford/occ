---
name: occ-architecture
description: Orient work in the Open Care Commons repository; apply its ADRs, block classifications and evidence rules before proposing changes. Use when planning OCC work, adding records, or answering architecture questions.
---

# OCC architecture

## Use when

- Proposing a new building block, software record, page or requirement.
- Answering "where does this belong in OCC?".
- Reviewing a change for consistency with accepted decisions.

## Do not use when

- The question is about GovStack's own specification text; cite it instead.
- The task is clinical advice or a live clinical decision.

## Procedure

1. Read `README.md`, `docs/roadmap.md` and the ADRs in `docs/adr/`.
2. Identify the actor and need (patient, clinician, administrator, public-health analyst).
3. Check the block classification in `data/blocks.json`: `direct-reuse`, `healthcare-profile`,
   `extension`, `healthcare-native`, `cross-cutting` or `research`.
4. Check whether an existing requirement (`data/requirements.json`) already covers the need.
5. Prefer existing standards and upstream components; record any gap rather than inventing an OCC standard.
6. Produce only the smallest change that is independently reviewable.
7. State evidence status: implemented, documented, tested, or unverified.

## Outputs

- A record or document change with IDs, sources and dates.
- An explicit list of what remains unknown.

## Guardrails

- openEHR remains the clinical foundation; FHIR is exchange, not the record.
- Never claim GovStack endorsement, conformance or clinical readiness.
- Unknown versions, licences and evidence stay unknown.
- Do not introduce a second documentation system.

## References

- `docs/adr/0001-openehr-foundation.md`
- `docs/adr/0002-fhir-boundary.md`
- `docs/adr/0004-block-classification.md`
- `docs/data-format.md`
- `docs/roadmap.md`
