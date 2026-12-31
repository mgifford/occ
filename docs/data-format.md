# Catalogue data format (version 1.0)

The catalogue is a set of canonical JSON records plus generated views. It is designed to be readable, diffable and validatable with the Python standard library.

## Canonical files

| File | Role |
| --- | --- |
| `data/blocks.json` | Building blocks: shared public infrastructure, healthcare-specific infrastructure and proposed OCC capabilities. |
| `data/software.json` | Independently identified software projects and artefacts. |
| `data/who-dpi-h.json` | The twelve WHO/ITU DPI-H Draft V1.0 components: candidate block mappings, source section, layer, rationale, review status and limits. |
| `data/who-dpi-h-goals.json` | Local G1–G7 goal dataset: paraphrase, source phrase, editorial assessment, components, scenario, proposed indicator, journeys, research questions and gaps. |
| `data/who-dpi-h-review.json` | Proposed Appendix C review register: local IDs, locators, paraphrases, relationships, reviewer status and explicit unreviewed scope. |
| `data/who-dpi-h-sources.json` | Dated source register: publisher, URL, edition, retrieval and verification dates, PDF digest and limits. |
| `data/govstack-sources.json` | Dated source register for observed GovStack revisions: declared version, ref, full commit, displayed revision, content snapshot, URN, release date, maturity, licence, review status, limitations and recorded disagreements. One entry per specification, channel and revision. |
| `data/govstack-mappings.json` | Candidate crosswalk from proposed OCC requirements to pinned GovStack wording: check, journey stages, source key, concept locators, upstream id or provisional working label, level, status, conditions, relationship, rationale, reviewer state, verification method and evidence references. Includes Document Management provisional labels DOC-1 to DOC-9. Not a second requirement register. |
| `data/govstack-procurement.json` | Generated procurement evidence rows for the Wallet and Document Management profiles: requirement and patient need, upstream edition/module/level, applicability, buyer question, supplier deliverable, acceptance steps, expected result, evidence reference, product/version, date, evaluator relationship, method, outcome, independence, limitations, next review and manual checks. No score, supplier qualification or conformance claim. |
| `data/govstack-monitor.json` | Configured public URLs and bounds for the optional GovStack revision monitor, plus the managed issue identifier. The static build and MCP do not fetch these URLs. |
| `data/govstack-monitor-baseline.json` | Reviewed baseline snapshots for Framework, Wallet and Document Management; source-scoped revision, module, capability and requirement inventory. Candidate observations never replace it. |
| `data/who-dpi-h-adjudication.json` | First-batch proposed coverage decisions for unmapped Appendix C requirement rows: proposed outcome, proposed new requirement ID, rationale, proposed test and reviewer state. |
| `data/assessments.json` | Versioned assessment records: seven local automated API-test results (EHRbase pass, CaboLabs partial, HAPI FHIR pass, FerroEHR pass, OpenCR partial, Snowstorm pass, X-Road partial) and no not-tested proposals. Results are scoped and not independent verification. |
| `data/assessment-triage.json` | Planning route for every software record: requirement test, component test, document review or OCC requirements first. Not an assessment result. |
| `data/requirements.json` | Normative and informative requirements with stable `OCC-<BLOCK>-R<NNN>` identifiers. |
| `data/gaps.json` | Prioritized gaps, referencing block identifiers and, where relevant, software identifiers. G01–G11 optionally carry a `migration` extension. G23–G31 record governance gaps and link `related_governance` principle identifiers and `research_question_ids` in `data/governance.json`. G32 records uncovered WHO/ITU Appendix C requirement coverage. |
| `data/transitions.json` | Canonical transition principles, pattern library, planner rules, migration assurance dimensions, procurement packages, readiness dimensions and research questions. |
| `data/governance.json` | Patient-centred governance principles, information categories, dynamic authorization model, lifecycle events, revocation classes, standards assessments, evidence model, procurement acceptance evidence, readiness dimensions and research questions. Proposed interpretation, not a consent standard or legal advice. |
| `data/research-programme.json` | Proposed research agenda questions, working-paper metadata, cited contextual references and methods, reconciled from the 2026-12-16 research package. Research questions and bibliographic leads, not a results register or parallel evidence catalogue. |
| `data/scenarios.json` | Generated sandbox data: replacement scenarios and the transition planner's options, patterns and deterministic rules. |
| `data/catalogue.json` | **Generated** consolidated export. Do not edit. |
| `data/legacy/catalogue-0.3.0.json` | Frozen input used by `tools/migrate_catalogue.py`. |

