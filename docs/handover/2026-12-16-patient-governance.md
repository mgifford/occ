# Handover: patient-centred information governance extension

Date: 2026-12-16. Repository: `mgifford/occ`. Scope: extend Open Care Commons with federated
knowledge and patient-centred information governance, without duplicating OLN or creating parallel
documentation, schemas, tools or assessment frameworks. This is a draft and a set of proposals; it is
not clinical validation, legal advice, procurement approval or an endorsement by any government,
standards body or other project.

## 1. What was added

| Area | Added | Where |
| --- | --- | --- |
| Canonical governance data | Principles, information categories, dynamic authorization model, lifecycle events, revocation classes, standards assessments, evidence model, procurement acceptance, readiness dimensions and research questions | [`data/governance.json`](../../data/governance.json), schema [`schemas/governance.schema.json`](../../schemas/governance.schema.json) |
| Requirements | 20 verifiable requirements for dynamic authorization, retention versus access, selective disclosure, delegation, offline/emergency limits, accessible permission management, identity without documentation, credential verification, secondary use and AI lifecycle/evaluation | [`data/requirements.json`](../../data/requirements.json) |
| Gaps | G23–G31 with research-question and governance links | [`data/gaps.json`](../../data/gaps.json) |
| Journeys | Five-stage synthetic cross-border continuity journey and five-stage cross-border childhood immunization journey | [`data/journeys.json`](../../data/journeys.json), rendered on [`journeys.html`](../../journeys.html) |
| Building blocks | Extended identity, consent, wallet, lifelong record, exchange, offline, workspace, registry and AI definitions, requirements and specification references; no new block | [`data/blocks.json`](../../data/blocks.json) |
| Software | OpenFGA and Open Integration Engine research candidates; no approval | [`data/software.json`](../../data/software.json) |
| Rendering | Governance principles, information categories, authorization model, lifecycle, revocation, standards, evidence model, procurement, readiness and research gaps on existing pages | [`tools/build.py`](../../tools/build.py) |
| Knowledge/MCP | Governance documents, OLN reference nodes, typed edges, one `get_governance` tool and one `occ://governance` resource, two search kinds | [`tools/knowledge.py`](../../tools/knowledge.py), [`workers/occ-mcp/src/service.js`](../../workers/occ-mcp/src/service.js) |
| Experiment | Synthetic authorization-continuity experiment, fixtures, report, schema and tests | [`demo/authorization/README.md`](../../demo/authorization/README.md), [`tools/authorization_experiment.py`](../../tools/authorization_experiment.py), [`tests/evidence/test_authorization_experiment.py`](../../tests/evidence/test_authorization_experiment.py) |
| Audit/evidence | Repository audit and evidence map | [`docs/reviews/governance-audit.md`](../reviews/governance-audit.md), [`docs/reviews/governance-evidence.md`](../reviews/governance-evidence.md) |
| Existing documentation | Extended data format, procurement, readiness, identity/consent profiles and MCP documentation | [`docs/data-format.md`](../data-format.md), [`docs/procurement/guidance.md`](../procurement/guidance.md), [`docs/adoption/change-plan-template.md`](../adoption/change-plan-template.md), [`docs/profiles/identity.md`](../profiles/identity.md), [`docs/profiles/consent.md`](../profiles/consent.md), [`docs/mcp/contract.md`](../mcp/contract.md), [`docs/mcp/evaluation-results.md`](../mcp/evaluation-results.md) |
| Tests/evaluation | Schema targets, evidence tests, MCP parity/smoke updates, 17 governance retrieval cases and a documented baseline | [`tools/validate_schemas.py`](../../tools/validate_schemas.py), [`tests/`](../../tests), [`docs/mcp/evaluation-results.md`](../mcp/evaluation-results.md) |

## 2. What existing functionality was reused

- openEHR as the longitudinal clinical information foundation, FHIR for exchange and SNOMED CT or
  local terminology as licensed.
- Existing building-block identifiers and definitions; existing requirement identifiers; existing gap
  register; existing journey model and site navigation; existing software-catalogue schema.
- Existing evidence tiers, assessment records, assurance page, evidence-strength table and
  requirement-to-test traceability.
