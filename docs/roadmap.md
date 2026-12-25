# OCC programme roadmap

The brief covers several phases. This roadmap keeps work reviewable: each item is independently useful, has an owner-supplied acceptance check, and states its dependencies. It is a plan, not evidence of completion.

## Status

**Delivered:** normalized blocks, software, WHO mappings and schemas; validator; generated catalogue; patient journeys and all 14 illustrated journey pages with previous/next navigation; evidence model; assurance and procurement guidance; governance; change plan; diagrams and 24 themed SVGs; licence backlog; dark-mode and multilingual ADRs; dark mode; terminology T1/T2 specification; patient Stage 1, research registry and procurement criteria; clinically led design position, handover test design; SEO/AEO fundamentals; health and DPG snapshots (44 of 47 scored; 47 with coverage and provenance metadata); bounded Technical Profiles (43 of 47 measured/partial); read-only MCP Worker (19 tools, 15 resources), live endpoint and discovery files; reusable Community Health card component; 28 of 47 software records with source-backed capabilities; sortable health snapshot table with accessible headers; five-record assessment starter pack marked proposed and not tested; glossary page and first-use acronym definitions; weekly internal/external link checker; 61 evidence tests; v2 dry-run review (15 provisional, 32 insufficient-evidence; no published v2 score).

**In review:** none. PR #83 merged the review fixes; all merged work is on `main`; automated confidence-gate evidence is recorded below.

**Known blockers:** DHIS2 execution (Docker Desktop cannot start); GovStack versions/maturity have no machine-readable manifest; 16 software licences remain parked; manual accessibility and patient participation need people.

## Priority order

The phases are a map, not a queue. This is the recommended order when capacity is limited.

| Order | Work | Why now | Depends on |
| --- | --- | --- | --- |
| 0 | Confidence gate: automated checks done; recruit external reviewers | All feature/evidence claims are public; automated evidence is complete but human sign-off is not | People |
| 1 | V2 method agreement and evidence batches | The dry run has 15 provisional records; weights, gate, governance and external-tracker treatment need agreement before publication | Reviewers + Atlas |
| 2 | Terminology T2 clinical review, then T3 execution | T2 specification/fixtures complete; needs terminologist and service | Reviewer + service |
| 3 | Assessment starter pack: review the five proposed tests, then execute | Proves schema, validator and rendering without inventing results; execution needs environments and people | P2-2 |
| 4 | X-6 completion: Search Console and snippet sampling | Metadata and allow-all crawler policy implemented; external validation remains | Owner account |
| 5 | Evaluate OHS, AI Commons, Calibrate and Isaree as optional application/AI layers | FHIR-native tooling can accelerate the edge, but only with the openEHR record authoritative; Isaree needs evidence | P4-1 |
| 6 | PE-7 illustrated journeys: review the completed 14-page set | All pages are built; clinical, patient and accessibility review must precede any validated-use claim | Confidence gate |
| 7 | Platform: Community Health/capability review, US English pass, multilingual implementation | After content/review freeze | Content freeze |
| 8 | Evidence tests: DHIS2, PROM/correction | Blocked on Docker/licensing | Environment |
| 9 | Upstream collaboration and remaining licences | Long external cycles | Approval |

### Do not start yet

- Treating the 14 illustrated pages as validated case studies before clinical, patient and accessibility review.
- A production patient portal or any clinical backend on GitHub Pages.
- A terminology server before the content licence and synthetic fixtures are settled.
- Multilingual string extraction before the homepage and journeys stop changing.
- More architecture diagrams while the patient-facing explanation is still being rewritten.

## Issue map

Phases are numbered for stable references, but the work is organised around the problem it addresses.

