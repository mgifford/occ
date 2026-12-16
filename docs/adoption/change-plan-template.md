# Transition readiness and change plan

Status: template, 2026-12-16. Copy it for one pathway and one bounded increment. It is not a maturity
score and does not prove that adoption happened.

## How to use

1. Choose a pathway (A–E in `docs/roadmap.md`) and one increment with a measurable outcome.
2. Complete sections 1–8 with evidence, not assertions.
3. Have a reviewer who is not the author check the evidence and the dissent.
4. Record the plan as a manual-assessment evidence record when it is used at a gate.
5. Keep it short enough to be read by a clinical lead, a finance officer and a patient representative.

## 1. Context and case for change

- What problem are patients and staff experiencing now?
- What happens if nothing changes?
- Which existing systems and workflows are retained?
- What is explicitly out of scope?

**Evidence:** current-state data, incident reports, staff and patient feedback.

## 2. Readiness

Do not score the organisation. Record what exists, what is missing and who owns the gap.

| Dimension | Evidence to look for | Warning sign |
| --- | --- | --- |
| Leadership and mandate | Named sponsor with decision rights and time | Sponsor delegates entirely |
| Clinical ownership | Clinicians who will own models and workflows | IT owns clinical content |
| Workforce capacity | Protected time, champions, backfill | Training is the only support |
| Data quality | Known gaps, reconciliation owner | “The data is fine” without measurement |
| Legal and privacy | Lawful basis, consent approach, DPIA | Consent assumed from a generic form |
| Technical support | Support desk, escalation, offline plan | No owner after go-live |
| Financial sustainability | Whole-life costs including maintenance and exit | One-off project funding only |
| Community trust | Engagement with patients, caregivers and community authority | Communication is a launch event |
| Data extraction rights | Contract clauses, tested export and legal review | Export rights assumed but never exercised |
| Documented schemas | Schema inventory, profiling report and known unknowns | Supplier says the data is standard without evidence |
| Shared clinical models | Versioned openEHR templates, terminology bindings and clinical review | Models exist only inside one application |
| Executable validation | Contract tests, fixtures and reconciliation reports | Validation is a spreadsheet or vendor claim |
| Standard interfaces | FHIR capability statements, OpenAPI and test results | Point-to-point custom interfaces only |
| Independent clinical review | Named clinical authority, review records and escalation | IT alone approves clinical semantics |
| Supplier substitution | Tested substitution exercise and retained assets | Exit plan written but never tested |
| Local operational capacity | Named roles, runbooks, training and restore test | Only a supplier can run the system |
| Historical preservation | Archive completeness and retrieval test | Retention depends on obsolete software |
| Tested recovery | Recovery and fallback rehearsal reports | Backups exist but restores were never tested |
| Sustainable governance | Budget, mandate and review cadence | One-off project funding only |
| Shared maintenance | Maintenance plan, contribution records and succession | Permanent local fork with no maintainer |

## 2a. Migration readiness by clinical domain

Do not reduce migration readiness to one institutional score. Complete this section separately for
each clinical domain (for example vital signs, prescribing, laboratory or patient access). An
institution may be strong in one domain and weak in another. Reassess before contract renewal and
major infrastructure changes, and record what remains unknown.

| Domain | Extraction rights | Shared models | Executable validation | Substitution tested | Historical access | Recovery tested | Local capacity |
| --- | --- | --- | --- | --- | --- | --- | --- |
| | | | | | | | |
| | | | | | | | |

Use the migration readiness dimensions and research questions in `data/transitions.json`, rendered
on `adoption.html#migration-readiness`, as prompts. Evidence states are not interchangeable: do not
describe a plan as implemented, tested or clinically reviewed without the corresponding evidence.

## 2b. Patient-centred authorization readiness

Assess this separately for each clinical domain and legal context. Do not reduce it to one score.
This table extends the readiness section; the authoritative dimension definitions are in
`data/governance.json` and `adoption.html#authorization-readiness`.

| Dimension | Question | Evidence to look for | Warning sign |
| --- | --- | --- | --- |
| Legal authority and lawful basis | Which bases apply for care, public health, emergencies, research and retention, and who interprets conflicts? | Legal review, purpose register, jurisdiction-specific policy, cross-border agreements | Consent treated as the only basis; one law assumed everywhere |
| Care-relationship records | How are current care relationships recorded, verified, changed and ended, and which system is authoritative? | Relationship register with dates, owner, update process and audit | A provider directory treated as proof of every relationship |
| Delegation and changing capacity | How are guardians, carers, supported decision-making, minors and age transitions recorded and reviewed? | Delegation register, authority types, review dates, age-transition process, safeguarding escalation | Family relationship assumed to create authority; shared credentials |
| Revocation and token/cache management | What are the documented maximum delays for tokens, caches, subscriptions, queues and offline copies, and how were they tested? | Revocation design, maximum lifetime setting, test results, residual-risk register | Immediate revocation claimed without evidence; no cache expiry |
| Accessible permission management | Can people understand and change permissions with assistive technology, low digital literacy and no smartphone? | WCAG 2.2 AA evaluation, manual AT test, user evaluation with disabled people, assisted channel | Hundreds of technical settings; automated scan treated as user evidence |
| Cross-border trust and recognition | Which trust credentials, agreements and identity reconciliation are accepted across jurisdictions, and what is not recognised? | Trust framework, credential/trust-list policy, agreement register, reconciliation tests, jurisdiction map | A credential or trust list assumed to grant access to a full record |
| Offline and emergency authorization | What is available when the network or policy service is down, for how long, under whose authority and with what review? | Bounded offline policy, minimum summary, emergency access log, retrospective review, fallback procedure | Disclose-everything or deny-everything default; no post-event review |
| Procurement evidence and independent verification | Which requirement IDs have passed which tests, who assessed them, and what remains unverified? | Traceable requirement-test-evidence register, independent assessor, procurement clauses, public limitations | A standards claim, logo or self-assessment accepted as evidence |

