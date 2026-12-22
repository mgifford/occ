---
name: govstack-alignment
description: Decide whether a healthcare capability should directly reuse a GovStack block, profile it, extend it, or use a healthcare-native standard. Use for mapping, classification, provenance questions and healthcare-profile authoring.
---

# GovStack alignment

Read [`skills/shared/occ-concepts.md`](../shared/occ-concepts.md) first. Resolve every path below
from the repository root (the directory containing `AGENTS.md`).

## Use when

- Classifying a capability against a GovStack block.
- Mapping an OCC requirement to GovStack wording or writing a healthcare profile.
- Checking which exact upstream revision a published reference used.

## Other skills own

- Whether an implementation exists, its licence or supplier evidence → `software-evaluation`.
- Planning or recording a test, evidence tier or independent reproduction → `conformance-evidence`.
- Incremental adoption, validation and rollback → `adoption-planning`.
- A repository-wide architectural question or new ADR → `occ-architecture`.

## Minimum inputs

- The capability or healthcare need in one neutral sentence, without a product name.
- The closest GovStack block, related OCC requirement or journey stage, if known.
- The source record or revision, or an explicit note that it has not been verified.
- Whether this would create a new record or change an existing one.

## Required references

- `skills/shared/occ-concepts.md`
- `docs/upstream/corpus-map.md`
- `docs/upstream/govstack-provenance.md`
- `docs/upstream/govstack-mappings.md`
- `data/govstack-sources.json`
- `data/govstack-mappings.json`
- `data/blocks.json`
- `schemas/block.schema.json`

## Optional references

- `docs/profiles/wallet.md`, `docs/profiles/document-management.md`
- `docs/adr/0004-block-classification.md`, `docs/adr/0010-requirements-provenance.md`
- `data/requirements.json`, `data/journeys.json`, `data/gaps.json`

## Procedure

1. State the capability as an outcome in one sentence, without naming a product.
2. Find the closest GovStack block and its authoritative page. Read the exact source record in
   `data/govstack-sources.json` (or record that no source revision is known).
3. Record the canonical page, preview/repository ref and `checked_at` date. Distinguish a draft
   preview from a release. If no version is published, use `null`; never infer one from a URL,
   path name or search summary. Keep missing, unknown and explicitly absent separate.
4. Choose exactly one classification:
   - `direct-reuse` — suitable without healthcare changes.
   - `healthcare-profile` — same block, added constraints or profiles.
   - `extension` — the upstream block lacks a required healthcare capability.
   - `healthcare-native` — an existing healthcare standard is the primary specification.
   - `cross-cutting` — applies across blocks, not itself deployable.
   - `research` — insufficient evidence.
5. Check for an existing OCC requirement/journey. Do not add a duplicate requirement. Do not put
   a GovStack id in `derived_from`; that field is only for WHO/ITU Appendix C rows.
6. For a candidate mapping, write a row in `data/govstack-mappings.json`, not a new requirement.
   State `relationship` (`candidate-match`, `partial-coverage`, `occ-addition` or `unresolved`),
   `upstream_level`, `occ_obligation`, `conditions`, `rationale`, reviewer state and a separately
   recorded `test_outcome`. A blank upstream id gets an explicit provisional working label, source
   file and line, not a made-up id.
7. For a profile or extension, name the upstream requirement or state why none exists. Record the
   source disagreements and the unsupported/unknown requirements explicitly.
8. List related blocks and WHO DPI-H components. Follow the block classification separately from
   any mapping relationship.
9. Record the evidence status and remaining questions; leave unsupported judgments pending.

### Worked workflow: author a healthcare profile

1. Confirm why the generic block is insufficient for a healthcare journey stage. If it is enough,
   do not create a profile.
2. Write `docs/profiles/<name>.md` from `docs/profiles/README.md`: healthcare need, source
   revision, who is who, what the upstream covers, added constraints, security and privacy,
   upstream-or-local boundary and evidence limits.
3. Name the core and extension concepts separately. Record extension dependencies and every
   conditional requirement; do not apply another block's module layout blindly.
4. Map each added check to an existing OCC requirement and, separately, to an upstream wording or
   an explicit gap. Use provisional labels for blank upstream ids.
5. Link the profile from `docs/profiles/README.md` and set the block's `profile_document`; link
   back to the block. If the block is a research candidate, say so and do not inflate its count.
6. Add only the smallest deterministic example or simulation. Label synthetic inputs, fixed time,
   expected results and actual observations. Say what is not validated.
7. Leave accessibility, clinical, wallet, document-service or trust-network validation pending
   unless someone actually performed it.

## Expected output

A block record update, mapping row or profile note with classification, source record key, dates,
scope, evidence status and unresolved gaps.

## Evidence limits

- A capability name or module locator is an outcome label, not proof of implementation.
- A draft preview does not establish a released version, maturity, licence or endorsement.
- A GOVStack requirement's level is not an OCC obligation or a test result.
- No conformance or equivalence is implied by a candidate match.

## Reviewer must decide

- A new or changed block classification, a new upstream relationship, or accepting a mapping.
- Whether a missing requirement is an OCC addition, an unresolved gap or an upstream request.
- Any claim of equivalence, maturity, conformance or healthcare readiness.