| Issue | Who feels it | Work | Phase |
| --- | --- | --- | --- |
| Repeated history and fragmented portals | Patients, caregivers, clinicians | Patient-first homepage, reuse requirement, burden measure | 8, 5 |
| Referral uncertainty and lost follow-up | Patients, referring clinicians | Traceable referral ownership and status; journey C | 8 |
| Results without review or explanation | Patients, clinicians | Result status, contact route, correction; journey D | 8 |
| Caregiver access and coercion risk | Patients, caregivers | Separate scoped credentials, revocation; journey E | 8 |
| Digital exclusion and offline care | Rural, disabled, older, low-income people | Assisted route, offline journey, accessibility tests | 8, 6 |
| Clinical meaning and terminology licensing | Patients, institutions, vendors | Terminology profile, OCL/Snowstorm evidence, licensing | 7 |
| Unverified interoperability claims | Procurers, clinicians, patients | DHIS2, terminology and integration tests | 3, 7 |
| Institutional adoption and procurement | Governments, institutions | Procurement, change plan, patient criteria | 5, 8 |
| Platform accessibility and language | Disabled people, language minorities | Dark-mode SVG phase 2, multilingual implementation | 6 |

## Status at a glance

| Phase | State | Next |
| --- | --- | --- |
| 1 Foundation | Complete: ADRs, classification, journeys, layers, provenance | GovStack version manifest (blocked upstream) |
| 2 Specs, evidence, knowledge | Complete: requirements, evidence tiers, corpus, skills, five proposed assessments | Review and execute proposed tests |
| 3 Demonstration | EHRbase executed; DHIS2 not executed | DHIS2 needs working Docker |
| 4 Reusable infrastructure | Profiles, exchange, QR/SHL, IPS mapping done; OHS/AI fit reviewed | P4-4 synthetic integration test; no implementation tested |
| 5 Ecosystem and procurement | Procurement, governance, change plan, upstream drafts | Upstream submission and patient procurement |
| 6 Inclusive presentation | Dark mode and SVG phase 2 merged; i18n ADR | Multilingual implementation after content freeze |
| 7 Terminology | T1 and T2 spec/fixtures complete | Clinical review and T3 execution |
| 8 Patient experience | Stage 1, research, criteria, five illustrations, handover tests; all 14 illustrated journeys built | Review illustrated set; PROM/correction blocked |
| 9 Clinical leadership | Position, requirements, gap, handover design | Clinician review and tests |
| X Diagrams | 10 planned: 9 produced, 1 covered by an illustration; 6 additional produced | Human visual review later |
| X Licences/registry | 5 resolved, 7 parked with evidence | Manual registry checks |
| X Manual AT | Automated axe/theme/reflow/keyboard gate passed; manual AT not started | Needs a person and assistive technology |
| X Review | Automated gate done; external reviewers not recruited | Recruit 3 reviewers (X-11) |
| X SEO/AEO | Automated canonical/JSON-LD/sitemap pass; allow-all crawler policy; Search Console not verified | Snippets and Search Console |
| X Link check | Weekly internal/external workflow live; 0 broken after URL repair | Fix regressions when the weekly issue opens |
| X Health/DPG snapshot | 44 of 47 scored; 47 with coverage/provenance metadata; 11 DPGs; 61 evidence tests | V2 method review; 32 records need more evidence; accessibility assessment not measured |
| X Technical Profile | 43 of 47 measured/partial; 4 not-measured; language/technology filters and API/MCP tools | Resolve or retire the four unmeasured records; SBOMs remain |
| X V2 dry run | 15 provisional, 32 insufficient-evidence; no published score | Agree weights, 60% gate and external-tracker policy |

## Phase 1 — architectural foundation

| ID | Task | Depends on | Acceptance evidence |
| --- | --- | --- | --- |
| P1-1 | Pin GovStack specification version, date and maturity per block | — | Every `govstack-*` block has a verified version and maturity, or a dated decision that only an unversioned page exists |
| P1-2 | Populate external registry links and review cadence | — | Each reference implementation has checked GovStack/DPG/openEHR registry entries with a `checked_at` date |

**P1-1 progress (2026-12-04):** published variant paths recorded for all 14 GovStack blocks with a dated
decision; no machine-readable version or maturity manifest exists upstream. See
`docs/upstream/govstack-provenance.md`. Gap G13 remains open.