Record what exists, what is missing and who owns the gap. The synthetic experiment in
`demo/authorization/` can prompt test questions, but it is not an assessment of the institution or a
supplier.

## 3. Stakeholders and decision rights

| Group | Interest | Decision right | Engagement |
| --- | --- | --- | --- |
| Patients and caregivers | Access, correction, consent | Can refuse or withdraw | Co-design, accessible channels |
| Clinicians | Safety, workload, workflow | Clinical model and safety sign-off | Champions, shadowing |
| Managers | Service continuity, budget | Go/no-go at gates | Readiness reviews |
| IT and operations | Support, security, recovery | Technical acceptance | Runbooks, testing |
| Privacy and legal | Lawful processing | Veto on non-compliance | DPIA, audit |
| Community authority | Collective rights, language | Consent for community data | Formal agreement |

## 4. Clinical and community engagement

- Who reviewed the clinical model and the failure modes?
- How will patients be told what changes, in which languages and channels?
- How are complaints, corrections and access requests handled during transition?
- What is the escalation path for a clinical safety concern?

## 5. Workforce and support

- Roles changed, created or removed; who is backfilled.
- Training content, competency check and refresher cadence.
- Named champions per site or team.
- Support model for the first 90 days and after.
- Union or professional-body consultation where required.

## 6. Transition and fallback

| Step | Detail |
| --- | --- |
| Parallel or shadow run | Period, scope and who compares results |
| Reconciliation | How differences are found, decided and recorded |
| Fallback | How to return to the previous process, and who can trigger it |
| Communication | Who is told what, when, and through which accessible channel |
| Decommissioning | Which old process stops, when, and what data is retained |
| Exit from the supplier | Data export, knowledge transfer and tested restore |

Do not claim migration is safe because a plan exists. Test the fallback.

## 7. Adoption and benefit measures

| Measure | Baseline | Target | Source | Review |
| --- | --- | --- | --- | --- |
| Intended use (for example, share of eligible visits captured) | | | System data | Monthly |
| Data completeness and validity | | | System data | Monthly |
| Clinical safety events and near misses | | | Incident log | Monthly |
| Staff time and burden | | | Survey/time study | Quarterly |
| Accessibility: task completion with assistive technology | | | Manual test | At each release |
| Patient access and correction requests | | | Service log | Quarterly |
| Cost per transaction and support load | | | Finance/support | Quarterly |

## 8. Gates and evidence

| Gate | Question | Evidence |
| --- | --- | --- |
| G0 Readiness | Are the prerequisites real, not assumed? | Sections 2–5 with sources |
| G1 Bounded pilot | Did it work for real users, safely? | Pilot measures, safety log, accessibility test |
| G2 Scale | Does it hold under load and across sites? | Operational data, support load, reconciliation |
| G3 Decommission | Can the old process stop without losing care? | Tested export, fallback, retention decision |

Each gate is a manual-assessment record at best; none is conformance certification.

## Illustrative example: Pathway A, DHIS2 reporting

*This is a shape, not a real plan.*

- Increment: monthly postpartum contact aggregate from one district.
- Readiness gap: no agreed indicator definition; owner assigned to public-health lead.
- Stakeholders: clinical lead, DHIS2 administrator, privacy officer, district manager.
- Parallel run: three months against the existing manual return.
- Fallback: manual return continues until two consecutive reconciliations match.
- Metrics: completeness, reconciliation variance, analyst time, small-number suppression checks.
- Gate G2: scale to a second district only after variance is explained and documented.

## What not to do

- Do not reduce change management to training.
- Do not use a readiness score that hides disagreement.
- Do not launch without a tested fallback and a named support owner.
- Do not claim adoption from go-live alone.
- Do not collect patient data in the plan itself.

## Related

- `adoption.html` and `journeys.html`
- `docs/procurement/guidance.md` (training, exit and knowledge transfer)
- `docs/adoption/migration-assets.md` (shared assets, licensing and governance)
- `data/transitions.json` (migration readiness dimensions and research questions)
- `skills/adoption-planning/SKILL.md`
- `GOVERNANCE.md` (review and disagreement)
