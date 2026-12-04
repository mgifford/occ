# OCC programme roadmap

The brief covers several phases. This roadmap keeps work reviewable: each item is independently useful, has an owner-supplied acceptance check, and states its dependencies. It is a plan, not evidence of completion.

## Status

**Delivered:** normalized blocks, software, WHO mappings and schemas; validator; `building-blocks.html` and `software.html`; generated exports; normalized substitution planner; accessibility suite; EHRbase reference note and executed run; ADRs; block classification; five-layer model; patient journeys; upstream questions; Phase 1 lessons.

**Known blockers:** DHIS2 execution (Docker Desktop cannot start in this environment); GovStack versions/maturity are not published in a machine-readable form that could be verified; eight software licences remain unresolved.

## Status at a glance

| Phase | State | Next |
| --- | --- | --- |
| 1 Foundation | Complete: ADRs, classification, journeys, layers, provenance | GovStack version manifest (blocked upstream) |
| 2 Specs, evidence, knowledge | Complete: requirements, evidence tiers, corpus, skills | Extend evidence records as tests are run |
| 3 Demonstration | EHRbase executed; DHIS2 not executed | DHIS2 needs working Docker |
| 4 Reusable infrastructure | Profiles, exchange assessment, QR/SHL research, IPS mapping | Journey and mapping already added; implementation untested |
| 5 Ecosystem and procurement | Procurement, governance, change plan, upstream proposals | Post proposals upstream |
| X Diagrams | 9 of 10 produced (diagram 6 covered by an existing illustration) | All accounted for; human visual review later |
| X Licences/registry | 5 resolved, 8 parked | Verify registry listings |
| X Manual AT | Not started | Needs a person and assistive technology |
| 7 Terminology | T1 knowledge started | Capability spec, demo and comparison |

## Phase 6 — inclusive presentation

| ID | Task | Depends on | Acceptance evidence |
| --- | --- | --- | --- |
| P6-1 | Dark mode | — | All pages and SVGs readable and contrast-checked in both schemes, forced-colors and print; no JavaScript required |
| P6-2 | Multilingual publishing | P6-1 content model | ADR, message catalogue, one reviewed pilot locale, accessible switcher, hreflang and locale sitemap |

**P6 progress (2026-12-04):** dark-mode and multilingual ADRs written. Implementation not started; SVG theming and string extraction are the main costs.

## Phase 7 — terminology and semantic interoperability

| ID | Task | Depends on | Acceptance evidence |
| --- | --- | --- | --- |
| T1 | Terminology knowledge, records and public explanation | — | Verified OCL and Snowstorm records, licensing note, profile and public sections; no conformance claimed |
| T2 | Capability specification, governance and fixtures | T1 | Minimum/optional profiles, binding lifecycle, test fixtures and acceptance criteria |
| T3 | Reproducible terminology demonstration | T2 | Licensed or synthetic fixture, executed operations, versions and failures recorded in assessments |
| T4 | OCL and Snowstorm comparison | T3 | Same edition and value sets; equivalent, different, incompatible or inconclusive recorded |
| T5 | Integrated clinical journey | T3, P3-2 | EHRbase observations, FHIR exchange and DHIS2 aggregate with terminology evidence |
| T6 | Upstream collaboration and procurement | T1-T5 | Reviewable upstream questions and functional procurement clauses |

**T1 progress (2026-12-04):** OCL and Snowstorm records verified from upstream repositories and licence files; licensing evidence, terminology profile, procurement guidance and demonstrator plan added. Mapping block and requirement extended; static comparison added to the sandbox; reference notes and illustration A added. No terminology service has been deployed and no OCC test has been executed. Illustrations B–D and executable fixtures remain outstanding.

## Phase 1 — architectural foundation

