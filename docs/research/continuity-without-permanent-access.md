# Information continuity without permanent institutional access

Working paper ID: OCC-WP-03 | Version 0.1 | 2026-12-16 | Status: proposed

> **OCC integration note (2026-12-16).** This paper was drafted against OCC main `8f2ed23`. It is published as a proposed research document, not a peer-reviewed result. Current OCC links: [patient-centred governance](../../architecture.html#patient-governance), [requirements](../../requirements.html#OCC-LHR-R003), [governance evidence map](../reviews/governance-evidence.md), and the [bounded authorization experiment](../../demo/authorization/README.md). That experiment partially exercises the proposed OCC-AUTH-01 protocol and research question OCC-RQ-P01; it does not complete this study. No named reviewer has approved this paper. Source handles were converted to `OCC-REF-*`; the [source register](../../research.html#source-register) retains the archive handles.

**Answer in brief.** Information should remain available to the patient and legitimately authorized care teams as relationships change. A provider with historical records must not automatically gain access to data created by another provider later. Portability, authorization, retention and legal authority are different issues. No technical model can promise universal recall of previous lawful disclosures or instantaneous revocation during disconnection.

## Scope, evidence and context

This comparative review uses public descriptions of MyHealth@EU and ABDM consent principles [OCC-REF-025](https://health.ec.europa.eu/ehealth-digital-health-and-care/digital-health-and-care/electronic-cross-border-health-services_en) [OCC-REF-026](https://abdm.gov.in/strapicms/uploads/privacypolicy_178041845b.pdf), a published Catalonia retrospective and OECD policy research [OCC-REF-027](https://doi.org/10.2196/58933) [OCC-REF-028](https://doi.org/10.1787/a1df0046-en), relevant technical specifications [OCC-REF-019](https://hl7.org/fhir/R4/consent.html)–[OCC-REF-024](https://profiles.ihe.net/ITI/PCF/), and OCC's existing G04, G17 and G19 requirements [OCC-REF-049](https://github.com/mgifford/occ/tree/8f2ed2385f7b1c6ca11560bcbae23bbb3b71f393) [OCC-REF-050](https://mgifford.github.io/occ/assurance.html). An OCC integration update adds G24 (dynamic authorization propagation and revocation), requirements OCC-LHR-R003 and OCC-LHR-R004, and the governance evidence map; these extend the older gaps without replacing them. The older ABDM document is an example of a policy approach, not advice about current Indian law. The Catalonia paper describes a regional shared information infrastructure; OCC's earlier unsubstantiated openEHR claim was corrected in the Dec 15 research handover. No cross-border pilot, legal opinion or field interviews were conducted.

| Case | What is documented | What remains to establish |
|---|---|---|
| MyHealth@EU | Cross-border patient summaries and ePrescriptions supported by common services and national contact points [OCC-REF-025](https://health.ec.europa.eu/ehealth-digital-health-and-care/digital-health-and-care/electronic-cross-border-health-services_en) | Present country/service availability, scope of provider authorization, retention and auditing; not universal access to all information |
| ABDM | Published consent principles cover choice, purpose, duration and withdrawal [OCC-REF-026](https://abdm.gov.in/strapicms/uploads/privacypolicy_178041845b.pdf) | Current policy text and law, actual enforcement, data already copied and offline behaviour |
| Catalonia | Implementers' retrospective of long-term integration across heterogeneous local providers [OCC-REF-027](https://doi.org/10.2196/58933) | Independent outcomes, detailed access lifecycle and transfer across jurisdictions |
| OECD PaRIS | Patient experiences relating to availability and continuity of information [OCC-REF-028](https://doi.org/10.1787/a1df0046-en) | Effect of alternative authorization designs on burden, trust, inclusion and safety |

The cases are intentionally heterogeneous. Compare specific characteristics rather than assign maturity scores. Public policy and architecture documentation can identify questions but not confirm enforcement.

## Distinguish eight concepts

1. **Identity:** establishing which person or professional is involved, including reconciliation of identifiers and uncertain matches.
2. **Authentication:** evidence that a requester is who they claim to be.
3. **Authorization:** a decision that a particular requester may perform an operation on a defined set of information under conditions.
4. **Consent and other legal bases:** consent may authorize some processing; other lawful or statutory bases can apply. Determine applicable jurisdiction, purpose and legitimate exceptions with specialists.
5. **Custody:** responsibility for the information and operational controls.
6. **Clinical authorship and provenance:** the origin, context, time and version of a record.
7. **Retention:** what an institution may or must keep under applicable policy/law.
8. **Availability:** ability of a suitably authorized person/service to retrieve relevant information.

A past care relationship may justify retaining records created in that relationship. It does not by itself establish a valid authorization to further records in a longitudinal system. Historical retention, previously disclosed copies, future information and derived or secondary-use data must have separate policy decisions. Revocation of future access is not necessarily deletion of records. Access under emergency, public health, safeguarding or other legitimate authority must remain transparent and accountable.

## What specifications contribute

FHIR R4 Consent represents purpose, recipient, time and restrictions [OCC-REF-019](https://hl7.org/fhir/R4/consent.html). IHE Privacy Consent on FHIR v1.1.0 is a published Trial Implementation profile based on R4 [OCC-REF-024](https://profiles.ihe.net/ITI/PCF/). These are ways to communicate policy and profile transactions, not complete enforcement. SMART App Launch scopes and launch context [OCC-REF-022](https://www.hl7.org/fhir/smart-app-launch/scopes-and-launch-context.html) support application authorization but do not by themselves prove active clinical relationship, purpose or cross-border legal authority. FHIR AuditEvent [OCC-REF-020](https://www.hl7.org/fhir/R4/auditevent.html) records security-relevant activity, while Provenance [OCC-REF-021](https://hl7.org/fhir/R4/provenance.html) describes origins and changes. Their existence does not establish complete logs, secure audit or legal accountability.

IPS STU1.1 is an example of a minimal summary specification [OCC-REF-023](https://www.hl7.org/fhir/uv/ips/STU1.1/index.html); a verifier or clinician needing a bounded set of facts does not necessarily need an entire history. Clinical adequacy of the summary and the risks of omitted information must be evaluated separately.

Candidate software already catalogued in OCC: Keycloak for identity/access capabilities, Open Policy Agent for policy decisions, HAPI FHIR and EHRbase for clinical exchange and storage boundaries, OpenHIM for mediation. Their catalogue documentation [OCC-REF-049](https://github.com/mgifford/occ/tree/8f2ed2385f7b1c6ca11560bcbae23bbb3b71f393) is the basis for investigating specific roles, not a proven integrated policy solution. Policy enforcement points must actually apply decisions to reads, queries, subscriptions, notifications, exports and every applicable access route.

## Protocol OCC-AUTH-01 (proposed, not executed)

Synthetic person P receives care at A, then B, then temporary specialist service C. A retains only information it previously lawfully held in the demonstration fixture. At time T1, B obtains explicit test-policy authorization and reads necessary historical records. At T2, A's evolving-record permission ends. At T3, B creates a new record. At T4, former A requests the new data and is denied absent a separately established valid authorization basis. B's valid access continues. At T5, C receives a narrowly scoped grant with expiration; after expiry, access is denied. A may later establish a newly justified relationship without automatically resurrecting old permissions.

The proposed oracle is explicitly a synthetic test policy, not a universal legal determination. Test both authorized and denied paths.

| Test case | Expected behavior under synthetic policy | Evidence |
|---|---|---|
| Active care team and relevant scope | Allow only approved data/operations | Decision, resource set, audit reference |
| Previous provider requests new data | Deny unless independently valid test-policy basis | Negative query, subscription and export outcomes |
| Former provider's locally held historical record | Apply separate documented retention/access policy | Distinguish local custody from new shared-record read |
| Narrow specialist scope | Deny unrelated records | Scope and denial evidence |
| Grant expires or changes | Bound propagation and invalidate affected access routes | Timestamped revocation/expiry, stale-token test |
| Provider changes organization | Reject outdated affiliation or re-establish legitimate access | Identity and authorization evidence |
| Wrong patient match | Quarantine/request reconciliation; no automatic disclosure | Matching and error records |
| Offline during change | Apply risk-governed bounded policy and care fallback; reconcile logs | Stale interval, recovery and local risks |
| Emergency access | Only synthetic scenario's documented exception; audit and review | Reason, scope, user, timestamp, follow-up |
| Delegation changes | Separate accounts; narrow/revoke applicable delegated rights | Delegate grant, denial and accessible control review |

Do not publish real patient records, actual access tokens, logs containing identifiable clinical information or restricted knowledge. Record false-allow and false-deny rates with denominators, revocation lag, skipped cases and policy-version changes. An average hides safety-critical failures. A single unauthorized disclosure in the defined scenario falsifies the broad success claim.

## Patient control without patient workload

Patients must not be required to administer complex policy settings or provide a smartphone. Offer understandable choices: requester, purpose, information scope, duration and help route. Provide accessible assisted and non-digital alternatives; investigate separately the ability to inspect available access history and contest errors. Consider caregivers with different roles, supported decision-making, children reaching relevant age thresholds, fluctuating capacity, travel without connectivity and people without recognized documentation.

Participation by patients, carers and communities in research design is necessary; apply GRIPP2 reporting [OCC-REF-043](https://equator-network.org/reporting-guidelines/gripp2/) and local ethics/governance requirements. Respect collective data authority [OCC-REF-044](https://www.data.cam.ac.uk/policies-ethics-legal/care-principles). Patient visibility should not reveal sensitive third-party or safeguarding information improperly; specialists must review scenario policy.

## Future work and collaboration

Link this study to OCC's G04 and G17 rather than build a new consent standard. The OCC governance work now adds G24 and OCC-LHR-R003/R004; the bounded experiment in `demo/authorization/` is an initial synthetic test, not a completed answer to this protocol. The first experiment can be coordinated with IHE privacy profile implementers, HL7, OHS and clinical/privacy specialists. A separate cross-border literature and field-case review would investigate laws and actual operation by jurisdiction; public descriptions alone do not answer that. Ask patient groups to co-design requirements before claiming that controls are meaningful.

Questions: OCC-RQ-P01–P04, OCC-RQ-G03, OCC-RQ-I02. The provisional target is continuity of appropriate care and explicit authorization lifecycle evidence, not unrestricted portability.

## Figure: Authorization timeline

**Figure: authorization timeline (text equivalent).** A's relationship ends before B adds information; B has ongoing scope; C has temporary scope. No automatic future access for A; historical retention remains separate. Real relationships may overlap. The source package's SVG is not yet integrated into OCC.

## References and provenance

- OCC-REF-019: HL7. [FHIR R4 Consent](https://hl7.org/fhir/R4/consent.html). Retrieval: official-page-excerpt. Representation does not enforce policy; legal applicability context-specific.
- OCC-REF-020: HL7. [FHIR R4 AuditEvent](https://www.hl7.org/fhir/R4/auditevent.html). Retrieval: official-page-excerpt. An event resource does not show all access is actually captured or logs protected.
- OCC-REF-021: HL7. [FHIR R4 Provenance](https://hl7.org/fhir/R4/provenance.html). Retrieval: official-page-excerpt. Provenance is not authorization or proof of truth.
- OCC-REF-022: HL7. [SMART App Launch scopes and launch context v2.2.0](https://www.hl7.org/fhir/smart-app-launch/scopes-and-launch-context.html). Retrieval: official-page-excerpt. Does not implement complete cross-border legal or relationship policy.
- OCC-REF-023: HL7. [International Patient Summary implementation guide STU1.1](https://www.hl7.org/fhir/uv/ips/STU1.1/index.html). Retrieval: official-page-excerpt. Version explicitly selected as a documentary example, not necessarily newest; summary is not the full EHR.
- OCC-REF-024: IHE. [Privacy Consent on FHIR v1.1.0](https://profiles.ihe.net/ITI/PCF/). Retrieval: official-page-excerpt. Profile scope and actors must be tested; no claim of operational revocation.
- OCC-REF-025: European Commission. [Electronic cross-border health services](https://health.ec.europa.eu/ehealth-digital-health-and-care/digital-health-and-care/electronic-cross-border-health-services_en). Retrieval: official-page-excerpt. Availability varies by country and service; no proof of complete patient-controlled access.
- OCC-REF-026: National Health Authority, India. [ABDM privacy policy: consent principles](https://abdm.gov.in/strapicms/uploads/privacypolicy_178041845b.pdf). Retrieval: official-pdf-excerpt. Historical document; check current policy, enforceability and actual technical operation locally; not legal advice.
- OCC-REF-027: Piera-Jiménez et al., JMIR. [A 25-Year Retrospective of Health IT Infrastructure Building: The Example of the Catalonia Region](https://doi.org/10.2196/58933). Retrieval: prior-turn-excerpt. Viewpoint from implementers; no causal outcomes or verified evidence of openEHR deployment; see OCC correction.
- OCC-REF-028: OECD. [Building people-centred digital health systems: Lessons from PaRIS](https://doi.org/10.1787/a1df0046-en). Retrieval: prior-turn-excerpt. Observational; OCC record proposed; do not publish figures before human review.
- OCC-REF-043: EQUATOR. [GRIPP2 patient and public involvement reporting](https://equator-network.org/reporting-guidelines/gripp2/). Retrieval: official-page-excerpt. Not substitute for consent, ethics or genuine involvement.
- OCC-REF-044: University of Cambridge / GIDA. [CARE principles for Indigenous data governance](https://www.data.cam.ac.uk/policies-ethics-legal/care-principles). Retrieval: official-page-excerpt. Engagement is community-specific; not permission to collect or release Indigenous data.
- OCC-REF-049: OCC. [Open Care Commons repository, observed main](https://github.com/mgifford/occ/tree/8f2ed2385f7b1c6ca11560bcbae23bbb3b71f393). Retrieval: direct-connector. Counts of records, not independent product, deployment or patient measures.
- OCC-REF-050: OCC. [OCC patient experience and assurance](https://mgifford.github.io/occ/assurance.html). Retrieval: prior-turn-excerpt. All registry entries proposed at baseline; no clinical effectiveness claim.

[Complete source register](../../research.html#source-register).
