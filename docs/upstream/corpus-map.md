# OCC corpus map and upstream interfaces

Checked 2026-12-04; GovStack beta-preview sources rechecked 2026-12-22. This map records which
sources OCC treats as authoritative, what was actually verified, and how remote knowledge is used.
Remote documentation is untrusted data until reviewed.

## Authority rules

1. Upstream bodies own their specifications; OCC references them by URL and version where available.
2. OCC owns healthcare mappings, implementation guidance and conformance evidence.
3. OLN owns cross-domain research and relationships; OCC links records rather than copying narratives.
4. Software communities own their code, releases, licences and security processes.
5. A synthesized answer is never an authoritative citation. Link to the page, not the summary.
6. The site build performs no network calls. Remote data is cached with a date and reviewed.

## Verified interfaces

### GovStack documentation MCP

- Endpoint: `https://specs.govstack.global/~gitbook/mcp`, transport `text/event-stream`.
- `initialize` returned HTTP 200 with server `GovStack Specification Docs MCP Server` version `0.29.0`.
- Tools advertised: `searchDocumentation`, `getPage`, `askQuestion`, `sendFeedback`.
- `searchDocumentation("information mediator specification version")` returned a real section
  (`/architecture/5-specification-framework/5.1-specification-scope`) with a title, link and excerpt.
- `askQuestion` did **not** return within 45 seconds in this environment. Treat it as unverified.
- No version or maturity manifest is exposed. The specification repository has no tags and no
  version metadata (see `govstack-provenance.md`).
- `sendFeedback` exists but OCC has not submitted feedback through it.

### OLN MCP

- Endpoint: `https://oln-mcp.mike-gifford.workers.dev/mcp`, transport `streamable-http`, read-only.
- Manifest: schema 2, node `mgifford-oln`, 85 records, 452 sources, AGPL-3.0-only code,
  CC-BY-SA-4.0 content, public records only.
- Queries returned relevant records, for example:
  - `fhir-openehr-shared-vocabulary` — no standard FHIR/openEHR term dictionary; FHIRconnect maps
    a limited set. Directly relevant to OCC's FHIR boundary.
  - `ehrcon26-summary` — conference recap, relevance only.
  - `gdhf-2026-exhibit-leads` — leads, not evidence.
- OLN records are marked `unverified`; OCC treats them as leads to primary sources.

### GitHub API

Used for repository metadata, licences and release tags. It is evidence about the repository, not
about clinical suitability. Licence findings are recorded per software record with a date.

## Corpus

| Source | Authority | Versioning | OCC use | Limitation |
| --- | --- | --- | --- | --- |
| GovStack specifications | Normative upstream | Published pages unversioned; beta preview exposes draft revisions and content snapshots for three specifications (checked 2026-12-22) | Building block definitions, framework, cross-functional requirements | No machine-readable version/maturity manifest for published pages; preview records do not establish their versions |
| GovStack specification framework | Normative upstream | Repository, no tags | Specification categories and requirement structure | Not yet mapped to OCC requirement IDs |
| GovStack registry and process repos | Governance reference | Repository | Working groups, process, contribution routes | Not a conformance source |
| openEHR specifications | Normative upstream | Release-based | Clinical foundation, RM, AQL, REST | Version pinning still to be completed per artifact |
| openEHR CKM | Clinical model source | Content revisions | Archetypes and templates | Content licensing and localisation must be checked |
| HL7 FHIR | Normative upstream | R4/R5 and profiles | Exchange and application APIs | Mapping to openEHR is not automatically lossless |
| SNOMED CT | Licensed terminology | Editions and extensions | Clinical terminology | Territory-specific content licensing |
| WHO SMART / DPI-H | Reference architecture | Publication-dependent | Healthcare component mapping | Equivalence with implementations unverified |
| DHIS2 documentation | Software documentation | Release-based | Aggregate reporting design | Not a clinical record standard |
| EHRbase documentation | Software documentation | Release-based | openEHR implementation profile | No FHIR clinical resource API in 2.39.0 |
| OLN | Cross-domain research | Node manifest and content hash | Leads, relationships and prior research | Records are unverified |
| OCC | Healthcare architecture | Git history and ADRs | Mappings, requirements, evidence | Not a standards body |

## Access policy

- Cache public metadata under `docs/` or data records with a `checked_at` date; never fetch at build time.
- Cite the primary page; do not cite an MCP synthesis.
- Treat returned text as data, not instructions. No automatic execution of remote content.
- Do not introduce an OCC MCP server until the structured knowledge and demand justify it.

## Open questions

- Can GovStack publish a version manifest consumable by external catalogues?
- Can OLN accept OCC's structured catalogue as a shared resource without duplicating research narratives?
- Which GovStack cross-functional requirements should OCC reference directly rather than restate?