**P1-1 progress (2026-12-22):** the GovStack beta preview exposes three draft snapshots with source
revisions and content snapshots (Specification Framework 1.0-draft.1, Wallet 2.0-draft, Document
Management 0.6-draft). They are recorded separately from published pages in
`data/govstack-sources.json`, so a reviewer can trace each preview to its repository commit and
distinguish it from a release. Release dates, the framework licence, most maturity values and the
published-page versions remain unresolved; G13 lists the residual work and stays open.

**P2-6 progress (2026-12-05):** 164 documents across journeys, research, blocks, requirements, gaps and software; controlled vocabulary; 982 typed explicit/inferred edges; static `/api` endpoints; MCP search and relationship tools; regression tests. Lexical only, not a clinical inference system.

**P2-1 progress (2026-12-04):** requirement identifiers and the 20-section block template are in place,
with 23 requirements covering all 15 healthcare/OCC blocks and six healthcare-relevant GovStack profiles.
Direct-reuse GovStack blocks intentionally carry no OCC-specific requirement; upstream requirements apply.

## Phase 2 — specifications, evidence and knowledge

| ID | Task | Depends on | Acceptance evidence |
| --- | --- | --- | --- |
| P2-1 | 20-part block specification template and stable requirement IDs | P1-3 | Template published; requirement IDs resolve in the validator; normative vs informative marked |
| P2-2 | Evidence model: documented capability, vendor claim, community report, automated test, independent verification, manual assessment, production evidence, unknown, failed | P2-1 | Assessment schema and software page show evidence type separately from coverage and licensing |
| P2-3 | Verify GovStack MCP endpoint, connect OLN, publish a corpus map | P1-1 | Connectivity and citation quality recorded; corpus map lists authoritative source, status, version and limitation |
| P2-4 | OCC-specific AI skills for architecture, GovStack alignment, clinical modelling, FHIR, evaluation and adoption | P2-1, P2-3 | Skills exist separately from upstream knowledge and carry an untrusted-source boundary |
| P2-5 | Assessment starter pack: 3–5 proposed records | P2-2 | Schema-valid records marked `proposed-not-tested`; no conformance or clinical claim; validates schema, validator and page rendering |
| P2-6 | Shared knowledge search, relationships, API and MCP discovery | P2-1 | One deterministic index; lexical search with explanations; typed graph; static API and Worker routes; regression tests; no invented records |

**P2-2 progress (2026-12-04):** evidence tiers, requirement-linked assessment schema, validator guards
and an assurance-page explanation are in place. The collection contains five proposed, not-tested records; no assessment result exists.

**P2-3 progress (2026-12-04):** GovStack MCP connectivity and tool inventory verified; its search cites
real specification sections, while `askQuestion` timed out and no version manifest exists. OLN MCP manifest
and sample records verified. Corpus map published at `docs/upstream/corpus-map.md`; OCC skills remain.

**P2-4 progress (2026-12-04):** five OCC skills (architecture, GovStack alignment, software evaluation,
conformance evidence, adoption planning) separated from upstream knowledge, with a manifest and
untrusted-source boundary. Review and installation remain operator decisions.

**P2-4 progress (2026-12-22):** the five existing skill IDs now have an explicit use/ownership/minimum
input/reference/output/evidence-limit/reviewer contract, a shared `skills/shared/occ-concepts.md`
reference, machine-checked shared dependencies and routing fixtures. The optional with/without
guidance evaluation is documented but not run. No new skill or MCP execution surface was added.

**P2-5 progress (2026-12-07):** Five schema-valid proposed test records cover EHRbase/openEHR, Snowstorm/FHIR terminology, HAPI FHIR exchange, OpenCR registry matching and X-Road information mediation. Each now has explicit acceptance evidence and limitations; all remain `proposed-test` and `not-tested`, with no assessor or result. Review findings and execution gaps are recorded in `docs/reviews/assessment-starter-review.md`. No assessment has been executed.

## Phase 3 — demonstration and conformance

