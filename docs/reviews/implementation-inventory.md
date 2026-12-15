# Implementation inventory: incremental migration and transition capabilities

Date: 2026-12-15. Scope: audit before and during the transition-capability extension. This inventory
records what already existed, what was extended, what was genuinely missing, what was deliberately
not duplicated, and what still requires verification. It is not a claim that the resulting framework
is clinically validated.

## 1. Audit sources

- Repository instructions: no `AGENTS.md` exists at the repository root. Existing conventions came
  from `README.md`, `CONTRIBUTING.md`, `GOVERNANCE.md`, `docs/data-format.md` and the source files.
- Generated site and source: `tools/build.py`, `tools/knowledge.py`, `tools/validate_catalogue.py`,
  `tools/check.py`, `tools/validate_schemas.py`, `assets/site.js`, `tests/`.
- Canonical data: `data/blocks.json`, `data/software.json`, `data/gaps.json`, `data/requirements.json`,
  `data/research.json`, `data/scenarios.json`, `data/assessments.json`, `data/illustrations.json`.
- Existing documentation: `docs/adoption/`, `docs/procurement/`, `docs/assurance/`, `docs/research/`,
  `docs/software/`, `docs/adoption/change-plan-template.md`, `docs/handover/2026-12-09.md`,
  `docs/reviews/`, `docs/mcp/`, `docs/upstream/`, `skills/`.
- Existing reference implementations: `demo/ehrbase-dhis2/`, `demo/handover/`, `demo/terminology/`,
  `docs/reference-implementations/`.
- Community health and technical evidence: `data/software-health.json`,
  `data/software-technical.json`, `data/software-repositories.json`,
  `docs/software/community-health-methodology-v2.md`, `docs/software/technical-profile.md`.
- Open work: GitHub API reported no open issues or pull requests on 2026-12-15. Recent merged pull
  requests were #116–#120 (MCP contract/evaluation, handover, source integrity, process lessons).
- Handover: `docs/handover/2026-12-09.md`.

## 2. Existing functionality to preserve

- The three adoption starting points and five programme pathways on `adoption.html`.
- The existing adoption pathway diagram (`assets/diagrams/07-adoption-pathways.svg`), incremental
  adoption illustration (`assets/illustrations/06-incremental-adoption.svg`), staged coexistence
  content, modular acquisition lots and implementation playbook.
- openEHR as the required clinical information foundation, with FHIR exchange and SNOMED CT
  terminology as complementary standards.
- The existing gap register G01–G22, its identifiers, priorities, deliverables, proofs and block
  links.
- The existing Sandbox substitution planner, its five scenarios and its downloadable JSON plan.
- The existing assurance evidence tiers, assessment records, research review rules and requirement
  IDs.
- The existing software catalogue, Community Health labels, Technical Profiles, repository
  inventory, licence evidence rules and stable software anchors.
- The existing static, dependency-free site generation, relative links, semantic HTML, skip link,
  theme support, forced-colours support and validation scripts.
- The read-only MCP service, its shared tool contract and local/remote parity arrangement.
- Existing tests, including generated-file freshness checks and the synthetic handover fixtures.
- Existing dual licensing (AGPL-3.0-only for code; CC BY-SA 4.0 for content).

## 3. Existing functionality extended

