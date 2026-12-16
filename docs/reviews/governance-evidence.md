# Evidence map: patient-centred information governance

Date: 2026-12-16. This is the interpretation record for `data/governance.json`. It connects public
standards, public architecture material and OLN records to OCC principles, requirements and journeys.
It is not a conformance test, legal opinion or clinical validation.

## 1. Reading rules

- A standard's existence does not establish implementation, security, accessibility or clinical safety.
- An OLN record keeps its own verification status. Its `verification` value is not an OCC endorsement.
- Standards conformance, interoperability, independent verification, operational deployment and
  clinical validation are different evidence states.
- OCC has not tested any combination of authorization standards. Claims that a combination works
  remain unverified.
- Dates and versions were checked against primary public sources on 2026-12-16 unless noted. Standards
  change; re-check before procurement or deployment.

## 2. Evidence map by architectural principle

| OCC principle | Primary evidence checked | Related OLN record(s) | OCC application |
| --- | --- | --- | --- |
| Patient-centred information continuity | openEHR Architecture Overview BASE 1.2.0; FHIR R5 Consent; OpenHIE architecture | `health-international-patient-summary`, `govstack-health-infrastructure` | LHR requirements, cross-border journey |
| Continuity is not authorization | FHIR R5 Consent (enforcement out of scope); openEHR EHR_ACCESS and access-control limits | `health-cross-border-data-sharing` | Identity, consent, exchange and LHR requirements |
| Historical retention is not future access | FHIR R5 Consent (periods and provisions); FHIR R5 Provenance | `health-cross-border-data-sharing` | G25, LHR-R004, journey stage 2/4 |
| Portability is not unrestricted access | W3C VC Data Model 2.0; FHIR Consent scope | `health-international-patient-summary`, `health-cross-border-data-sharing` | Exchange and wallet requirements |
| Authorization follows current circumstances | FHIR R5 Consent actors/purpose/period; SMART App Launch 2.2.0 | `govstack-health-infrastructure`, `health-cross-border-data-sharing` | Identity-R002, G24, cross-border journey |
| Minimum necessary, purpose bound | IHE PCF 1.1.0; FHIR Consent scope/purpose | `health-international-patient-summary`, `who-smart-guidelines` | Exchange-R004, wallet-R001 |
| Auditable and contestable | FHIR R5 AuditEvent (maturity 4); openEHR versioning/security | `health-caregiver-proxy-access`, `indigenous-health-data-evaluation-question` | Patient-R005/R007/R013 |
| Accessible permission management | WCAG 2.2; OLN summaries of caregiver proxy evidence | `govstack-accessibility-requirement-disagreement`, `health-caregiver-proxy-access` | Workspace-R002, G28 |
| Delegation without shared credentials | W3C VC Data Model 2.0 (subject/holder); FHIR Consent grantor/grantee | `health-caregiver-proxy-access` | Consent-R003, Patient-R006, G27 |
| Open standards enable but do not guarantee replacement | openEHR conformance criteria; FHIR profiles; OLN stewardship records | `govstack-open-source-stewardship`, `govstack-health-infrastructure`, `health-catalonia-health-it-retrospective` | Exchange-R005, G30 |
| Law and jurisdiction set authority | FHIR Consent regulatoryBasis; RFC 9700 security context | `health-cross-border-data-sharing`, `indigenous-health-data-evaluation-question` | Identity-R002, AI-R002, cross-border journey |
| Degraded-mode safety must be bounded | FHIR Consent periods; RFC 9700 token limits | `health-cross-border-data-sharing` | Offline-R002, G29 |
| Proposals and experimental software are labelled | OCC evidence policy; OLN stewardship synthesis | `govstack-open-source-stewardship`, `govstack-accessibility-requirement-disagreement` | All pages and experiment |
| Evidence is separated from aspiration | OCC assurance tiers; openEHR conformance criteria | `govstack-open-source-stewardship`, `govstack-health-infrastructure` | Evidence model and traceability chain |
| AI is optional and governed clinical work | WHO SMART Guidelines; OCC AI block and requirements; OLN conference and model-licence records | `gdhf-2026-ai-commons-day-two`, `open-health-models`, `who-smart-guidelines` | AI-R001 to R004, secondary-use tests and procurement evidence |

## 3. Standards assessment summary

