---
name: occ-architecture
description: Orient work in the Open Care Commons repository; apply its ADRs, block classifications and evidence rules before proposing changes. Use when planning OCC work, adding records, or answering architecture questions.
---

# OCC architecture

Read [`skills/shared/occ-concepts.md`](../shared/occ-concepts.md) first. Resolve every path below
from the repository root (the directory containing `AGENTS.md`), not from this file's directory.

## Use when

- Proposing a new building block, software record, page or requirement.
- Answering "where does this belong in OCC?" or "why is this the clinical foundation?".
- Reviewing a change for consistency with accepted decisions.

## Other skills own

- A GovStack classification, crosswalk or healthcare-profile question → `govstack-alignment`.
- A software record, licence or supplier capability → `software-evaluation`.
- An evidence tier, test result or independent reproduction → `conformance-evidence`.
- An incremental migration, validation and rollback plan → `adoption-planning`.

## Minimum inputs

- The decision or question in one sentence, plus the person or care task affected.
- The files, records or identifiers already proposed or suspected to be relevant.
- The current repository state: branch, commit and any unflushed work, so you do not overwrite it.

## Required references

- `skills/shared/occ-concepts.md`
- `docs/adr/0001-openehr-foundation.md`
- `docs/adr/0002-fhir-boundary.md`
- `docs/adr/0003-govstack-dependency.md`
- `docs/adr/0004-block-classification.md`
- `docs/data-format.md`
- `docs/roadmap.md`

## Optional references

- `docs/adr/README.md`, `docs/upstream/corpus-map.md`, `docs/reviews/awaiting-review.md`
- `skills/README.md` for the routing table.

## Procedure

1. Read the shared concepts, then the ADRs named above. If this is an upstream-specification
   question, read the primary source at its pinned revision rather than this skill.
2. Identify the actor and need (patient, clinician, administrator, public-health analyst) and the
   journey stage or user problem. Use `data/journeys.json`; do not duplicate a journey.
3. Check the block classification in `data/blocks.json`: `direct-reuse`, `healthcare-profile`,
   `extension`, `healthcare-native`, `cross-cutting` or `research`.
4. Check whether an existing OCC requirement (`data/requirements.json`) covers the need before
   proposing anything new. Treat `derived_from` as the WHO/ITU Appendix C candidate trace only.
5. Prefer existing standards and upstream components; record a gap rather than inventing an OCC
   standard. Never claim this record is an upstream approval.
6. Produce only the smallest change that is independently reviewable. Keep new obligations
   `proposed`; leave unsupported judgments for review.
7. State the evidence status: documented, locally tested, independently reproduced or unverified.
   Do not use a capability name as proof of implementation.
8. State what is deliberately out of scope and what remains unknown.

## Expected output

- A record or document change with stable IDs, sources, dates and a declared evidence status.
- An explicit list of what remains unknown and which reviewer decision is required.

## Evidence limits

- This repository is a discussion draft, not a clinical service, conformance body or legal opinion.
- Decision records, block classifications and capability names are not test evidence.
- A local run is not independent verification; a summary is not a citation. Cite the primary page
  and date.

## Reviewer must decide

- A new or changed architectural decision, or a deviation from an accepted ADR.
- Any claim of conformance, clinical readiness, endorsement or maturity.
- Conflicts between sources, an unsupported classification, or a proposed new requirement.
