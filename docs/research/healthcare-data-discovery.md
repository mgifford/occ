# Healthcare data discovery, quality and general data infrastructure

Status: research note, 2026-12-15. Repository and licence metadata was read through the GitHub API on
2026-12-15. OCC did not execute these tools. Descriptions are bounded by upstream documentation and
OCC's software records; suitability for a particular institution remains unverified.

## Primary sources

- OHDSI WhiteRabbit: <https://github.com/OHDSI/WhiteRabbit>
- OHDSI Usagi: <https://github.com/OHDSI/Usagi>
- OHDSI Data Quality Dashboard: <https://github.com/OHDSI/DataQualityDashboard>
- Apache NiFi: <https://github.com/apache/nifi>
- Debezium: <https://github.com/debezium/debezium>
- OpenRefine: <https://github.com/OpenRefine/OpenRefine>
- dlt: <https://github.com/dlt-hub/dlt>
- Soda Core: <https://github.com/sodadata/soda-core>
- Open Data Contract Standard: <https://github.com/bitol-io/open-data-contract-standard>
- Data Contract CLI: <https://github.com/datacontract/datacontract-cli>
- OpenHIM: <https://github.com/jembi/openhim-core-js>
- Synthea: <https://github.com/synthetichealth/synthea>
- Inferno Framework: <https://github.com/inferno-framework/inferno-core>
- FHIR Crucible: <https://github.com/fhir-crucible/crucible>

## Why this matters for transition

Migration work starts with evidence about existing information: what exists, what it means, what is
missing and what can be extracted lawfully. OCC records candidate tools in the existing software
catalogue rather than requiring any of them. No institution needs all of these tools, and no
particular deployment model (cloud, Kubernetes, microservices or streaming) is required.

## OHDSI: discovery, terminology mapping and data quality

| Tool | Intended role | Evidence and limits |
| --- | --- | --- |
| OHDSI WhiteRabbit | Database profiling and ETL design | Apache-2.0; long-lived specialist tool; latest GitHub release was a pre-release on 2026-09-28. Profiling output may contain sensitive values. |
| OHDSI Usagi | Mapping local codes to standard vocabulary concepts | Licence file not found at the checked revision; long-lived tool; automated suggestions require human review. |
| OHDSI Data Quality Dashboard | Completeness, conformance and plausibility checks | Licence file not found at the checked revision; latest release v2.9.1 on 2026-10-17. |

OHDSI's experience with heterogeneous healthcare information is useful for OCC in four ways:

- profile schemas before proposing a target;
- separate database discovery from terminology mapping;
- treat completeness, conformance and plausibility as distinct checks;
- require human clinical review of automated mapping suggestions and iterate on quality findings.

**Observational research models are not operational clinical records.** OMOP is designed for
observational research and analytics. It is not OCC's operational clinical architecture and does not
replace openEHR clinical information models, versioning, contributions, access control or care
workflow. Tools oriented to OMOP can inform migration discovery and data quality without becoming the
system of record. Conversely, OCC does not adopt OMOP as a replacement for its clinical foundation.

## General-purpose data infrastructure

| Tool | Role | Licence and maintenance notes |
| --- | --- | --- |
| Apache NiFi | Data flow and mediation | Apache-2.0; established infrastructure; latest release 2.13.0 on 2026-11-26. Adds operational components and requires capacity. |
| Debezium | Change data capture | Apache-2.0; established infrastructure; active repository. GitHub releases API did not list releases on 2026-12-15; check upstream release channels. |
| OpenRefine | Data cleaning and reconciliation | BSD-3-Clause; mature specialist tool; latest release 3.10.1 on 2026-03-04. Manual processing needs provenance and review. |
| dlt | Data loading library | Apache-2.0; mature specialist library; latest release 1.33.0 on 2026-12-02. Pipeline code and credentials require governance. |
| Soda Core | Data quality checks | Elastic License 2.0, a source-available licence, not OSI open source; latest release v4.35.0 on 2026-12-15. Verify terms before adoption. |

These tools can support extraction, reconciliation, synchronization, data quality and provenance.
OCC does not require all of them and does not add them to the standard deployment. For low-capacity
settings, simple views, controlled exports and a small validation script may be safer and less
expensive than a streaming platform. For high-volume coexistence, change capture or orchestration
may be justified by measured need.

## Data contracts

- **Open Data Contract Standard (ODCS)**: Apache-2.0 specification; current published version
  v3.2.0 (2026-09-08), independently governed under Bitol/LF AI & Data Foundation. It defines
  machine-readable schema, quality, ownership, support and related metadata.
- **Data Contract CLI**: MIT tool for validating, testing and exporting from contracts; latest
  release v1.2.12 on 2026-12-03. It implements ODCS-related testing, but supported engines and
  versions must be pinned.

Data contracts can express acceptance criteria and executable validation, but a contract does not by
itself create an openEHR clinical repository. Contract evolution, compatibility and the source
clinical model need governance. OCC's synthetic experiment uses a small illustrative contract that
is not claimed to conform to ODCS; extending it to a published ODCS version is a remaining
investigation.

## Healthcare integration and testing

| Tool | Role | Verification |
| --- | --- | --- |
| OpenHIM | Health information mediator | MPL-2.0; latest release v8.5.0 on 2024-09-16; repository active through 2026. Used in OpenHIE contexts; OCC has not verified a deployment. |
| Synthea | Synthetic patient data generation | Apache-2.0; latest release on 2026-11-25. Synthetic data does not reproduce real clinical complexity or safety risk. |
| Inferno Framework | FHIR conformance testing | Apache-2.0; latest release v1.7.0 on 2026-12-14. Maintained; preferred over historical FHIR testing projects. |
| FHIR Crucible | Historical FHIR testing application | Repository archived in 2023 and no licence verified. Not added to the software catalogue; no unmet requirement justified its inclusion. |

## Sustainability and operational efficiency

No CPU, memory, storage, network or staffing measurements were taken for these tools. The
synthetic experiment in `demo/migration/` used a temporary SQLite database and standard-library
Python only; its measured cost in this repository is one short local process, not an institutional
estimate. Choosing open-source, cloud or incremental approaches does not by itself reduce
environmental impact. Compare measured resource use, duplicate data retention, backup needs,
hardware reuse, low-bandwidth operation, local deployment, maintenance staffing and dependency
complexity before committing.

## Limits

- GitHub stars, contributor counts and recent commits are not evidence of production readiness.
- Licence metadata from a repository API is not a legal review; some repositories had no recognised
  licence file.
- OCC did not test interoperability, accessibility, security or clinical suitability of these tools.
- Upstream status and release history may change after 2026-12-15.