- Existing procurement templates, readiness/change-plan template, patient charter and burden method.
- Existing accessible static site, theme/forced-colours support, skip link, text alternatives and
  automated checks.
- Existing read-only MCP service, one shared contract for local and remote transports, discovery card,
  parity test, smoke test, search engine, knowledge index and Graph relationships.
- Existing OLN relationship and attribution conventions; no OLN code or records were copied.
- Existing migration and handover experiment conventions: synthetic fixtures, deterministic script,
  committed evidence, explicit limitations and a README.
- Existing generated-file freshness checks and CI workflow configuration.

## 3. What was deliberately not duplicated

- No new building block for every standard or technical component; authorization is added to existing
  identity, consent, exchange and wallet blocks.
- No new universal consent standard or normative policy format. The illustrative policy is labelled
  conceptual.
- No new gap register, research corpus or assessment framework; research questions extend the existing
  gap mechanism and evidence tiers.
- No new site, application, illustration system or sandbox. The experiments extend existing patterns.
- No new MCP server, no dedicated tool per topic and no mandatory MCP-to-MCP runtime calls.
- No GDHF crawler, transcript index, conference knowledge database or external knowledge discovery
  subsystem.
- No new software-catalogue pipeline; OpenFGA and Open Integration Engine use the existing schema.
- Solid implementations were reviewed as an architectural pattern but not added to the software
  catalogue: no existing OCC block represents patient-mediated storage and health suitability was not
  verified. Avoiding a false block mapping was more important than adding a name.
- No legal identity documentation requirement for care, no single national database and no smartphone
  requirement for essential care were introduced.
- No content from the restricted consultation draft was used, published, committed, summarised,
  indexed or exposed. See section 10.

## 4. Public sources verified

Checked against primary public pages on 2026-12-16: FHIR R5 Consent (Trial Use, maturity 2; enforcement
out of scope), FHIR R5 AuditEvent and Provenance (maturity 4), SMART App Launch 2.2.0 (STU 2.2), IHE
Privacy Consent on FHIR 1.1.0 (Trial Implementation, 2024-02-23), W3C ODRL 2.2 (Recommendation 2018),
W3C VC Data Model 2.0 (Recommendation 15 May 2025), Solid Protocol 0.11.0 (Community Group Draft, 12
May 2024), RFC 9700 (January 2025), OpenID Connect Core 1.0 with errata set 2 (2023), UMA 2.0 Grant
(Kantara Recommendation 2018), WHO SMART Trust 1.7.4 (Release, active 2026-10-12, with WHO demo
disclaimer), WHO GDHCN page, GovStack Consent page, openEHR Architecture Overview BASE 1.2.0 (STABLE,
including its statement that no published formal, proven shared access-control model exists), OpenHIE
pages, WCAG 2.2, International Patient Summary hub and FHIR IPS 2.0.1 continuous build, and
OpenFGA/Open Integration Engine/Community Solid Server licence and project evidence.

Not verified: no standard was run against a validator or product; no implementation, identity, patient
matching, accessibility, legal, security, scale or clinical test was executed. Versions and dates are
recorded in `data/governance.json` and `docs/reviews/governance-evidence.md`. Re-check before
procurement or deployment.

## 5. OLN resources referenced

Referenced by id and canonical URL, with the verification value returned by OLN. None was copied into
OCC and none was independently verified by OCC for this work:

- `health-international-patient-summary` — unverified.
- `health-cross-border-data-sharing` — unverified.
- `govstack-health-infrastructure` — unverified.
- `health-caregiver-proxy-access` — unverified.
- `govstack-accessibility-requirement-disagreement` — unverified.
- `who-smart-guidelines` — unverified.
- `govstack-open-source-stewardship` — unverified.
- `health-standards-map` — unverified.
- `health-catalonia-health-it-retrospective` — unverified.
- `health-public-implementations` — unverified.
- `indigenous-health-data-evaluation-question` — unverified.
- `gdhf-2026-summary` — partially verified.
- `gdhf-2026-ai-commons-day-two` — unverified.
- `open-health-models` — unverified.

Canonical URLs and the use, limits and caveats are in `data/governance.json#related_oln` and
`docs/reviews/governance-evidence.md`. Where no OLN record existed (FHIR Consent, SMART, OAuth, ODRL,
Solid, OpenFGA, Open Integration Engine, WHO SMART Trust), primary public sources were used directly.
OCC does not call OLN or GDHF at runtime.

