# Handover: HAPI FHIR exchange kit and OCC-EXCHANGE-R001 pass

Date: 2026-12-21. Status: in review on branch `assessment/hapi-fhir-exchange-kit`, based on
`origin/main` at `7bb3570b` (PR #174 merged). PR: [#175](https://github.com/mgifford/occ/pull/175).
Work is in the isolated worktree `/private/tmp/occ-assessment-hapi`.

## What changed

- Added [`tools/exchange_assessment.py`](../../tools/exchange_assessment.py), a standard-library
  HAPI FHIR R4 test kit for OCC-EXCHANGE-R001. It validates and submits a valid transaction
  Bundle, validates a nearly identical invalid Bundle, confirms the invalid Transaction was
  rejected and its Observation was not persisted, and records the result.
- Added [`demo/exchange-assessment`](../../demo/exchange-assessment/README.md): protocol, HL7 R4
  blood-pressure profile copy with SHA-256, valid and invalid synthetic transaction Bundles, the
  HAPI FHIR 9.0.0 run report and mapping limitations. The Observation maps the same synthetic
  blood-pressure values (118/76 mm[Hg]) used by the LHR kit.
- Ran with HAPI FHIR 9.0.0 (image `hapiproject/hapi:v9.0.0-1`, record digest in the report) and
  request validation enabled. All 14 checks passed:
  - valid `$validate`: HTTP 200, 0 errors, 6 LOINC-code-system warnings;
  - valid transaction: HTTP 200, two `201 Created` responses; read-back has 118/76 and declares
    `http://hl7.org/fhir/StructureDefinition/bp` in `meta.profile`;
  - invalid `$validate`: HTTP 422 with one error at `Observation.effective[x]` from
    `...bp|4.0.1`, plus the Observation's `Bundle.entry[1]` expression;
  - invalid transaction: HTTP 422; GET of its Observation: 404;
  - five mapping limitations and the rejected resource are recorded in the report.
- Recorded `starter-hapi-fhir-exchange` as a scoped automated API-test **pass** for
  OCC-EXCHANGE-R001 at HAPI FHIR 9.0.0, with `assessor_independence: none`, date, artifacts,
  limitations and `kit_id: occ-exchange-r001`. The other three first-wave tests remain
  `proposed-test` / `not-tested`.
- Updated the site summary count to 2 pass, 1 partial, 3 not tested and added the exchange kit link
  to assessment cards. Updated the programme, data-format, README and knowledge summaries.
- Added [the exchange kit method](../assurance/occ-exchange-r001-test-kit.md), tests, the
  [lesson](../lessons/2026-12.md#validate-both-acceptance-and-rejection-paths-2026-12-21) and this
  handover. Regenerated HTML, APIs and Pagefind.
- Corrected an unintended anchor move during review: an early "HL7" in the new limitation text
  consumed the glossary's first-use expansion in an existing consent heading. The limitation text
  now says "R4 blood pressure profile", restoring the public anchor.

## Verification

- `python3 tools/build.py`, `python3 tools/validate_catalogue.py`, `python3 tools/check.py` — pass.
- Schema validation — 228 records across 23 schemas.
- `python3 -m unittest discover -s tests/evidence -p 'test_*.py'` — 305 tests passed.
- Node knowledge evaluation, discovery, search, planner, MCP worker/parity and server card — pass.
- HAPI FHIR 9.0.0 local run — 14/14 checks passed. The local container was removed after the run.
- Preservation baseline `occ-preservation-2026-12-21-hapi-fhir-exchange` was promoted after review. The
  one subsequent generated `pagefind/pagefind-entry.json` delta is covered by the accepted decision
  `hapi-fhir-exchange-pagefind-2026-12-21`; no source content is unreviewed.
- Not run: independent reproduction, other three first-wave tests, browser accessibility suite,
  live deployment check. No upstream contact was made.

## Outstanding

- Human review of the HAPI FHIR pass. It is an automated local result, not independent verification
  or product-wide conformance.
- The remaining first-wave proposals are Snowstorm (licensed terminology), OpenCR (source/licence
  clarification) and X-Road (multi-party environment).
- Broaden the exchange kit to another implementation and re-run independently before a substitution
  claim.

## Lessons learned

Recorded in [December 2026 lessons](../lessons/2026-12.md#validate-both-acceptance-and-rejection-paths-2026-12-21):
validate both acceptance and rejection, check the reported path and non-persistence, disclose
terminology warnings and profile limits, and watch glossary first-use effects on public anchors.

## Related records

- [OCC-EXCHANGE-R001 test kit](../assurance/occ-exchange-r001-test-kit.md)
- [Exchange run report](../../demo/exchange-assessment/evidence/hapi-run.json)
- [Assessment programme](../assurance/assessment-programme.md)
- [CaboLabs LHR finding](../reviews/2026-12-21-cabolabs-lhr-retrieval.md)
- [Software catalogue](../../software.html)
