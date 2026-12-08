# Community Health and Technical Profile audit

Status: audit complete; evidence-integrity work is stage 1. 2026-12-08.

## Scope

This audit covers the current Community Health collector, software catalogue generator, knowledge graph,
MCP services, schemas, browser tests and snapshot workflow. Apache Kafka is the first regression fixture
because it exposes several failure modes at once: a large Apache project, an external release channel, an
external issue tracker, multiple repositories and a high public profile.

The audit does not change scores. The legacy score is kept under an explicit methodology version while
the evidence layer is repaired.

## Current implementation

- `tools/health_snapshot.py` reads GitHub repository metadata, contributors, the latest commit, the
  community profile, root and `.github` files, and the latest ten GitHub releases. It writes
  `data/software-health.json`.
- `tools/build.py` renders the Community Health panel and the health table from that file.
- `tools/validate_catalogue.py` checks score arithmetic, coverage arithmetic and accessibility state.
- `tools/validate_schemas.py` validates the published records against `schemas/*.json`.
- `tools/check_live.py` checks that the deployed Worker matches the static API.
- `tools/knowledge.py` indexes software into the knowledge bundle; `workers/occ-mcp` and
  `tools/occ_mcp.py` expose it read-only.
- `.github/workflows/snapshot.yml` refreshes health, DPG and OHS data monthly and opens a review PR.

## Confirmed defects and evidence risks

### Repository identity

`repo_from()` uses a regular expression over the first repository URL. It does not validate scheme,
credentials, ports, owner/name syntax, query strings, fragments, subpaths or renamed repositories. A
non-GitHub repository is treated as if there were no public source repository, which is a false negative.
A record with several repositories is reduced to the first one without any role, fork or mirror analysis.

### Failure handling

`get()` returns `(None, headers)` for every exception and HTTP error. Callers cannot distinguish a 404
from a 403, a 429, a timeout, a 202 pending computation or a transport failure.

`root_names()` returns `[]` when the contents API fails. `project_files()` therefore reports that
`ACCESSIBILITY.md` and `SECURITY.md` are absent when the repository was not inspected at all. That
converts a collection failure into a measured negative. The same pattern affects documentation detection.

### Scoring and coverage

Unknown repository facts currently score zero in `score_parts()`. The four explicitly unmeasured signals
are excluded, but an unreadable code of conduct or failed release query still lowers the score. A verified
zero and a verified `False` are valid measurements; an unknown is not.

Release downloads count assets on the latest ten GitHub releases only. Apache Kafka distributes through
Apache mirrors and its download page, so a GitHub download count of zero is not adoption evidence for
Kafka. Stars and forks are adoption context, not maintenance evidence.

Release cadence, issue closure, first response time, contributor concentration and contributor absence
are not measured at all. The panel names them as unmeasured, which is better than inventing zero, but the
catalogue cannot yet answer the questions the project asks about responsiveness and resilience.

### Refresh and retention

The monthly workflow runs the collector without `--resume`. The collector refuses to write when scores
would fall, but a successful refresh of one record can still replace a previous successful observation
with a newer failure before the write guard sees it. There is no per-observation history, freshness state
or last-attempt record.

### Multi-repository and grouped records

Only the first repository is inspected. OHS Foundation records that group several tools are explicitly
unscored, but there is no repository-level evidence or component table. Specification resources and
terminology datasets use the same collector as executable software.

### Technical profile

Languages, manifests, SBOMs, deployment descriptors and technical dependencies are not collected.
There is no `data/software-technical.json`, no technology identifiers and no filters by language or
framework.

### Anchors

The software card article has `id="apache-kafka"`, while the generated heading permalink is
`#apache-kafka-2` because the heading slug collides with the article ID. Inbound links use the article
ID. The suffix is an artefact of `add_h3_permalinks()` and should not be a public canonical anchor.

### Apache Kafka specifics

- The canonical source is `https://github.com/apache/kafka`.
- Kafka's project governance, downloads and release process are documented at `kafka.apache.org`.
- Kafka's issue tracker and contribution workflow are Apache-run; GitHub Issues is not the only source.
- Kafka is an event-streaming substrate. It does not implement openEHR, FHIR profiles, consent,
  clinical terminology or clinical semantics.