Schemas: [`schemas/who-component.schema.json`](../schemas/who-component.schema.json), [`schemas/who-goals.schema.json`](../schemas/who-goals.schema.json), [`schemas/who-review.schema.json`](../schemas/who-review.schema.json), [`schemas/who-sources.schema.json`](../schemas/who-sources.schema.json), [`schemas/who-adjudication.schema.json`](../schemas/who-adjudication.schema.json), [`schemas/govstack-sources.schema.json`](../schemas/govstack-sources.schema.json), [`schemas/govstack-mappings.schema.json`](../schemas/govstack-mappings.schema.json), [`schemas/govstack-procurement.schema.json`](../schemas/govstack-procurement.schema.json), [`schemas/block.schema.json`](../schemas/block.schema.json), [`schemas/software.schema.json`](../schemas/software.schema.json), [`schemas/assessment.schema.json`](../schemas/assessment.schema.json), [`schemas/assessment-triage.schema.json`](../schemas/assessment-triage.schema.json), [`schemas/software-repositories.schema.json`](../schemas/software-repositories.schema.json), [`schemas/transition.schema.json`](../schemas/transition.schema.json), [`schemas/transition-plan.schema.json`](../schemas/transition-plan.schema.json), [`schemas/migration-evidence.schema.json`](../schemas/migration-evidence.schema.json), [`schemas/governance.schema.json`](../schemas/governance.schema.json), [`schemas/authorization-evidence.schema.json`](../schemas/authorization-evidence.schema.json), [`schemas/research-programme.schema.json`](../schemas/research-programme.schema.json).

## Identifiers

Identifiers are lowercase ASCII, hyphenated and stable. Existing OCC block identifiers are preserved (`lhr`, `exchange`, `registry`). GovStack blocks use the `govstack-` prefix. WHO components use readable slugs such as `client-registry`.

Software identifiers are derived from the project name. They are independent of block membership and must not change when mappings change.

## Building block record

Required: `id`, `name`, `category`, `origin`, `status`, `kind`, `purpose`, `healthcare_application`, `related_blocks`, `who_components`, `sources`, `software_ids`.

- `category`: `shared-public-infrastructure`, `healthcare-specific-infrastructure`, `proposed-occ-capability`.
- `origin`: `govstack`, `who`, `openEHR`, `HL7`, `SNOMED CT`, `occ`.
- `status`: `required-foundation`, `occ-proposed`, `upstream-specification`.
- `kind`: `building-block` or `shared-baseline`. A baseline is not an independently deployable block.
- `specifications[]`: organization, URL, version, maturity and `checked_at`. A null version or `unknown` maturity means it was not verified — not that it does not exist.
- `software_ids` is computed from the software records; the validator checks it matches.

## Software record

Required: `schema_version`, `id`, `name`, `kind`, `summary`, `homepage`, `licensing`, `implementations`, `sources`, `review`.

