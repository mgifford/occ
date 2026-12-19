# GitHub GraphQL snapshot pilot

Date: 2026-12-19. Branch: `feat/github-graphql-pilot`.

The pilot adds an opt-in `--graphql` path to `tools/health_snapshot.py`, modelled on the one-query GitHub snapshot in `mgifford/dpg-dpi-govstack-map` PR #59. It uses one POST for repository metadata, latest commit, the ten most recent releases and their asset download totals, and root/`.github` file names. It leaves contributor statistics, participation/active weeks, issue samples and pull-request review samples on REST.

## Tested

- Unit tests cover normalization, GraphQL error-path field fallback, a missing `.github` directory (measured empty, not failure), query contents, one-request caching and fallback after a failed query.
- A bounded live query against `apache/kafka` on 2026-12-19 returned one request with measured repository metadata, latest commit, releases and both file listings. The live repository name was `apache/kafka`; stars were 34,511 at the time; the latest commit was 2026-12-19T08:34:48Z. The live `releases?per_page=10` REST result was zero and the GraphQL release value was zero, so they agreed.
- The attempted full REST-versus-GraphQL `collect()` comparison was stopped after more than 300 seconds while waiting on GitHub's contributor statistics/participation path. It produced no saved data and no snapshot file was changed. The pilot therefore has not yet measured a full request-count reduction on an end-to-end repository run.

## Next

Run `health_snapshot.py --graphql --software <id>` in a token-backed environment and compare the resulting `github_requests` and observations with a REST run. Keep the opt-in flag until that comparison passes. The pilot does not change the committed `data/software-health.json` yet.