- Using Kafka for healthcare events requires additional authorization, encryption, retention, schema
  governance, replay handling and audit controls.
- A complete Kafka assessment needs release evidence from Apache channels, not only GitHub releases.

## Stage plan

### Stage 1 — audit and evidence foundation

- Add reusable repository identity parsing, observation states and merge rules.
- Add fixture-driven tests, including Apache Kafka and the HTTP states that currently collapse.
- Fix the generated heading-anchor suffix without changing article IDs.
- Record the audit and the legacy methodology boundary.

### Stage 1 delivered (2026-12-08)

- `tools/evidence/` now provides repository identity parsing, the observation
  model, HTTP state classification, a GitHub adapter, merge rules and a small
  conditional cache.
- `tests/evidence/` has 22 fixture-driven tests, including Apache Kafka, a
  failed root read, a verified missing `.github`, HTTP 202/403/404/429/500,
  retries, conditional cache, verified zero/False, identity invalidation and
  retention of a previous measurement through a failed refresh.
- `health_snapshot.py` now uses the shared parser, records `repository_id`,
  distinguishes unsupported/invalid source URLs, preserves a previous scored
  item when a metadata refresh fails, writes atomically, writes
  `data/software-health-diagnostics.json`, and supports
  `--software apache-kafka` targeted refreshes.
- Card-title heading permalinks now point at the stable `<article>` id. The
  generated `-2` heading id is retained as a legacy target, so existing links
  continue to resolve without becoming the canonical anchor.

Stage 2 has started: the collector now uses the evidence client for repository
metadata, contributors, latest commit, community profile, contents and releases.
Each metric has a named observation with state, observed_at and last_attempt; a
failed metric keeps its previous measured value. Pagination beyond the explicit
release cap, issue/response metrics and the revised methodology remain.

### Stage 2 — health collector reliability

- Replace the collector's ad hoc `get()` with the evidence client.
- Distinguish measured, cached, stale, partial, rate-limited, timeout, pending, not-found,
  permission-denied, unsupported, invalid-url, not-applicable, not-measured and collection-error.
- Preserve previous valid observations through temporary failures.
- Add targeted refresh flags, diagnostics, conditional requests, backoff and atomic writes.
- Keep the legacy score unchanged; publish the evidence alongside it.

### Stage 3 delivered (2026-12-08)

- `tools/repository_inventory.py` builds `data/software-repositories.json` with canonical repository ids,
  documented roles, duplicate membership and OHS component membership.
- The inventory covers 47 software records, 61 repositories and 10 OHS components without averaging
  repository-level activity into a project score.
- `software.html` now renders a “Repositories and components” disclosure for multi-repository and
  grouped records. OHS groups list each component and its repositories; single-repository records keep
  the compact source link.
- Repository and component assessment is explicitly `not-measured`; this is not an accessibility
  assessment, conformance claim or Community Health score.
- `tests/evidence/test_repository_inventory.py` checks identity uniqueness, reference resolution,
  grouped OHS components and multi-repository roles.

### Stage 3 — multi-repository and grouped records

- Inspect every repository with a documented role.
- Aggregate repository-level observations without inventing contributor identities.
- Present OHS groups and specification resources with component-level coverage.

### Stage 4a delivered (2026-12-08)

- Release observations now include a 12-month release count and latest publication date.
- A capped 12-month commit sample records sampled commits, sampled active weeks and a `partial` state.
- External release channels and external issue trackers are explicit observations; Kafka records Apache
  mirrors and Apache Jira as external, not as zero.
- The draft methodology is documented in `docs/software/community-health-methodology-v2.md`; no v2 score
  is published.
- The legacy score is unchanged.

Remaining: issue/PR response sampling, contributor concentration/absence, evidence thresholds and the
shared Atlas methodology agreement.

### Stage 4b delivered (2026-12-08)

- GitHub issue sampling records sample size, unanswered/comment-error counts, response proportion,
  human first-response median and closure proportion.