## 6. Architectural decisions made

- Longitudinal clinical information is continuous, but authorization is a separate, current decision
  based on care relationship, role, purpose, scope, time, jurisdiction, delegation and lawful
  authority. Historical retention does not create future access.
- Four information categories are distinguished: authored by the institution, previously disclosed to
  it, subsequently created elsewhere and derived from prior access. Each may have different
  authorization, retention and limitations.
- Policy representation and policy enforcement remain separate. FHIR Consent, SMART/OAuth, IHE PCF,
  ODRL, UMA, openEHR access controls and verifiable credentials are assessed for what they can and
  cannot do; no combination is claimed proven.
- Revocation is a lifecycle and evidence problem. OCC proposes bounded cache/token lifetime, offline
  grace and delay classes, explicitly as proposed evaluation targets, not standards or guarantees.
- Accessibility is an architectural requirement for the permission controls, not an add-on: WCAG 2.2 AA
  baseline, grouped plain-language scopes, assisted and non-smartphone routes, and evaluation with
  disabled people.
- Delegation uses separate, scoped, revocable access rather than shared credentials; authority types
  and age transitions are distinct.
- Credential verification is not access to the clinical record. Selective disclosure and purpose
  limitation apply to summaries and credentials.
- One canonical `data/governance.json` feeds existing pages, the knowledge index and the MCP service;
  one consolidated `get_governance` tool and one resource were added rather than a tool per topic.
- The synthetic experiment uses a local deterministic policy model; it is not a production identity,
  FHIR or openEHR deployment.

## 7. Decisions that remain provisional

- The exact maximum acceptable revocation delay and offline grace values. OCC proposes 5 minutes for
  revocation-sensitive cached clinical access and 24 hours of offline grace as evaluation targets; both
  require clinical, legal, operational and accessibility review and may be wrong for a given setting.
- Whether an authorization model should be represented primarily in FHIR Consent, IHE PCF, ODRL, UMA,
  SMART scopes, openEHR access controls or a combination. OCC poses this as a test question.
- Whether the four information categories are sufficient or need finer legal and clinical distinctions.
- Whether the OCC principle set is complete; it is an independently testable proposal, not a mandate.
- Whether the synthetic negative cases generalise; they are local policy evaluations, not evidence about
  a real system.
- The status, suitability and licensing of candidate software records; they remain research candidates
  with pending review.

## 8. Implementation claims that were independently tested

No external party independently tested OCC's claims. OCC ran its own deterministic tests:

- The local policy evaluator was executed and reproduced from fixtures.
- One synthetic patient, three care institutions and an unrelated institution were exercised through a
  five-step sequence and 15 denial cases (14 required plus AI secondary use).
- A patient-facing synthetic view was produced from grants and decisions without credential IDs.
- Schema validation, site generation, link checks, MCP local/remote parity, MCP smoke test and knowledge
  retrieval evaluation passed on the repository data (see section 11).

These are self-tests. They establish only that the fixture and evaluator behave consistently for the
tested cases. They do not establish clinical safety, security, accessibility, standards conformance,
interoperability with a product, legal validity or production readiness.

## 9. Capabilities that remain experimental or unverified

- `get_governance`, `occ://governance` and the governance search kinds are new source-level MCP
  capabilities. The Worker must be deployed before the regenerated card is published.
- The standards assessments are dated readings, not conformance tests.
- The authorization experiment is synthetic, local and limited; the offline and unavailable-policy
  cases are simulated flags, not real disconnected devices or failed services.
- The cross-border journeys are fictional design scenarios. No patient, caregiver, clinician, legal
  expert or accessibility tester reviewed them.
- No OCC authorization implementation, policy engine integration, identity provider, credential wallet
  or patient-facing permission interface exists.
- The OpenFGA and Open Integration Engine records are pending review; their health suitability,
  security, accessibility and mature maintenance are not established.

## 10. Legal, clinical and specialist questions requiring review

- Lawful basis beyond consent; statutory retention; deletion and portability rights; public-health
  and emergency duties; cross-border transfer and data-localisation rules; conflict between
  jurisdictions.
