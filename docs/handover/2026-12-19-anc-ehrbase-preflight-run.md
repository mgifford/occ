# Handover: ANC EHRbase preflight execution and fixes

Date: 2026-12-19. Scope: the executed EHRbase 2.39.0 preflight for the ANC blood-pressure pilot.
Status: in review. PR: [#153](https://github.com/mgifford/occ/pull/153).

## What changed

- Executed the preflight against `ehrbase/ehrbase:2.39.0` and
  `ehrbase/ehrbase-v2-postgres:16.2` from `demo/ehrbase-dhis2/compose.yaml` on a clean database.
  The committed evidence is [`demo/anc-pilot/evidence/ehrbase-run.json`](../../demo/anc-pilot/evidence/ehrbase-run.json).
- Fixed the derived OPT: the composition-root term text is now `occ-anc-blood-pressure.v0.1.0`, so
  the EHRbase web-template `tree.id` (the flat-path prefix) matches the registered template ID. New
  template SHA-256:
  `a711ccafb22669be580cdec8f2bcbc318db19d00bf224b772057cbb28c03975f`.
- Fixed [`tools/anc_ehrbase_check.py`](../../tools/anc_ehrbase_check.py):
  - flat composition POSTs use `application/openehr.wt.flat.schema+json` and the
    `?templateId=<id>` query parameter;
  - connection resets while EHRbase starts are retried (previously only `URLError` was caught);
  - the web-template `tree.id` is read and compared with the template ID;
  - failed compositions record a response excerpt; UID extraction handles any `/_uid` flat key;
  - the template-delete 405 is recorded without aborting.
- Fixed [`demo/anc-pilot/indicator-ind7.aql`](../../demo/anc-pilot/indicator-ind7.aql): removed the
  `IS NOT NULL` predicates that EHRbase 2.39.0's AQL parser rejects; the query counts distinct EHRs
  with a blood-pressure observation.
- Updated the preflight README, demo README, root README and third-party notice to the executed
  state; added one test for the flat-composition templateId path.
- No requirements, WHO alignment, review register, gaps or generated HTML/API output changed.

## Run result

Executed 2026-12-19 19:34:36Z to 19:34:38Z (UTC), clean database after `docker compose down -v`:

- template upload: 201; web-template `tree.id` = `occ-anc-blood-pressure.v0.1.0` matches the template ID;
- 6 EHRs created (201); 5 flat compositions created (201) for the five valid-measurement contacts;
- row query: 5 rows, 3 distinct EHRs (HTTP 200);
- draft ANC.IND.7 numerator AQL: count 3 (HTTP 200);
- evidence: `"status": "executed-preflight"`, `"passed": true`.

The first live attempts failed and produced the fixes above:

1. Sending flat JSON as `application/json` was parsed as canonical JSON, giving the misleading
   "Composition missing mandatory attribute: name". The flat media type is required.
2. Without `?templateId=`, a flat composition POST returned 500 `Template null not found`.
3. The flat-path prefix is the web-template `tree.id`, not necessarily `<template_id>`; the
   composition-root term text had to be renamed too.
4. `IS NOT NULL` is not accepted by EHRbase 2.39.0's AQL parser.
5. `DELETE /definition/template/adl1.4/{id}` returned 405; a clean `down -v` is the reliable reset.

## Verification

- Live EHRbase 2.39.0 run as above; evidence file committed.
- `python3 -m unittest discover -s tests/evidence -p 'test_*.py'`: 200 tests passed.
- `python3 tools/build.py` twice: deterministic; 432 knowledge documents, 5,380 relationships, 0
  orphaned references.
- `python3 tools/check.py`: 32 pages checked, 30 unique capabilities, 33 linked gaps; all local
  targets resolve.
- `python3 tools/validate_catalogue.py`: passed (30 blocks, 12 WHO components, 81 software, 5
  assessments).
- `python3 tools/validate_schemas.py` with `jsonschema`: 225 records across 22 schemas passed.
- `node workers/occ-mcp/test.mjs`, `node tests/mcp/parity_test.mjs`,
  `node tests/knowledge/search_test.mjs` and `node tests/knowledge/eval_test.mjs`: passed.
- Not run: accessibility suite (no HTML/API change), openEHR tooling validation of the derived OPT
  beyond the EHRbase upload, FHIR/terminology validation and clinical review.

## Outstanding

- This is a preflight, not the ANC-specific template: it uses a trimmed MIT vital-signs OPT, emits
  initial readings only (not repeats) and does not model ANC.B8.DE22–DE26, encounter/pregnancy
  context, LOINC bindings or the cohort denominator.
- The preflight expects 3 distinct EHRs with blood pressure; the synthetic ANC.IND.7 numerator after
  the closed-record computation is 2. The difference is recorded in the evidence `notes`.
- Build a real ANC-specific OPT with openEHR tooling and rerun the preflight against it; settle the
  five open model questions in the demo README with a clinician/terminology reviewer.
- The named-reviewer gap for the WHO/ITU DPI-H Appendix C crosswalk is unchanged: 63 rows
  `not-reviewed`, six decisions `proposed`, 25 rows unmapped, nine components unreviewed.
- The local Docker containers were stopped after the run; the disposable data was left in the
  `docker compose down -v` step.

## Lessons learned

The durable lessons are recorded in [docs/lessons/2026-12.md](../lessons/2026-12.md#anc-ehrbase-preflight-execution-2026-12-19). In short:

- EHRbase 2.39 flat JSON needs its own media type and `?templateId=`; generic JSON errors are
  misleading.
- The flat-path prefix is the web-template `tree.id`, which can come from term text rather than
  `<template_id>`.
- AQL grammar support is version-specific: `IS NOT NULL` failed on 2.39.0; test queries against the
  engine rather than assuming.
- A failed first run is useful when the evidence keeps the response excerpts; fix the payload, reset
  the disposable DB and rerun for clean evidence.

## Related records

- [EHRbase startup-wait fix](2026-12-19-anc-ehrbase-startup-wait.md)
- [ANC EHRbase preflight README](../../demo/anc-pilot/ehrbase/README.md)
- [EHRbase preflight evidence](../../demo/anc-pilot/evidence/ehrbase-run.json)
- [EHRbase preflight staging handover](2026-12-19-anc-ehrbase-preflight-staging.md)
- [ANC blood-pressure pilot handover](2026-12-19-anc-blood-pressure-pilot.md)
- [ANC pilot demo](../../demo/anc-pilot/README.md)
- [ADR 0010: requirements provenance](../adr/0010-requirements-provenance.md)
- [Issue #139](https://github.com/mgifford/occ/issues/139)
- [December 2026 lessons](../lessons/2026-12.md)
