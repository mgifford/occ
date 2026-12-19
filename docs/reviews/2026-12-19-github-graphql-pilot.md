# GitHub GraphQL snapshot pilot

Date: 2026-12-19. Pilot merged in PR #146; this note records the end-to-end verification on main.

The pilot adds an opt-in `--graphql` path to `tools/health_snapshot.py`, modelled on the one-query GitHub snapshot in `mgifford/dpg-dpi-govstack-map` PR #59. It uses one POST for repository metadata, latest commit, the ten most recent releases and their asset download totals, and root/`.github` file names. It leaves contributor statistics, participation/active weeks, issue samples and pull-request review samples on REST.

## Tested

- Unit tests cover normalization, GraphQL error-path field fallback, a missing `.github` directory (measured empty, not failure), query contents, one-request caching and fallback after a failed query.
- A bounded live query against `apache/kafka` on 2026-12-19 returned one request with measured repository metadata, latest commit, releases and both file listings. The live repository name was `apache/kafka`; stars were 34,511 at the time; the latest commit was 2026-12-19T08:34:48Z. The live `releases?per_page=10` REST result was zero and the GraphQL release value was zero, so they agreed.
- A token-backed end-to-end `collect()` comparison for `apache/kafka` on 2026-12-19 completed: REST used 21 requests and `--graphql` used 17. Both produced score 80, band `strong`, no metric differences and identical observation states (11 measured). The 16 REST calls remaining are contributors, community profile, commits, participation, contributor statistics, pull requests and 10 pull reviews; one GraphQL request replaced five REST calls (metadata, latest commit, releases, root contents and .github contents). No snapshot file was changed by this comparison.
- A second token-backed comparison for `archie` on 2026-12-19 covered a small repository with GitHub issue sampling: REST used 32 requests and `--graphql` used 28. Both produced score 56, band `moderate`, no metric differences and identical observation states; the issue sample was measured with 10 issues sampled. The constant saving of four requests is metadata, latest commit, releases, root contents and .github contents (five calls to one GraphQL POST).
- Verification also found a pre-existing bug in the REST pending-statistics path: `from datetime import time` shadowed the `time` module, so a GitHub 202 response crashed on `time.sleep`. The import is now aliased and a regression test exercises the retry. This affected the REST client independently of GraphQL.

## Next

The large `apache/kafka` record (external tracker) and small `archie` record (GitHub issue sampling, 10 sampled) both passed with unchanged metrics and states, saving four requests each. A third, broader sample would still be useful before enabling GraphQL by default. Keep the opt-in flag for now. The pilot does not change the committed `data/software-health.json` yet.