Full fields are in `data/governance.json` and rendered at `assurance.html#standards-evidence`.

| Standard | Status checked | Representation | Enforcement | Revocation / offline limit |
| --- | --- | --- | --- | --- |
| FHIR R5 Consent | R5 (5.0.0), Trial Use, maturity 2 | Consent decisions, provisions, purpose, scope, period; policyBasis | Explicitly out of scope | No cross-system propagation; cached copies can stale |
| FHIR R5 AuditEvent | Trial Use, maturity 4 | Records who/what/when/why; policy references | None | Can log revocation; no propagation |
| FHIR R5 Provenance | Trial Use, maturity 4 | Provenance assertions and signatures | None | Records transformation/correction; no propagation |
| SMART App Launch 2.2.0 | STU 2.2 | Scopes, launch context, discovery, introspection | Enforced by authorization/resource server | Token/cache lifetime; offline separate |
| IHE PCF 1.1.0 | Trial Implementation, 2024-02-23 | Privacy consent for FHIR document-sharing exchanges | Requires grouped actors | No offline guarantee; limited scope |
| OAuth 2.0 / RFC 9700 | OAuth 2020; BCP January 2025 | Scopes/audience/authorization details | Resource servers enforce | Token revocation is not universal or instant |
| OpenID Connect Core 1.0 | Final + errata set 2 (2023) | Authentication and claims | Not clinical authorization | Session/token management only |
| UMA 2.0 Grant | Kantara REC 2018 | Resource-owner policy conditions | Authorization server/resource server | Token revocation; policy UI and health semantics external |
| W3C ODRL 2.2 | Recommendation 2018 | Permissions, prohibitions, duties, constraints | No health enforcement engine | Policy change is not runtime revocation |
| W3C VC Data Model 2.0 | Recommendation 15 May 2025 | Portable claims and selective presentations | Verifier business rules | Status lists can be stale offline; disclosed claims cannot be recalled |
| Solid Protocol 0.11.0 | Community Group Draft, 12 May 2024 | Per-resource ACLs | Solid server enforces | Copies and other systems outside enforcement; offline not guaranteed |
| WHO SMART Trust / GDHCN | v1.7.4 Release, active 2026-10-12; WHO demo disclaimer | Trust domains, certificate governance, data models | Trust network verifies signatures/status | Offline needs fresh trust material; credential verification is not record access |
| WHO SMART Guidelines | Individual guides have own status | Clinical guidance | Not applicable | Not a revocation mechanism |
| GovStack Consent | Version/maturity not verified | Generic consent decisions | Generic enforcement claims; health gaps | Withdrawal propagation needs profile requirements |
| openEHR Architecture Overview | BASE 1.2.0 STABLE | EHR_ACCESS settings and versioning | Repository implementation | No formal shared access-control model; distributed revocation outside scope |
| OpenHIE | Community architecture | Architecture-level privacy/security behaviours | Implementation-dependent | Not a cross-system guarantee |
| International Patient Summary | ISO 27269; FHIR IPS 2.0.1 STU 2 continuous build | Minimal content set | Not an access control | Printed/QR summaries cannot be recalled |

## 4. Overlaps, complements and unresolved gaps

- **FHIR Consent + IHE PCF + SMART/OAuth:** represent a decision, profile the exchange context and
  restrict an app's token. None automatically verifies a current care relationship or decides legal
  authority. A common decision model is unproven.
- **openEHR EHR_ACCESS + external policy:** openEHR stores local access settings and versioned
  clinical information; the architecture itself states there is no published formal, proven shared
  health access-control model. External policy must be integrated at records and exchange points.
- **ODRL + verifiable credentials + UMA:** can express and transport policy/claims and support
  user-managed authorization, but they do not supply identity, care-relationship verification,
  clinical purpose semantics, enforcement or legal authority.
- **Solid + patient-mediated storage:** an interesting patient-controlled storage direction; the
  protocol is a Community Group Draft, not a W3C Standard, and health data models, audit, clinical
  safety and cross-jurisdiction governance are unresolved. No OCC implementation test exists.
- **WHO SMART Trust/GDHCN + immunization:** supports credential verification and trust domains; it
  does not replace the longitudinal immunization record. A verifier's need to know a vaccination
  status should not become a right to the full record.
- **Provider-scoped records + IPS:** an International Patient Summary is a minimal extract for
  unplanned care. It is not the record and conformance does not imply technical interoperability.