| ID | Task | Depends on | Acceptance evidence |
| --- | --- | --- | --- |
| P3-1 | Execute DHIS2: metadata bootstrap, validation rule, submission, correction, audit | working Docker, P1-3 | Recorded run with HTTP results, period value, audit history and correction; no patient identifiers |
| P3-2 | EHRbase–DHIS2 integration evidence and tests | P3-1 | Reproducible script and captured evidence for the aggregate path; limitations documented |
| P3-3 | Deployment, backup/recovery and operations documentation | P3-1 | Install, upgrade, backup, restore and failure-recovery steps reviewed against a real environment |

## Phase 4 — reusable infrastructure

| ID | Task | Depends on | Acceptance evidence |
| --- | --- | --- | --- |
| P4-1 | Healthcare profiles for identity, consent, registries, information mediation and Wallet | P1-1, P2-1 | Profile notes identify upstream requirement IDs, added healthcare constraints and security/privacy implications |
| P4-2 | Assess additional exchange models (X-Road and alternatives) against real requirements | P4-1 | Written comparison tied to requirements, not catalogue popularity; no mandatory dependency |
| P4-3 | Patient-controlled QR / SMART Health Link sharing | P2-1, P4-1 | Research note, share-token and no-smartphone requirements, journey and mapping assessment |
| P4-4 | Evaluate OHS/AI Commons/Calibrate/Isaree as optional application and AI layers | P4-1, P4-3 | Synthetic OHS Player→FHIR façade→openEHR test with no parallel record; licence/security review; AI Commons/Calibrate evaluation; Isaree watchlist until code/licence; Indigenous governance input |
| P4-5 | Record third-party GovStack compliance evidence | P4-1 | `external_registries` metadata with assessor, date, spec version, blocks, result, limits and URL; never folded into OCC score or clinical claims |

**P4-1 progress (2026-12-04):** healthcare profile notes drafted for GovStack identity, consent, registries
and information mediation, linked from the block records and mapped to OCC requirements. No profile has
been tested with an implementation.

**P4-1 progress (2026-12-22):** added the Wallet profile and its 16-case synthetic immunization
decision simulation. It covers minimum disclosure, denial of full-record and unrelated-data
requests, expiry/revocation, the inclusive freshness boundary, unknown-result fallbacks, guardian
and age authority, and paper/assisted routes. It is a local decision model only: no wallet,
cryptographic, clinical, accessibility or trust-network validation is claimed. Manual scripts are
not run. See gap G31.

**P4-1 progress (2026-12-22):** added Document Management as a research candidate with one
`classification: research` block record (not counted as a published GovStack block), a profile,
provisional DOC-1 to DOC-9 labels from the v0.6 test branch and four candidate mappings. The
18-action synthetic simulation covers status without content, exact-version release under a
scoped grant, denial controls, correction/supersession history, previous-provider retention and
revocation without recall. No wallet, document-service, clinical, accessibility or trust-network
validation is claimed; the manual and document checks are not run.

**P4-2 progress (2026-12-04):** X-Road, OpenHIE/OpenHIM, direct FHIR, API gateway and broker options
compared against exchange, identity and consent requirements. No option is mandatory and none was
deployed; operational cost and healthcare precedent remain open.

**P3-3 progress (2026-12-04):** EHRbase deployment, backup, restore, upgrade and rollback documented.
Install and clinical flow are verified; backup, restore and upgrade are explicitly unexecuted.

**P5-1 progress (2026-12-04):** procurement guidance maps requirement IDs to evidence tiers, contract
clauses, evaluation design and common failure modes. Draft; not legal advice.

**P5-1 progress (2026-12-22):** added seven structured procurement evidence rows for the Wallet
and Document Management profiles, generated from `data/govstack-procurement.json` into the
adoption page and a portable Markdown export. Method, outcome and independence are separate.
There is no total score, no supplier is qualified, and synthetic model passes are not supplier
evidence. Nine accessibility manual checks are documented as not run.

**P5-2 progress (2026-12-04):** governance process published in `GOVERNANCE.md` (roles, decision paths,
review checklist, disagreement, versioning, conflicts). Issue-ready upstream proposals drafted in
`docs/upstream/collaboration.md`; none submitted.

**P4-3 progress (2026-12-04):** CMS “Kill the Clipboard” research, two patient-share requirements, a
check-in journey and an openEHR to IPS v2.0.1 mapping assessment with a loss taxonomy and test plan.
No mapper, SHL implementation or fixture has been validated.

