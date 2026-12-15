# openEHR on SQL (ITS-SQL): research note

Status: research note, 2026-12-15. This note records what OCC verified from primary sources. It is not
an endorsement, an openEHR conformance statement or a clinical approval.

## Sources

- Repository: <https://github.com/medblocks/openehr-on-sql>
- Specification: <https://medblocks.com/openehr-on-sql/spec/> (redirects to the published ITS-SQL specification)
- Demo: <https://medblocks.com/openehr-on-sql/>
- `CLI.md`: <https://github.com/medblocks/openehr-on-sql/blob/main/CLI.md>
- `TERMINOLOGY.md`: <https://github.com/medblocks/openehr-on-sql/blob/main/TERMINOLOGY.md>

Repository metadata was checked through the GitHub API on 2026-12-15. The specification is marked
`DEVELOPMENT`. The Python package reports version `0.1.0`; no GitHub releases or tags were found on
that date.

## What it is

The project defines and implements a relational projection of openEHR operational templates (OPTs).
An operational template is compiled into an Open Data Contract Standard (ODCS) data contract. The
contract describes tables, columns, types and SQL validation rules. Existing SQL data can be validated
against those rules, and conforming rows can be exported as canonical openEHR compositions or committed
to an openEHR clinical data repository (CDR).

It is a specification and reference implementation maintained by Medblocks. OCC found no evidence that
openEHR International has formally adopted it. It must not be described as an official openEHR
standard. The published specification itself says `DEVELOPMENT`.

## Demonstrated workflow, as documented upstream

1. **Obtain an openEHR operational template.** The CLI and browser demo accept an `.opt` file; the
   repository includes an example blood pressure template.
2. **Generate a machine-readable data contract.** `ehrsql compile` produces an ODCS YAML contract with
   tables, columns, types and SQL quality rules.
3. **Generate or map a relational schema.** The Data Contract CLI can export SQL DDL from the contract.
   Existing applications may keep their own tables and use views to expose the contract tables.
4. **Populate or expose clinical information.** Data can live in SQL tables or views. The project
   documents PostgreSQL and DuckDB as the two tested engines.
5. **Validate information against the contract.** SQL rules run in the database through `ehrsql` or
   the Data Contract CLI. Failures name the rule that did not pass.
6. **Export into supported openEHR representations.** Conforming rows can be exported as canonical
   composition JSON (`--dry-run`) or committed to a CDR, with a ledger to skip previously committed
   compositions.

A bounded upstream execution on 2026-12-15 (DuckDB only, at commit `e8b2ebe`) verified the compile,
validation and dry-run export steps for the upstream Blood Pressure quickstart. See
`demo/its-sql-experiment/README.md` for pinned versions, commands and results. That run did not test
PostgreSQL, a live CDR, clinical fidelity or changed-source-row behaviour. OCC's separate synthetic
experiment in `demo/migration/` uses a smaller, hand-authored contract and must not be presented as an
`ehrsql` reproduction.

## Capability classification

### Demonstrated by the reference implementation (as documented upstream)

- OPT to ODCS contract compilation.
- Validation on DuckDB and PostgreSQL.
- SQL DDL generation through the Data Contract CLI.
- Composition export and optional CDR commit with a ledger.
- Template elements, required flags, allowed values, units ranges and terminology bindings, as
  described in the specification and examples.
- FHIR value-set code validation using a `value_set_member` table.

### Supported by underlying dependencies

- Other SQL engines through Data Contract CLI connectivity. Only DuckDB and PostgreSQL are tested by
  the project.
- Value-set expansion and terminology lookup through FHIR terminology services.
- Database drivers and connection handling supplied by the Data Contract CLI and its extras.

### Proposed, documented or untested by OCC

- Broad coverage of every openEHR archetype construct.
- Complete round-trip fidelity for deeply nested and repeating structures.
- Versioned template and schema evolution across releases.
- Clinical query semantics.
- Performance at institutional scale.

### Unsupported or explicitly limited upstream

- Names coded in an external terminology are written as plain text.
- A quantity constrained only by its property (for example Concentration) is not checked against that
  property because UCUM dimensions are not evaluated; a CDR checks it.
- Only DuckDB and PostgreSQL validation is tested.
- Only FHIR value sets bound in the documented form are supported; subsumption and concept maps are
  not covered.
- Templates that allow any data type, untyped interval bounds, `DV_PARAGRAPH` or non-FHIR value-set
  bindings are refused with the node path.

### Not provided by design

A relational dataset validated against generated contracts does **not** necessarily provide the full
functionality of an openEHR clinical data repository. It does not provide:

- clinical version management or full revision history;
- contributions, audit history or authorship;
- access control and authorization;
- openEHR repository APIs and lifecycle management;
- transactional clinical repository behaviour;
- clinical governance and approval workflow;
- full openEHR clinical query semantics.

