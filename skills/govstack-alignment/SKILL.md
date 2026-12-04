---
name: govstack-alignment
description: Decide whether a healthcare capability should directly reuse a GovStack block, profile it, extend it, or use a healthcare-native standard. Use for mapping, classification and provenance questions.
---

# GovStack alignment

## Procedure

1. State the capability in one sentence, without naming a product.
2. Find the closest GovStack block and its authoritative page.
3. Record the page URL, published variant paths and a `checked_at` date. If no version is published,
   write `null`; do not infer one from a path name.
4. Choose exactly one classification:
   - `direct-reuse` — suitable without healthcare changes.
   - `healthcare-profile` — same block, added constraints or profiles.
   - `extension` — the upstream block lacks a required healthcare capability.
   - `healthcare-native` — an existing healthcare standard is the primary specification.
   - `cross-cutting` — applies across blocks, not itself deployable.
   - `research` — insufficient evidence.
5. For a profile or extension, name the upstream requirement or state why none exists.
6. List related blocks and WHO DPI-H components.
7. Record evidence status and remaining questions.

## Guardrails

- Do not copy GovStack text; link to it.
- Do not claim a block is "GovStack compliant".
- Do not create a new specification for a configuration difference.
- Do not treat similarly named capabilities as interoperable.

## Outputs

A block record update or a mapping note with classification, sources, dates and gaps.

## References

- `docs/upstream/govstack-provenance.md`
- `docs/upstream/corpus-map.md`
- `data/blocks.json`
- `schemas/block.schema.json`
