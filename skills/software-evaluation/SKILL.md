---
name: software-evaluation
description: Verify and record a software implementation for the OCC catalogue without overclaiming licensing, sustainability, accessibility or conformance. Use when adding or reviewing a software record or assessing a candidate supplier.
---

# Software evaluation

Read [`skills/shared/occ-concepts.md`](../shared/occ-concepts.md) first. Resolve every path below
from the repository root (the directory containing `AGENTS.md`).

## Use when

- Adding or reviewing a software record in `data/software.json`.
- Assessing a candidate supplier's artefact, licence or maintenance evidence.
- Checking whether a repository exists for a claimed OCC capability.

## Other skills own

- Choosing an evidence tier, recording a test result or claiming independent verification →
  `conformance-evidence`.
- Classifying a capability or writing a GovStack profile → `govstack-alignment`.
- Designing an adoption pathway or rollback → `adoption-planning`.
- An architectural boundary or new block → `occ-architecture`.

## Minimum inputs

- The actual artefact URL: repository, release, container or package.
- The claimed capability or block and the edition or version to assess.
- The licence evidence and the date it was checked.
- Who is asking and what decision the record will support.

## Required references

- `skills/shared/occ-concepts.md`
- `docs/upstream/corpus-map.md`
- `docs/data-format.md`
- `schemas/software.schema.json`
- `data/software.json`
- `docs/upstream/govstack-provenance.md`

## Optional references

- `schemas/assessment.schema.json`, `data/assessments.json`
- `docs/adr/0003-govstack-dependency.md`, `docs/adr/0004-block-classification.md`
- `docs/mcp/README.md` for discovery surfaces.

## Procedure

1. Identify the actual artefact type: deployable implementation, partial implementation,
   application, SDK, library, adapter, reference implementation, content, test tool or
   specification resource.
2. Verify the upstream repository and the licence file for the relevant edition. Record the SPDX
   expression and `verified_at`; classify `open-source`, `open-core`, `source-available`,
   `proprietary` or `unknown`.
3. Check maintenance signals: archived status, latest release, recent activity. Do not infer
   quality from popularity, stars or a marketing claim.
4. Record supported standards and versions; separate documented support from tested support. Do
   not use catalogue inclusion as evidence of a capability.
5. Map the software to blocks with a role and coverage. Coverage is not assessment evidence.
6. Choose the evidence tier only if a test or evidence record exists; otherwise leave it unknown
   and route the result to `conformance-evidence`.
7. Record limitations, source URLs, retrieval dates and licence scope. Preserve an unresolved
   licence as `unknown` rather than guessing.
8. Update `data/software.json`, then run `python3 tools/build.py`, `python3 tools/check.py` and
   the relevant validator.

## Expected output

A schema-valid software record (or a dated review note) with version, licence, source dates,
capability mapping, evidence type, limitations and unresolved questions.

## Evidence limits

- An open-source licence is not evidence of sustainability, accessibility, security or clinical
  fitness. A repository badge is not licence verification.
- Documented support is not tested support. A capability mapping is not an assessment.
- Do not classify mixed editions as simply open source or claim the whole repository's licence
  covers every component.
- Supplier assertions are a tier, not independent verification.

## Reviewer must decide

- Accepting a licence classification or resolving a mixed-licence question.
- Promoting an evidence claim beyond documented capability.
- Confirming a supplier's suitability or any clinical, security or accessibility claim.
