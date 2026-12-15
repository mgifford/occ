# Handover — incremental migration and transition capabilities

Date: 2026-12-15. This report covers the transition-capability extension to Open Care Commons. It
records what was implemented, what was actually verified, what remains unverified and what should
happen next. No changes were merged when it was written, no unsupported production-readiness claims
were made, and no unrelated repositories were modified.

**Merged after this report was written.** The work landed on `main` as PR #123 (merge commit
`9d0f1b3`) on 2026-12-15, with three integration fixes: the planner data embedded in `sandbox.html`
now includes software metadata and the full readiness dimensions so the interactive planner matches
the Python planner and the example plan; the migration evidence no longer embeds the interpreter and
SQLite versions in every record (they remain at report level), so the determinism test is portable;
and the research legend and migration assurance tables carry distinct landmark names on
`assurance.html`. The MCP card now advertises 20 tools and 16 resources, while the live Worker still
serves 19 tools and 15 resources until it is redeployed: `tools/check_live.py` fails until then
(`docs/mcp/deployment-history.md`).

## 1. Executive summary

OCC now has a transition framework integrated into its existing adoption, sandbox, assurance, gaps,
procurement, readiness, software and knowledge surfaces. It includes:

- twelve transition principles extending the existing adoption pathways;
- an explicit **Strangler Fig** section, healthcare example and accessible four-stage SVG;
- a 13-pattern transition library with conditions, risks, accessibility and governance implications,
  rollback, building blocks, candidate software, evidence and when not to use each pattern;
- **data-first modernization** as an additional entry point, with explicit limitations;
- a deterministic **transition planner** in the existing Sandbox, using transparent rules and the
  existing downloadable JSON pattern;
- 13 modular migration procurement packages and 12 migration readiness dimensions in the existing
  frameworks;
- migration research questions linked to existing gap IDs G01–G11;
- 24 new software records and 2 updated records, with dated maintenance, licence and maturity
  evidence, and no vendor dependency;
- an **executed synthetic legacy migration experiment**: 17 synthetic records, all fixture
  expectations met, with 6 accepted, 3 transformed, 3 rejected, 4 quarantined and 1 unsupported;
- migration-specific assurance dimensions and evidence-state separation;
- synchronized knowledge index, API, MCP resource (`occ://transitions`) and tool (`get_transition`);
- tests and accessibility checks, including a 28-page axe/Playwright suite with 0 violations.

The main boundaries are explicit: structural validation is not clinical correctness; the experiment
is synthetic; EHRbase import was blocked by an unavailable Docker daemon; the illustrative contract
and exports are not official openEHR or ODCS conformance; openEHR on SQL is a vendor-maintained
specification under development, not an official openEHR standard; and no manual assistive-technology
or clinical review has been completed.

## 2. Existing capabilities discovered

The repository already contained:

- three adoption starting points and five programme pathways, with a staged coexistence diagram and
  incremental-adoption illustration;
- openEHR as the required clinical information foundation, with FHIR and SNOMED CT as complementary
  standards;
- a substitution planner in the Sandbox with five scenarios and JSON export;
- gap register G01–G22, requirements with stable IDs, research records, assurance evidence tiers and
  assessment records;
- a software catalogue with licensing classification, Community Health labels, Technical Profiles,
  repository inventory, DPG/OHS status and stable anchors;
- existing synthetic handover fixtures, a Docker-based EHRbase demonstrator and terminology
  comparison material;
- an institution readiness/change-plan template and modular procurement guidance;
- a read-only MCP service with a shared tool contract, local/remote parity tests and discovery card;
- static site generation, theme variants, SVG accessibility checks and GitHub Actions validation.

