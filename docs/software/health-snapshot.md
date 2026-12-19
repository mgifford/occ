# Open-source health snapshot

Status: snapshot 2026-12-05; Kafka targeted refresh 2026-12-08; scoring revised 2026-12-07. A scannable heuristic, not a certification or ranking.

## What it is

A Community Health label, inspired by a food nutrition label, for each software record with a public
GitHub repository. It pulls out the community side of a record: contributors, last commit, stars, forks,
`ACCESSIBILITY.md`, `SECURITY.md`, code of conduct, documentation and GitHub release downloads. Licence
and homepage are part of the record itself, so the label neither shows nor scores them. It answers “what
should I look at next?” before reading the full record.

These are facts that are quick to read from GitHub. They are clues, not a verdict: whether a lively
community stands behind a project, with people answering questions, reviewing changes and deciding in the
open, takes reading the project's own channels.

The summary table on the software page is sorted by score without JavaScript. Each sortable column
has a header button with `aria-sort`, and missing values sort last whichever the direction.

The design follows the spirit of CHAOSS community health metrics — activity, community and governance
signals — without claiming CHAOSS conformance. It is deliberately small and reproducible from GitHub
metadata.

## Coverage, provenance and assessment state

The panel now carries a machine-readable `quality` block alongside the score. It records:

- how many of 13 Community Health signals were measured;
- which signals were not measured;
- the source, retrieval date, method and confidence for the repository facts;
- a separate accessibility assessment state: `not-assessed`, `self-declared`,
  `third-party-audited` or `tested`, with no implied conformance when no assessment exists.

Nine repository signals are currently read: contributors, last commit, stars, forks, code of conduct,
security file, accessibility file, documentation and release downloads. Release cadence is read from
GitHub releases only where GitHub is the documented release channel; an external channel is named
`not-measured`, not zero. Issue closure and human first-response time are sampled for records whose
authoritative tracker is GitHub Issues; external trackers are named not-measured. Accessibility
assessment remains unmeasured. When a repository fact cannot be read (for example the community profile is unavailable),
it is named as not measured in the coverage list and shown as `Unknown`.

This follows the useful parts of the DPI Ecosystem Atlas approach: separate activity, community,
sustainability, governance, documentation and accessibility; show evidence coverage; and keep provenance
visible. OCC does not adopt the Atlas composite scores or weights. The existing OCC score remains
unchanged and still includes repository file presence as a weak signal, not an accessibility audit.

An `ACCESSIBILITY.md` file is recorded as an **accessibility file**, not as an accessibility assessment.
A missing file does not demonstrate inaccessibility, and a present file does not demonstrate WCAG
conformance.

## External assessments

GovStack compliance evaluations are recorded in `external_registries`, separately from the health
score and DPG status. They are third-party, dated and scoped; they are not OCC verification or clinical
approval. See `docs/software/govstack-compliance.md`.

## DPG status

A registered Digital Public Good is shown as a separate badge and table column. It is **not folded into
the score**: DPG status is a third-party assessment against the DPG Standard, while the score is a
heuristic over repository metadata. Governments can use the badge as a vetting signal without the score
implying clinical or security approval. See `docs/software/dpg-status.md`.

## Score

The score adds up the signals the label shows, out of 100. The points are the earlier weights with
licence (15), homepage (4) and “not archived” (3) taken out, scaled to 100 and rounded to the nearest 5.
`tools/health_snapshot.py` holds them in `SIGNALS` and writes them into `data/software-health.json`;
the software page builds its method table from that file.

| Signal | Points | Rule |
| --- | --- | --- |
| Contributors | 20 | 10+ = 20, 3–9 = 12, 1–2 = 5 |
| Last commit | 20 | ≤90 days = 20, ≤365 = 12, older = 4, counted from the day the snapshot was taken |
| `ACCESSIBILITY.md` | 15 | Present at the repository root or in `.github/` |
| `SECURITY.md` | 15 | Present at the repository root or in `.github/` |
| Documentation | 10 | `docs/` or `documentation/` directory at the root, or a documentation URL in the record |
| Code of conduct | 5 | GitHub community profile reports one |
| Stars | 5 | 500+ = 5, 50–499 = 3, 5–49 = 1 |
| Forks | 5 | 100+ = 5, 10–99 = 3, 1–9 = 1 |
| GitHub release downloads | 5 | Files attached to the 10 latest releases: 1,000+ = 5, 100–999 = 3, 1–99 = 1 |

Bands: 75–100 **strong**, 50–74 **moderate**, 25–49 **limited**, below 25 **weak**, not scored
**unknown**.

