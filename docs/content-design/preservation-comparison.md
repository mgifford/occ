# Preservation comparison

- Baseline: `occ-preservation-2026-12-21-phase-1d1-adoption-navigation`
- Observation: `561799e3e90519e0fb5e79cf60b5c0b4286277134959301aea21461e0e52a8fc`
- Baseline observation digest: `dfd87b8fd28ec628d74905cc3fdb64e697274339ddb8edc001de2a5443f7c652`

This is a change report for review, not an automatic statement that the
change was approved. Removals, modifications and relocations need a
review decision; additions do not.

| Change | Count |
| --- | ---: |
| Added | 141 |
| Removed | 0 |
| Modified | 33 |
| Relocated | 0 |
| Needs review | 33 |

## By category

| Category | Added | Removed | Modified | Relocated |
| --- | ---: | ---: | ---: | ---: |
| anchor | 11 | 0 | 0 | 0 |
| api-file | 2 | 0 | 0 | 0 |
| contract | 0 | 0 | 1 | 0 |
| fragment-reference | 13 | 0 | 0 | 0 |
| linked-json | 2 | 0 | 0 | 0 |
| linked-resource | 5 | 0 | 6 | 0 |
| page-link | 22 | 0 | 0 | 0 |
| prose | 80 | 0 | 3 | 0 |
| public-json-hash | 2 | 0 | 19 | 0 |
| search-contract | 0 | 0 | 1 | 0 |
| section | 2 | 0 | 0 | 0 |
| structured-field | 0 | 0 | 3 | 0 |
| table | 2 | 0 | 0 | 0 |

## Changes