- `kind` distinguishes a deployable implementation from a library, adapter, tooling, content or specification resource. `educational-reference` identifies course or training material that is not a production product. A FHIR SDK is not a FHIR server.
- `migration` is an optional object recording intended migration role, a classification (`established-infrastructure`, `mature-specialist`, `developing`, `experimental`, `educational`, `archived` or `unknown`), maturity basis, evidence date, dated maintenance observations, release stability, standards maturity, operational deployment evidence, independent clinical assurance, accessibility evidence, substitution capabilities, resource requirements and sources. These are classifications and observations, not a score and not a production-readiness verdict. OCC keeps Community Health, software maturity and clinical assurance separate.
- `licensing.classification`: `open-source`, `open-core`, `source-available`, `proprietary`, `unknown`. `open-source` requires a verified `spdx_expression` and `verified_at`.
- `implementations[]` records the block mapping: `block_id`, `role`, `coverage`, versions and `evidence_ids`. Coverage and assessment provenance are separate. Allowed coverage values are `candidate`, `documented-partial`, `documented-implementation`, `externally-assessed`, `independently-tested`, `not-applicable` and `unknown`; the schema is authoritative.
- `review.status`: `pending`, `reviewed`, `rejected`. Every record carries its limitations.

## Requirements

Requirements are separate from blocks and software. Each has `id`, `block_id`, `type`
(`normative`/`informative`), `status`, `statement`, `rationale`, `source`, `verification` and, for
OCC-specific normative requirements, `why_occ_specific`. Schema:
[`schemas/requirement.schema.json`](../schemas/requirement.schema.json). The authoring template is
[`docs/block-specification-template.md`](block-specification-template.md).

Coverage rule: every healthcare/OCC block has at least one requirement. GovStack blocks classified
`direct-reuse` carry no OCC-specific normative requirement; their upstream requirements apply and are
referenced rather than restated. A `healthcare-profile` block may add requirements where the generic
specification is insufficient.

An OCC requirement may also carry `derived_from`, a list of WHO/ITU DPI-H Appendix C functional
requirement review row IDs it answers. This is a candidate provenance trace, not an adoption claim or a
review outcome; `source.kind` stays `occ` for an OCC-authored requirement. `source.kind: upstream` is
reserved for a requirement reproduced from an upstream source, with its reference, URL and version.
The validator requires every `derived_from` id to exist in `data/who-dpi-h-review.json` and the trace to
match an `add-requirement` coverage decision in both directions. See
[ADR 0010](../adr/0010-requirements-provenance.md).

## WHO DPI-H alignment records

`data/who-dpi-h.json` keeps the existing component IDs and block_ids. Each record now adds `section`, `layer`, `layer_name`, `mapping_rationale`, `mapping_status`, `proposed_check`, `source` and `review`. The source edition is WHO/ITU **Draft V1.0**, not the unverified online folio. `review.reviewer_status` is `not-reviewed`; a reviewed claim requires a named reviewer, date and evidence. Requirement, journey, software and assessment references are derived from the mapped block and list, not copied into the component records.

`data/who-dpi-h-goals.json` is an OCC reading. The goal titles are shortened paraphrases with the source phrase retained; `assessment` (`Strong`, `Partial`, `Limited`) is editorial, not a WHO rating or a composite score. Local goal IDs are `G1`–`G7`. `expected_counts` records the Draft V1.0 scope (seven goals, twelve components, two layers); a later edition may change those counts when its own dataset states and matches them.

`data/who-dpi-h-review.json` holds local Appendix C IDs (`OCC-WHO-AC-*`) because WHO supplies no requirement IDs for these paraphrases. A relationship carries a type from `direct`, `partial`, `specialization`, `extension`, `alternative`, `potential-conflict`, `unmapped` and `outside-scope`, candidate requirement IDs and uncovered parts. Requirement links are discovery candidates only. `reviewer_status: reviewed` needs a named reviewer and dated review. The register always lists every component that has not been reviewed.

The register's `functional_requirement_reviews` array records a first-pass row-level comparison for Lifelong Health Record (21 rows), Terminology Service (25 rows) and Logical Information Model Repository (17 rows). Each row has a local ID such as `OCC-WHO-AC-LHR-FR01`, source row number, official external references when present, business process, source status, locator, paraphrase, relationship, candidate OCC requirement IDs, rationale, uncovered parts, reviewer status and evidence. `unmapped` means no OCC requirement is currently proposed. Every row stays `not-reviewed` until a named reviewer records a decision. The rows are not a conformance score; uncovered coverage is tracked as gap G32.

