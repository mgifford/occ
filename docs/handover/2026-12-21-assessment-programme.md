# Handover: neutral assessment states and the first LHR test kit

Date: 2026-12-21. Status: in review on branch `assessment/evaluation-programme`, based on
`origin/main` at `b917b278`. PR: [#172](https://github.com/mgifford/occ/pull/172). Work was done in
the isolated worktree `/private/tmp/occ-assessment-programme`; the original checkout was left on
its OpiCalc branch.

## What changed

- Removed the blanket limitation "OCC conformance has not been evaluated." from the 76 software
  records that carried it. A generated assessment status on every software card now says whether
  OCC has a requirement-level assessment recorded or only work still to do. It also names the
  assessment route and queue position. The status is neutral; it is not a finding about the
  project.
- Added `data/assessment-triage.json`: one route for all 82 software records, with a reason and
  queue. The 2026-12-21 snapshot has 38 requirement-test, 34 component-test, 5 document-review and
  5 "OCC requirements first" records. Six records are in the first wave, 71 queued and 5 waiting
  on an OCC requirement. Triage is a draft plan, not an assessment result.
- Added the triage schema and validation: every software record has exactly one route; a
  requirement-test route requires a block with an OCC requirement; a requirements-gap route does
  not have one; first-wave records equal the six records with assessment plans; the old blanket
  sentence cannot return. The consolidated catalogue includes the triage.
- Added the paired CaboLabs EHRServer plan for OCC-LHR-R001 and referenced the shared `occ-lhr-r001`
  kit from both LHR plans. The six assessment records remain `proposed-test` / `not-tested`.
- Added the [assessment programme](../assurance/assessment-programme.md) and
  [OCC-LHR-R001 test kit method](../assurance/occ-lhr-r001-test-kit.md). The kit has a synthetic
  flat composition, protocol manifest, standard-library runner, tests and runbook under
  [`demo/lhr-assessment`](../../demo/lhr-assessment/README.md).
- Executed the first bounded kit against local EHRbase 2.39.0 on 2026-12-21. The report at
  [`demo/lhr-assessment/evidence/ehrbase-run.json`](../../demo/lhr-assessment/evidence/ehrbase-run.json)
  records 11 passing checks: store, read back content, VERSION audit present, correction creates
  version 2, both versions retrievable, audit retained. This is a local automated run, not
  independent verification and not an accepted assessment result. CaboLabs EHRServer has not been
  run yet.
- Updated the assurance page with the programme and route counts, linked the run from the
  assessment section, and adjusted site text that previously said no test had been executed.
- Regenerated the HTML, catalogues, APIs, search index and Pagefind files.
- Reviewed the substantive content-preservation comparison (456 additions, 196 modifications,
  1 relocation and 308 removals; no anchors removed) and promoted the new approved baseline
  `occ-preservation-2026-12-21-assessment-programme`. The comparison and accepted decision are
  archived at `docs/content-design/preservation-comparisons/assessment-programme-2026-12-21.*`;
  the prior baseline remains in `preservation-baselines/`.
- Re-pinned the 52 knowledge evaluation snapshot fields to 2026-12-21 in
  `tests/knowledge/eval.json` and updated the refresh note in `docs/mcp/README.md`.

## Verification

- `python3 tools/build.py` — completed; knowledge index 433 documents, 5270 relationships, no
  orphaned references.
- `python3 tools/validate_catalogue.py` — passed: 30 blocks, 12 WHO components, 82 software,
  6 assessments.
- `/private/tmp/occ-assessment-venv/bin/python tools/validate_schemas.py` — passed: 228 records
  across 23 schemas.
- `python3 tools/check.py` — passed: 32 pages, 30 Pagefind pages, no broken local targets.
- `python3 tools/build_site_search.py` with a writable temporary npm cache — rebuilt Pagefind 1.4.0
  for 30 indexed pages and wrote 30 source hashes.
- LHR runner: local EHRbase 2.39.0 run passed 11 checks. The `--dry-run` plan verifies the fixture
  and template SHA-256 digests. The Docker containers and disposable volumes were removed with
  `docker compose down -v` after the run.
- `python3 -m unittest discover -s tests/evidence -p 'test_*.py'` — 291 tests passed.
- `node tests/knowledge/eval_test.mjs` — 25 health, 17 governance, 10 research cases and
  82 health records passed after the snapshot re-pin; `discovery_test.mjs` — 82 cards;
  `search_test.mjs` — 18 cases; `transition_planner_test.mjs` — passed.
- `node workers/occ-mcp/test.mjs`, `node tests/mcp/parity_test.mjs` and
  `node tools/mcp_card.mjs --check` — passed (22 tools, 20 resources, 56 tool calls).
- `python3 tools/content_inventory.py` after baseline promotion — comparison is empty.
- Not run: browser accessibility/usability suite, live deployment check, CaboLabs EHRServer run,
  or independent human review of the assessment programme and triage.

## Outstanding

- Human review of the assessment triage and of the local LHR run is required. The run is not
  independent verification, a product-wide conformance result or clinical safety evidence.
- Run the same LHR kit against CaboLabs EHRServer (an adapter and pinned environment need to be
  added) and then repeat in a second repository product before any substitution claim.
- Complete the four other starter tests; add shared kits for the next block cohorts. Five
  requirement-free blocks need reviewed OCC requirements first.
- The assessment record schema still records `proposed-test` / `not-tested` for both LHR plans.
  Promotion to a result requires a reviewed evidence record rather than editing the plan silently.

## Lessons learned

Recorded in [December 2026 lessons](../lessons/2026-12.md#software-assessment-states-and-the-first-lhr-kit-2026-12-21):
an assessment gap is not a project limitation; route every record before asking for one kind of
conformance; keep local test runs scoped and unaccepted; read audit from the openEHR VERSION
wrapper; and pin reusable fixtures by digest.

## Related records

- [Assessment programme](../assurance/assessment-programme.md)
- [OCC-LHR-R001 test kit](../assurance/occ-lhr-r001-test-kit.md)
- [Local LHR kit run](../../demo/lhr-assessment/evidence/ehrbase-run.json)
- [Assessment starter review](../reviews/assessment-starter-review.md)
- [December 2026 lessons](../lessons/2026-12.md)
- [Software catalogue](../../software.html)