To change the points, edit `SIGNALS` and `score_parts()` together, then run
`python3 tools/health_snapshot.py --rescore`: it recomputes every score from the stored facts without
calling GitHub.

## Archived repositories

An archived GitHub repository is read-only: it accepts no commits, issues or pull requests. Its record is
not scored. The software page lists it under “Archived upstream”, after the main catalogue, with an
“archived” tag, and its label says why it has no score. The record stays visible until a reviewer decides
whether to remove it, in line with the contribution guide's rule against silent removal.

## Records without a single repository

A record that groups several tools, each in its own repository, is not scored: no single repository
speaks for it. The OHS FHIR foundations record groups six Open Health Stack tools kept in eight
repositories (`data/ohs-status.json`, `foundation_tools`); its label says so.

## How values are worded

- **Unknown**: the fact could not be read. It scores zero.
- **Not found**: the file was looked for where the rule says and is not there.
- **No docs folder or link**: no `docs/` or `documentation/` folder at the root and no documentation URL in
  the record. The project may still publish documentation elsewhere; adding its URL to the record fixes
  this.
- **None counted** (GitHub release downloads): no downloads of files attached to the latest GitHub
  releases. Projects that publish through package registries, app stores, mirrors or their own website show
  none, so this is not evidence of low use. From the next snapshot, **No release files** means the latest
  releases have no attached files at all.
- Counts are written out in full (2,702, not 2.7k), so no number hides in a tooltip.

## What it does not measure

- Code quality, security, clinical suitability, conformance or community inclusiveness.
- Bus factor, maintainer concentration, responsiveness or funding.
- Whether documentation is accurate or accessible.
- Projects without a single GitHub repository. On 2026-12-07, 3 of 47 records are not scored: one archived,
  one with no consolidated repository and one that groups several repositories.
- Data completeness: a missing code of conduct or docs link lowers the score even when the project may
  have them elsewhere.

