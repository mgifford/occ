# Preservation comparison

- Baseline: `occ-preservation-2026-12-21-phase-1d1-adoption-navigation`
- Observation: `392ce7b17cade4839b1b2f3086356363c678e981a711a2a16417019ed8bc1a44`
- Baseline observation digest: `dfd87b8fd28ec628d74905cc3fdb64e697274339ddb8edc001de2a5443f7c652`

This is a change report for review, not an automatic statement that the
change was approved. Removals, modifications and relocations need a
review decision; additions do not.

| Change | Count |
| --- | ---: |
| Added | 32 |
| Removed | 0 |
| Modified | 32 |
| Relocated | 0 |
| Needs review | 32 |

## By category

| Category | Added | Removed | Modified | Relocated |
| --- | ---: | ---: | ---: | ---: |
| anchor | 2 | 0 | 0 | 0 |
| api-file | 1 | 0 | 0 | 0 |
| contract | 0 | 0 | 1 | 0 |
| fragment-reference | 3 | 0 | 0 | 0 |
| linked-json | 1 | 0 | 0 | 0 |
| linked-resource | 2 | 0 | 6 | 0 |
| page-link | 4 | 0 | 0 | 0 |
| prose | 16 | 0 | 3 | 0 |
| public-json-hash | 1 | 0 | 18 | 0 |
| search-contract | 0 | 0 | 1 | 0 |
| section | 1 | 0 | 0 | 0 |
| structured-field | 0 | 0 | 3 | 0 |
| table | 1 | 0 | 0 | 0 |

## Changes

