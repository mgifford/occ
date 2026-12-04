---
name: software-evaluation
description: Verify and record a software implementation for the OCC catalogue without overclaiming licensing, sustainability, accessibility or conformance. Use when adding or reviewing a software record.
---

# Software evaluation

## Procedure

1. Identify the actual artefact type: deployable implementation, partial implementation, application,
   SDK, library, adapter, reference implementation, content, test tool or specification resource.
2. Verify the upstream repository and the licence file for the relevant edition. Record the SPDX
   expression and `verified_at`; classify `open-source`, `open-core`, `source-available`,
   `proprietary` or `unknown`.
3. Check maintenance signals: archived status, latest release, recent activity. Do not infer quality
   from popularity.
4. Record supported standards and versions; separate documented support from tested support.
5. Map the software to blocks with a role and coverage. Coverage is not assessment evidence.
6. Choose the evidence tier (see `conformance-evidence`) and record limitations.
7. Update `data/software.json`, then run `tools/build.py` and `tools/check.py`.

## Guardrails

- An open-source licence is not evidence of sustainability, accessibility, security or clinical fitness.
- A repository badge is not a licence verification.
- Do not classify mixed editions as simply open source.
- Do not treat catalogue inclusion as conformance.

## References

- `docs/data-format.md`
- `schemas/software.schema.json`
- `data/software.json`
- `docs/upstream/corpus-map.md`
