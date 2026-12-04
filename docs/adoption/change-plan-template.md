# Transition readiness and change plan

Status: template, 2026-12-04. Copy it for one pathway and one bounded increment. It is not a maturity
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
- `skills/adoption-planning/SKILL.md`
- `GOVERNANCE.md` (review and disagreement)