No open issues or pull requests existed on the GitHub API on 2026-12-15. Recent merged work
(#116–#120) covered the MCP contract and evaluation, handover, source integrity and process lessons.

## 3. Changes made

### Canonical data and schemas

- Added [`data/transitions.json`](../../data/transitions.json) with principles, 13 patterns,
  data-first guidance, 7 starting conditions, 24 deterministic planner rules, 11 assurance
  dimensions, 13 procurement packages, 12 readiness dimensions, 12 research questions, openEHR on SQL
  findings, DHCF alignment and migration-asset guidance.
- Added [`schemas/transition.schema.json`](../../schemas/transition.schema.json),
  [`schemas/transition-plan.schema.json`](../../schemas/transition-plan.schema.json) and
  [`schemas/migration-evidence.schema.json`](../../schemas/migration-evidence.schema.json).
- Extended [`schemas/software.schema.json`](../../schemas/software.schema.json) with the optional
  `migration` object and the `educational-reference` kind.
- Extended [`data/gaps.json`](../../data/gaps.json) G01, G02, G03, G04, G05, G06, G07, G09 and G11
  with migration extensions. Existing IDs and fields preserved.
- Added transition continuity scenarios to [`data/journeys.json`](../../data/journeys.json).
- Added 24 software records and updated `medblocks-ui` and `openfhir` in
  [`data/software.json`](../../data/software.json). Recomputed block `software_ids` in
  [`data/blocks.json`](../../data/blocks.json).
- Added Strangler Fig metadata to [`data/illustrations.json`](../../data/illustrations.json) and
  glossary entries for ODCS, ITS-SQL and DHCF to [`data/glossary.json`](../../data/glossary.json).

### Generated pages and assets

- Extended [`adoption.html`](../../adoption.html) with transition principles, Strangler Fig,
  data-first modernization, pattern library, migration readiness, migration assets, DHCF alignment
  and migration procurement packages. Existing pathways remain.
- Extended [`sandbox.html`](../../sandbox.html) with an interactive transition planner, static
  example plan, openEHR on SQL investigation and proposed reference architecture.
- Extended [`assurance.html`](../../assurance.html) with migration assurance dimensions and evidence
  states.
- Extended [`gaps.html`](../../gaps.html) with migration extensions and 12 research questions.
- Extended [`journeys.html`](../../journeys.html) with continuity-during-modernization scenarios.
- Added `assets/illustrations/10-strangler-fig.svg` and
  `assets/diagrams/17-migration-architecture.svg` with theme and forced-colours variants; added
  [`assets/transition-planner.js`](../../assets/transition-planner.js).
- Extended [`software.html`](../../software.html) with a migration-role and evidence disclosure for
  each record that has migration metadata.
- Added API/knowledge output: `api/transitions.json`, transition and migration-question documents,
  typed relationships, and OpenAPI entries.

### Research and guidance documents

- Added [`docs/research/openehr-on-sql.md`](../research/openehr-on-sql.md).
- Added [`docs/research/healthcare-data-discovery.md`](../research/healthcare-data-discovery.md).
- Added [`docs/research/dhcf-alignment.md`](../research/dhcf-alignment.md).
- Added [`docs/adoption/migration-assets.md`](../adoption/migration-assets.md).
- Extended [`docs/procurement/guidance.md`](../procurement/guidance.md) with modular transition
  procurement packages, asset-rights and reversible-transition clauses.
- Extended [`docs/adoption/change-plan-template.md`](../adoption/change-plan-template.md) with
  migration readiness dimensions and maturity by clinical domain.
- Updated [`docs/data-format.md`](../data-format.md), [`README.md`](../../README.md),
  `llms.txt` and MCP documentation for the new knowledge surfaces.
- Added [`docs/reviews/implementation-inventory.md`](../reviews/implementation-inventory.md).
- Added this handover.

### Executable experiment

- Added [`demo/migration/`](../../demo/migration/README.md) with:
  - synthetic legacy schema and 17 synthetic records in `fixtures/`;
  - illustrative blood pressure template and data contract in `contract/`;
  - [`tools/migration_experiment.py`](../../tools/migration_experiment.py), standard-library only;
  - committed evidence in `demo/migration/evidence/` (JSON and Markdown reconciliation report,
    illustrative openEHR-shaped compositions, FHIR-shaped observations and quarantine records);
  - [`tools/transition_planner.py`](../../tools/transition_planner.py) as the Python planner
    matching the browser planner;
  - `demo/scenarios/example-transition-plan.json` as a schema-valid example plan.

## 4. Existing functionality reused

- Existing adoption pathways, staged coexistence content and diagrams were preserved and extended.
- The Sandbox's existing substitution planner, form/output structure and JSON download pattern were
  reused for transition planning.
- Existing gap identifiers, gap structure and validation were reused.
- Existing software records, schema, catalogue build, stable anchors and evidence rules were reused;
  openFHIR was updated rather than duplicated.
- Existing assurance evidence tiers and assessment framework were reused.
- Existing procurement guidance and change-plan template were extended rather than replaced.
- Existing illustration pipeline, metadata, theme variants, forced-colours handling and checks were
  reused.
- Existing knowledge index, relationships, search, OpenAPI and MCP parity infrastructure were reused.
- Existing synthetic fixtures and demonstrators were referenced; the new experiment uses only the
  Python standard library and no new service.

## 5. Duplicate proposals omitted and reasons

- No second gap register: research questions live in `transitions.json` and link to existing gaps.
- No competing maturity model: readiness remains part of the institutional readiness/change-plan
  framework and is assessed by clinical domain.
- No separate planner application: transition planning was added to the existing Sandbox.
- No parallel software catalogue: records use `data/software.json` and the existing schema/build.
- No duplicate openFHIR record: the existing record was updated.
- No new assurance framework: dimensions were added to the existing assurance infrastructure.
- No new procurement document set: packages were added to existing guidance and rendered from data.
- No new illustration system: existing SVG/theme/check conventions were followed.
- OMOP was not adopted as an operational clinical architecture; OHDSI tools are candidates for
  discovery, mapping and quality.
- Crucible was not added to the catalogue because its repository is archived; the maintained Inferno
  framework is the preferred conformance-testing candidate.
- No vendor dependency or partnership claim was created for Medblocks, DHCF or any upstream project.

## 6. Software investigated

Added records for: openEHR on SQL, openEHR Sync Service, FHIR Facade Python example, EHRbase Vitals
example, SMART on FHIR example, Epic Integration Course, FHIR Benchmarking, openFHIR custom mapping
plugin, EHR analytics pipeline, openEHR Bootcamp, Medblocks Skills, OHDSI WhiteRabbit, OHDSI Usagi,
OHDSI Data Quality Dashboard, Apache NiFi, Debezium, OpenRefine, dlt, Soda Core, Open Data Contract
Standard, Data Contract CLI, OpenHIM, Synthea and Inferno.

Updated records: `medblocks-ui` (maintenance and release cadence require verification; latest
release 2023-05-16, last commit 2025-05-29) and `openfhir` (development moved to `openFHIR/openfhir`;
the Medblocks repository is archived; latest openFHIR release 3.0.8 on 2026-11-30).

Classifications used as evidence-based labels, not scores: established infrastructure (Apache NiFi,
Debezium), mature specialist tools (WhiteRabbit, Usagi, Data Quality Dashboard, OpenRefine, dlt,
Soda Core, OpenHIM, Synthea, Inferno, ODCS), developing (Data Contract CLI, openFHIR, Medblocks
Skills), experimental (openEHR on SQL, FHIR Benchmarking, custom mapping plugin), educational
(Medblocks UI-related examples, FHIR Facade, EHRbase Vitals, SMART on FHIR, Epic Course, analytics
pipeline, Bootcamp) and unknown/unverified (Medblocks UI, Medblocks Sync Service). Crucible was
evaluated and excluded as archived.

Licence notes: several Medblocks repositories had no licence file at the checked revision;
Usagi and Data Quality Dashboard had no recognised licence file at the checked revision; Soda Core
uses Elastic License 2.0 and is classified source-available, not OSI open source. Unknown licensing
was left unknown.

## 7. Verified and unverified claims

### Verified in this pass

- Repository locations, archived status, licences where present, and release/commit metadata through
  the GitHub API on 2026-12-15.
- openEHR on SQL README, CLI, terminology and specification pages: the specification is marked
  `DEVELOPMENT`, the implementation reports version 0.1.0, and no GitHub releases or tags were found
  on 2026-12-15. OpenEHR on SQL is not confirmed as an official openEHR International standard.
- The openFHIR organization owns current development; the earlier Medblocks repository is archived.
- DHCF publications and public statements were read: the material describes proposed governance,
  stewardship and assessment arrangements; DHCF states it is not a regulator or certifier. No
  operational certification scheme was verified.
- The synthetic experiment results in section 8 are actual results of the committed script.

### Unverified or explicitly not claimed

- No clinical correctness, safety or production readiness of any pattern, software or experiment.
- No full openEHR repository behaviour from the relational contract experiment (versioning, audit,
  contributions, access control, repository APIs and clinical query semantics are not provided).
- No ODCS conformance of the illustrative contract.
- No openEHR Reference Model, archetype, FHIR-profile or terminology-server validation of exports.
- No EHRbase import (Docker daemon unavailable).
- No independent reproduction, no clinical review, no manual assistive-technology review.
- No case-study findings for Norway/DIPS, Catalonia, NHS England, Finland/Kanta, Estonia, India ABDM,
  OpenMRS, Bahmni, OHDSI or Medblocks; these remain not-reviewed investigations.
- No endorsement, partnership or affiliation with Medblocks, DHCF or any upstream community.
- No Digital Public Good recognition for any migration asset, software or pattern.

## 8. New or updated evidence

- Synthetic experiment: 17 source records, 6 accepted, 3 transformed, 3 rejected, 4 quarantined,
  1 unsupported; all fixture expectations met; no record silently discarded.
- Evidence files:
  - [`demo/migration/evidence/reconciliation-report.json`](../../demo/migration/evidence/reconciliation-report.json)
  - [`demo/migration/evidence/reconciliation-report.md`](../../demo/migration/evidence/reconciliation-report.md)
  - [`demo/migration/evidence/exported-compositions.json`](../../demo/migration/evidence/exported-compositions.json)
  - [`demo/migration/evidence/exported-fhir-observations.json`](../../demo/migration/evidence/exported-fhir-observations.json)
  - [`demo/migration/evidence/quarantine-records.json`](../../demo/migration/evidence/quarantine-records.json)
- The report records source identifiers, schema/template/contract/transformation versions, target
  identifiers, validation outcomes, preserved/transformed/lost/unsupported fields, provenance status,
  required clinical review, tool versions and explicit not-demonstrated items.
- One example candidate transition plan is published at
  [`demo/scenarios/example-transition-plan.json`](../../demo/scenarios/example-transition-plan.json)
  and validated against the schema.

## 9. Tests executed and results

Commands run from the repository root on 2026-12-15:

```sh
python3 tools/build.py
python3 tools/check.py
python3 tools/validate_catalogue.py
PYTHONPATH=/tmp/occ-jsonschema39 python3 tools/validate_schemas.py
python3 -m unittest discover -s tests/evidence -p 'test_*.py'
python3 tools/migration_experiment.py
node workers/occ-mcp/test.mjs
node tests/mcp/parity_test.mjs
node tests/knowledge/search_test.mjs
node tests/knowledge/eval_test.mjs
node tests/knowledge/transition_planner_test.mjs
node tests/agent/shim_test.mjs
node tools/mcp_card.mjs --check
BASE_URL=http://127.0.0.1:8137 node tests/a11y.mjs
```

Results:

- Site build: 216 knowledge documents, 1772 relationships, 0 orphaned references.
- Site check: 29 pages; 30 unique capabilities; 22 linked gaps; 10 illustrations in 13 placements;
  26 SVG assets themed; all local targets resolved.
- Catalogue: 30 blocks (14 GovStack), 12 WHO components, 71 software records, 5 proposed
  assessments.
- Schema validation: 168 records across 13 schemas.
- Python tests: 88 tests passed, including migration experiment, configured evidence freshness,
  transition planner, transition guidance and existing evidence tests.
- Experiment: 17 records; all fixture expectations met; outcomes accepted=6, transformed=3,
  rejected=3, quarantined=4, unsupported=1.
- MCP smoke test: 20 tools.
- MCP parity: 20 tools, 16 resources, 37 tool calls, 8 check groups; local and remote identical.
- Knowledge search: 18 cases passed.
- Layered evaluation: 25 health cases, 13 research records, 47 health records; consistent.
- Transition planner test: 8 example patterns, 24 rules; browser output matches the published plan.
- Evaluation shim: 8 tools work and 3 known-bad arguments fail as documented.
- Accessibility suite: 28 pages, 0 pages with failures, 0 axe violations; reflow, skip link and focus
  checks passed. The sandbox transition planner was additionally exercised with Playwright: pattern,
  procurement, exit-criteria and research-question output rendered, the JSON export button enabled,
  no page errors and 0 axe violations after generation.

## 10. Accessibility findings

- Automated axe/Playwright checks passed on all 28 sitemap pages in light, dark and expanded states,
  including 320px reflow, skip-link, visible focus and disclosure checks.
- One issue found and fixed during the work: a `<details>` summary contained a glossary link, creating
  nested interactive controls (`nested-interactive`). The summary was changed to avoid the link.
- New SVG assets have title/description, theme variants, forced-colours handling, and no script or
  raster content; the illustration pipeline check passes.
- New content uses semantic headings, labels, native disclosures, plain-language status text and
  non-colour-dependent outcomes.
- **Manual keyboard and assistive-technology verification has not been completed.** Automated
  results do not establish WCAG 2.2 AA/AAA conformance. No conformance claim is made.

## 11. Performance and sustainability findings

- No new service, cloud dependency, message broker or orchestration platform was introduced.
- The migration experiment uses only the Python standard library and a temporary SQLite database;
  the reconciliation report records Python and SQLite versions. It is a small synthetic run, not an
  institutional performance measurement.
- The browser planner is deterministic and client-side, with no external AI service or network call.
- The new illustration and diagram follow the existing lightweight SVG approach; no remote assets
  or extra fonts were added.
- No CPU, memory, storage growth, network volume or staffing measurement was taken for institutional
  coexistence. Resource requirements for upstream tools remain recorded as unknown/not measured.
- Open-source, cloud or incremental modernization is not assumed to reduce environmental impact.
  Measured comparison, duplicate-data retention, backup burden, hardware reuse, low-bandwidth
  operation and maintenance capacity remain required before claims of efficiency.

## 12. Clinical and operational limitations

- The experiment is synthetic only. It does not establish clinical correctness, plausibility or
  safety.
- Structural validation and deterministic mapping were demonstrated; clinical review was not.
- No EHRbase import was executed because the Docker daemon was unavailable. The proposed reference
  architecture is not an end-to-end demonstrated integration.
- The illustrative contract is hand-authored and is not claimed to conform to ODCS or any published
  standard. Exports are illustrative and not validated against the openEHR Reference Model,
  archetypes, FHIR profiles or a terminology server.
- Relational validation does not provide full openEHR repository behaviour: clinical version
  management, contributions, audit history, access control, lifecycle management, repository APIs,
  transactional behaviour and clinical query semantics are missing by design.
- Template/schema evolution, interrupted migrations, partial writes, replay, rollback against a CDR
  and production dual-write behaviour were not tested. No production dual-write is implemented.
- No clinical authority agreement, identifier reconciliation against real demographics, or legal
  accountability was tested.
- No manual accessibility, clinical, privacy or security review was completed for the new pages or
  any upstream tool.
- Case-study research and DHCF operational verification remain incomplete.
- No shared maintenance funding or institutional commitment exists for the new assets.

## 13. Upstream collaboration opportunities

- **Medblocks / openFHIR:** ask about openEHR on SQL specification governance and release status,
  licensing of generated artefacts, supported archetype constructs, and whether independent
  implementations exist. Offer the synthetic fixture patterns and test cases as contributions, not
  as an endorsement or partnership claim.
- **Medblocks UI and Sync Service:** verify maintenance, release cadence and licence status before
  further reliance.
- **openFHIR:** contribute mapping-fidelity fixtures and report defects through the current
  `openFHIR/openfhir` organization; do not revive the archived Medblocks repository.
- **ODCS / Data Contract CLI:** investigate a valid ODCS contract for the synthetic experiment,
  version compatibility and machine-readable procurement acceptance criteria.
- **OHDSI:** learn from database profiling, terminology mapping and data-quality methods; do not
  adopt OMOP as the operational clinical architecture.
- **DHCF:** technical evidence from OCC could complement institutional assurance and stewardship
  proposals. No certification scheme, endorsement or affiliation should be implied.
- **OCC / Open Learning Network:** propose research records for Medblocks, openEHR on SQL, openFHIR,
  OHDSI migration methods, DHCF, Strangler Fig, ODCS and healthcare migration case studies. OCC
  remains the source of truth for architecture and implementation evidence. The OLN repository was
  not modified.

## 14. Remaining investigations

1. Full case reviews of Norway/DIPS, Catalonia, NHS England, Finland/Kanta, Estonia, India ABDM,
   OpenMRS, Bahmni, OHDSI and Medblocks using primary sources, with starting architecture, costs,
   duration, authority, failures and reuse recorded.
2. Import of illustrative compositions into the existing EHRbase demonstrator once Docker is
   available; compare full-history fidelity and rollback.
3. Execution of the upstream openEHR on SQL CLI against a real OPT and comparison with the
   hand-authored contract; independent implementation and template-evolution tests.
4. Failure testing for interrupted migrations, partial writes, duplicate imports, replay, schema and
   template changes, invalid terminology, synchronization delay and recovery.
5. Measurement of coexistence cost and resource use in a bounded synthetic or approved environment.
6. Machine-readable procurement acceptance criteria using existing OCC requirement IDs and a pinned
   ODCS version.
7. Manual keyboard/screen-reader/AT verification and clinical review of new pages, diagrams, planner
   and experiment outputs.
8. Resolution of unknown licences and maintenance status for Medblocks and other records.
9. Shared maintenance and funding model, including digital public goods assessment.
10. Proposal of OLN research records, subject to authorization.

## 15. Recommended next implementation steps

1. Run the EHRbase import experiment in an environment with a working Docker daemon within an
   explicitly authorized workflow; do not add it to every CI run.
2. Add a pinned ODCS contract version and validate generated contracts with the Data Contract CLI;
   record compatibility and failures.
3. Execute openEHR on SQL upstream on the synthetic blood pressure template and compare workflows.
4. Extend the procurement package data with existing OCC requirement IDs and machine-readable
   acceptance tests.
5. Complete primary-source case studies and record them in existing research structures; do not
   infer Strangler Fig merely from incremental timing.
6. Recruit clinical, accessibility and privacy reviewers; treat their findings as manual evidence.
7. Resolve licence and maintenance uncertainties, then refresh the relevant software records.
8. Propose OLN research records only after authorization; keep OCC as architectural source of truth.
9. Keep transition knowledge synchronized when data changes: run `python3 tools/build.py`,
   `node tools/mcp_card.mjs`, and re-pin evaluation snapshot cases deliberately.

## Decisions made without prior guidance

- Created `data/transitions.json` as a schema-validated source for transition guidance and planning.
- Added one `get_transition` MCP tool and one `occ://transitions` resource rather than one tool per
  content category.
- Added `educational-reference` to the software `kind` vocabulary.
- Excluded archived Crucible from the software catalogue and documented why.
- Used a temporary SQLite database and a hand-authored contract for the smallest reproducible
  experiment rather than adding Docker, a cloud service or a new framework.
- Added a proposed reference-architecture SVG rather than embedding a Mermaid diagram.
- Added migration metadata to existing gaps without creating new gap IDs.
- Re-pinned the knowledge evaluation snapshot from 2026-12-09 to 2026-12-15 because adding dated
  transition data moved the corpus snapshot; the documented evaluation process requires deliberate
  re-pinning.
- Did not merge changes, publish to production, create an OLN record or modify another repository.
