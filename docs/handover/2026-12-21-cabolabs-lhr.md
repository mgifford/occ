# Handover: CaboLabs EHRServer LHR adapter and first partial result

Date: 2026-12-21. Status: in review on branch `assessment/cabolabs-first-wave`, based on
`origin/main` at `1a04c2e7` (PR #172 merged). PR: [#174](https://github.com/mgifford/occ/pull/174).
Work is in the isolated worktree `/private/tmp/occ-assessment-cabolabs`.

## What changed

- Added [`tools/lhr_assessment_cabolabs.py`](../../tools/lhr_assessment_cabolabs.py), a
  standard-library CaboLabs v1 REST adapter for the shared OCC-LHR-R001 kit. It authenticates,
  verifies the OPT, creates a synthetic EHR, commits version 1, reads it back, submits a correction
  as version 2, and tests the version list, contribution history and documented read endpoint.
- Added the same synthetic content as openEHR canonical JSON and a CaboLabs namespace-adjusted OPT
  copy. The only OPT change is one added `xmlns:xs` declaration required by CaboLabs's XSD
  validator. Both digests are in `demo/lhr-assessment/protocol.json`.
- Clean local run on CaboLabs EHRServer 2.3 from source commit
  `ca4088c6e78fb458346e1591b542f79532690400` with Grails 3.3.10 on Java 8 and a disposable MySQL 8
  database. Report: [`demo/lhr-assessment/evidence/cabolabs-run.json`](../../demo/lhr-assessment/evidence/cabolabs-run.json).
  It passed 13 of 14 checks and recorded one finding: after version 2 was accepted, GET
  `/rest/v1/compositions/{composition_uid}` still returned version 1 (systolic 118). The composition
  list reported version 2 as latest and contributions listed both UIDs. The local database and
  version files confirm both versions exist; see
  [`cabolabs-storage-check.json`](../../demo/lhr-assessment/evidence/cabolabs-storage-check.json).
- Recorded scoped automated API-test results in `data/assessments.json`: EHRbase 2.39.0 **pass**
  (11/11 checks) and CaboLabs 2.3 at `ca4088c6` **partial** (13/14), both with
  `assessor_independence: none` and explicit limits. The four other first-wave tests remain
  `proposed-test` / `not-tested`.
- Updated the assurance page, software cards and relevant copy to show real result labels,
  assessor/date/independence, artifacts and findings while keeping the neutral "not assessed"
  status. Added validation and tests for evidence-backed results; re-pinned the knowledge
  evaluation snapshot to 2026-12-21 after the data refresh.
- Added [`docs/reviews/2026-12-21-cabolabs-lhr-retrieval.md`](../reviews/2026-12-21-cabolabs-lhr-retrieval.md)
  and the [durable lesson](../lessons/2026-12.md#verify-a-correction-through-a-fresh-read-and-the-version-history-2026-12-21).
- Regenerated HTML, APIs, search and Pagefind. The preservation baseline was promoted after review;
  one follow-up `llms.txt` summary correction is covered by the accepted decision
  `cabolabs-lhr-results-doc-summary-2026-12-21` in `preservation-review-decisions.json`.

## Verification

- `python3 tools/build.py`, `python3 tools/validate_catalogue.py`, `python3 tools/check.py` — pass
  after the final regeneration.
- Schema validation via the temporary `jsonschema` venv — all records passed.
- `python3 -m unittest discover -s tests/evidence -p 'test_*.py'` — 298 tests passed.
- Node knowledge evaluation, discovery, search, planner, MCP worker, parity and server card — pass.
- CaboLabs adapter: `13` checks pass, `corrected_version_retrievable` fails as described. EHRbase
  report from the previous PR still passes 11/11 and was not changed by this branch.
- Not run: browser accessibility/usability suite, independent reproduction, upstream bug report or
  contact, other first-wave tests.

## Outstanding

- Human review of the CaboLabs partial result and the retrieval finding. Optional: approve an
  upstream issue about the stale composition read; none was filed.
- An independent party should reproduce both LHR runs. The results are non-independent automated
  tests only.
- The absence of a documented version-specific REST route should be investigated along with the
  stale single-composition response before deciding whether to re-run or remediate.
- Four first-wave tests remain proposed: Snowstorm, HAPI FHIR, OpenCR and X-Road.

## Lessons learned

Recorded in [December 2026 lessons](../lessons/2026-12.md#verify-a-correction-through-a-fresh-read-and-the-version-history-2026-12-21):
verify a correction through a fresh read and the version history, record a partial result when one
acceptance check fails, use storage evidence to distinguish a missing record from a lookup problem,
and disclose adapter-specific fixture changes.

## Related records

- [CaboLabs retrieval finding](../reviews/2026-12-21-cabolabs-lhr-retrieval.md)
- [Assessment programme](../assurance/assessment-programme.md)
- [OCC-LHR-R001 test kit](../assurance/occ-lhr-r001-test-kit.md)
- [CaboLabs run report](../../demo/lhr-assessment/evidence/cabolabs-run.json)
- [CaboLabs storage corroboration](../../demo/lhr-assessment/evidence/cabolabs-storage-check.json)
- [Software catalogue](../../software.html)