- Guardianship, capacity, supported decision-making, temporary and long-term incapacity, powers of
  attorney, child age thresholds, conflicting claims, safeguarding and death.
- Retention versus future access in each jurisdiction; whether a retention grant should be modelled as
  a distinct authorization for a former provider at all.
- Clinical appropriateness of emergency access, minimum necessary summaries and selective disclosure;
  whether a verification authority should ever see more than a specific claim.
- Accessibility of real permission controls; assisted authorization and supported decision-making
  without shared credentials; accessible authentication; low digital literacy and cognitive load.
- Security of token, cache, offline and credential revocation; threat models; incident handling.
- Use of clinical information for AI training, secondary research, product development and commercial
  analytics; model evaluation and withdrawal.
- Whether a candidate software record's licence, governance and maintenance are suitable for a
  particular procurement.

## 11. Tests passed or failed

Executed on 2026-12-16 from the repository root:

| Command | Result |
| --- | --- |
| `python3 tools/build.py` | Passed; regenerated site/API/catalogue. |
| `python3 tools/check.py` | Passed; internal links, headings, image alternatives, illustration and sitemap coverage. |
| `python3 tools/validate_catalogue.py` | Passed; 30 blocks, 78 software records, 5 assessment plans. |
| `local/venv/bin/python tools/validate_schemas.py` | Passed; 199 records across 16 schemas (run with a local jsonschema install). |
| `python3 -m unittest discover -s tests/evidence -p 'test_*.py' -v` | Passed; 141 tests, including `test_authorization_experiment.py` and `test_governance.py`. |
| `python3 tools/authorization_experiment.py` | Passed; 20 requests, 3 permitted, 17 denied, 15/15 negative cases passed. |
| `node workers/occ-mcp/test.mjs` | Passed; 21 tools, 18 resources, governance index/detail. |
| `node tools/mcp_card.mjs --check` | Passed; card matches the source contract. |
| `node tests/mcp/parity_test.mjs` | Passed; 21 tools, 18 resources, 44 calls, local and Worker responses identical. |
| `node tests/knowledge/search_test.mjs` | Passed. |
| `node tests/knowledge/transition_planner_test.mjs` | Passed. |
| `node tests/knowledge/discovery_test.mjs` | Passed. |
| `node tests/knowledge/eval_test.mjs` | Passed; 25 health cases, 17 governance cases, 14 research records. |
| `node tests/agent/shim_test.mjs` | Passed; policy-search predicate updated for either authorization candidate. |
| `node tests/a11y.mjs` (served site) | Passed; 29 pages, 0 with failures, axe-core 4.14.1; software discovery checks passed. |
| Targeted external link check of governance evidence URLs | 37 URLs checked, 0 broken, 0 blocked. |

The browser accessibility suite is a development check, not a WCAG conformance evaluation. It runs
axe-core, reflow, skip link, focus and disclosure checks; it cannot confirm screen-reader behaviour,
real high-contrast settings or target size. The manual accessibility review in
`docs/assurance/manual-review-plan.md` remains outstanding.

**Failure or environment limits:** the live MCP Worker was not deployed or live-checked in this
workspace. No automated test failure remains; the last a11y run passed after fixing heading levels in
the new journey sections and making the software-count check derive from the catalogue instead of a
hard-coded 76. The browser suite still cannot establish WCAG conformance or screen-reader behaviour. `tools/check_live.py` would report the Worker/card lag until deployment. The generated MCP
card advertises 0.5.0 and must not be published ahead of the Worker deploy. The synthetic experiment
does not test a real policy service, identity provider, FHIR server, openEHR repository, device or
network. No failure was hidden; the report lists every denial reason it found, including multiple
reasons on some negative cases.

## 12. Maintenance costs introduced

- One more canonical JSON file and schema that must be validated and kept consistent when a standard
  changes status or an OLN record is re-verified.
- 20 new requirements, 9 new gaps, 13 research questions, 2 journeys and 2 software records to review
  and maintain; none is a substitute for current primary-source verification.
- One MCP tool, one resource and two search kinds to maintain in the shared contract and parity test.
- A local experiment script, fixtures, committed evidence, schema and tests. Changes to fixtures or
  policy logic require regenerating the evidence and re-running tests.