**P4-5 progress (2026-12-05):** GovStack candidate fit-gap for Diia.engine (2023-04-18, EPAM, spec 0.9) recorded for Digital Registries, Registration and Workflow. Interoperable Europe, OECD OPSI and OGP listings are recorded separately. Diia.engine is scoped as open source/Apache-2.0 for its public components; the complete distribution and dependency licences, current compliance and clinical/OCC assessment remain unverified. The separate Diia app is EUPL-1.2.

**P4-4 progress (2026-12-05):** Calibrate added as a candidate AI-evaluation layer: structured evals, LLM-judge alignment and CI regression checks, with CC BY-SA 4.0 licence caveat and no clinical-validation claim. **P4-4 progress (2026-12-05):** source review published in `docs/research/ai-ecosystem-fit.md`. OHS is
FHIR-native application/edge infrastructure, not an openEHR record; OHS AI Commons is an optional
evaluation/tool layer, not a clinical authority; Isaree is docs-stage with no licence file and no FHIR/
openEHR implementation; Indigenous AI Commons is a governance resource, not a software dependency.
No integration, contact or partnership has occurred.

**P5-3 progress (2026-12-04):** transition readiness and change-plan template published, with an
illustrative Pathway A shape, readiness dimensions, stakeholders, metrics and gates. No real plan
has been completed.

## Phase 5 — ecosystem and procurement

| ID | Task | Depends on | Acceptance evidence |
| --- | --- | --- | --- |
| P5-1 | Procurement and implementation guidance tied to verifiable standards | P2-1, P2-2 | Sample requirements map to standards and evidence fields; exit and portability terms included |
| P5-2 | Governance process and upstream collaboration issues | P1-1, P2-3 | Proposal/review/deprecation process documented; concrete issues opened with GovStack, openEHR/EHRbase and DHIS2 |
| P5-3 | Change management: readiness, stakeholders, transition plan and metrics | P5-1, P4-1 | Completed plan with evidence, reviewed by a non-author, tied to one pathway |

## Phase 6 — inclusive presentation

| ID | Task | Depends on | Acceptance evidence |
| --- | --- | --- | --- |
| P6-1 | Dark mode | — | All pages and SVGs readable and contrast-checked in both schemes, forced-colors and print; no JavaScript required |
| P6-2 | Multilingual publishing | P6-1 content model | ADR, message catalogue, one reviewed pilot locale, accessible switcher, hreflang and locale sitemap |

**P6 progress (2026-12-05):** dark mode phase 1 is merged — tokens, chrome, components and a dark-mode axe scan. SVG phase 2 is implemented: all diagrams and illustrations self-theme through internal dark and forced-colors media queries. Manual visual, forced-colors and print review remains. Multilingual remains at ADR stage; string extraction is the main cost.

## Phase 7 — terminology and semantic interoperability

| ID | Task | Depends on | Acceptance evidence |
| --- | --- | --- | --- |
| T1 | Terminology knowledge, records and public explanation | — | Verified OCL and Snowstorm records, licensing note, profile and public sections; no conformance claimed |
| T2 | Capability specification, governance and fixtures | T1 | Minimum/optional profiles, binding lifecycle, test fixtures and acceptance criteria |
| T3 | Reproducible terminology demonstration | T2 | Licensed or synthetic fixture, executed operations, versions and failures recorded in assessments |
| T4 | OCL and Snowstorm comparison | T3 | Same edition and value sets; equivalent, different, incompatible or inconclusive recorded |
| T5 | Integrated clinical journey | T3, P3-2 | EHRbase observations, FHIR exchange and DHIS2 aggregate with terminology evidence |
| T6 | Upstream collaboration and procurement | T1-T5 | Reviewable upstream questions and functional procurement clauses |

**T1 progress (2026-12-04):** T1 merged. OCL and Snowstorm records verified; licensing evidence, terminology profile, procurement guidance, reference notes, mapping block and requirement, static comparison and illustration A added.