- **added / api-file** — `public-json:data/govstack-mappings.json`.
- **added / api-file** — `public-json:data/govstack-sources.json`.
- **added / linked-json** — `json-link:data/govstack-mappings.json`.
- **added / linked-json** — `json-link:data/govstack-sources.json`.
- **added / fragment-reference** — `reference:building-blocks.html -> building-blocks.html#GVM-WALLET-001`.
- **added / fragment-reference** — `reference:building-blocks.html -> building-blocks.html#GVM-WALLET-002`.
- **added / fragment-reference** — `reference:building-blocks.html -> building-blocks.html#GVM-WALLET-003`.
- **added / fragment-reference** — `reference:building-blocks.html -> building-blocks.html#GVM-WALLET-004`.
- **added / fragment-reference** — `reference:building-blocks.html -> building-blocks.html#GVM-WALLET-005`.
- **added / fragment-reference** — `reference:building-blocks.html -> building-blocks.html#GVM-WALLET-006`.
- **added / fragment-reference** — `reference:building-blocks.html -> building-blocks.html#GVM-WALLET-007`.
- **added / fragment-reference** — `reference:building-blocks.html -> building-blocks.html#govstack-beta-preview-provenance`.
- **added / fragment-reference** — `reference:building-blocks.html -> building-blocks.html#govstack-wallet-requirement-crosswalk`.
- **added / fragment-reference** — `reference:building-blocks.html -> building-blocks.html#mapping-rationale-and-checks`.
- **added / fragment-reference** — `reference:building-blocks.html -> building-blocks.html#recorded-discrepancies`.
- **added / fragment-reference** — `reference:building-blocks.html -> glossary.html#url`.
- **added / fragment-reference** — `reference:building-blocks.html -> requirements.html#OCC-GOVSTACK-WALLET-R001`.
- **added / anchor** — `building-blocks.html:GVM-WALLET-001`.
- **added / anchor** — `building-blocks.html:GVM-WALLET-002`.
- **added / anchor** — `building-blocks.html:GVM-WALLET-003`.
- **added / anchor** — `building-blocks.html:GVM-WALLET-004`.
- **added / anchor** — `building-blocks.html:GVM-WALLET-005`.
- **added / anchor** — `building-blocks.html:GVM-WALLET-006`.
- **added / anchor** — `building-blocks.html:GVM-WALLET-007`.
- **added / anchor** — `building-blocks.html:govstack-beta-preview-provenance`.
- **added / anchor** — `building-blocks.html:govstack-wallet-requirement-crosswalk`.
- **added / anchor** — `building-blocks.html:mapping-rationale-and-checks`.
- **added / anchor** — `building-blocks.html:recorded-discrepancies`.
- **modified / structured-field** — `gaps:G13:fields.deliverable`. Words: 28 → 38.
- **modified / structured-field** — `gaps:G13:fields.proof`. Words: 24 → 47.
- **modified / structured-field** — `gaps:G13:fields.why`. Words: 32 → 88.
- **modified / prose** — `gaps.html#open-gap-register::p#263`. Before: GovStack publishes an unversioned current page and named variant paths, but no machine-readable per-block version, publication date or maturity manifest was fou After: GovStack published pages still expose an unversioned current page and named variant paths; no machine-readable per-block version, publication date or maturity m Words: 32 → 88.
- **modified / prose** — `gaps.html#open-gap-register::dd#265`. Before: A GovStack-published version manifest or explicit version statement per block. Until then, OCC pins the current page at a checked_at date and lists the publishe After: A GovStack-published version manifest or explicit version statement per block. Until then OCC keeps the reviewed source register at data/govstack-sources.json f Words: 28 → 38.
- **modified / prose** — `gaps.html#open-gap-register::dd#267`. Before: Either each block records a verified version, date and maturity, or GovStack confirms that the unversioned current page is authoritative, with a review date. After: Each registered preview traces to a full commit, declared version, content snapshot and checked date; only supported values are filled in; the three records cov Words: 24 → 47.
- **added / section** — `building-blocks.html#govstack-beta-preview-provenance`. After: GovStack beta preview provenance
- **added / section** — `building-blocks.html#govstack-wallet-requirement-crosswalk`. After: GovStack Wallet requirement crosswalk
- **added / prose** — `building-blocks.html#capability-catalogue::p::482fe4a931fe`. After: Healthcare profile: read the profile
- **added / prose** — `gaps.html#open-gap-register::h4::a2372d894547`. After: Residual work
- **added / prose** — `gaps.html#open-gap-register::h4::a2372d894547`. After: Residual work
- **added / prose** — `gaps.html#open-gap-register::li::874fc8450654`. After: Observe the published (non-preview) pages for Specification Framework, Wallet and Document Management. The preview records do not establish what the published p
- **added / prose** — `gaps.html#open-gap-register::li::061993d956f9`. After: Establish the licence for Specification Framework; no licence file or statement was found at the pinned commit.
- **added / prose** — `gaps.html#open-gap-register::li::ebd14482212c`. After: Recheck the Wallet 2.0-draft and Document Management 0.6-draft previews when a release or migrated page supersedes them.
- **added / prose** — `gaps.html#open-gap-register::li::abcf5f09c1a3`. After: Extend the register, when evidence justifies it, to the other 13 GovStack building blocks that still have only unversioned published-page references.
- **added / prose** — `gaps.html#open-gap-register::li::b260c61d5192`. After: Add a reviewed change monitor that writes candidates separately and preserves this baseline when retrieval fails (#185).
- **added / prose** — `gaps.html#open-gap-register::li::87f9e35caf61`. After: Resolve the Document Management disagreement between the beta index summary, the preview metadata box and the declared conformance_modules without choosing one
- **added / prose** — `gaps.html#open-gap-register::h4::4664827f8e89`. After: Progress
- **added / prose** — `gaps.html#open-gap-register::li::5d7728b445df`. After: 2026-12-22: demo/govstack-wallet adds a deterministic synthetic decision simulation for the childhood-immunization journey. 16 of 16 synthetic expectations matc
- **added / prose** — `gaps.html#open-gap-register::li::e1150f530c9c`. After: The simulation covers a local decision model only. It uses synthetic inputs, a fixed clock and an illustrative freshness interval. It does not implement or test
- **added / prose** — `gaps.html#open-gap-register::li::3f3c2a367c57`. After: The manual keyboard, screen-reader, plain-language, language-change and assisted-service scripts in docs/profiles/wallet-manual-checks.md have not been run. No
- **added / prose** — `gaps.html#open-gap-register::li::5ca2b3284678`. After: Test the Wallet profile with an implementation of the core and relevant extensions, including issuer trust and status-list handling; no independent run exists.
- **added / prose** — `gaps.html#open-gap-register::li::8b4a4b0a0780`. After: Run the manual accessibility and assisted-service scripts with disabled participants and record the results separately.
- **added / prose** — `gaps.html#open-gap-register::li::58292ae6b805`. After: Resolve the open offline-freshness requirement gap, decision time limits with a clinical/legal reviewer, and obtain independent reproduction.
- **added / prose** — `building-blocks.html#govstack-beta-preview-provenance::h2::bc2077a6751e`. After: GovStack beta preview provenance
- **added / prose** — `building-blocks.html#govstack-beta-preview-provenance::p::001f156a122b`. After: Draft observations stay separate from published references. Every value is either sourced or recorded as missing, unknown or explicitly absent.
- **added / prose** — `building-blocks.html#govstack-beta-preview-provenance::p::d3b2c76e41f9`. After: Three GovStack beta previews were rechecked on 2026-12-22. The table records what the preview page itself displayed, its repository ref and snapshot, and which
- **added / prose** — `building-blocks.html#govstack-beta-preview-provenance::h3::87ec404d70d8`. After: Recorded discrepancies
- **added / prose** — `building-blocks.html#govstack-beta-preview-provenance::li::c7338aeae4ce`. After: GovStack Specification Framework: The beta index shows 'development @ c125e24' (7 characters); the preview page footer shows 'c125e243' (8 characters). Both poi
- **added / prose** — `building-blocks.html#govstack-beta-preview-provenance::li::b5aa116460f3`. After: Wallet: The beta index shows 'feat/v2.0 @ 180a420' (7 characters); the preview page footer shows '180a420b' (8 characters). Both point to full commit 180a420b56
- **added / prose** — `building-blocks.html#govstack-beta-preview-provenance::li::44bb4e5b4f0e`. After: Document Management: The beta index shows 'v0.6 @ 3785bbd' (7 characters); the preview page footer shows '3785bbd1' (8 characters). Both point to full commit 37
- **added / prose** — `building-blocks.html#govstack-beta-preview-provenance::li::6f2cf1d6b300`. After: Document Management: The beta index summary calls Document Management a 'Test draft, not yet migrated to a core and extensions'. The preview page metadata box s
- **added / prose** — `building-blocks.html#govstack-beta-preview-provenance::li::56b6b7ebfe29`. After: Document Management: The beta index uses the specification name 'Document Management' and the repository path bb-file-management; the preview Uniform Resource L
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::h2::38864b641178`. After: GovStack Wallet requirement crosswalk
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::p::630ec771af7b`. After: A candidate row is one edge between an OCC requirement and an upstream requirement or a recorded gap. One requirement may have many rows; one upstream requireme
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::p::4923424d3316`. After: Seven candidate mapping rows connect the proposed obligation OCC-GOVSTACK-WALLET-R001 to the Wallet 2.0-draft preview at 180a420b. They cover four independently
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::p::f9d373c241c3`. After: Relationship counts (rows, not products): candidate-match: 2 · partial-coverage: 3 · occ-addition: 1 · unresolved: 1.
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::h3::c08cfb092402`. After: Mapping rationale and checks
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::summary::95a7ba04a222`. After: GVM-WALLET-001 · Minimum disclosure · partial-coverage
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::p::099990899d58`. After: Rationale. The published Wallet requirement describes presenting a selected subset of claims. It is conditional on claiming the Verifiable Credentials extension
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::p::6cebc7025283`. After: Conditions. applies_when: remote-presentation or proximity-presentation; the wallet claims the verifiable-credentials extension
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::p::29cddcdb58d3`. After: Verification method. From a synthetic credential with several claims, request only the immunisation-status claim. Assert that fields beyond that claim are not d
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::p::c5a6219d6462`. After: Upstream wording. Wallet requirement 16 — modules/extensions/verifiable-credentials/functionalities/privacy-preserving-presentation.md line 15 (requirements[0]
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::p::c334c7d2816a`. After: Test outcome. not-tested; evidence: none recorded; no test run. Reviewer status. not-reviewed.
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::p::c334c7d2816a`. After: Test outcome. not-tested; evidence: none recorded; no test run. Reviewer status. not-reviewed.
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::p::c334c7d2816a`. After: Test outcome. not-tested; evidence: none recorded; no test run. Reviewer status. not-reviewed.
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::p::c334c7d2816a`. After: Test outcome. not-tested; evidence: none recorded; no test run. Reviewer status. not-reviewed.
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::p::c334c7d2816a`. After: Test outcome. not-tested; evidence: none recorded; no test run. Reviewer status. not-reviewed.
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::p::c334c7d2816a`. After: Test outcome. not-tested; evidence: none recorded; no test run. Reviewer status. not-reviewed.
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::p::c334c7d2816a`. After: Test outcome. not-tested; evidence: none recorded; no test run. Reviewer status. not-reviewed.
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::p::2e60c835ae02`. After: Source: Wallet (2.0-draft, revision 180a420b).
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::p::2e60c835ae02`. After: Source: Wallet (2.0-draft, revision 180a420b).
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::p::2e60c835ae02`. After: Source: Wallet (2.0-draft, revision 180a420b).
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::p::2e60c835ae02`. After: Source: Wallet (2.0-draft, revision 180a420b).
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::p::2e60c835ae02`. After: Source: Wallet (2.0-draft, revision 180a420b).
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::p::2e60c835ae02`. After: Source: Wallet (2.0-draft, revision 180a420b).
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::p::2e60c835ae02`. After: Source: Wallet (2.0-draft, revision 180a420b).
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::summary::d2c20ae40511`. After: GVM-WALLET-002 · Minimum disclosure · candidate-match
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::p::3da1f3484cf8`. After: Rationale. The draft core requirement makes the wallet show the holder which credential and which claims will be presented. Its upstream id is blank at this sou
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::p::67396256f252`. After: Conditions. none
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::p::67396256f252`. After: Conditions. none
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::p::67396256f252`. After: Conditions. none
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::p::69f86909a85b`. After: Verification method. Before consent, show the holder the credential and claim list for a synthetic presentation. Fail if the list names extra claims, is missing
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::p::19e03c17b2e9`. After: Upstream wording. show-credential-and-claims-before-presentation (provisional working label) — modules/core/functionalities/presenting-a-credential.md line 68 (
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::summary::30f60eefe489`. After: GVM-WALLET-003 · Status checking · candidate-match
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::p::7ee3c4a1f951`. After: Rationale. The draft extension requirement states a MUST to check the status of a verifiable credential that references a status list. It is a candidate match f
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::p::c5c06a8a427c`. After: Conditions. only a verifiable credential that references a status list
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::p::0ee1d67b0ca9`. After: Verification method. Present a synthetic credential that references a status list with a stale or unavailable response. Assert that no positive verification is
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::p::9349e2b789c3`. After: Upstream wording. check-status-of-credential-referencing-status-list (provisional working label) — modules/extensions/verifiable-credentials/functionalities/vc-
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::summary::141765c86aa6`. After: GVM-WALLET-004 · Status checking · partial-coverage
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::p::3558c3586ccc`. After: Rationale. The core draft requirement requires the wallet to show the holder which credentials are revoked or suspended. It covers the holder-visible part of cr
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::p::f27131a35f75`. After: Conditions. for every credential whose type defines a status mechanism
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::p::ddbcbd77aaa4`. After: Verification method. Give the synthetic wallet a revoked and a suspended credential. Assert that the holder can see the status and that the wallet does not offe
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::p::c6acd69d46b1`. After: Upstream wording. show-revoked-or-suspended-credential (provisional working label) — modules/core/functionalities/identifying-revoked-credentials.md line 13 (re
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::summary::24bd8db63874`. After: GVM-WALLET-005 · Offline freshness · unresolved
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::p::0c64dc7a6967`. After: Rationale. Wallet 2.0-draft describes proximity presentation where neither side may be online, but no located requirement bounds the age of a cached status chec
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::p::ccfe4f07e5e6`. After: Conditions. context: proximity presentation may occur where neither side is online; no freshness bound is specified
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::p::01510a8686cf`. After: Verification method. Freeze a synthetic clock just inside, exactly at and just outside a declared illustrative freshness interval. Assert that cached status bec
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::p::3206a0a0d7f3`. After: Upstream wording. No matching upstream requirement located — modules/extensions/proximity-presentation/introduction.md line 13 (context only: neither side may b
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::summary::0ae97c960cc6`. After: GVM-WALLET-006 · Record-access denial · occ-addition
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::p::8abb9358899a`. After: Rationale. Wallet governs what a holder presents to a verifier, but no located Wallet requirement states that a credential check cannot authorize access to a se
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::p::b2156ff8745a`. After: Verification method. After a successful minimum-disclosure credential check, use the same actor to request the longitudinal record and expect a separate denial
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::p::9809cc11a913`. After: Upstream wording. No upstream requirement; OCC addition. Declared level: not assigned; upstream status: not assigned.
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::summary::050072279e36`. After: GVM-WALLET-007 · Status checking · partial-coverage
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::p::460ce6eb1ee5`. After: Rationale. The core draft requirement requires the wallet to show which credentials have expired, using the credential's own dates. That covers expiry visibilit
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::p::cefaa70a42a8`. After: Verification method. Use a synthetic credential just inside and outside its validity dates. Assert that the expired credential is shown as expired and that a po
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::p::591153ae980c`. After: Upstream wording. show-expired-credential (provisional working label) — modules/core/functionalities/identifying-expired-credentials.md line 22 (requirements[1]
- **added / prose** — `building-blocks.html#govstack-wallet-requirement-crosswalk::p::99d29bcc5c76`. After: Read the mapping register (JSON) · Source register (JSON) · Mapping method and missing-value rules
- **added / table** — `building-blocks.html#govstack-beta-preview-provenance::table-1`. After: GovStack beta previews observed 2026-12-22; declarations are not a release or maturity claim
- **added / table** — `building-blocks.html#govstack-wallet-requirement-crosswalk::table-1`. After: Candidate mapping rows for OCC-GOVSTACK-WALLET-R001 against the Wallet 2.0-draft preview at 180a420b
- **added / linked-resource** — `data/govstack-mappings.json`.
- **added / linked-resource** — `data/govstack-sources.json`.
- **added / linked-resource** — `docs/profiles/wallet.md`.
- **added / linked-resource** — `docs/upstream/govstack-mappings.md`.
- **added / linked-resource** — `docs/upstream/govstack-provenance.md`.
- **modified / linked-resource** — `api/search-index.json`.
- **modified / linked-resource** — `api/summary.json`.
- **modified / linked-resource** — `data/catalogue.json`.
- **modified / linked-resource** — `data/gaps.json`.
- **modified / linked-resource** — `llms.txt`.
- **modified / linked-resource** — `pagefind/pagefind-entry.json`.
- **added / public-json-hash** — `data/govstack-mappings.json`.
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
- **modified / public-json-hash** — `data/blocks.json`.
- **modified / public-json-hash** — `data/catalogue.json`.
- **modified / public-json-hash** — `data/gaps.json`.
- **modified / contract** — `api/tools.json`.
- **modified / search-contract** — `search-index-metadata`. Before: {'counts': {'assessments': 7, 'blocks': 30, 'gaps': 33, 'governance': 62, 'governance-questions': 13, 'journeys': 16, 'migration-questions': 12, 'organizations' After: {'schema_version': '1.0', 'snapshot': '2026-12-22', 'counts': {'assessments': 7, 'blocks': 30, 'journeys': 16, 'research': 14, 'requirements': 67, 'gaps': 33, '
- **added / page-link** — `building-blocks.html::capability-catalogue::1: read the profile -> docs/profiles/wallet.md`. After: docs/profiles/wallet.md
- **added / page-link** — `building-blocks.html::govstack-beta-preview-provenance::1: Catalogue export (JSON) -> data/catalogue.json`. After: data/catalogue.json
- **added / page-link** — `building-blocks.html::govstack-beta-preview-provenance::1: Provenance method and questions -> docs/upstream/govstack-provenance.md`. After: docs/upstream/govstack-provenance.md
- **added / page-link** — `building-blocks.html::govstack-beta-preview-provenance::1: Read the source register (JSON) -> data/govstack-sources.json`. After: data/govstack-sources.json
- **added / page-link** — `building-blocks.html::govstack-beta-preview-provenance::1: URL -> glossary.html#url`. After: glossary.html#url
- **added / page-link** — `building-blocks.html::govstack-wallet-requirement-crosswalk::1: Mapping method and missing-value rules -> docs/upstream/govstack-mappings.md`. After: docs/upstream/govstack-mappings.md
- **added / page-link** — `building-blocks.html::govstack-wallet-requirement-crosswalk::1: No matching upstream requirement located -> https://github.com/GovStackWorkingGroup/bb-wallet/blob/180a420b565cb785eb07bff69355031f704dc878/modules/extensions/proximity-presentation/introduction.md#L13`. After: https://github.com/GovStackWorkingGroup/bb-wallet/blob/180a420b565cb785eb07bff69355031f704dc878/modules/extensions/proximity-presentation/introduction.md#L13
- **added / page-link** — `building-blocks.html::govstack-wallet-requirement-crosswalk::1: OCC-GOVSTACK-WALLET-R001 -> requirements.html#OCC-GOVSTACK-WALLET-R001`. After: requirements.html#OCC-GOVSTACK-WALLET-R001
- **added / page-link** — `building-blocks.html::govstack-wallet-requirement-crosswalk::1: Read the mapping register (JSON) -> data/govstack-mappings.json`. After: data/govstack-mappings.json
- **added / page-link** — `building-blocks.html::govstack-wallet-requirement-crosswalk::1: Source register (JSON) -> data/govstack-sources.json`. After: data/govstack-sources.json
- **added / page-link** — `building-blocks.html::govstack-wallet-requirement-crosswalk::1: Wallet -> https://beta.specs.govstack.global/bb/wallet/`. After: https://beta.specs.govstack.global/bb/wallet/
- **added / page-link** — `building-blocks.html::govstack-wallet-requirement-crosswalk::1: Wallet requirement 16 -> https://github.com/GovStackWorkingGroup/bb-wallet/blob/180a420b565cb785eb07bff69355031f704dc878/modules/extensions/verifiable-credentials/functionalities/privacy-preserving-presentation.md#L15`. After: https://github.com/GovStackWorkingGroup/bb-wallet/blob/180a420b565cb785eb07bff69355031f704dc878/modules/extensions/verifiable-credentials/functionalities/privac
- **added / page-link** — `building-blocks.html::govstack-wallet-requirement-crosswalk::1: check-status-of-credential-referencing-status-list (provisional working label) -> https://github.com/GovStackWorkingGroup/bb-wallet/blob/180a420b565cb785eb07bff69355031f704dc878/modules/extensions/verifiable-credentials/functionalities/vc-lifecycle.md#L23`. After: https://github.com/GovStackWorkingGroup/bb-wallet/blob/180a420b565cb785eb07bff69355031f704dc878/modules/extensions/verifiable-credentials/functionalities/vc-lif
- **added / page-link** — `building-blocks.html::govstack-wallet-requirement-crosswalk::1: show-credential-and-claims-before-presentation (provisional working label) -> https://github.com/GovStackWorkingGroup/bb-wallet/blob/180a420b565cb785eb07bff69355031f704dc878/modules/core/functionalities/presenting-a-credential.md#L68`. After: https://github.com/GovStackWorkingGroup/bb-wallet/blob/180a420b565cb785eb07bff69355031f704dc878/modules/core/functionalities/presenting-a-credential.md#L68
- **added / page-link** — `building-blocks.html::govstack-wallet-requirement-crosswalk::1: show-expired-credential (provisional working label) -> https://github.com/GovStackWorkingGroup/bb-wallet/blob/180a420b565cb785eb07bff69355031f704dc878/modules/core/functionalities/identifying-expired-credentials.md#L22`. After: https://github.com/GovStackWorkingGroup/bb-wallet/blob/180a420b565cb785eb07bff69355031f704dc878/modules/core/functionalities/identifying-expired-credentials.md#
- **added / page-link** — `building-blocks.html::govstack-wallet-requirement-crosswalk::1: show-revoked-or-suspended-credential (provisional working label) -> https://github.com/GovStackWorkingGroup/bb-wallet/blob/180a420b565cb785eb07bff69355031f704dc878/modules/core/functionalities/identifying-revoked-credentials.md#L13`. After: https://github.com/GovStackWorkingGroup/bb-wallet/blob/180a420b565cb785eb07bff69355031f704dc878/modules/core/functionalities/identifying-revoked-credentials.md#
- **added / page-link** — `building-blocks.html::govstack-wallet-requirement-crosswalk::2: Wallet -> https://beta.specs.govstack.global/bb/wallet/`. After: https://beta.specs.govstack.global/bb/wallet/
- **added / page-link** — `building-blocks.html::govstack-wallet-requirement-crosswalk::3: Wallet -> https://beta.specs.govstack.global/bb/wallet/`. After: https://beta.specs.govstack.global/bb/wallet/
- **added / page-link** — `building-blocks.html::govstack-wallet-requirement-crosswalk::4: Wallet -> https://beta.specs.govstack.global/bb/wallet/`. After: https://beta.specs.govstack.global/bb/wallet/
- **added / page-link** — `building-blocks.html::govstack-wallet-requirement-crosswalk::5: Wallet -> https://beta.specs.govstack.global/bb/wallet/`. After: https://beta.specs.govstack.global/bb/wallet/
- **added / page-link** — `building-blocks.html::govstack-wallet-requirement-crosswalk::6: Wallet -> https://beta.specs.govstack.global/bb/wallet/`. After: https://beta.specs.govstack.global/bb/wallet/
- **added / page-link** — `building-blocks.html::govstack-wallet-requirement-crosswalk::7: Wallet -> https://beta.specs.govstack.global/bb/wallet/`. After: https://beta.specs.govstack.global/bb/wallet/