- Author comments and bot accounts are excluded; external trackers remain `not-measured`.
- HAPI FHIR demonstrates the sample: four recent issues, 50% closure, 25% response proportion and a
  6.53-hour median first human response, with 714 commits and 51 active weeks over 12 months.
- Activity and response values are displayed but are not part of the legacy score.
- No v2 score is published.

### Stage 4c delivered (2026-12-08)

- Contributor statistics record contributors with commits, total commits, top-contributor share and a
  concentration index.
- GitHub 202 "computing" responses are stored as `pending`, not zero. HAPI FHIR now reports 59
  contributors, a 22.8% top-contributor share and 0.087 concentration; Kafka reports 151 contributors,
  5.2% and 0.021.
- Activity and concentration evidence remain outside the legacy score.

Remaining: PR review/acceptance sampling, published v2 thresholds and scoring.

### Stage 4d delivered (2026-12-08)

- PR sampling records reviewed proportion, median first human review time, merge proportion and
  review-collection errors.
- Author and bot reviews are excluded; sample caps are labelled.
- HAPI FHIR: 60% reviewed, 53.27-hour median first review, 40% merged in the sample.
- Apache Kafka: 90% reviewed, 28.71-hour median first review, 20% merged in the sample.
- Contributor concentration statistics remain `pending` for both repositories; pending is not zero.
- No v2 score is published.

### Stage 4 — revised Community Health

- Add the grouped measures, response sampling and CHAOSS-aligned revised methodology.
- Keep DPG/OHS and accessibility assessment outside the score.
- Publish methodology identifiers and evidence thresholds.

### Stage 5 delivered (2026-12-08, first batch)

- `data/software-technical.json` and its schema now exist; all 47 records are present, four explicitly
  `not-measured` and 43 measured/partial.
- GitHub language bytes and percentages, a bounded manifest list, build/deployment signals and documented
  standards are recorded with provenance.
- `api/software-technical.json` and `api/technologies.json` expose the data.
- The software card has a Technical Profile disclosure with an evidence table.
- The catalogue filters by programming language and detected technology, with shareable URL parameters.
- Detection rules are tested; no upstream software is executed or dependency-resolved.

### Stage 5 — Technical Profile

- Add `data/software-technical.json` and its schema.
- Collect languages, manifests, deployment descriptors and SBOMs with deterministic rules.
- Add technology filters, detail views and knowledge relationships.

### Stage 6 partial (2026-12-08)

- The Worker is version 0.3.0 with 19 tools and 15 resources.
- New tools: `get_technical_profile`, `list_technologies`, `find_software_by_technology`,
  `compare_software`, `get_collection_status`.
- New resources: `occ://software-technical`, `occ://technologies`, `occ://collection-status`.
- `api/collection-status.json` reports coverage and the last collection attempt for health, technical and
  repository datasets.
- The legacy local Python MCP server exposes the same technical, technology and collection-status tools.
- Worker tests and the live drift check now require 19 tools and 15 resources.

- Atlas evidence exchange is defined in `docs/software/evidence-exchange.md` and enforced by
  `tools/evidence/atlas.py`: canonical forge identity, structural validation, no overwrite of newer or
  measured local evidence, provenance on accepted values, and diagnostics for rejected observations.
- Nine Atlas import tests cover valid, stale, failed, identity-changed and absent/failed-local cases.
- The published-contract suite checks Technical Profile reconciliation, catalogue/technology membership,
  observation states, 19-tool MCP parity and OpenAPI endpoint coverage.

Remaining: a real Atlas export and a review report comparing shared observations.

### Stage 6 — API, MCP, shared Atlas evidence and fixtures

- Add the technical and collection-status APIs and MCP tools.
- Align observation and technology identifiers with the DPI Ecosystem Atlas.
- Add the remaining fixtures and CI checks.

## Rules for the work

- Do not silently change the legacy score.
- Do not turn a failed collection into a measured negative.
- Do not treat a repository file or technology dependency as conformance.
- Do not treat Apache Kafka as a complete information mediator or clinical record.
- Do not claim tests passed unless they were executed.