`data/who-dpi-h-sources.json` records the WHO/ITU PDF and the online folio separately. Do not assign the PDF's edition to the folio without evidence. Source observations are dated and retrieval is not verification of every claim. `tools/monitor_sources.py` includes these URLs in its optional availability/change-marker report.

## GovStack source observations

`data/govstack-sources.json` records one observation per specification, channel and revision: the
local key, optional block link, title, publication status, declared version, URN, canonical and
preview URLs, repository, ref, full commit, displayed revision, snapshot, reviewed-bytes digest,
release date, maturity, licence, checked date, retrieval method, review status, limitations and any
recorded disagreements. A beta preview is a `draft-preview`, not a release.

`declared_version`, `upstream_urn`, `immutable_commit`, `release_date`, `maturity` and `licence` each
use an observation object. `{"state":"present","value":"..."}` carries a sourced value. The states
`missing`, `unknown` and `explicitly-absent` require a note explaining what was observed; they are
not interchangeable. A published page may validly have an explicitly absent declared version, but a
record marked `published` may not carry a draft version or a `beta-preview` channel.
`tools/govstack_sources.py` checks duplicate keys, block links, URL shapes, revision and digest
relationships, publication status and the observation states. The schema is
`schemas/govstack-sources.schema.json`; validation is local and never fetches a source.

## GovStack candidate mappings

`data/govstack-mappings.json` is a versioned, candidate crosswalk from OCC requirements to
GovStack wording at a source key in the register above. It is deliberately separate from
`data/requirements.json`: GovStack ids do not go into `derived_from`, which remains the WHO/ITU
Appendix C trace, and the OCC requirement's `source.kind` and `why_occ_specific` fields are not
rewritten.

Each row has a stable local mapping id, check key and label, OCC requirement id, OCC obligation,
applicable journey stages, source key, capability, functionality, module, module dependencies,
upstream requirement id (or `null`), optional provisional working label, locator, upstream level
and status, conditions, relationship, rationale, mapping status, reviewer state, verification
method, test outcome and evidence references. Upstream level, OCC obligation and actual test
outcome are three separate fields. The values and missing-value rules are documented in
[`docs/upstream/govstack-mappings.md`](upstream/govstack-mappings.md).

`tools/govstack_mappings.py` validates the register offline. It rejects duplicate ids, dangling
source keys, unknown requirements, journey or stage ids, a functionality in the wrong module, a
wrong module dependency, a capability the functionality does not realise, a missing provisional
working label, an accepted or reviewed claim on a draft preview or a `DRAFT` upstream requirement,
and evidence references that do not exist. `supersedes` / `superseded_by` must be two-way. A
published page with an absent upstream id may still be represented; an `unresolved` row needs its
rationale. The generated crosswalk is on `building-blocks.html` and the full register is in the
`govstack_mappings` field of `data/catalogue.json`.

The top-level `provisional_working_labels` records Document Management labels `DOC-1` to `DOC-9`
from YAML comments: they have blank `id` fields at the pinned source and are not issued ids. Each
keeps its level, DRAFT status, source key, file and line; only DOC-4 to DOC-7 currently have live
mapping rows. The Wallet and Document Management vocabularies, extension dependencies and module
membership are checked from the pinned previews, not from a generic guess.