**T2 progress (2026-12-04):** capability profiles, FHIR R4 pin, synthetic fixtures and 13 protocol cases defined; fixture integrity check passes. Clinical terminologist review, execution against OCL/Snowstorm and assessment records remain. Specification-complete, execution-incomplete.

## Phase 8 — patient experience and burden

| ID | Task | Depends on | Acceptance evidence |
| --- | --- | --- | --- |
| PE-1 | Evidence base, research registry, charter, audit and burden method | — | Canonical research records with method, geography, limits and review status; first-person charter marked as design objectives; burden worksheet; no invented testimony |
| PE-2 | Patient-first homepage, four freedoms, evidence section and research-linked journeys | PE-1 | Four questions answered before technical sections; research IDs on journeys; evidence section organised by need, not paper titles |
| PE-3 | Patient requirements and gap register | PE-1 | Each need maps to a verifiable requirement and a test; institutional process gaps distinguished from software gaps |
| PE-4 | Illustrations A–D and a synthetic static prototype | PE-2, PE-3 | Accessible SVG with text equivalents; prototype uses synthetic data, shows uncertainty and failure states, and is usable without JavaScript |
| PE-5 | Participation, patient-oriented evaluation and procurement criteria | PE-1, PE-3 | Patients and caregivers review before design freeze; burden and experience measures have a baseline; procurement asks for representative journeys |
| PE-6 | Patient-reported outcome and correction demonstrations | PE-1, PE-3, P3-2 | Validated instrument and licence; synthetic data; self-report, assisted and offline channels; correction lifecycle with unresolved disagreement |
| PE-7 | Illustrated patient journeys: index and 14 detail pages | PE-2, PE-4 | 42 SVGs + manifest; all 14 pages built with previous/next navigation; theme/alt/text equivalents; sitemap/canonical; nested-page tests; content reconciled |

**PE-7 progress (2026-12-07):** 14 system-theme SVGs, 28 explicit light/dark variants and the manifest are imported; all 14 illustrated pages are built with previous/next navigation and linked from the full journey text. Clinical, patient and accessibility review remains before treating them as validated.

**PE progress (2026-12-07):** evidence note, audit, charter and burden worksheet; patient-first homepage; four freedoms; research registry and evidence section; four structured journeys; eleven patient requirements and seven gaps; procurement criteria; five reference configurations; five reference illustrations and all 14 journey illustrations. Manual accessibility, visual and patient-review plan added; the next gate is executing the manual review.

## Phase 9 — clinical leadership and national strategy

| ID | Task | Depends on | Acceptance evidence |
| --- | --- | --- | --- |
| CL-1 | Clinically led design method and requirement | PE-1 | Clinical/patient design review, handover simulation and explicit unknown handling |
| CL-2 | National public-health alignment | CL-1, P3-2 | Minimum data set derived from care pathways; indicator traceable to clinical definitions; missingness published |

**CL progress (2026-12-05):** position, requirements `OCC-CLINICAL-R001`/`R002`, gap G22, handover test design and four synthetic fixtures added. No clinical usability, handover or indicator-reconciliation test has been run.

## Cross-cutting

| ID | Task | Depends on | Acceptance evidence |
| --- | --- | --- | --- |
| X-1 | Refresh the ten diagrams as accessible SVG with text equivalents | P1-3 | Diagrams distinguish standards, software, capabilities and flows; no colour-only meaning |
| X-2 | Resolve the seven remaining licences and verify registry listings | — | Each record is open-source with SPDX evidence, or explicitly parked with a dated note |
| X-3 | Manual assistive-technology and accessibility testing | P1-3 | Keyboard and screen-reader results for journeys, planner and disclosures; automated scans are not sufficient |
| X-4 | Open-source health snapshot | — | Scripted GitHub snapshot, canonical JSON, sortable table with accessible headers and per-project labels; method and limits published; monthly PR-based refresh workflow |
| X-5 | DPG registry status | — | Scripted match against the public DPG registry, canonical JSON, card/table status, monthly PR-based refresh; method and limits |
| X-6 | Search and answer-engine discoverability (SEO/AEO) | X-1, P6-1 | Valid metadata, canonicals and JSON-LD; sitemap/robots/llms current; answer-first summaries with citations and limits; no cloaking, tracking or invented FAQs |
| X-7 | Open contracting alignment | P5-1 | Review Open Contracting Partnership resources; map disclosure, lifecycle and monitoring practices into procurement guidance; cite the source; no compliance or endorsement claim |
| X-8 | US English spelling standard | X-6 | Style guide; public/docs converted; automated check for common UK variants with exceptions; code keys, URLs and quoted titles unchanged |
| X-9 | Weekly internal and external link check | X-6 | Scheduled workflow, markdown/JSON report, one issue for broken links, clean-run closure, documented categories |
| X-10 | Community Health component and evidence-backed capabilities | X-4 | Reusable all-card panel; optional capability schema; source-dated signals; search/API/MCP integration; scores and DPG kept separate |
| X-11 | Recruit external reviewers | — | Public bounded review asks; at least three reviewers across clinical, terminology, accessibility or security; record consent and what changed |

