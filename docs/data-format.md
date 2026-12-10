# Catalogue data format (version 1.0)

The catalogue is a set of canonical JSON records plus generated views. It is designed to be readable, diffable and validatable with the Python standard library.

## Canonical files

| File | Role |
| --- | --- |
| `data/blocks.json` | Building blocks: shared public infrastructure, healthcare-specific infrastructure and proposed OCC capabilities. |
| `data/software.json` | Independently identified software projects and artefacts. |
| `data/who-dpi-h.json` | The twelve WHO DPI-H components and their candidate block mappings. |
| `data/assessments.json` | Versioned evidence records. Currently empty: OCC has executed no assessments. |
| `data/requirements.json` | Normative and informative requirements with stable `OCC-<BLOCK>-R<NNN>` identifiers. |
| `data/gaps.json` | Prioritized gaps, referencing block identifiers and, where relevant, software identifiers. |
| `data/catalogue.json` | **Generated** consolidated export. Do not edit. |
| `data/legacy/catalogue-0.3.0.json` | Frozen input used by `tools/migrate_catalogue.py`. |

Schemas: [`schemas/block.schema.json`](../schemas/block.schema.json), [`schemas/software.schema.json`](../schemas/software.schema.json), [`schemas/assessment.schema.json`](../schemas/assessment.schema.json), [`schemas/software-repositories.schema.json`](../schemas/software-repositories.schema.json).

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

- `kind` distinguishes a deployable implementation from a library, adapter, tooling, content or specification resource. A FHIR SDK is not a FHIR server.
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

## Research records

One record, one source. A record cites a paper, report or standard, not several; split further sources
into their own records and ids. Every record carries `retrieval` (`read`, `abstract-only`, `blocked` or
`not-attempted`), a nullable `verified_at` (the date the source was actually read), `review_note` (what
was checked) and `assisted_by` (`tool`, `model`, `role`, `at`) when a model drafted or changed it.
`doi`, `pmid` and `pmcid` are filled only from the source or an identifier lookup. Schema:
[`schemas/research.schema.json`](../schemas/research.schema.json).

Reviewers follow the same seven steps as [`GOVERNANCE.md`](../GOVERNANCE.md): one source per record;
start from the identifier; check findings and figures against the source; record a blocked page without
a verified date; leave unknown details empty; disclose who drafted it; and set `reviewed` last with a
name, a date and one line on what was checked. Figures are published only for `reviewed` records;
`tools/build.py` drops them from the HTML and the API for everything else.

`tools/check_citations.py` compares recorded titles, first authors, journals, years and DOIs with
PubMed/PMC and Crossref. It runs by hand, never during the build, reports mismatches and changes nothing:

```zsh
python3 tools/check_citations.py
```

## Evidence model

Assessments separate what is claimed from what is established. Each record carries an
`evidence_type`: `documented-capability`, `maintainer-claim`, `community-report`, `automated-test`,
`manual-assessment`, `independent-verification`, `production-deployment`, `unknown` or `failed`.
Records reference stable `requirement_ids` and keep the result (`pass`, `fail`, `partial`,
`not-tested`, `not-applicable`, `inconclusive`) separate from the evidence tier. Independent
verification requires an assessor, date and method; a failed result requires limitations. The
collection is empty because OCC has executed no assessment.

Schema: [`schemas/assessment.schema.json`](../schemas/assessment.schema.json). The tiers are
explained on the assurance page.

## Gaps

Each gap has `id`, `name`, `priority`, `blocks`, `why`, `deliverable` and `proof`. An optional
`software_ids` array names the software records a gap concerns (for example, records whose licence
is unverified). Gaps are proposals for investigation; they are not claims that no implementation exists.

## Assessments

An assessment links one software release to one block and specification, with an assessment type, method, result (`pass`, `fail`, `partial`, `not-tested`, `not-applicable`, `inconclusive`), artifacts and limitations. OCC does not generate results; the collection stays empty until real evidence exists.

## Generated export and compatibility

`data/catalogue.json` is rebuilt by `tools/build.py`. It keeps the legacy fields (`group`, `role`, `contract`, `test`, `gap`) for the original fifteen blocks so existing readers do not break, and adds the normalized structures. Its `schema_version` is `1.0.0`.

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
