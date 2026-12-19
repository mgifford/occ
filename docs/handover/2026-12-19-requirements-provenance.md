# Handover: requirements provenance decision and WHO trace

Date: 2026-12-19. Scope: the decision on issue #139 and the requirement-to-WHO trace. Status: in review. PR: [#147](https://github.com/mgifford/occ/pull/147).

## What changed

- Adds [ADR 0010](../adr/0010-requirements-provenance.md): OCC adopts source-agnostic, patient-first requirements provenance (options B and C from issue #139) rather than a WHO requirements baseline. Patient journeys stay the baseline; WHO/ITU DPI-H, SMART Guidelines DAKs and logical models, national requirements and other authoritative sources are candidate upstream sources; `source.kind` stays `occ` for OCC-authored requirements.
- Adds `derived_from` to the six requirements proposed by the first WHO coverage batch (`OCC-LHR-R006`, `OCC-LHR-R007`, `OCC-TERMINOLOGY-R004`, `OCC-TERMINOLOGY-R005`, `OCC-MODELS-R002`, `OCC-MODELS-R003`). Together they trace the 15 WHO/ITU DPI-H Appendix C rows those decisions cover back to the requirement that answers them. The requirements register links each trace row to its WHO review entry and marks it `candidate; not reviewed`.
- Adds `derived_from` to `schemas/requirement.schema.json`, validator checks in `tools/who_dpi_h.py` (known row ids, no duplicates, and a two-way match with the `add-requirement` coverage decision) and two regression tests.
- Documents the field in [docs/data-format.md](../data-format.md#requirements) and updates the [ADR index](../adr/README.md) and [docs map](../README.md).
- Does not change the WHO review register: 63 rows stay `not-reviewed`, six decisions stay `proposed`, 25 rows stay unmapped and nine components stay unreviewed. No requirement source or status changes; all 67 requirements remain `source.kind: "occ"` and `status: "proposed"`.
- Does not run the ANC logical-model experiment. The decision allows it as a bounded candidate experiment; it does not adopt a WHO baseline or logical model.

## Verification

- `python3 tools/build.py` twice: byte-identical generated output; 431 knowledge documents, 5,358 relationships, 0 orphaned references.
- `python3 tools/check.py`: 32 pages checked, 30 unique capabilities, 33 linked gaps, 27 themed SVG assets; all local targets resolve.
- `python3 tools/validate_catalogue.py`: 30 blocks (14 GovStack), 12 WHO components, 80 software records, 5 assessments; passed.
- `python3 tools/validate_schemas.py` (with `jsonschema`): 224 records across 22 schemas passed.
- `python3 -m unittest discover -s tests/evidence -p 'test_*.py'`: 171 tests passed.
- `node workers/occ-mcp/test.mjs`: 22 tools, technical 7 assertions, 5 search hits, related 7 nodes, API search 3, batch 2 replies; passed.
- `node tests/mcp/parity_test.mjs`: 22 tools, 20 resources, 56 tool calls, 8 check groups; local and Worker responses identical.
- `node tests/knowledge/search_test.mjs`: 18 cases, 6 baselines, 6 boolean, 2 negative queries passed.
- `node tests/knowledge/eval_test.mjs`: 25 health, 17 governance and 10 research cases passed.
- `BASE_URL=http://127.0.0.1:8137 node tests/a11y.mjs`: 31 pages, 0 failures, axe-core 4.14.1; the requirements page passes axe, reflow, skip-link and focus checks.
- Not run here: a manual browser or assistive-technology review. This change adds text and links to the existing requirements cards; no interaction type or layout was added.

## Outstanding

- A named reviewer still has to accept, reject, correct or defer the six coverage decisions and review the 63-row Appendix C crosswalk. The trace added here records where the requirements came from; it does not make them reviewed or accepted.
- The 25 still-unmapped Appendix C rows and the nine unreviewed components are unchanged. Do not extend the crosswalk further before a reviewer has checked a slice.
- The next bounded step is one ANC logical-model to openEHR template experiment. Before starting it, verify the current ANC DAK and FHIR IG edition, the logical-model artefact and its licence. The [WHO SMART Guidelines publication table](https://smart.who.int/) lists the ANC DAK as February 2021, while the [smart-anc IG](https://github.com/WorldHealthOrganization/smart-anc/releases) has a v0.3.0 release from July 2025 and recent repository activity. Do not treat the experiment as a baseline or a conformance claim.
- No deployment was run as part of this change. Merging to `main` publishes the regenerated site and Worker through the normal workflows.

## Lessons learned

The durable lessons are recorded in [docs/lessons/2026-12.md](../lessons/2026-12.md#requirements-provenance-and-who-alignment-2026-12-19). In short:

- A crosswalk is not a baseline; keep a candidate upstream comparison in a dated review register instead of changing requirement sources.
- A provenance link needs both directions: record the trace on the requirement itself and validate it as a set against the coverage decision.
- Do not promote a draft upstream document to the normative baseline; patient journeys and OCC-specific obligations stay primary.
- A coverage count is not conformance; describe an unreviewed crosswalk as a proposal, not alignment or evidence.

## Related records

- [ADR 0010](../adr/0010-requirements-provenance.md)
- [Issue #139](https://github.com/mgifford/occ/issues/139)
- [WHO DPI-H handoff review](../reviews/2026-12-18-who-dpi-h-handoff-review.md)
- [December 2026 lessons](../lessons/2026-12.md)
- [Requirements register](../../requirements.html)