**X-4 progress (2026-12-09):** Evidence audit and foundation are complete: shared repository identity parsing, observation states and merge rules, a GitHub adapter with explicit 202/403/404/429/500 handling, Kafka fixtures, diagnostics, atomic writes, per-metric retention and 61 evidence tests. The collector uses the evidence client for repository, contributors, commit, community, contents, release, participation, contributor-statistic, issue and PR observations. The repository/component inventory records multi-repository roles and OHS component membership without averaging them into a score. External release channels and issue trackers are explicit; Apache Jira and Apache mirrors are not substituted with GitHub equivalents. Parallel collection defaults to two workers and retries an unreadable repository serially before refusing a partial snapshot. A v2 dry run is implemented with proposed weights and a 60% evidence gate; 15 records are provisional, 32 insufficient-evidence. No v2 score is published and the public score is unchanged.

**X-4 progress (2026-12-07):** The snapshot table is sorted by score without JavaScript and supports accessible sorting by Project, Snapshot, Contributors, Last commit, Licence, Code of conduct, Docs and DPG. Missing values remain last. Community Health panels now record evidence coverage, source and retrieval provenance, and a separate accessibility assessment state. Nine of 13 signals are measured for 18 records and 8 of 13 for 27; two records have no applicable repository. Release cadence, issue closure, response time and accessibility assessment are not measured, and an unreadable code of conduct is named as not measured too. Scores and the DPG snapshot are unchanged.

**X-6 progress (2026-12-05):** canonical URLs, Open Graph/Twitter metadata, WebSite/WebPage JSON-LD and a generated sitemap added; page ledes already answer-first. Search Console verification and snippet/citation sampling remain; the crawler policy now explicitly allows all crawlers, including AI crawlers.

**X-10 progress (2026-12-09):** All 47 cards use one reusable Community Health panel; scores and methodology are unchanged. `capabilities` is an optional, source-backed schema field, with 28 representative projects researched and the remaining 19 showing an explicit fallback. Technical Profiles, language/technology filters, collection status and 19-tool/15-resource MCP parity are added. Remaining: research the other capabilities, agree the v2 method and complete manual visual/AT review.

**Technical Profile progress (2026-12-08):** `data/software-technical.json` and its schema exist. Forty-three records are measured/partial; four are explicitly not-measured where the documented repository has no language or manifest evidence. The software catalogue filters by language and technology with URL parameters, and the card shows a provenance table. Runtime dependency resolution, SBOMs and vulnerability data remain. The Worker is version 0.3.0 with 19 tools and 15 resources, including technical-profile, technology-search, comparison and collection-status operations.

**GovStack monitor progress (2026-12-22):** an offline comparison baseline and explicit refresh checker for Framework, Wallet and Document Management are documented in `docs/upstream/govstack-monitor.md`; the weekly/manual workflow is gated by the `OCC_GOVSTACK_MONITOR` repository variable. The reviewed mapping is exposed through one `get_govstack_mapping` MCP operation (23 tools, 20 resources) in the same service used by stdio and the Worker. No candidate is adopted automatically; no supplier is qualified and the source register remains draft.