- Documentation and cross-references on existing pages, docs and MCP contract; generated HTML and API
  must be rebuilt and committed.
- No new runtime service, external dependency, database, cloud resource or server was introduced; the
  site remains static and the MCP service remains read-only.
- Inevitable work to re-check standards versions, OLN record verification, licence evidence and
  candidate-software health. This is ongoing stewardship, not a one-time cost.
- Cloudflare Worker deployment and Pages publication still require the existing credentials and
  operational process.

## 13. Further work that requires human review

- Clinical, legal, accessibility and security review of the principles, authorization model,
  revocation bounds, journeys, procurement criteria and experiment.
- Independent test of any standards combination; this cannot be replaced by OCC self-tests.
- Review of all new requirement IDs, gap priorities and research questions with maintainers and
  affected communities.
- Review of OpenFGA and Open Integration Engine records, including licence, security maintenance,
  governance, community health, accessibility and DPA/DPG status.
- Review of the OLN records used and their current verification state; update or remove links when a
  record changes.
- Worker deployment, then `python3 tools/check_live.py`; Pages publication only after the Worker serves
  0.5.0.
- Manual accessibility testing of the new governance and journey content with the existing plan.
- Decision on whether the proposed 5-minute cache and 24-hour offline-grace values should be changed,
  and confirmation of the legal basis for retention-versus-access separation in each target
  jurisdiction.

## 14. Deployment and handover steps

1. Review the diff and the audit/evidence documents.
2. Run the build and validation commands in section 11.
3. Run `node tools/mcp_card.mjs --check`; it should pass.
4. Deploy the MCP Worker (`workers/occ-mcp`) before publishing the regenerated `.well-known/mcp.json`.
   The repository card claims a capability the currently deployed Worker does not yet serve.
   The Worker fetches `data/governance.json` from the public site, so Pages must serve the governance
   data no later than the first call to the new tool. Coordinate the two deployments: either deploy
   the Worker and then publish Pages in the same release window, or publish the data-only site change
   before the card; do not leave the card advertising a tool whose data file is unpublished.
5. Run `python3 tools/check_live.py` and confirm the Worker reports 0.5.0, 21 tools and 18 resources
   and that the published card matches.
6. Publish the site through the existing Pages workflow only after the Worker deploy order above.
7. Re-run the accessibility suite and record manual accessibility/clinical/legal review separately.

## 15. Relevant files and records

- Audit: [docs/reviews/governance-audit.md](../reviews/governance-audit.md)
- Evidence map: [docs/reviews/governance-evidence.md](../reviews/governance-evidence.md)
- Canonical data: [data/governance.json](../../data/governance.json)
- Requirements: [data/requirements.json](../../data/requirements.json)
- Gaps: [data/gaps.json](../../data/gaps.json)
- Journeys: [data/journeys.json](../../data/journeys.json)
- Building blocks: [data/blocks.json](../../data/blocks.json)
- Software candidates: [data/software.json](../../data/software.json)
- Experiment: [demo/authorization/README.md](../../demo/authorization/README.md), [report JSON](../../demo/authorization/evidence/authorization-report.json), [report Markdown](../../demo/authorization/evidence/authorization-report.md)
- Tests: [tests/evidence/test_authorization_experiment.py](../../tests/evidence/test_authorization_experiment.py), [tests/mcp/parity_test.mjs](../../tests/mcp/parity_test.mjs), [tests/knowledge/eval.json](../../tests/knowledge/eval.json)
- MCP contract: [docs/mcp/contract.md](../mcp/contract.md), [service.js](../../workers/occ-mcp/src/service.js)
- Procurement: [docs/procurement/guidance.md](../procurement/guidance.md)
- Readiness: [docs/adoption/change-plan-template.md](../adoption/change-plan-template.md)
- Site pages: [architecture.html](../../architecture.html), [assurance.html](../../assurance.html), [adoption.html](../../adoption.html), [journeys.html](../../journeys.html), [gaps.html](../../gaps.html), [sandbox.html](../../sandbox.html)
- Generated knowledge API: [api/governance.json](../../api/governance.json), [api/summary.json](../../api/summary.json), [api/openapi.json](../../api/openapi.json)