| Existing capability | Extension |
| --- | --- |
| Adoption framework (`adoption.html` and build source) | Added 12 transition principles, explicit Strangler Fig guidance with an accessible four-stage SVG, a 13-pattern library, data-first modernization as an additional entry point, migration readiness, reusable migration assets, DHCF alignment and migration procurement packages. Existing pathways were not replaced. |
| Gap register (`data/gaps.json`) | Extended G01, G02, G03, G04, G05, G06, G07, G09 and G11 with migration extensions, research question links, evidence requirements, limitations and upstream projects. Existing IDs and fields preserved. |
| Sandbox (`sandbox.html`, `data/scenarios.json`, `assets/site.js`) | Added a deterministic transition planner in the existing sandbox, with downloadable JSON, static fallback example and accessible form/results. Reused the existing planner presentation and JSON download pattern. |
| Software catalogue (`data/software.json`) | Added 24 records and updated 2 existing records (Medblocks UI and openFHIR), with evidence dates, maintenance observations, migration roles, maturity classifications, limitations and licences. Existing schema extended backward-compatibly. |
| Data contracts and mapping research | Added an openEHR on SQL research note, software record and Sandbox section distinguishing demonstrated, dependency-supported, proposed, untested, unsupported and unknown capabilities. |
| Assurance framework (`assurance.html`) | Added 11 migration assurance dimensions and explicit separation of proposed, documented, implemented, tested, independently reproduced, clinically reviewed and production-demonstrated states. |
| Procurement guidance (`docs/procurement/guidance.md`) | Added 13 modular transition procurement packages, asset-right clauses and reversible-transition clause. |
| Institutional readiness (`docs/adoption/change-plan-template.md`) | Extended the readiness table with migration dimensions and added migration readiness by clinical domain; no single institutional score. |
| Knowledge index and MCP (`tools/knowledge.py`, `workers/occ-mcp/src/service.js`) | Added transition and migration-question documents, typed relationships, `api/transitions.json`, the `occ://transitions` resource and the `get_transition` tool. Existing search, read-only behaviour and parity contract preserved. |
| Reference implementation | Added `demo/migration/` with synthetic legacy SQL fixtures, illustrative template/contract, executed experiment, reconciliation evidence and tests. Existing EHRbase demonstrator was not modified. |
| Documentation and navigation | Integrated into existing pages and docs; no new top-level navigation destination. |

## 4. Genuine gaps addressed

- Explicit named Strangler Fig guidance and a healthcare-specific stage diagram were absent.
- A consolidated complementary transition-pattern library did not exist.
- Data-first modernization was not established as an independent entry point.
- The Sandbox had substitution planning but no transition planning based on existing infrastructure,
  access, criticality, capacity, connectivity or sovereignty.
- Migration assurance evidence was not separated into its own dimensions.
- Migration-specific procurement packages and asset-rights requirements were not listed as modular
  packages.
- The gap register did not link open migration research questions to existing gaps.
- Medblocks projects and complementary data-quality/integration projects were not represented in the
  software catalogue, with the exception of Medblocks UI and openFHIR.
- openEHR on SQL status, workflow and architectural limits were not documented.
- There was no executed synthetic legacy SQL migration experiment.

## 5. Duplicate proposals omitted and reasons

- **No second gap register.** Migration research questions were added to `data/transitions.json` and
  linked to existing gap IDs, preserving G01–G22.
- **No competing maturity model.** Migration readiness uses the existing institutional readiness and
  change-plan approach, assessed by clinical domain without a single score.
- **No separate migration application.** Transition planning was added to the existing Sandbox;
  substitution planning and JSON download infrastructure were reused.
- **No new software catalogue.** New projects were added as records in `data/software.json` using
  the existing schema and build pipeline.
- **No duplicate openFHIR record.** The existing `openfhir` record was updated to the current
  `openFHIR/openfhir` organization and its archived Medblocks origin was documented.
- **No new assurance framework.** Migration assurance dimensions were added to the existing
  assurance page and evidence model.
- **No new procurement document set.** Packages were added to `docs/procurement/guidance.md` and
  rendered from canonical data.
- **No new illustration system.** The Strangler Fig SVG follows the existing illustration pipeline,
  metadata, theme variants and checks.
- **No vendor dependency.** Medblocks is treated as an upstream research subject, not a required or
  exclusive supplier. No partnership is implied.
- **No duplicate OMOP architecture.** OHDSI tools are recorded as discovery, quality and mapping
  candidates; OMOP is not adopted as OCC's operational clinical architecture.
- **Crucible not added to the catalogue.** Its repository was archived in 2023. The maintained
  Inferno framework is the preferred conformance-testing candidate; Crucible is recorded in this
  inventory as evaluated but not catalogued.