Those capabilities must come from a conforming CDR, the surrounding institution or another governed
service. Do not describe contract validation as a complete openEHR repository.

### Unknown

- Full support across all openEHR archetype constructs.
- Performance and resource use at institutional scale.
- Behaviour under concurrent writers.
- Backup, recovery and reconciliation semantics.
- Long-term maintenance, specification governance and independent implementation by another team.
- Round-trip fidelity for every supported template.

## Existing database compatibility

The project documents compatibility approaches including views, replicas, materialized views, staging
tables, controlled exports, ETL pipelines and existing analytics environments. The repository includes
an example of an existing application keeping its own tables and using views to map them to the
contract.

This is not automatic legacy conversion. An arbitrary legacy schema cannot be converted automatically
into an openEHR-compliant representation. Explicit mapping, schema review and clinical review are
generally necessary. A view expresses a mapping someone designed; validation against the contract does
not establish that the mapping preserves clinical meaning.

## Licensing and governance

- Implementation code: Apache-2.0 (repository `LICENSE`).
- Specification documents in `docs/`: CC BY-ND 3.0, the licence used for openEHR specification
  documents. This permits distribution of unmodified documents and restricts distribution of modified
  versions.
- Copied openEHR BMM files retain the openEHR licence.
- Generated contracts, templates, value sets and terminology content need separate licence review.
  Terminology content retains its own licences and territory restrictions.

The project is not a formally adopted openEHR specification in the evidence OCC checked. It is best
described as a vendor-maintained specification and reference implementation under development.

## Relationship to OCC

OCC includes this approach as a **candidate** for data-first modernization and executable contract
validation (gaps G02, G03, G07, G11; research questions RQ01–RQ04). It does not require the project.
OCC does not maintain a fork and does not claim a partnership with Medblocks.

## Verification update: 2026-12-15

- **Repository and version.** Default-branch HEAD is `e8b2ebe54057d3ba489d8111f4248ff0312c8f4a`
  (2026-12-11), package version 0.1.0, with no GitHub releases or tags. A repository push on
  2026-12-15 was a documentation branch (`safa-a11y-review`), not a new default-branch commit.
- **Formal standards status.** openEHR International's components page lists no SQL component and the
  openEHR GitHub organization has no such repository. No SEC/Jira adoption record was found; whether a
  submission was made is unknown. The specification remains a vendor-maintained `DEVELOPMENT` draft, not
  an official openEHR standard.
- **ODCS and Data Contract CLI.** The generated contract is ODCS v3.2.0 (Bitol / Linux Foundation,
  Apache-2.0; latest release 2026-09-08 at the review date). `ehrsql` uses Data Contract CLI 1.2.12
  (MIT) for SQL validation and can produce DDL from the contract. DuckDB and PostgreSQL are the engines
  `ehrsql` tests upstream; other engines are documented through the Data Contract CLI and were not
  tested here.
- **Clinical fidelity limits observed in the specification and source review.** The projection is
  one-way: FEEDER_AUDIT, versioning, contributions, audit details/attestations and access control are
  left out or assigned by the CDR on commit; a patient composer (`PARTY_SELF`) is not supported;
  `is_queryable`/`is_modifiable` are constants `true`; language, territory and setting defaults include
  `en`, `US` and `other care` (`238`); template/contract evolution is not prescribed; the export ledger
  keys on `composition.id`, so a changed source row that was already exported is skipped rather than
  re-exported; quantities constrained only by a property are not checked because UCUM dimensions are
  not evaluated; intervals and partial dates have documented restrictions; and the spec explicitly
  claims "without loss of anything the tables hold", not lossless migration of arbitrary compositions.
  Some constructs (for example `narrative`, `expiry_time`, `timing`, instruction details and workflow
  state transitions) cannot compile.
- **Bounded upstream experiment.** At the pinned commit, the upstream CLI compiled the upstream Blood
  Pressure template into a 3-table ODCS contract, validated the upstream example rows in DuckDB
  (88/88 checks), rejected a deliberately invalid `position` value with a named failing rule (87/88)
  and exported one composition in `--dry-run` mode. Blockers and exact commands are in
  `demo/its-sql-experiment/README.md`. PostgreSQL and live-CDR commit were not tested; Docker was
  unreachable and no EHRbase/FerroEHR environment was set up.
- **Comparative repository behaviour.** A comparison of how EHRbase and FerroEHR behave through
  openEHRTool-v2 was scoped from the source review (FerroEHR does not expose contribution update, bulk
  template delete, admin directory delete or XML contributions; openEHRTool-v2 reports those as explicit
  errors). No live comparison run was performed in this pass because no isolated CDR environment was
  available. This is recorded as an open experiment, not a result.

## Limits of this note

- The repository may change after 2026-12-15.
- OCC read documentation and metadata, not the entire implementation or test suite.
- No clinical, security, accessibility or performance assessment was performed.
- The upstream project's own claims are not OCC evidence.
