# Handover: software maturity, ecosystem discovery and incremental clinical data adoption

Date: 2026-12-15. Branch: `feat/software-maturity-discovery`. Review PR:
[#131](https://github.com/mgifford/occ/pull/131) (open; MCP, accessibility and AccessLint checks pass).
Status: **review only — not merged, not published and not deployed**. No snapshot collection workflow,
Pages deployment or Worker deployment was launched for this work; the upstream ITS-SQL experiment ran
locally in a temporary environment only.

## 1. What changed and why

This pass extends Open Care Commons from a software catalogue with health signals into an evidence-based
discovery surface for software maturity, organizations, relationships and data-first clinical data
adoption. It keeps Community Health v1 and the v2 draft intact and keeps maturity, health, lifecycle,
operational adoption and clinical assurance as separate evidence dimensions. There is no composite
maturity score.

Headline outcomes:

- A documented 5-stage maturity pathway and separate lifecycle states (`docs/software/maturity-pathway.md`).
- Canonical organization records, role semantics and an ecosystem-concentration review.
- Five new software records and a reassessment of FerroEHR, all with pinned evidence and explicit limits:
  `openehrtool-v2`, `hl7apy`, `flatehr`, `ferrobridge`, `ferroterm`; `ferroehr` updated;
  `openehr-on-sql` refreshed. The catalogue moves from 71 to 76 records. Existing IDs are preserved.
- Organization and relationship graph edges (with reverse edges), an organization page, organization
  API and MCP resource.
- Software discovery controls: combined facets, grouping, compact/detailed views, shareable URL state,
  Back/Forward, empty states, alias-aware search, labelled related software and a comparison view with a
  shareable URL.
- A bounded upstream ITS-SQL execution, expanded research notes, adoption/procurement guidance updates
  and the final handover (this file).

## 2. Maturity pathway and lifecycle

`docs/software/maturity-pathway.md` (methodology 1.0) defines:

- Stages: `individual-experimentation`, `organizational-experimentation`,
  `developing-shared-software`, `established-production-software`,
  `sustainable-shared-infrastructure`.
- Assessment statuses: `not-assessed`, `insufficient-evidence`, `provisional`, `reviewed`, `stale`.
- Lifecycle: `active`, `maintenance-mode`, `dormant`, `discontinued`, `archived`, `superseded`, `unknown`.
- Separate evidence dimensions (licensing, maintainership, contribution/participation, releases/support,
  operational/deployment evidence, interoperability/conformance, assurance/security/accessibility,
  ecosystem concentration) rather than a single score.
- Stage 5 requires unrestricted open-source licensing. Source-available software can be recorded at up to
  stage 4 and cannot reach stage 5.
- Stage 5 is not inferred from stage 4; stage 3 distinguishes projects **inviting** participation from
  those with **demonstrated** independent participation.
- Low commit frequency is not by itself proof of abandonment; low stars/commits do not establish low
  maturity, and high Community Health does not establish high maturity or governance authority.
- Every assessment here is `provisional`; none is owner-`reviewed`. No `reviewed` maturity record or
  organization profile was created.

## 3. Community Health and v2 observations

- Community Health v1 is unchanged. The v2 preview and methodology remain unchanged and are still
  labelled preview. Both now cover 76 records because the five new records were added to the same
  health/technical snapshots (collected 2026-12-15); no formula or weight was changed.
- Maturity, lifecycle and organization roles are recorded in separate fields from health bands; the
  software cards still render the health panel and maturity information separately.
- Activity is not governance authority: a high-activity repository does not become a governor or
  maintainer; contribution counts do not confer authority. Organization roles (originator, maintainer,
  governor, sponsor, funder, copyright-holder, participant, distributor) are recorded only where
  evidence supports them.
- No employer or individual affiliation was inferred from names or email domains. GitHub organization
  ownership is recorded as an institutional role, with limits; contributor lists are treated as
  signals, not verified staffing.

## 4. Data model, organization IDs and relationship semantics

- `schemas/organization.schema.json` (new): document with `schema_version`, `status`, `checked_at` and
  `items`; each item has a stable ID, name, kind, description, evidence URLs with observation dates,
  limitations and a review block. `data/organizations.json` contains four records: `medblocks`, `crs4`,
  `ferrohealth`, `cadasto`.
- `schemas/software.schema.json` (extended): `aliases`, `maturity`, `lifecycle`, `organizations`,
  `related_software`; existing fields retained. `data/software.json` remains a list.
- Stable IDs: existing software IDs preserved; new IDs are `openehrtool-v2`, `hl7apy`, `flatehr`,
  `ferrobridge`, `ferroterm`. Organization IDs are lowercase slugs.
- Organization roles are enumerated; every organization is referenced by at least one software record
  and every role reference must resolve (validator + tests).
- `related_software` relationships are labelled with a type (`candidate-alternative-to`, `integrates-with`,
  `tested-with`, `depends-on`, `shares-capability-with`, `transforms-to`, `derived-from`, `supersedes`,
  `complements`, `shares-standard`) and a `basis`: `explicit` (documented upstream) or `inferred` (OCC
  inference, never a verified substitute). The UI prints the basis and the graph keeps it.
- Reverse edges were added to `tools/knowledge.py` for organization roles, standards, capabilities,
  languages/frameworks, migration patterns and explicit related-software links. Tests assert reverse
  edges exist for the new relationship families.
- Validation: `tools/validate_catalogue.py` enforces organization references and roles, maturity and
  lifecycle enums, stage-5 licensing prerequisites, reviewed-status consistency, non-empty aliases,
  related-software targets, and required rationale/limitations/evidence for provisional assessments.
  `tools/validate_schemas.py` validates organizations against the new schema (175 records across 14
  schemas). Negative tests live in `tests/evidence/test_maturity.py`.

## 5. Software records added or changed

| Record | Change | Maturity (provisional) | Lifecycle | Licence finding |
| --- | --- | --- | --- | --- |
| `openehrtool-v2` | new | organizational-experimentation | active | GPL-3.0-only (inferred from LICENSE; no "or later") |
| `hl7apy` | new | developing-shared-software | active | MIT |
| `flatehr` | new | organizational-experimentation | dormant | GPL-3.0-only, explicit |
| `ferrobridge` | new | organizational-experimentation | active | BUSL-1.1 server; 10 library crates MIT/Apache-2.0 after 2026-12-12 |
| `ferroterm` | new | organizational-experimentation | active | BUSL-1.1 server; 10 reader crates MIT/Apache-2.0; content licensed separately |
| `ferroehr` | reassessed | organizational-experimentation | active | BUSL-1.1, Licensor Cadasto B.V.; non-commercial production grant; four-year conversion to Apache-2.0; 11 `openehr-*` crates MIT OR Apache-2.0 |
| `openehr-on-sql` | refreshed | organizational-experimentation | active | Apache-2.0 implementation; specification docs CC BY-ND 3.0; BMM copies retain upstream licence |

- Five records have no prior Community Health/technical entry; both snapshots were refreshed for them
  (76 of 76 health, 76 technical with 71 measured/partial) and DPG/OHS statuses were regenerated.
- FerroEHR's assessment is deliberately conservative: releases, governance and contribution documents
  exist, but independent participation/review is not demonstrated (one named maintainer, bus-factor-one
  statements, AI-assisted development disclosed, self-tested conformance with the same owner's
  instrument). Reviewers may revisit this boundary; the rationale is in the record and
  `docs/research/ferroehr-reassessment.md`.
- FerroFED and Veredictum are **research references only**, not software records. FerroFED is a 0.0.26
  implementation of an openEHR Federation Tier working-group proposal; Veredictum is a separate
  repository/licence but shares the same owner and is not independent assurance.
- Existing Medblocks records gained organization references; existing maturity was not invented for
  them. Where no assessment exists, the UI and search show "Not assessed" or omit maturity; groups show
  "Not assessed". `medblocks-ui` governance now names Medblocks.

## 6. Discovery, catalogue and comparison behaviour

- The software page now has: search; maturity, organization, licence, kind and language filters;
  grouping (organization, language, maturity, capability, standard); detailed/compact view; clear-all;
  counts; and an "advanced" disclosure with lifecycle, health band, role, DPG, OHS, standard, block,
  capability and technology filters.
- Facets combine with **AND across facets**; one value per facet (including search terms). Multi-valued
  record fields (organizations, standards, blocks, capabilities, languages, technologies) match when
  the selected value is one of the record's recorded values. Filter tags inside software cards apply
  the corresponding facet. Grouping uses the **first recorded value** for multi-valued fields; this is
  stated in the status line when grouping is active.
- Search box: matches the visible card text plus aliases (`data-aliases`), so `ITS-SQL` or `ehrsql`
  finds `openehr-on-sql` even though the alias is not displayed. The shared search index additionally
  indexes aliases, organizations, standards, languages, frameworks, maturity, lifecycle, blocks and
  migration patterns.
- URL state: filters/query/group/view/compare are serialized with stable parameter names
  (`maturity`, `organization`, `licence`, `kind`, `language`, `group`, `view`, `q`, `compare`, plus
  advanced filters). Filter changes use `pushState`; typing uses `replaceState`; Back/Forward restore
  the UI. Copying the URL restores the same filtered/grouped/compared view. Comparison needs at least
  two and at most four records; the compare matrix is built from embedded data and the comparison
  section is hidden until two records are selected.
- Empty state names what happened and where unknown values can be found; counts report shown/total.
  Unknown values are selectable ("Not assessed", "Unknown", "Not scored").
- Related-software labels show the relationship and its basis (for example "integrates with
  (explicit)", "candidate alternative to (inferred)"); reverse labels are rendered from the same data.
- No JS remains the baseline: filters are server-rendered controls inside a hidden-by-default form that
  is revealed only when the enhancement initializes; cards remain readable and discoverable without JS.
  The site remains static and dependency-free.

## 7. Organizations and ecosystem concentration

- New `organizations.html` lists Medblocks, CRS4, FerroHEALTH and Cadasto B.V. with kind, description,
  evidence, limitations, roles observed across catalogue records, and links to each organization's
  software. A concentration table summarises the records per organization.
- `docs/reviews/ecosystem-concentration.md` records: Medblocks (70 public repos, 12 OCC records,
  founder-led/small core, 40/70 repos without detected licences, shared `medblocks-ui` dependency);
  CRS4 (public research centre, 3 records, individually concentrated projects, no shared release
  infrastructure); FerroHEALTH (one public member, one named maintainer/bus factor one across products,
  shared BUSL-1.1 licensor, shared crates and self-test instrument); shared upstreams and
  cross-organisation links; unknowns.
- Cadasto B.V. is recorded as copyright-holder/licensor for Ferro products, not as technical maintainer.
- Organization profiles remain `pending` review; no claim is made that an org profile is endorsed.

## 8. ITS-SQL, ODCS/Data Contract CLI and the bounded experiment

- `docs/research/openehr-on-sql.md` was extended with the 2026-12-15 verification update: default-branch
  HEAD `e8b2ebe` (a later push was a docs branch), no formal openEHR adoption (no SQL component in
  openEHR's components; SEC/Jira status unknown), ODCS v3.2.0 and Data Contract CLI 1.2.12 context,
  licensing boundaries, clinical-fidelity limits (one-way projection; missing FEEDER_AUDIT, versioning,
  contributions, audit and access control; patient composer unsupported; `is_queryable`/`is_modifiable`
  constants; defaults `en`/`US`/`other care 238`; ledger keyed on composition id; template evolution
  not prescribed; some constructs cannot compile) and the experiment result.
- **Upstream experiment** (`demo/its-sql-experiment/README.md`): at pinned commit `e8b2ebe` the upstream
  `ehrsql` 0.1.0 compiled the upstream Blood Pressure template into a 3-table ODCS v3.2.0 contract;
  DuckDB 1.5.6 validation passed 88/88 checks; a deliberately invalid `position` failed 87/88 with the
  named rule; dry-run export built one composition with observed defaults and no `feeder_audit`.
  Environment: Python 3.14.5, Data Contract CLI 1.2.12, DuckDB 1.5.6, temporary venv. This is separate
  from `demo/migration/` (hand-authored contract; not an ITS-SQL reproduction).
- **Blockers**: PostgreSQL not exercised; no live CDR commit (`--cdr`) attempted; Docker unreachable and
  no isolated EHRbase/FerroEHR environment; changed-source-row, concurrency and template-evolution
  behaviour untested; clinical fidelity and accessibility not assessed.
- **Comparative repository behaviour** (EHRbase vs FerroEHR via openEHRTool-v2): source review identified
  operations FerroEHR does not expose (contribution update, bulk template delete, admin directory delete,
  XML contributions) which openEHRTool-v2 reports as explicit errors. No live comparison run was done;
  it remains an open experiment. This is documented as a blocker, not a result.

## 9. Adoption, procurement, gaps and research questions

- Adoption page (data-first section) now names three deployment contexts (application-owned database,
  application edge, analytical data lake), the benefit of clinical modelling before a CDR decision, and
  the cautions that a projection is not a CDR and validation/export is not lossless migration.
- `docs/procurement/guidance.md` gained a procurement-posture table (experimental evaluation, limited
  pilot, production procurement, long-term shared infrastructure) tied to maturity evidence, plus
  warnings: source-available is not open source, self-tests are not independent assurance, one
  maintainer is a concentration risk, AI-assisted development is disclosed but not disqualifying,
  ecosystem concentration, and data-first validation is not a CDR.
- Records connect to the existing gap register and research questions (G02, G03, G07, G11, RQ01–RQ04,
  Strangler Fig and data-first patterns). No new gap register entries were added; Ferro/ITS-SQL evidence
  is linked from the research notes and records. Existing `data/transitions.json` and planner rules
  were not changed in this pass.

## 10. Accessibility (WCAG 2.2 AA)

- `tests/a11y.mjs` ran all 29 sitemap pages plus a new **software discovery interaction** scenario against
  the locally built site (`BASE_URL=http://127.0.0.1:8137`).
- Result: `29 pages · 0 with failures · axe-core 4.14.1`; every page 0 axe violations in closed,
  expanded and dark-mode states, reflow at 320px ok, skip link and focus visibility ok; software
  catalogue 76/76 health panels; discovery scenario ok (combined facets 6→2, compact view, Back/Forward,
  clear-all 76, alias search, compare rows 14 with 0 axe violations, empty state, compare clear).
- Compare table has a caption and row/column headers; CSS includes a forced-colors border rule and
  compact/detailed layout keeps 320px reflow. Manual screen-reader/assistive-technology testing and a
  VPAT/ACR were **not** performed; automated checks do not replace manual testing. No accessibility
  claim is made for third-party software.

## 11. API and MCP

- `api/organizations.json` is generated from `data/organizations.json`; OpenAPI includes
  `/api/organizations.json`; `api/search-index.json` includes the organizations collection and new
  software fields.
- MCP: the shared contract stays at `occ-knowledge` 0.4.0 with **20 tools, 17 resources, 37 parity calls**.
  Added resource `occ://organizations`. Search `kind` now accepts `organizations`. The `search` tool
  keeps its required `query` and gains an optional `filters` object (AND-combined keys: organization,
  language, standard, block, maturity, lifecycle, capability), implemented in the shared search engine.
- Discovery card regenerated (`.well-known/mcp.json` passes `--check`); `api/tools.json` regenerated;
  `docs/mcp/contract.md` and README resource counts updated. Worker smoke test and local/remote parity
  pass.

## 12. Tests added/updated and commands

Run on 2026-12-15 after the final build:

```text
python3 tools/build.py                         Knowledge: 226 documents, 3009 relationships, 0 orphaned references
python3 tools/check.py                         30 pages checked; ... All local targets resolve.
python3 tools/validate_catalogue.py            Catalogue valid: 30 blocks, 12 WHO components, 76 software records, 5 assessments.
/tmp/occvenv/bin/python tools/validate_schemas.py   Schema validation passed: 175 records across 14 schemas.
python3 -m unittest discover -s tests/evidence -p 'test_*.py'   Ran 118 tests ... OK
node workers/occ-mcp/test.mjs                  MCP smoke test passed: 20 tools, ...
node tools/mcp_card.mjs --check                Discovery card matches the tool contract.
node tests/mcp/parity_test.mjs                 MCP parity passed: 20 tools, 17 resources, 37 tool calls, 8 check groups.
node tests/knowledge/search_test.mjs           18 cases, 6 baselines, 6 boolean, 2 negative queries passed.
node tests/knowledge/discovery_test.mjs        Software discovery passed: 76 cards, 18 controls, 4 organizations.
node tests/knowledge/eval_test.mjs             Layered evaluation: 25 health cases, 14 research records, 76 health records ...
node tests/knowledge/transition_planner_test.mjs  Transition planner passed: 8 patterns, 24 rules.
node tests/agent/shim_test.mjs                 Evaluation shim: 8 tools work, 3 known-bad arguments fail as documented.
BASE_URL=http://127.0.0.1:8137 node tests/a11y.mjs  29 pages, 0 with failures; software discovery ok.
```

Added/updated tests: `tests/evidence/test_maturity.py` (new negative/positive maturity validator cases
and published-data invariants), `tests/evidence/test_contracts.py` (organization/reference integrity,
no automatic review, source-available stage-5 ban, reverse edges), `tests/evidence/test_repository_inventory.py`
(software count derived from catalogue), `tests/knowledge/search_test.mjs` (required discovery queries and
filters), `tests/knowledge/discovery_test.mjs` (new generated-markup contract), `tests/a11y.mjs`
(discovery interactions), `workers/occ-mcp/test.mjs` (organizations resource and search filters),
`tests/mcp/parity_test.mjs` (17 resources). `tests/knowledge/eval.json` updated one deliberate ranking
expectation: `snomed-licensing` max rank 3 → 4 because the new terminology-server records legitimately
rank above the conceptual block; the note is recorded in the case.

## 13. Reviewable increments and publication status

The branch is committed in logical increments (docs/research; canonical data and validation; knowledge,
search, API and MCP; discovery UI, generated pages, accessibility and CI). **Review PR #131 is open**
(mergeable; MCP tests, accessibility suite and AccessLint pass). **Nothing has been merged, published or
deployed.** PR CI (MCP tests and accessibility suite) runs as part of the review process;
no snapshot workflow, deployment workflow or live check was dispatched. The PR should be reviewed,
then merged by the maintainer under the established process; Pages/Worker updates follow only after
that approval.

## 14. Known limitations and follow-ups

- Existing Medblocks and other older records without a maturity assessment remain `not-assessed`;
  classifying the remaining 64 records was out of scope. The software page shows "Not assessed" and
  groups accordingly; no maturity was inferred from health or repository activity.
- `openfhir`'s organization/governance and open-source-versus-enterprise framing were noted by the
  ecosystem review but are not changed in this pass; treat as a follow-up.
- FerroFED is not a software record; the 0.x Federation Tier proposal needs a future record if adoption
  evidence appears. Veredictum is not an independent assurance body.
- FerroEHR maturity is recorded as organizational-experimentation; a reviewer may argue for
  developing-shared-software based on its release history. The basis for the conservative choice is
  documented in the record and research note.
- No independent production deployments, independent conformance reproduction, clinical assurance or
  security assessment were verified for any newly added record; all remain pending review.
- Comparative live repository testing (EHRbase/FerroEHR through openEHRTool-v2), PostgreSQL ITS-SQL
  validation and live CDR commits were not performed; see blockers above.
- `data/organizations.json` is marked draft and all organization/software review records remain
  `pending`; no owner review is implied.
- External links were not rechecked by the scheduled link-check workflow; local targets are checked by
  `tools/check.py`.
- Server-rendered filtering without JavaScript is not interactive; the no-JS experience remains the full
  catalogue, grouping/compact/compare are enhancements.
- MCP filters match indexed text fields with AND semantics; they are not a substitute for SQL-style
  structured filtering or for the web facets, and an unmatched value returns no results rather than an
  error. Documentation of this limit is in the search tool description.
- Search ranking is deterministic and local; no model was called. The one re-pinned expectation above
  is the only change to an existing evaluation rank.

## 15. Provenance and reproduction

- Upstream commits, branches, release tags, timestamps and source URLs are pinned in each software record,
  the research notes and `local/research/` notes (local working material, not committed).
- FerroHEALTH evidence: LICENSE, MAINTAINERS.md, CODEOWNERS, AI_STATEMENT.md and the product sites at the
  dates in `docs/research/ferroehr-reassessment.md` and `docs/reviews/ecosystem-concentration.md`.
- ITS-SQL experiment: commit `e8b2ebe54057d3ba489d8111f4248ff0312c8f4a`; commands, versions and results in
  `demo/its-sql-experiment/README.md`. The temporary venv and clone are outside the repository and not
  required to read the evidence.
- Snapshots: health and technical snapshots were refreshed for the five new records on 2026-12-15; DPG and
  OHS statuses regenerated; all generated API/HTML files are rebuilt by `tools/build.py`.

## 16. What needs human review

1. Owner review of the four organization profiles and their role/evidence claims.
2. Owner review of the seven changed/added software records, especially FerroEHR's licence wording,
   maturity boundary and conformance claims; the five new records remain pending review.
3. OpenEHR community/standards question: whether ITS-SQL has been submitted to or adopted by openEHR
   (unknown, not assumed); the design and limits of the data-first adoption guidance.
4. Whether the procurement-posture table and ecosystem-concentration review fit OCC's editorial voice
   and whether any gap/transition entries should be added.
5. Accessibility: automated checks pass, but manual screen-reader/keyboard testing and an owner
   accessibility statement are still needed before claiming WCAG 2.2 AA conformance.
6. Merge/deploy decision and scheduling of snapshots/Pages/Worker after review.
