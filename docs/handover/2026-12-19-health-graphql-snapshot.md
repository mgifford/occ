# Handover: health-community GraphQL snapshot and map repairs

Date: 2026-12-19. Scope: the health-community intake, GitHub GraphQL snapshot, OpenMRS candidate, map repository corrections and the first full GraphQL snapshot. Status: merged (PR [#156](https://github.com/mgifford/occ/pull/156)); cleaned up after merge.

## What changed

- **Health-community intake (PR #145):** added the DPI-map health-community review and gap G33.
- **GraphQL snapshot path (PRs #146, #149, #154):** `tools/health_snapshot.py --graphql` reads repository metadata, latest commit, ten releases, root/`.github` files and the 10-issue response sample in one POST. Issue sampling merges the top issue and pull-request pages to preserve the REST sample definition. Per-field fallback remains; contributor stats, participation and PR reviews stay on REST.
- **First full GraphQL snapshot (2026-12-19, this branch):** `python3 tools/health_snapshot.py --graphql --workers 4` wrote all 81 records (78 scored) with `complete: true` and no rate limiting. It issued 1,134 requests. The REST-equivalent estimate is about 1,816 requests: 78 records × 10 base calls + 377 issue list/comment calls + 659 PR list/review calls, counted from measured sample sizes. This is an estimate, not a logged REST run.
- GraphQL supplied the covered observations for all 78 repository records, with no per-field fallback; 75 records have a GraphQL issue sample. Observation states: 931 measured, 6 not-measured, 2 not-found.
- **Score changes in that refresh:** `datashield` 46 → 54, `medplum` 68 → 70, `sovereign-cloud-stack` 49 → 51, `medblocks-sync-service` 24 → 16. `diia-engine`, `fhir-bridge` and `ohs-fhir-foundations` remain unscored, as before. The scoring model is unchanged.
- **CLI wiring fix:** `main()` now declares `global CLIENT`; the first run of `--graphql` through `main()` had silently kept REST and reported zero GraphQL requests. Added `tests/evidence/test_graphql_cli.py`, which runs `main()` with a fake GraphQL client and asserts the recorded request count. GitHub request accounting is now guarded by a lock for concurrent workers.
- **Scheduled workflow:** `.github/workflows/snapshot.yml` now invokes `python3 tools/health_snapshot.py --graphql`. The CLI flag itself remains opt-in.
- **OpenMRS (PRs #150, #154):** pending software record with a `workspace` candidate mapping; health snapshot collected; technical profile now `partial` with Java, Maven, Docker, Docker Compose and GitHub Actions; one source-backed HL7 FHIR R4 standard added from OpenMRS documentation. No conformance or block-fit claim.
- **Map repairs:** PRs #62–#64 corrected Bahmni, OpenSRP and the first processed refresh; PR #65 corrected OpenELIS's upstream repository and licence (MPL-2.0 from its LICENSE), removed the stale OpenSRP client-core repository record and refreshed OpenELIS. PR #66 (in review) recognises `fhircore` as a core application and restores `opensrp/opensrp-server-web` as a secondary repository without letting it take the headline.
- **Snapshot pin:** re-pinned `tests/knowledge/eval.json` and `docs/mcp/README.md` from 2026-12-18 to 2026-12-19 after the refresh.

## Verification

- Full token-backed snapshot: `Wrote 81 of 81 records; 78 checked; complete=True`; `github_requests: 1134`; `rate_limited: false`.
- `python3 tools/build.py`, `tools/check.py`, `tools/validate_catalogue.py`, `tools/validate_schemas.py`: passed (81 software records, 225 schema records).
- `python3 -m unittest discover -s tests/evidence -p 'test_*.py'`: 206 tests passed, including the new CLI wiring test.
- `node tests/knowledge/search_test.mjs`, `tests/knowledge/eval_test.mjs`, `workers/occ-mcp/test.mjs`, `tests/mcp/parity_test.mjs`: passed; evaluation re-pinned to 2026-12-19.
- `BASE_URL=http://127.0.0.1:8139 node tests/a11y.mjs`: 31 pages, 0 failures.
- Map PR #66: `npm run validate:data`, `npm test` (277 tests), `npm run build`, `npm run check`; CI green and mergeable.
- Not tested: a manual screen-reader review; a scheduled GitHub Actions run with `--graphql` (the workflow change has not yet run there). The request-saving comparison is a measured GraphQL count against a shape-based estimate, not a paired full REST run.

## Outstanding

- PR #156 is merged. Its `data/software-health.json` and diagnostics are the first full GraphQL-path snapshot; the four score changes and three unchanged unscored records still need human review.
- The first scheduled snapshot run that uses `--graphql` has not yet run; review its `github_requests`, completeness and fallback or rate-limit state before making the CLI flag the default.
- OpenMRS remains `review.status: pending`: block fit, FHIR resource coverage, accessibility, security and conformance are unverified.
- The next health candidate is **OpenELIS Global**, whose map repository and licence are now corrected; then CommCare, OpenSRP and Bahmni.
- Merge map PR #66 before the next monthly refresh so the role fix and restored server repository are included.
- No change to the Community Health method, weights, block requirements or software review status beyond OpenMRS being pending.

## Cleanup

After PR #156 merged, all nine merged topic branches from this work were removed locally and on origin (PRs #142–#146, #149, #150, #154 and #156): `feat/who-dpi-h-alignment`, `feat/who-dpi-h-adjudication`, `fix/who-attribution`, `research/health-community-intake`, `feat/github-graphql-pilot`, `feat/graphql-e2e-verification`, `feat/openmrs-candidate`, `feat/graphql-issue-sampling` and `chore/graphql-snapshot-wrapup`. Only `main` remains in OCC. Each branch was matched to a merged PR before deletion because squash merges do not make the branch commit an ancestor of `main`.

Map PRs #62–#65 merged; their local branches were removed from the temporary clone. Map PR #66 (role inference and restored OpenSRP server) is still open, so its `fix/core-role-suffix` branch was kept. The temporary map clone at `/tmp/dpg-map-review` was kept only until that PR can be merged. No tracked working-tree files were left behind.

## Lessons learned

The durable lessons are recorded in [docs/lessons/2026-12.md](../lessons/2026-12.md#health-community-graphql-snapshot-and-map-repairs-2026-12-19). In short:

- A one-query replacement must match the REST page semantics, not just field names; merge the issue and pull-request pages before filtering PRs.
- A CLI flag is not wired until the real entry point uses it; test `main()` and assert the request count.
- Measure request savings and state the method; the 1,134 GraphQL requests compare with an estimated 1,816 REST-equivalent calls.
- GraphQL errors can arrive with HTTP 200; fall back per field and keep an absent directory measured empty.
- Verify repository leads and roles from primary sources before trusting their metrics.
- A software record is a bundle: add its health and technical snapshot rows in the same change.
- A squash merge does not make a branch an ancestor of main; verify each branch's merged PR before cleanup.

## Related records

- [GraphQL pilot review](../reviews/2026-12-19-github-graphql-pilot.md)
- [Health-community intake review](../reviews/2026-12-19-health-community-intake.md)
- [Health snapshot method](../software/health-snapshot.md)
- [December 2026 lessons](../lessons/2026-12.md)
- [Map PR #66](https://github.com/mgifford/dpg-dpi-govstack-map/pull/66)
