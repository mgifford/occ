# Terminology profile

Status: draft, 2026-12-04. Terminology is healthcare-specific infrastructure, not a database of codes.
It supports the openEHR record and FHIR exchange; it does not become the record.

## Responsibilities

| Component | Responsibility | Not responsible for |
| --- | --- | --- |
| openEHR | Clinical information modelling, archetypes, templates, persistence | Terminology content or code-system licensing |
| EHRbase | open-source openEHR repository | Being a terminology server or terminology authority |
| SNOMED CT | Clinical concepts and formal relationships | Record structure, exchange messaging, local governance |
| LOINC | Observation and laboratory concepts | Clinical diagnosis or record persistence |
| UCUM | Units of measurement | Quantities' clinical interpretation |
| ICD | Classification and statistical reporting | Longitudinal clinical recording |
| CIEL | Curated dictionary and mappings for global health | Replacing licensed national editions |
| Open Concept Lab | Collaborative dictionary management, mappings, distribution, FHIR terminology interface | Full SNOMED CT reasoning or authoring-platform functions |
| Snowstorm | SNOMED CT services: ECL, subsumption, hierarchies, editions, FHIR API | Collaborative cross-community dictionary governance |
| HL7 FHIR | Exchange and terminology service interfaces | Terminology content or record authority |
| DHIS2 | Aggregate population-health reporting | Patient-level clinical record or terminology authority |

Overlaps are real: OCL and Snowstorm both expose FHIR terminology APIs; FHIR and openEHR both have
APIs; CIEL and SNOMED CT both contain concepts. Overlap is not interchangeability.

## Capability profiles

Not every deployment needs every capability. Profiles let a jurisdiction buy only what its clinical
requirements justify.

### Minimum interoperability

- Code-system metadata and version identification.
- Concept lookup by code and system.
- Code validation against a named system and version.
- Value-set validation and expansion for reviewed sets.
- Stable identifiers in stored clinical data.
- A documented failure mode when the service is unavailable.

### Optional advanced

- Subsumption and hierarchical queries.
- ECL (SNOMED CT) and reference-set operations.
- Concept translation and cross-terminology mapping.
- Authoring, review and publication workflows.
- Offline or intermittently connected operation.
- Bulk distribution and local caching.

### Governance

- Edition approval, release notes and rollback.
- Clinical review of new concepts and mappings.
- Deprecation and inactive-code policy.
- Translation approval and language reference sets.
- Access audit and change history.

### Licensed content

Full SNOMED CT relationships, hierarchies and descriptions require a licence; GPS does not include them.
Do not make advanced SNOMED-only operations mandatory for an initial service unless a clinical
requirement justifies them.

## OCL and Snowstorm compared

Evidence states: **documented** (upstream documentation), **claim** (maintainer statement),
**tested** (OCC executed), **unknown**, **unsupported**.

| Capability | Open Concept Lab | Snowstorm |
| --- | --- | --- |
| Collaborative dictionary management | documented | not its primary purpose |
| Cross-terminology mapping | documented (ConceptMap, `$translate`) | unknown |
| FHIR terminology API | documented, beta (`$lookup`, `$validate-code`, `$expand`, `$translate`) | documented, read-only FHIR API |
| SNOMED CT-specific services | unknown | documented (specialist API, ECL, subsumption, editions) |
| ValueSet expansion | documented | documented |
| National extensions | documented | documented (multiple editions) |
| ECL | unknown | documented (ECL v2.0) |
| Subsumption | unknown | documented in the specialist API; FHIR `$subsumes` not verified |
| Multilingual | documented | documented |
| Self-hosting | documented | documented (Docker, Elasticsearch) |
| Offline operation | unknown | unknown |
| Operational requirements | not evaluated | Elasticsearch cluster; not evaluated |
| AI / MCP | OCL Mapper (beta) | snowstorm-mcp-server (Apache-2.0) |
| Governance | Open Concept Lab / OpenMRS community | SNOMED International |

