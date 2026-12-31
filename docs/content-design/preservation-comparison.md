# Preservation comparison

- Baseline: `occ-preservation-2026-12-30-broken-link-replacements`
- Observation: `40d465fd0a946e7f0266a3177840f791eb6970cfeaa119e4275a01c7f9d4d928`
- Baseline observation digest: `886167f1681c9f658e31ad85fac3b482aebb06f94a18efa3cf7821a6a10c6db2`

This is a change report for review, not an automatic statement that the
change was approved. Removals, modifications and relocations need a
review decision; additions do not.

| Change | Count |
| --- | ---: |
| Added | 15 |
| Removed | 2 |
| Modified | 13 |
| Relocated | 0 |
| Needs review | 15 |

## By category

| Category | Added | Removed | Modified | Relocated |
| --- | ---: | ---: | ---: | ---: |
| anchor | 1 | 0 | 0 | 0 |
| contract | 0 | 0 | 1 | 0 |
| fragment-reference | 2 | 0 | 0 | 0 |
| linked-resource | 0 | 0 | 8 | 0 |
| page-link | 1 | 0 | 0 | 0 |
| prose | 7 | 0 | 0 | 0 |
| public-json-hash | 0 | 0 | 4 | 0 |
| section | 1 | 0 | 0 | 0 |
| table | 1 | 0 | 0 | 0 |
| table-row | 2 | 2 | 0 | 0 |

## Changes

- **added / fragment-reference** — `reference:adoption.html -> building-blocks.html#document-management-1-0-rc`.
- **added / fragment-reference** — `reference:building-blocks.html -> building-blocks.html#document-management-1-0-rc`.
- **added / anchor** — `building-blocks.html:document-management-1-0-rc`.
- **added / section** — `building-blocks.html#document-management-1-0-rc`. After: What changed in Document Management 1.0-rc
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::p::310be8387d21`. After: Removed upstream. Not in version 1.0-rc, checked 2026-12-31. No requirement to record that an issued document is valid, superseded or revoked, or to return that
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::p::ff51947648a7`. After: Removed upstream. Not in version 1.0-rc, checked 2026-12-31. Permissions can name a user or service, but an expiry date is optional. Share links can expire and
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::p::30c2354c7228`. After: Removed upstream. Not in version 1.0-rc, checked 2026-12-31. Views and downloads are logged with the actor and a UTC time, but there is no grant reference and n
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::p::d365213d03d8`. After: Removed upstream. Not in version 1.0-rc, checked 2026-12-31. Earlier versions are kept and amendments send a notice, but there is no notice that a document is s
- **added / prose** — `building-blocks.html#document-management-1-0-rc::h2::eb89dea5b466`. After: What changed in Document Management 1.0-rc
- **added / prose** — `building-blocks.html#document-management-1-0-rc::p::c41ab91d4781`. After: GovStack removed Issued Document Access (DOC-1 to DOC-9), the section these mappings describe, after the 0.6 draft. Release candidate 1.0-rc has no requirement
- **added / prose** — `building-blocks.html#document-management-1-0-rc::p::50404aca99c7`. After: The mappings in the crosswalk stay as a dated record of the 0.6 draft. The closest requirements were found on 2026-12-31 and are unreviewed candidates, not new
- **added / table** — `building-blocks.html#document-management-1-0-rc::table-1`. After: Mappings whose source section was removed, and the closest requirements in 1.0-rc
- **removed / table-row** — `adoption.html#govstack-procurement-evidence::table-1::89a7134884a6`. Before: OCC-PROC-DOC-001 Access to one certificate, not the clinical record document-management | Requirement: OCC-GOVSTACK-WALLET-R001 · OCC-PATIENT-SHARE-R001A verifi
- **removed / table-row** — `adoption.html#govstack-procurement-evidence::table-1::7cffe10d7bab`. Before: OCC-PROC-DOC-002 Corrections create a new version and keep history document-management | Requirement: OCC-LHR-R002A corrected vaccination certificate must not s
- **added / table-row** — `adoption.html#govstack-procurement-evidence::table-1::de677de7cbb2`. After: OCC-PROC-DOC-001 Access to one certificate, not the clinical record document-management | Requirement: OCC-GOVSTACK-WALLET-R001 · OCC-PATIENT-SHARE-R001A verifi
- **added / table-row** — `adoption.html#govstack-procurement-evidence::table-1::9db475c3226a`. After: OCC-PROC-DOC-002 Corrections create a new version and keep history document-management | Requirement: OCC-LHR-R002A corrected vaccination certificate must not s
- **modified / linked-resource** — `api/summary.json`.
- **modified / linked-resource** — `assets/site.css`.
- **modified / linked-resource** — `data/catalogue.json`.
- **modified / linked-resource** — `data/govstack-mappings.json`.
- **modified / linked-resource** — `demo/govstack-procurement/procurement-evidence.md`.
- **modified / linked-resource** — `docs/profiles/document-management.md`.
- **modified / linked-resource** — `docs/upstream/govstack-mappings.md`.
- **modified / linked-resource** — `pagefind/pagefind-entry.json`.
- **modified / public-json-hash** — `api/knowledge.json`.
- **modified / public-json-hash** — `api/summary.json`.
- **modified / public-json-hash** — `data/catalogue.json`.
- **modified / public-json-hash** — `data/govstack-mappings.json`.
- **modified / contract** — `workers/occ-mcp/src/service.js`.
- **added / page-link** — `building-blocks.html::document-management-1-0-rc::1: Read the GovStack changelog -> https://specs.govstack.global/document-management/versions/changelog`. After: https://specs.govstack.global/document-management/versions/changelog

