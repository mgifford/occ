# Handover: ANC blood-pressure candidate mapping and synthetic check

Date: 2026-12-19. Scope: the bounded ANC logical-model to openEHR experiment from issue #139 and
ADR 0010. Status: in review. PR: [#151](https://github.com/mgifford/occ/pull/151).

## What changed

- Added [`demo/anc-pilot/`](../../demo/anc-pilot/README.md):
  - `mapping.json` — a versioned candidate mapping from four ANC DAK blood-pressure rows to
    `openEHR-EHR-OBSERVATION.blood_pressure.v2` (CKM mirror revision 2.0.17), with source workbook
    handles, SHA-256 digests, LOINC/SNOMED codes, validation conditions, indicator definitions and
    unresolved elements.
  - `template-contract.json` — a hand-authored, illustrative data contract. It is not an openEHR
    operational template and was not validated with openEHR tooling.
  - `fixtures/synthetic-cases.json` — six fictional women and eight contacts covering valid readings,
    a repeat reading, not measured, out of range, still open and missing data.
  - `indicator-ind7.aql` — a draft numerator query shape, not executed or syntax-checked.
  - `evidence/report.json` and `evidence/illustrative-compositions.json` — output of
    `tools/anc_pilot.py`.
- Added `tools/anc_pilot.py`: standard-library validation of the candidate mapping and a deterministic
  synthetic check of DAK range rules, repeat readings, not-taken handling, handling of missing data and
  the reporting-period denominator. It exports illustrative openEHR-shaped compositions.
- Added `tests/evidence/test_anc_pilot.py`: 12 regression tests, including committed-evidence parity,
  determinism, rejection cases and non-claims.
- Added the ANC DAK workbooks as sources only (not redistributed): retrieved through the IRIS DSpace
  API on 2026-12-19. The core data dictionary (WHO-SRH-21.1-eng.xlsx) and indicator table
  (WHO-SRH-21.3-eng.xlsx) were read; the decision-support and requirements annexes were not.
- Added an addendum to [the ANC scoping note](../reviews/2026-12-19-anc-logical-model-scoping.md)
  recording that the workbooks were subsequently reachable through the IRIS API.
- Updated `README.md` with the demo entry and the ADR index range.
- Does not change `data/requirements.json`, the WHO/ITU DPI-H alignment, the review register, the gap
  register, generated HTML/API output or any review status.

## Key results

- The DAK links ANC.B8.DE17 (systolic) and ANC.B8.DE19 (diastolic) to ANC.IND.7 and ANC.IND.8, with
  LOINC 8480-6 / 8462-4 and SNOMED CT 271649006 / 271650006. Repeat readings are DE20/DE21. The DAK
  validation condition is 60–260 mmHg for all four rows, transcribed as written and flagged for
  clinical review.
- ANC.B8.DE22 (blood pressure cannot be taken) and DE23–DE26 (reasons) have no mapped openEHR target.
  The DAK says LOINC cannot classify DE22. Without a target, "not measured" cannot be distinguished
  from missing data; this is an open model question.
- **ANC.IND.7's denominator definition and computation disagree** in the indicator table (clients with
  a first contact versus records closed in the reporting period). Both are recorded; the synthetic
  check uses the computation.
- The synthetic check gives 6 women, 8 contacts, 5 valid-measurement contacts, 6 measurement events,
  1 not-measured contact and 2 rejected contacts. Using the computation, 2 of 5 closed women are in
  the numerator: **40.0% synthetic fixture proportion**, not an ANC.IND.7 estimate.
- No EHRbase or other CDR was available (Docker daemon not running), so no composition was imported
  and no AQL was executed. CKM publication status of the archetype revision was not checked.

## Verification

- `python3 tools/anc_pilot.py`: deterministic synthetic check; 6 women, 8 contacts, 5 valid
  measurement contacts, 1 not measured, 2 rejected; 2/5 = 40.0% for the fixture.
- `python3 -m unittest discover -s tests/evidence -p 'test_*.py'`: 192 tests passed, including the 12
  new ANC tests.
- `python3 tools/build.py` twice: deterministic output; 432 knowledge documents, 5,380
  relationships, 0 orphaned references.
- `python3 tools/check.py`: 32 pages checked, 30 unique capabilities, 33 linked gaps; all local
  targets resolve.
- `python3 tools/validate_catalogue.py`: passed (30 blocks, 12 WHO components, 81 software, 5
  assessments).
- `python3 tools/validate_schemas.py` with `jsonschema`: 225 records across 22 schemas passed.
- `node workers/occ-mcp/test.mjs`, `node tests/mcp/parity_test.mjs`,
  `node tests/knowledge/search_test.mjs` and `node tests/knowledge/eval_test.mjs`: passed.
- Not run: the accessibility suite (no HTML, API or interaction output changed), EHRbase/AQL
  execution, openEHR template validation, FHIR validation, terminology-server validation and any
  clinical or terminology review.

## Outstanding

- Resolve the open model questions in the demo README: not-taken representation, 60–260 validation
  for diastolic, LOINC binding in a real template, encounter/pregnancy/cohort context, and whether
  repeat readings affect ANC.IND.7.
- Confirm the blood-pressure slice with a clinician or terminology reviewer. It remains a candidate.
- Generate a real operational template with openEHR tooling and validate it; then import into EHRbase
  when Docker is available and run the draft ANC.IND.7 numerator query on synthetic compositions.
- A named reviewer is still needed for the WHO/ITU DPI-H Appendix C crosswalk and the six coverage
  decisions: 63 rows `not-reviewed`, six decisions `proposed`, 25 rows unmapped, nine components
  unreviewed.
- The DAK is CC BY-NC-SA 3.0 IGO; re-use of any workbook content needs a licence review.

## Lessons learned

The durable lessons are recorded in [docs/lessons/2026-12.md](../lessons/2026-12.md#anc-mapping-and-synthetic-check-2026-12-19). In short:

- Retrieve the actual artefact before declaring it unavailable; the IRIS DSpace API resolved the same
  handles that the legacy links did not.
- Record an indicator's definition and computation separately when they disagree, and state which one
  a calculation uses.
- "Not measured" is not the same as "missing data"; unresolved model decisions must stay visible.
- A synthetic proportion is a fixture check, not a population estimate.
- Do not silently adopt a validation range from a source without flagging it for clinical review.

## Related records

- [ANC pilot demo](../../demo/anc-pilot/README.md)
- [ANC logical-model pilot scoping](../reviews/2026-12-19-anc-logical-model-scoping.md)
- [ADR 0010: requirements provenance](../adr/0010-requirements-provenance.md)
- [Requirements provenance handover](2026-12-19-requirements-provenance.md)
- [Issue #139](https://github.com/mgifford/occ/issues/139)
- [December 2026 lessons](../lessons/2026-12.md)