## 5. OLN records referenced

All OLN URLs below are canonical record URLs returned by the OLN service. Their verification status
travels with them; OCC does not claim they were independently verified for this work.

- [health-international-patient-summary](https://mgifford.github.io/oln/records/health-international-patient-summary/) — unverified; IPS minimalism, conformance limits and thin benefit evidence.
- [health-cross-border-data-sharing](https://mgifford.github.io/oln/records/health-cross-border-data-sharing/) — unverified; sovereignty, trust, equity and legal agreements for cross-border data.
- [govstack-health-infrastructure](https://mgifford.github.io/oln/records/govstack-health-infrastructure/) — unverified; horizontal capabilities versus clinical standards, and the absence of a verified GovStack/DPI-H integration.
- [health-caregiver-proxy-access](https://mgifford.github.io/oln/records/health-caregiver-proxy-access/) — unverified; separate scoped proxy accounts versus shared log-ins.
- [govstack-accessibility-requirement-disagreement](https://mgifford.github.io/oln/records/govstack-accessibility-requirement-disagreement/) — unverified; different WCAG versions, scopes and obligations across GovStack instruments.
- [who-smart-guidelines](https://mgifford.github.io/oln/records/who-smart-guidelines/) — unverified; five layers, licensing and accessibility gaps.
- [govstack-open-source-stewardship](https://mgifford.github.io/oln/records/govstack-open-source-stewardship/) — unverified; conformance, licensing, DPG status and community health are different tests.
- [health-standards-map](https://mgifford.github.io/oln/records/health-standards-map/) — unverified; open question about where standards start.
- [health-catalonia-health-it-retrospective](https://mgifford.github.io/oln/records/health-catalonia-health-it-retrospective/) — unverified; shared layers and long-lived federation in one region, not a universal model.
- [health-public-implementations](https://mgifford.github.io/oln/records/health-public-implementations/) — unverified; starting points for adoption evidence.
- [indigenous-health-data-evaluation-question](https://mgifford.github.io/oln/records/indigenous-health-data-evaluation-question/) — unverified; questions about authority, provenance, continuity and secondary use.
- [gdhf-2026-summary](https://mgifford.github.io/oln/records/gdhf-2026-summary/) — partially verified; conference themes and component-level documentation limits, not technical specifications.
- [gdhf-2026-ai-commons-day-two](https://mgifford.github.io/oln/records/gdhf-2026-ai-commons-day-two/) — unverified; conference report on AI evaluation, procurement and data sharing, not a technical specification.
- [open-health-models](https://mgifford.github.io/oln/records/open-health-models/) — unverified; health AI model licence comparison; quality and safety were not checked.

No GDHF crawler, transcript index, conference knowledge database or external discovery subsystem was
built in OCC. No OLN record was copied into OCC. Where an OLN record was unavailable for a topic
(FHIR Consent, SMART, OAuth, ODRL, Solid, OpenFGA, Open Integration Engine, WHO SMART Trust), OCC
referenced primary standards or software documentation directly.

## 6. What was verified and what was not

**Checked directly on 2026-12-16** (public pages, not a conformance test): FHIR R5 Consent,
AuditEvent and Provenance pages; SMART App Launch 2.2.0; IHE PCF 1.1.0; ODRL 2.2; VC Data Model 2.0;
Solid Protocol 0.11.0; RFC 9700; OpenID Connect Core 1.0; UMA 2.0; WHO SMART Trust v1.7.4; WHO
GDHCN page; GovStack Consent page; openEHR Architecture Overview BASE 1.2.0; OpenHIE pages; WCAG 2.2;
the International Patient Summary hub and FHIR IG build; OpenFGA, Open Integration Engine and
Community Solid Server project/licence evidence.

**Not verified or not tested:** no standard was run against a validator or product; no identity
assurance or patient matching was tested; no accessibility conformance evaluation was performed;
no legal analysis was completed; no clinical review was performed; no production deployment,
scale, recovery or security test was performed. The synthetic experiment is not a substitute for any
of these.

## 7. Restricted content

A restricted consultation draft received for comment and marked not for citation was deliberately
excluded. No content, summary, quotation, derived identifier or claim from it appears in this
evidence map, the site, the JSON, the knowledge index or the MCP service. See the audit for the
handling statement.