GitHub release downloads count files attached to the latest GitHub releases only; they are not package
installs or real-world use. Where a record declares an authoritative external release channel (for
example Apache Kafka's Apache mirrors), GitHub release cadence is recorded as not-measured, not zero.
Commits over the previous twelve months and active weeks come from GitHub participation statistics
when available, with a capped commit sample as a fallback labelled `partial`. Lifetime contributors are
shown separately. These activity measures are displayed but are not part of the legacy score.
A high score is not an endorsement. A low score is not proof of abandonment; it may be missing metadata.

## Contributor concentration

GitHub's `/stats/contributors` endpoint provides contributor commit totals and weekly activity. The
collector records contributors with commits, total commits, top-contributor share and a concentration
index. A 202 response is `pending`, not zero, and may remain pending until GitHub finishes computing the
statistics. The 12-month window now filters the contributor weeks, so all-time totals are not presented
as current activity. Lifetime reported contributors remain a separate measure.

## Issue and response sampling

For records without an external tracker, the collector samples up to ten recently updated issues over
a 12-month window. It fetches the first page of comments for each issue and reports:

- sampled issues, unanswered issues and comment-collection errors;
- human first-response time (median hours), excluding the issue author's own comments and bot accounts;
- response proportion and lifetime closure within the sample;
- whether the sample or comment page was capped.

The sample is not a complete issue history. A response is not a resolution. Apache Kafka declares
Apache Jira as authoritative, so its GitHub issue sample is not used.

For pull requests the collector samples recently updated PRs in the same window and records the
proportion with a human review, median first-review time, merge proportion and review-collection
errors. Author self-reviews and bot reviews are excluded. A merged PR is not a quality verdict.

## Method

`tools/health_snapshot.py` reads `data/software.json`, parses each repository URL with the shared
identity parser and uses the first supported GitHub repository. It records the canonical
`repository_id`; an unsupported forge or invalid URL is recorded as such, not as “no public source”.
Multi-repository aggregation is a later stage. The collector queries the GitHub API for repository
metadata, contributors (including anonymous), the latest commit, the community profile, root/`.github`
file names and the files attached to the 10 latest releases (their download total and how many there
are). Requests go through the shared evidence client: each metric is a named observation with its
state, observation date, latest attempt, source URL and HTTP status. A failed metric keeps its previous
measured value and records the failure in `last_attempt`; it is not converted to a measured negative.
The collector writes `data/software-health.json` and `data/software-health-diagnostics.json`.
`software-health-diagnostics.json` now reports `github_requests`, the number of requests issued during that
invocation (including retries and conditional requests). This is a rate-limit measurement, not a quality metric.
The site build reads that file only; **no network call happens during the build**.

A previous scored record is retained when a metadata refresh fails, with the failure in `last_attempt`
and a freshness value. Per-metric observations follow the same rule, so a failed contributors or release
request does not erase the previous count. The script writes both files atomically and refuses to
overwrite the snapshot when a repository cannot be read or when the number of scores would fall;
`--allow-partial` is only for a deliberate, reviewed partial snapshot.

Refresh manually and commit the result. A token is optional: without one GitHub allows 60 requests/hour,
which covers roughly 12 records. Use `--limit` only together with `--resume` to pace across sessions; the script stops
cleanly when the limit is reached and keeps previous results. The script refuses to overwrite the
snapshot when a repository cannot be read or when the number of scores would fall; `--allow-partial` is
only for a deliberate, reviewed partial snapshot. Parallel collection defaults to two workers; any
repository still unreadable after the first pass is retried serially once before the snapshot is refused.
Use `--workers 1` for a large batch where secondary rate limits are likely.

```zsh
python3 tools/health_snapshot.py --limit 12 --resume   # repeat until complete
python3 tools/health_snapshot.py --software apache-kafka  # targeted refresh; keeps other records
python3 tools/health_snapshot.py --retry-failed          # only transient failures
python3 tools/health_snapshot.py --refresh-stale         # records older than 45 days
python3 tools/health_snapshot.py --rescore             # recompute scores only, no network
GITHUB_TOKEN=... python3 tools/health_snapshot.py      # or one authenticated run
python3 tools/build.py
python3 tools/validate_catalogue.py
python3 tools/check.py
python3 -m pip install jsonschema   # CI installs this; optional locally
python3 tools/validate_schemas.py
python3 -m unittest discover -s tests/evidence -p 'test_*.py'
```

Record the snapshot date on the software page. Do not present an old snapshot as current.

## CHAOSS alignment

CHAOSS defines metrics across activity, community, diversity, evolution, risk and value. This snapshot
uses a small subset — contributors and commit recency — and adds code of conduct, documentation,
`ACCESSIBILITY.md` and `SECURITY.md` because they affect adoption and governance. It does not implement CHAOSS metrics
formally; a future version should adopt the relevant metric definitions and document deviations.

## GraphQL snapshot path

`python3 tools/health_snapshot.py --graphql` uses one GitHub GraphQL query per repository for repository metadata, the latest commit, the ten most recent releases with asset downloads, the root and `.github` file names, and the 10-issue response sample. Contributor requests, participation and pull-request review samples remain on REST.

The query is enabled only with `GITHUB_TOKEN`; without a token the CLI prints a note and uses REST. If a field has a GraphQL error path, only that field falls back to REST. If the query itself fails, every overridden field falls back. `github_requests` in the diagnostics counts the GraphQL POST plus any REST fallback requests. This is a fetch-layer pilot: it does not change the Community Health method or scoring weights.

On 2026-12-19 token-backed end-to-end `collect()` comparisons for `apache/kafka` (21 REST vs 17 GraphQL-path requests), `archie` (32 vs 17, 10 sampled issues) and `ohdsi-data-quality-dashboard` (32 vs 17, issue-heavy sample) produced the same metrics and observation states. The issue sample also matched value-for-value in the two repos that used it. Keep the CLI option opt-in until the first scheduled-workflow run is reviewed.

The first full token-backed run on 2026-12-19 covered 81 records (78 with a repository) in 1,134 requests. The REST-equivalent shape is about 1,816 requests (estimated from ten base calls per repository plus measured issue-comment and PR-review sample sizes). Three records remain unscored (diia-engine, fhir-bridge, ohs-fhir-foundations), unchanged from the prior snapshot. The scheduled workflow now passes `--graphql`.

## Scheduled refresh

`.github/workflows/snapshot.yml` runs on the first day of each month and can be started manually.
It uses the workflow `GITHUB_TOKEN` (higher rate limit, no personal token), runs the health snapshot with
`--graphql` and then the technical snapshot, rebuilds the site, validates the catalogue and runs the
local checks. If data changed it opens a PR against `main`; it never pushes directly.

The repository must allow GitHub Actions to create pull requests (Settings → Actions → General → Workflow permissions). If that setting is disabled, the job stops after pushing a branch and reports it.

PRs created with the workflow token may not trigger other workflows. The refresh job runs build,
validation and `check.py` itself, but review the diff and run the accessibility suite if the software
page changed. A maintainer can close the PR if the upstream data looks wrong.
