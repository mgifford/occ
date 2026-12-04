# Patient-experience criteria for procurement

Status: draft, 2026-12-04. Functional requirements, not a product shortlist. Local law and clinical
governance still apply. Not legal advice.

## Principle

Buy evidence of a representative care journey, not a feature list. A supplier that can demonstrate
continuity, correction, delegation and assisted access is safer than one that reports a portal feature
but cannot show what happens when information is missing, conflicting or unavailable.

## Mandatory gates

| Criterion | Requirement | Evidence to require |
| --- | --- | --- |
| Assisted access | `OCC-PATIENT-R001` | Complete intake and result discussion by phone or in person, without a smartphone or account |
| Information reuse | `OCC-PATIENT-R002` | Transfer between two teams without unnecessary re-entry; show what had to be repeated and why |
| Referral accountability | `OCC-PATIENT-R003` | Referral with named owner, traceable status and no-response escalation |
| Result follow-up | `OCC-PATIENT-R004` | Reviewed/unreviewed status, contact route and critical-result escalation |
| Correction | `OCC-PATIENT-R005` | Request, review, decision, version history, downstream reconciliation |
| Caregiver delegation | `OCC-PATIENT-R006` | Separate credentials, scoped access, revocation, denial of unrelated access |
| Access transparency | `OCC-PATIENT-R007` | Access history with purpose and a report route |
| Outage fallback | `OCC-PATIENT-R008` | Manual fallback, reconciliation and no lost or duplicated record |
| Patient-reported information | `OCC-PATIENT-R009` | Provenance of reporter, time, language and channel; separation from clinical interpretation |
| Replacement continuity | `OCC-PATIENT-R010` | Records and outstanding actions survive a component change, with rollback evidence |
| AI independence | `OCC-PATIENT-R011` | Essential tasks work with AI disabled; no silent AI write |

Accessibility is a gate, not a score booster: WCAG 2.2 AA for interfaces, ATAG-informed authoring, and
usable assisted routes. A critical safety, privacy or accessibility failure cannot be offset by a high
technical score.

## Demonstration scenarios

Use synthetic data and the same scenario across suppliers.

1. A person with several chronic conditions moves between primary, hospital and laboratory care.
2. A referral is sent, acknowledged, accepted, delayed and escalated.
3. A result is unreviewed, then reviewed, then corrected; the patient sees the status.
4. A caregiver is delegated access, then revoked; unrelated sensitive information stays hidden.
5. A person without a smartphone completes intake and receives results.
6. A disabled person completes the same essential task as other participants.
7. A record error is reported, reviewed, resolved and propagated to a downstream summary.
8. A clinical application is replaced; information and outstanding actions survive.
9. The terminology or exchange service is unavailable; care continues safely.

## Evaluation

- Observe the journey, not the slide deck. Include clinical, patient, caregiver, privacy and
  accessibility reviewers.
- Measure time, steps, accounts, anxiety and assistance for patients and caregivers, not only
  institutional efficiency (`docs/adoption/patient-burden.md`).
- Record what was unavailable, withheld, outdated or absent; do not treat missing data as a pass.
- Distinguish protocol success from clinical follow-up. A delivered message is not a completed action.
- Do not use a single aggregate score. Publish gates, failures and exceptions.
- Require the same evidence from incumbents and new entrants, with equivalent-evidence routes.

## Contract clauses

- Content and terminology licences, territory and redistribution limits.
- Export of local dictionaries, mappings, value sets and audit history at exit.
- Named responsibility for referral/result follow-up states and escalation.
- Maintenance, security, accessibility remediation and upstream contribution.
- Continuity during replacement, including outstanding actions and rollback.
- Reporting of failures to the institution and, where appropriate, the community.

## What not to require

- A named product, portal or vendor.
- A specific AI feature.
- A single central database or a national portal.
- Byte-for-byte identical vendor demonstrations.
- Patient participation without compensation, accessible materials and interpretation.

## Open questions

- Which criteria are mandatory in low-resource procurement?
- How should patient and caregiver reviewers be selected and compensated?
- What is the minimum acceptable evidence for a first deployment?
