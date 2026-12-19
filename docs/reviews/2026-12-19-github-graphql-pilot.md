# GitHub GraphQL snapshot pilot

Date: 2026-12-19. Pilot merged in PR #146; end-to-end verification and the issue-sample extension followed.

The opt-in `--graphql` path in `tools/health_snapshot.py` uses one POST for repository metadata, latest commit, the ten most recent releases and their asset download totals, root/`.github` file names, and OCC's 10-issue response sample. Contributor statistics, participation/active weeks and pull-request review sampling stay on REST.

## Issue-sample parity

OCC's REST issue sampling reads a mixed updated-desc page of 20 issues and pull requests, filters out PRs, then takes 10 issues. GitHub's GraphQL `issues` connection excludes PRs, so the query also reads the 20 most recently updated pull requests and merges them by `updatedAt` before applying the same page, filter and sample logic. The sample preserves author/bot exclusion, first non-author non-bot comment timing, closure rate, caps and `window_start`.

## Tested

- Unit tests cover normalization, per-field GraphQL error fallback, a missing `.github` directory (measured empty, not failure), query contents, one-request caching, failed-query fallback, issue rule parity, PR-aware page merging and issue-field error fallback.
- Live token-backed end-to-end `collect()` comparisons on 2026-12-19, each REST and `--graphql` on the same software record:

| Record | REST requests | `--graphql` requests | Score (both) | Metric diffs | State diffs |
|---|---:|---:|---:|---:|---:|
| `apache/kafka` | 21 | 17 | 80 | 0 | 0 |
| `archie` | 32 | 17 | 56 | 0 | 0 |
| `ohdsi-data-quality-dashboard` | 32 | 17 | 58 | 0 | 0 |

- For `archie` and `ohdsi-data-quality-dashboard`, the issue-sample values also matched exactly, including response medians, counts and caps. `apache/kafka` uses an external issue tracker, so it does not call issue sampling.
- A direct live check for `archie` showed REST issue sampling in 11 requests and GraphQL issue sampling in the same single snapshot POST, with identical metric values.
- The constant baseline saving is four requests (metadata, latest commit, releases, root contents and `.github` contents: five REST calls replaced by one GraphQL POST). Issue sampling adds the list and comment calls it replaces; the two issue-sampling records each saved 15 requests in total.

## Earlier finding

Verification of the first pilot exposed a pre-existing REST bug: `from datetime import time` shadowed the `time` module, so a GitHub 202 response crashed on `time.sleep`. Fixed in PR #149 with a regression test; the pending retry now uses the clock.

## Next

The opt-in flag still has to be exercised in the scheduled snapshot workflow. One repository from each tested category (large/external tracker, small with issue sampling, issue-heavy) passed. Before making `--graphql` the CLI default, run the monthly snapshot with it via reviewed PR and check `github_requests` and the resulting health diff. This pilot does not change the Community Health method or scoring weights.