| ID | Task | Depends on | Acceptance evidence |
| --- | --- | --- | --- |
| P1-1 | Pin GovStack specification version, date and maturity per block | — | Every `govstack-*` block has a verified version and maturity, or a dated decision that only an unversioned page exists |
| P1-2 | Populate external registry links and review cadence | — | Each reference implementation has checked GovStack/DPG/openEHR registry entries with a `checked_at` date |
| P1-3 | Merge Phase 1 PR (#4) | review | Merged PR, CI green, `main` deployed |

**P1-1 progress (2026-12-04):** published variant paths recorded for all 14 GovStack blocks with a dated
decision; no machine-readable version or maturity manifest exists upstream. See
`docs/upstream/govstack-provenance.md`. Gap G13 remains open.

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

**P2-2 progress (2026-12-04):** evidence tiers, requirement-linked assessment schema, validator guards
and an assurance-page explanation are in place. The assessment collection remains intentionally empty.

**P2-3 progress (2026-12-04):** GovStack MCP connectivity and tool inventory verified; its search cites
real specification sections, while `askQuestion` timed out and no version manifest exists. OLN MCP manifest
and sample records verified. Corpus map published at `docs/upstream/corpus-map.md`; OCC skills remain.

**P2-4 progress (2026-12-04):** five OCC skills (architecture, GovStack alignment, software evaluation,
conformance evidence, adoption planning) separated from upstream knowledge, with a manifest and
untrusted-source boundary. Review and installation remain operator decisions.

## Phase 3 — demonstration and conformance

| ID | Task | Depends on | Acceptance evidence |
| --- | --- | --- | --- |
| P3-1 | Execute DHIS2: metadata bootstrap, validation rule, submission, correction, audit | working Docker, P1-3 | Recorded run with HTTP results, period value, audit history and correction; no patient identifiers |
| P3-2 | EHRbase–DHIS2 integration evidence and tests | P3-1 | Reproducible script and captured evidence for the aggregate path; limitations documented |
| P3-3 | Deployment, backup/recovery and operations documentation | P3-1 | Install, upgrade, backup, restore and failure-recovery steps reviewed against a real environment |

## Phase 4 — reusable infrastructure

| ID | Task | Depends on | Acceptance evidence |
| --- | --- | --- | --- |
| P4-1 | Healthcare profiles for identity, consent, registries and information mediation | P1-1, P2-1 | Profile notes identify upstream requirement IDs, added healthcare constraints and security/privacy implications |
| P4-2 | Assess additional exchange models (X-Road and alternatives) against real requirements | P4-1 | Written comparison tied to requirements, not catalogue popularity; no mandatory dependency |
| P4-3 | Patient-controlled QR / SMART Health Link sharing | P2-1, P4-1 | Research note, share-token and no-smartphone requirements, journey and mapping assessment |

**P4-1 progress (2026-12-04):** healthcare profile notes drafted for GovStack identity, consent, registries
and information mediation, linked from the block records and mapped to OCC requirements. No profile has
been tested with an implementation.

**P4-2 progress (2026-12-04):** X-Road, OpenHIE/OpenHIM, direct FHIR, API gateway and broker options
compared against exchange, identity and consent requirements. No option is mandatory and none was
deployed; operational cost and healthcare precedent remain open.

**P3-3 progress (2026-12-04):** EHRbase deployment, backup, restore, upgrade and rollback documented.
Install and clinical flow are verified; backup, restore and upgrade are explicitly unexecuted.

**P5-1 progress (2026-12-04):** procurement guidance maps requirement IDs to evidence tiers, contract
clauses, evaluation design and common failure modes. Draft; not legal advice.

**P5-2 progress (2026-12-04):** governance process published in `GOVERNANCE.md` (roles, decision paths,
review checklist, disagreement, versioning, conflicts). Issue-ready upstream proposals drafted in
`docs/upstream/collaboration.md`; none submitted.

**P4-3 progress (2026-12-04):** CMS “Kill the Clipboard” research, two patient-share requirements, a
check-in journey and an openEHR to IPS v2.0.1 mapping assessment with a loss taxonomy and test plan.
No mapper, SHL implementation or fixture has been validated.

**P5-3 progress (2026-12-04):** transition readiness and change-plan template published, with an
illustrative Pathway A shape, readiness dimensions, stakeholders, metrics and gates. No real plan
has been completed.

## Phase 5 — ecosystem and procurement

| ID | Task | Depends on | Acceptance evidence |
| --- | --- | --- | --- |
| P5-1 | Procurement and implementation guidance tied to verifiable standards | P2-1, P2-2 | Sample requirements map to standards and evidence fields; exit and portability terms included |
| P5-2 | Governance process and upstream collaboration issues | P1-1, P2-3 | Proposal/review/deprecation process documented; concrete issues opened with GovStack, openEHR/EHRbase and DHIS2 |
| P5-3 | Change management: readiness, stakeholders, transition plan and metrics | P5-1, P4-1 | Completed plan with evidence, reviewed by a non-author, tied to one pathway |

## Cross-cutting

| ID | Task | Depends on | Acceptance evidence |
| --- | --- | --- | --- |
| X-1 | Refresh the ten diagrams as accessible SVG with text equivalents | P1-3 | Diagrams distinguish standards, software, capabilities and flows; no colour-only meaning |
| X-2 | Resolve the eight remaining licences and verify registry listings | — | Each record is open-source with SPDX evidence, or explicitly parked with a dated note |
| X-3 | Manual assistive-technology and accessibility testing | P1-3 | Keyboard and screen-reader results for journeys, planner and disclosures; automated scans are not sufficient |

## Sequencing rules

1. Merge Phase 1 before starting Phase 2, so later work builds on reviewed decisions.
2. Requirement identifiers (P2-1) precede evidence work (P2-2); evidence must point at stable requirements.
3. DHIS2 (P3-1) needs a working Docker environment; do not start P3-2 before it.
4. Phase 4 profiles must reference upstream requirement IDs; do not create OCC-only requirements without a recorded reason.
5. No task may claim conformance, clinical readiness or endorsement. Unknown remains a valid result.

## Definition of done for a task

- The change is on a review branch with a pull request.
- `python3 tools/check.py` and `python3 tools/validate_catalogue.py` pass.
- The browser accessibility suite passes for every page touched.
- Evidence is captured in the repository, or the task explicitly records that it is unexecuted and why.
- Limitations and upstream questions are written down, not implied.
