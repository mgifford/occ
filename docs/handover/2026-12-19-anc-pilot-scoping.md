# Handover: ANC logical-model pilot scoping

Date: 2026-12-19. Scope: the source check before the bounded ANC logical-model to openEHR template
experiment proposed in issue #139. Status: in review. PR: [#148](https://github.com/mgifford/occ/pull/148).

## What changed

- Adds [the ANC scoping note](../reviews/2026-12-19-anc-logical-model-scoping.md). It records what the
  WHO SMART Guidelines publication table, the `smart-anc` FHIR IG, the WHO/ITU DPI-H Draft V1.0 folio,
  WHO SMART Base and the openEHR CKM mirror actually provide.
- Records that the DPI-H folio describes the LIMR as a component requirement set; it does not link to a
  WHO-hosted LIMR instance or an ANC logical-model catalogue. No ANC `LogicalModel` definition was found
  in the checked `smart-anc` FSH input, which is a FHIR IG of Observation profiles, Questionnaires, Plan
  Definitions, Libraries and value sets.
- Names a candidate first slice only: the ANC blood-pressure pair (`anc-b8-de17`, `anc-b8-de19`) and the
  `openEHR-EHR-OBSERVATION.blood_pressure.v2` archetype. No mapping, template, AQL query or test was
  created.
- Adds one line to `README.md` pointing to the scoping note.
- Does not change the requirements, WHO alignment, review register, gaps, generated HTML/API output or
  the decision in ADR 0010. The earlier 2026-12-19 requirements-provenance decision (PR #147) stands.

## Verification

- `python3 tools/build.py` twice: byte-identical generated output.
- `python3 tools/check.py`: 32 pages checked, 30 unique capabilities, 33 linked gaps; all local targets
  resolve.
- `python3 tools/validate_catalogue.py`: passed (30 blocks, 12 WHO components, 80 software, 5
  assessments).
- `python3 -m unittest discover -s tests/evidence -p 'test_*.py'`: 179 tests passed.
- `node workers/occ-mcp/test.mjs`, `node tests/mcp/parity_test.mjs`,
  `node tests/knowledge/search_test.mjs` and `node tests/knowledge/eval_test.mjs`: passed.
- Not run: the accessibility suite. This change adds a Markdown note and no HTML, API or interaction
  output. No DAK workbook was downloaded or read; the legacy `apps.who.int` XLSX links returned a DSpace
  application shell.

## Outstanding

- Retrieve the ANC DAK spreadsheets through a working IRIS/WHO route; record edition, retrieval date,
  digest and licence, and read the core data dictionary rows and one indicator row.
- Confirm the blood-pressure slice with a clinician or terminology reviewer. It is a candidate, not
  agreed scope.
- Build one candidate openEHR template from pinned CKM archetype revisions and write the versioned
  mapping artefact with declared loss and gaps.
- Run one small AQL query on EHRbase with synthetic compositions if the environment is available; record
  the server and template versions and limitations.
- No FHIR validation, clinical review or terminology review has been performed.
- The named-reviewer gap for the WHO/ITU DPI-H Appendix C crosswalk and the six coverage decisions
  remains: 63 rows `not-reviewed`, six decisions `proposed`, 25 rows unmapped, nine components
  unreviewed.

## Lessons learned

The durable lessons are recorded in [docs/lessons/2026-12.md](../lessons/2026-12.md#anc-pilot-scoping-and-upstream-availability-2026-12-19). In short:

- A reference-architecture component is not a published repository; check whether the artefact exists
  before planning to use it.
- Check the artefact type before naming a next step: the ANC SMART Guidelines repository is a FHIR IG of
  Observation profiles and clinical reasoning resources, with no logical-model definitions in the
  checked input.
- A source check belongs before a technical spike; record what could not be retrieved rather than
  mapping against a profile and calling it a logical model.

## Related records

- [ANC logical-model pilot scoping](../reviews/2026-12-19-anc-logical-model-scoping.md)
- [ADR 0010: requirements provenance](../adr/0010-requirements-provenance.md)
- [Requirements provenance handover](2026-12-19-requirements-provenance.md)
- [Issue #139](https://github.com/mgifford/occ/issues/139)
- [December 2026 lessons](../lessons/2026-12.md)