No OCC test has been executed against either service. Versions checked 2026-12-04: OCL API
2.3.282, Snowstorm 11.0.0. Do not treat the table as conformance evidence.

## Deployment models

### A — OCL-led

OCL provides dictionary management, mappings, value sets and FHIR terminology operations. Suitable
where collaborative authoring and cross-system mapping matter more than formal SNOMED reasoning.
Snowstorm-specific needs (ECL, subsumption, full hierarchies) must be shown to be unnecessary or
handled elsewhere.

### B — Snowstorm-led

Snowstorm provides SNOMED CT and other code systems through its FHIR and specialist APIs. Collaborative
dictionary management, cross-terminology mapping and publication workflow need another tool or a
governed process. Do not assume Snowstorm provides OCL's authoring model.

### C — Complementary

OCL manages and maps; Snowstorm provides advanced SNOMED services. This requires explicit ownership
per code system, version alignment, routing and conflict rules. Two servers are justified only when
each has a distinct, tested role.

## openEHR and FHIR boundaries

- Archetypes and templates bind to external code systems; local archetype codes are not a substitute
  for external terminology identifiers.
- Store the code, code-system identifier, code-system version (or edition/release), the display term
  as recorded, and the value-set or mapping version used.
- Validate on entry where a service is available; never silently rewrite historical identifiers.
- When a service is unavailable, degrade to explicit unknown or cached validated bindings; do not
  invent a code or block urgent care without an audited fallback.
- Terminology release changes can alter display terms, inactivate concepts or change hierarchy. The
  record must retain what was recorded and why.

## Failure and portability

- Cache only content the licence permits; verify the right to host and redistribute before caching.
- Record which server, operation and version answered a validation request.
- Export local dictionaries, mappings and value sets in a documented format; do not make them
  hostage to a supplier.
- Test inactive codes, wrong systems, stale versions, missing translations and service outage.

## Open questions

- Which minimum capabilities are mandatory for a first deployment in a low-resource setting?
- How should OCL and Snowstorm be routed per code system without creating a central bottleneck?
- What evidence would justify two servers rather than one?
- Who owns the mapping when OCL and Snowstorm disagree?

## Governance roles

Terminology is not maintained by software alone. A sustainable service needs:

- **Clinical professionals** to approve concepts, value sets and mappings.
- **Terminologists** to manage relationships, reference sets and equivalence.
- **Health information managers** to maintain releases, history and corrections.
- **National standards bodies** to own editions, extensions and licences.
- **Ministry representatives** to fund and mandate the service.
- **Language specialists** to approve translations and display terms.
- **Software maintainers** to operate interfaces, backups and upgrades.
- **Data protection and security** to review access, audit and disclosure.
- **Patients and community representatives** to challenge unclear or harmful terminology.

Processes: propose a local concept, review a mapping, approve a translation, publish a value set,
release an edition, deprecate a concept, resolve disagreement, report an error, and retain historical
references. Decisions are recorded with reviewer, date and rationale; they are not delegated to
software developers or AI systems.

## AI-assisted terminology

Existing tools include OCL Mapper (beta), snowstorm-mcp-server, terminology search APIs and research
interfaces such as OLN.

Permitted uses: finding candidate concepts, exploring relationships, comparing releases, detecting
duplicate local concepts and drafting documentation. AI output is an **unverified suggestion** until a
named reviewer approves it. AI must not silently assign codes, alter records or approve mappings.

Prefer existing MCP servers to new OCC-specific ones. An MCP knowledge interface is not an operational
terminology service and must not receive identifiable patient data or restricted content.

## Institutional responsibility

A national terminology authority can retain local ownership while contributing to international
interoperability by publishing its edition, extensions, value sets and mapping policy, and by
participating in SNOMED International and openEHR/FHIR communities. It should not depend on one hosted
service or supplier for access to its own governed terminology.