## 6. Claims requiring further verification

- Whether openEHR International has adopted or recognised ITS-SQL. OCC found no evidence; the
  published specification is marked `DEVELOPMENT`.
- Whether Medblocks UI continues active maintenance elsewhere. No release after 2023 was verified;
  the record is `unknown` and labelled "requires maintenance verification".
- Whether Medblocks Sync Service and other repositories have acceptable licensing. Several
  repositories had no licence file at the checked revision.
- Whether `dlt`, Soda Core, OpenHIM, OpenRefine, NiFi, Debezium and other tools are suitable in a
  particular healthcare deployment. This was not tested.
- Whether the illustrative migration template and exports preserve clinical meaning. Structural
  validation was performed; clinical review was not.
- Whether the migration experiment integrates with EHRbase. Not tested because the Docker daemon was
  unavailable.
- Whether the DHCF assessment model is operational. Only published proposals and public statements
  were reviewed.
- Any claim that OCC, DHCF, Medblocks or another organisation has endorsed or partnered with another.
  None is claimed.
- Case-study findings for Norway/DIPS, Catalonia, NHS England, Finland/Kanta, Estonia, India ABDM,
  OpenMRS, Bahmni, OHDSI and Medblocks. These remain `not-reviewed` investigations with no findings
  claimed.

## 7. Dependencies requiring investigation

- EHRbase and Docker for the proposed import experiment.
- Upstream openEHR on SQL CLI, Data Contract CLI, ODCS version compatibility and database drivers if
  the experiment is extended.
- Terminology content licensing and value-set access for any real mapping work.
- Browser and assistive-technology availability for manual accessibility testing.
- Long-term maintenance and funding for shared migration assets and upstream projects.
- Operational capacity for change capture, synchronization or event-driven integration if an
  institution chooses those patterns.

## 8. Schema and data changes

- Added `schemas/transition.schema.json` for `data/transitions.json`.
- Added `schemas/transition-plan.schema.json` for candidate transition plans and the published
  example.
- Added `schemas/migration-evidence.schema.json` for the reconciliation report.
- Extended `schemas/software.schema.json` with the optional `migration` object and the
  `educational-reference` kind. The change is backward-compatible; existing records remain valid.
- Added optional `migration` objects to existing gap records. No gap IDs were removed or renumbered.
- Added `data/transitions.json`, `demo/scenarios/example-transition-plan.json` and
  `demo/migration/` fixtures/contract/evidence.
- Extended `data/illustrations.json` with `10-strangler-fig.svg`.
- Added `assets/diagrams/17-migration-architecture.svg` and its theme variants.
- Extended `data/glossary.json` with ODCS, ITS-SQL and DHCF.
- Extended `data/scenarios.json` generation with the transition planner data.
- Added `api/transitions.json` and transition documents to the generated knowledge bundle.
- Added `schemas/` targets to `tools/validate_schemas.py` and cross-reference checks to
  `tools/validate_catalogue.py`.

## 9. Decisions made without prior guidance

- Created `data/transitions.json` as the canonical transition data file because adoption-page content
  was otherwise embedded only in `tools/build.py` and needed a schema-validated source for the
  planner, knowledge index and MCP.
- Added a single `get_transition` MCP tool and one `occ://transitions` resource rather than a tool
  per content category.
- Added `educational-reference` to the software `kind` vocabulary rather than misclassifying course
  material as deployable software.
- Excluded the archived Crucible repository from the catalogue and documented the decision.
- Used an in-memory/temporary SQLite database and a hand-authored contract for the smallest
  reproducible experiment instead of adding Docker, a cloud service or a new framework.
- Added migration-specific security, accessibility and exit expectations to each procurement package
  as structured data rather than duplicating the procurement guide.
- Re-pinned the knowledge evaluation snapshot from 2026-12-09 to 2026-12-15 because adding dated
  transition data moved the corpus snapshot; the evaluation test instructions require this.