- **added / api-file** — `public-json:data/govstack-sources.json`.
- **added / linked-json** — `json-link:data/govstack-sources.json`.
- **added / fragment-reference** — `reference:building-blocks.html -> building-blocks.html#govstack-beta-preview-provenance`.
- **added / fragment-reference** — `reference:building-blocks.html -> building-blocks.html#recorded-discrepancies`.
- **added / fragment-reference** — `reference:building-blocks.html -> glossary.html#url`.
- **added / anchor** — `building-blocks.html:govstack-beta-preview-provenance`.
- **added / anchor** — `building-blocks.html:recorded-discrepancies`.
- **modified / structured-field** — `gaps:G13:fields.deliverable`. Words: 28 → 38.
- **modified / structured-field** — `gaps:G13:fields.proof`. Words: 24 → 47.
- **modified / structured-field** — `gaps:G13:fields.why`. Words: 32 → 88.
- **modified / prose** — `gaps.html#open-gap-register::p#263`. Before: GovStack publishes an unversioned current page and named variant paths, but no machine-readable per-block version, publication date or maturity manifest was fou After: GovStack published pages still expose an unversioned current page and named variant paths; no machine-readable per-block version, publication date or maturity m Words: 32 → 88.
- **modified / prose** — `gaps.html#open-gap-register::dd#265`. Before: A GovStack-published version manifest or explicit version statement per block. Until then, OCC pins the current page at a checked_at date and lists the publishe After: A GovStack-published version manifest or explicit version statement per block. Until then OCC keeps the reviewed source register at data/govstack-sources.json f Words: 28 → 38.
- **modified / prose** — `gaps.html#open-gap-register::dd#267`. Before: Either each block records a verified version, date and maturity, or GovStack confirms that the unversioned current page is authoritative, with a review date. After: Each registered preview traces to a full commit, declared version, content snapshot and checked date; only supported values are filled in; the three records cov Words: 24 → 47.
- **added / section** — `building-blocks.html#govstack-beta-preview-provenance`. After: GovStack beta preview provenance
- **added / prose** — `gaps.html#open-gap-register::h4::a2372d894547`. After: Residual work
- **added / prose** — `gaps.html#open-gap-register::li::874fc8450654`. After: Observe the published (non-preview) pages for Specification Framework, Wallet and Document Management. The preview records do not establish what the published p
- **added / prose** — `gaps.html#open-gap-register::li::061993d956f9`. After: Establish the licence for Specification Framework; no licence file or statement was found at the pinned commit.
- **added / prose** — `gaps.html#open-gap-register::li::ebd14482212c`. After: Recheck the Wallet 2.0-draft and Document Management 0.6-draft previews when a release or migrated page supersedes them.
- **added / prose** — `gaps.html#open-gap-register::li::abcf5f09c1a3`. After: Extend the register, when evidence justifies it, to the other 13 GovStack building blocks that still have only unversioned published-page references.
- **added / prose** — `gaps.html#open-gap-register::li::b260c61d5192`. After: Add a reviewed change monitor that writes candidates separately and preserves this baseline when retrieval fails (#185).
- **added / prose** — `gaps.html#open-gap-register::li::87f9e35caf61`. After: Resolve the Document Management disagreement between the beta index summary, the preview metadata box and the declared conformance_modules without choosing one
- **added / prose** — `building-blocks.html#govstack-beta-preview-provenance::h2::bc2077a6751e`. After: GovStack beta preview provenance
- **added / prose** — `building-blocks.html#govstack-beta-preview-provenance::p::001f156a122b`. After: Draft observations stay separate from published references. Every value is either sourced or recorded as missing, unknown or explicitly absent.
- **added / prose** — `building-blocks.html#govstack-beta-preview-provenance::p::d3b2c76e41f9`. After: Three GovStack beta previews were rechecked on 2026-12-22. The table records what the preview page itself displayed, its repository ref and snapshot, and which
- **added / prose** — `building-blocks.html#govstack-beta-preview-provenance::h3::87ec404d70d8`. After: Recorded discrepancies
- **added / prose** — `building-blocks.html#govstack-beta-preview-provenance::li::c7338aeae4ce`. After: GovStack Specification Framework: The beta index shows 'development @ c125e24' (7 characters); the preview page footer shows 'c125e243' (8 characters). Both poi
- **added / prose** — `building-blocks.html#govstack-beta-preview-provenance::li::b5aa116460f3`. After: Wallet: The beta index shows 'feat/v2.0 @ 180a420' (7 characters); the preview page footer shows '180a420b' (8 characters). Both point to full commit 180a420b56
- **added / prose** — `building-blocks.html#govstack-beta-preview-provenance::li::44bb4e5b4f0e`. After: Document Management: The beta index shows 'v0.6 @ 3785bbd' (7 characters); the preview page footer shows '3785bbd1' (8 characters). Both point to full commit 37
- **added / prose** — `building-blocks.html#govstack-beta-preview-provenance::li::6f2cf1d6b300`. After: Document Management: The beta index summary calls Document Management a 'Test draft, not yet migrated to a core and extensions'. The preview page metadata box s
- **added / prose** — `building-blocks.html#govstack-beta-preview-provenance::li::56b6b7ebfe29`. After: Document Management: The beta index uses the specification name 'Document Management' and the repository path bb-file-management; the preview Uniform Resource L
- **added / table** — `building-blocks.html#govstack-beta-preview-provenance::table-1`. After: GovStack beta previews observed 2026-12-22; declarations are not a release or maturity claim
- **added / linked-resource** — `data/govstack-sources.json`.
- **added / linked-resource** — `docs/upstream/govstack-provenance.md`.
- **modified / linked-resource** — `api/search-index.json`.
- **modified / linked-resource** — `api/summary.json`.
- **modified / linked-resource** — `data/catalogue.json`.
- **modified / linked-resource** — `data/gaps.json`.
- **modified / linked-resource** — `llms.txt`.
- **modified / linked-resource** — `pagefind/pagefind-entry.json`.
- **added / public-json-hash** — `data/govstack-sources.json`.
- **modified / public-json-hash** — `api/gaps.json`.
- **modified / public-json-hash** — `api/governance.json`.
- **modified / public-json-hash** — `api/journeys.json`.
- **modified / public-json-hash** — `api/knowledge.json`.
- **modified / public-json-hash** — `api/organizations.json`.
- **modified / public-json-hash** — `api/related.json`.
- **modified / public-json-hash** — `api/requirements.json`.
- **modified / public-json-hash** — `api/research-programme.json`.
- **modified / public-json-hash** — `api/research.json`.
- **modified / public-json-hash** — `api/search-index.json`.
- **modified / public-json-hash** — `api/software.json`.
- **modified / public-json-hash** — `api/summary.json`.
- **modified / public-json-hash** — `api/technologies.json`.
- **modified / public-json-hash** — `api/tools.json`.
- **modified / public-json-hash** — `api/transitions.json`.
- **modified / public-json-hash** — `api/who-dpi-h.json`.
- **modified / public-json-hash** — `data/catalogue.json`.
- **modified / public-json-hash** — `data/gaps.json`.
- **modified / contract** — `api/tools.json`.
- **modified / search-contract** — `search-index-metadata`. Before: {'counts': {'assessments': 7, 'blocks': 30, 'gaps': 33, 'governance': 62, 'governance-questions': 13, 'journeys': 16, 'migration-questions': 12, 'organizations' After: {'schema_version': '1.0', 'snapshot': '2026-12-22', 'counts': {'assessments': 7, 'blocks': 30, 'journeys': 16, 'research': 14, 'requirements': 67, 'gaps': 33, '
- **added / page-link** — `building-blocks.html::govstack-beta-preview-provenance::1: Catalogue export (JSON) -> data/catalogue.json`. After: data/catalogue.json
- **added / page-link** — `building-blocks.html::govstack-beta-preview-provenance::1: Provenance method and questions -> docs/upstream/govstack-provenance.md`. After: docs/upstream/govstack-provenance.md
- **added / page-link** — `building-blocks.html::govstack-beta-preview-provenance::1: Read the source register (JSON) -> data/govstack-sources.json`. After: data/govstack-sources.json
- **added / page-link** — `building-blocks.html::govstack-beta-preview-provenance::1: URL -> glossary.html#url`. After: glossary.html#url