The optional top-level `upstream_changes` records that a published version no longer has the wording a
mapping cites. It is a dated, unreviewed observation and does not change the mapping. See the
[mapping method](upstream/govstack-mappings.md#when-upstream-wording-is-removed).

The monitor is documented in [`docs/upstream/govstack-monitor.md`](upstream/govstack-monitor.md). Its candidates are not part of `data/catalogue.json` and are never read by the MCP service. `tools/govstack_monitor.py` validates snapshots before comparison; an explicit `--refresh` is the only network path.

## WHO DPI-H coverage decisions

`data/who-dpi-h-adjudication.json` holds the first batch of analyst-proposed coverage decisions for rows recorded as `unmapped` in the requirement-level register. Each decision names the requirement review rows, a proposed outcome, the proposed new OCC requirement id, a rationale, a synthetic test proposal with acceptance criteria and negative cases, and unassigned owner/reviewer fields. State starts as `proposed`; a proposed decision must not name a reviewer, date or evidence. A real decision (`accepted`, `rejected`, `corrected` or `deferred`) requires a named reviewer and date. The proposed requirement text is added to `data/requirements.json` with status `proposed`.

The six first-batch decisions link 15 previously unmapped rows to six proposed OCC requirements: `OCC-LHR-R006`, `OCC-LHR-R007`, `OCC-TERMINOLOGY-R004`, `OCC-TERMINOLOGY-R005`, `OCC-MODELS-R002` and `OCC-MODELS-R003`. The validator checks two-way row links, duplicate decision ownership, decision state requirements, that each proposed requirement exists in a mapped block, and that an `add-requirement` requirement's `derived_from` rows match the decision's review rows. A decision is not a conformance result; the remaining unmapped rows stay unresolved.

## Research records

One record, one source. A record cites a paper, report or standard, not several; split further sources
into their own records and ids. `doi`, `pmid` and `pmcid` are filled only from the source or an
identifier lookup. Schema: [`schemas/research.schema.json`](../schemas/research.schema.json).

### Provenance semantics

| Field | Intended meaning |
| --- | --- |
| `retrieval` | Extent to which the source was accessed: `read`, `abstract-only`, `blocked` or `not-attempted`. |
| `verified_at` | Date of the documented source verification activity (which may be an abstract or full-text read). Null when no verification was completed. |
| `review_status` | Status of OCC's approval of the research interpretation: `proposed` or `reviewed`. |
| `reviewed_by` | Accountable reviewer where applicable. Do not populate with a human identity without that person's authorization. |
| `review_note` | Scope, limitations and results of verification, including access routes and what was not checked. |
| `assisted_by` | Recorded AI or other assistance (`tool`, `model`, `role`, `at`). |
| `updated` | Optional date of a later revision to the same source, kept separate from the original `published` date. |
| `published` | Original publication date or year; `unknown` is permitted when the source could not be read. |

Explicit boundaries:

- Source retrieval does not establish research quality.
- Reading a paper does not establish clinical validity.
- Citation validation does not establish claim accuracy.
- AI-assisted source review does not constitute independent human approval.
- A successful CI run does not constitute clinical assurance.
- A proposed research record may contain accurate findings without being formally approved.

Reviewers follow the same seven steps as [`GOVERNANCE.md`](../GOVERNANCE.md): one source per record;
start from the identifier; check findings and figures against the source; record a blocked page without
a verified date; leave unknown details empty; disclose who drafted it; and set `reviewed` last with a
name, a date and one line on what was checked. Do not automatically promote records from `proposed` to
`reviewed`.

Figures are published only for `reviewed` records; `tools/build.py` and `tools/knowledge.py` drop
`quantitative` from the HTML and API for everything else. `review_note` stays visible so readers can see
what was checked; do not put figures in a review note for a proposed record. The research card displays
source access, interpretation review and verification dates as distinct labels. The provenance labels
on `assurance.html` explain what those labels do and do not establish.

`tools/check_citations.py` compares recorded titles, first authors, journals, years and DOIs with
PubMed/PMC and Crossref. It runs by hand, never during the build, reports mismatches and changes nothing:

```zsh
python3 tools/check_citations.py
```

`tools/validate_catalogue.py` validates research ids, source identifiers, retrieval/date consistency,
required notes, reviewer fields, DOI/PMID/PMCID formats, publication-date shape and cross-references.
It also prints non-failing advisories for heuristics such as wording that suggests more than the one
cited source, figures recorded for an unread source, or potentially overconfident causal language.
Advisory warnings are prompts for human review, not proof of a research error. Schema validation and
interpretive review remain separate.

## Migration and software research

Forthcoming investigations into Medblocks, openEHR on SQL, openFHIR, Strangler Fig, data-first
modernization and institutional transition follow [`docs/research/migration-research-guidance.md`](research/migration-research-guidance.md).
The guide maps claim types to required evidence and records the cautions for openEHR on SQL and
similar approaches. It reuses the existing research schema, software records and assurance tiers.

### Validation boundaries

| Validation activity | Can establish | Cannot establish |
| --- | --- | --- |
| Schema validation | Structural consistency | Research accuracy |
| Citation metadata check | Publication identity | Support for individual claims |
| Link checking | URL accessibility or resolution | Publication quality |
| Source comparison | Whether a statement is supported by accessible text | Independent clinical validity |
| Human review | Accountable interpretation | Universal applicability |
| Clinical evaluation | Suitability within an evaluated context | Suitability in every healthcare setting |

Automated checks and advisory warnings are separated from interpretive review. Heuristics such as
multiple-source wording, causal language or figures recorded for an unread source are prompts for a
person to check, not proof of a research error. No mandatory external AI service is used in validation.

## Evidence model

Assessments separate what is claimed from what is established. Each record carries an
`evidence_type`: `documented-capability`, `maintainer-claim`, `community-report`, `automated-test`,
`manual-assessment`, `independent-verification`, `production-deployment`, `unknown` or `failed`.
Records reference stable `requirement_ids` and keep the result (`pass`, `fail`, `partial`,
`not-tested`, `not-applicable`, `inconclusive`) separate from the evidence tier. Independent
verification requires an assessor, date and method; a recorded result requires an assessor, date,
method, artifacts and limitations. The collection contains seven assessment records: seven local
automated API-test results (EHRbase pass, CaboLabs partial, HAPI FHIR pass, FerroEHR pass, OpenCR partial, Snowstorm pass, X-Road partial); none is `not-tested`. No independent verification has been completed.

Schema: [`schemas/assessment.schema.json`](../schemas/assessment.schema.json). The tiers are
explained on the assurance page.

## Gaps

Each gap has `id`, `name`, `priority`, `blocks`, `why`, `deliverable` and `proof`. An optional
`software_ids` array names the software records a gap concerns (for example, records whose licence
is unverified). An optional `migration` object extends an existing gap (G01–G11) with an
`extension` description, `research_question_ids`, `evidence_requirements`, `limitations` and
`upstream_projects`. Existing gap identifiers are preserved; research questions are defined once in
`data/transitions.json` and linked from the gaps. Gaps are proposals for investigation; they are not
claims that no implementation exists.

## Assessments

An assessment links one software release to one block and specification, with an assessment type, method, result (`pass`, `fail`, `partial`, `not-tested`, `not-applicable`, `inconclusive`), artifacts and limitations. OCC does not generate results; the collection stays empty until real evidence exists.

## Generated export and compatibility

`data/catalogue.json` is rebuilt by `tools/build.py`. It keeps the legacy fields (`group`, `role`, `contract`, `test`, `gap`) for the original fifteen blocks so existing readers do not break, and adds the normalized structures. Its `schema_version` is `1.0.0`.

## Transition knowledge and plans

`data/transitions.json` is the source of truth for transition principles, the 13-pattern library,
starting conditions, deterministic planner rules, migration assurance dimensions, procurement
packages, readiness dimensions and 12 research questions. The same rules are implemented in
`tools/transition_planner.py` and `assets/transition-planner.js`; the published example plan is
`demo/scenarios/example-transition-plan.json` and is validated against
`schemas/transition-plan.schema.json`. Plans must state `production_readiness: not_assessed` and
must not claim clinical approval.

## Patient-centred information governance

`data/governance.json` is the single source for the governance principles, information categories,
dynamic authorization model, lifecycle events, revocation classes, standards assessments, evidence
model, procurement acceptance evidence, readiness dimensions and research questions. The same record
is rendered on existing pages (`architecture.html#patient-governance`,
`architecture.html#authorization-model`, `architecture.html#authorization-lifecycle`,
`assurance.html#standards-evidence`, `assurance.html#governance-evidence`,
`adoption.html#authorization-procurement`, `adoption.html#authorization-readiness`,
`gaps.html#governance-research-questions`) and exposed through the knowledge bundle and MCP.

Boundaries:

- The model does not create a universal consent standard or policy format. The illustrative policy is
  labelled conceptual.
- Policy representation and policy enforcement are distinguished. A consent decision does not enforce
  itself across independent systems.
- Standards assessments are dated readings of public sources. They are not conformance tests.
- OLN references keep their own verification status and are not OCC endorsements.
- Restrictive legal, clinical and accessibility questions remain open; the data says so.

Requirement identifiers added for this work are listed in `data/requirements.json` and mapped to
acceptance evidence in `data/governance.json#procurement_acceptance`. Requirements are not restated in
the acceptance evidence.

## Research programme

`data/research-programme.json` holds the research programme's four distinct objects:

- research agenda questions (`OCC-RQ-*`) with hypothesis or tension, method, measure/disconfirm criteria,
  existing OCC links, working-paper links and reference links;
- working-paper metadata (`OCC-WP-*`) with proposed status, provenance and publication state. Two
  papers are published as Markdown under `docs/research/`; the other records are planning metadata;
- cited contextual references (`OCC-REF-001`–`OCC-REF-053`), retaining the archive handles `S01`–`S53`,
  retrieval status and limits, and linking existing empirical research records where they match;
- research methods records pointing to the proposed protocol, review/correction process and
  collaboration plan.

It is not a second empirical evidence register: `data/research.json` remains the one-source empirical
research collection. Sources are referenced, not duplicated. The archive snapshot was reconciled with
current OCC in `docs/research/research-package-reconciliation.md`. The programme was authored with AI
assistance; authors and reviewers are deliberately unassigned until a named human accepts responsibility.
Publication metadata states what is published and does not imply peer review, clinical validation or
institutional endorsement. The source figures are not integrated; the published papers include textual
equivalents and the records preserve the figure names.

Research agenda questions and publications are exposed through the knowledge index, the read-only MCP
service and `api/research-programme.json`. MCP `get_research` accepts empirical research IDs plus
`OCC-RQ-*`, `OCC-WP-*`, `OCC-REF-*`, method IDs and `overview`.

## Synthetic authorization evidence

`demo/authorization/evidence/authorization-report.json` is the result of the deterministic local policy
experiment. `schemas/authorization-evidence.schema.json` requires the fixture hash, policy engine
version, synthetic-only and not-clinically-validated flags, the sequence, decisions, negative-case
results, patient view, limitations and not-demonstrated list. The experiment tests a local policy model;
it does not test a real identity provider, FHIR server, openEHR repository, network, device or legal
system. The negative cases are simulated by flags where no real component exists; the report says so.

## Migration evidence

`demo/migration/evidence/reconciliation-report.json` records the result of the bounded synthetic
experiment. `schemas/migration-evidence.schema.json` requires the fixture and source identifiers,
template, contract and transformation versions, target identifier, validation outcome, preserved,
transformed, lost and unsupported fields, provenance status, required clinical review, tool
versions, synthetic-only status and `production_readiness: not_assessed`. The human-readable report
is generated from the same run.

## Source monitoring

`tools/monitor_sources.py` collects upstream URLs from the canonical records and checks their
availability and HTTP change markers. It writes a review report only; it never edits canonical
records, never promotes a candidate, and never runs during the site build.

```zsh
python3 tools/monitor_sources.py --out /tmp/source-report.json
```

Treat the report as a prompt for human review, not as evidence of conformance or version currency.

## Validation

`tools/validate_catalogue.py` checks identifier uniqueness, references, enums, licensing evidence,
research provenance (retrieval, blocked pages without a verified date, reviewed records with a reviewer,
a note and an identifier), GovStack (14) and WHO (12) coverage, software-to-block consistency and export
freshness. `tools/check.py` runs it alongside the site checks. `tools/validate_schemas.py` validates the records against `schemas/*.json`; CI runs it after installing the `jsonschema` package.
