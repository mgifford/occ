# OCC governance

Status: draft, 2026-12-04. OCC is an independent discussion draft, not a legal entity, standards body
or certification authority. This process is deliberately lightweight; it can grow when contributors
and a maintainer group exist.

## Principles

1. **Upstream first.** Reference and improve existing standards and software rather than forking them.
2. **Evidence over assertion.** A claim carries a source, a date and an evidence tier.
3. **Visible disagreement.** Alternatives and dissent are recorded, not deleted.
4. **No implied endorsement.** GovStack, WHO, openEHR, HL7, DHIS2 and others have not endorsed OCC.
5. **Open process.** Proposals and reviews happen in public issues and pull requests.
6. **Human review for safety.** Clinical, accessibility, privacy and procurement decisions need a person
   accountable for the outcome.

## Roles

| Role | Responsibility | Current arrangement |
| --- | --- | --- |
| Maintainer | Merge decisions, releases, repository administration | Repository owner |
| Domain reviewer | Clinical, public-health or standards accuracy | Invited per proposal |
| Accessibility reviewer | WCAG/ATAG and assistive-technology evidence | Invited per proposal |
| Clinical safety reviewer | Safety, escalation and failure modes | Required before clinical claims |
| Contributor | Proposals, records, tests, documentation | Anyone via issue or pull request |
| Community representative | Patient, caregiver or community authority input | Invited; not yet formalised |

Roles are not honorary titles. A reviewer who did not review a change is not named on it.

## Decision paths

| Change | Path | Record |
| --- | --- | --- |
| Typo, link or formatting fix | Pull request | Commit |
| Software record or licence correction | Pull request with source evidence | Software record + review note |
| New or changed requirement | Proposal issue → pull request | `data/requirements.json` + rationale |
| New building block or profile | Proposal issue → discussion → pull request | Block record + ADR if architectural |
| Architectural change | ADR in `docs/adr/` → pull request | ADR with status; index updated or the decision explicitly reviewed |
| Session close-out | Pull request; no separate approval needed | Dated handover in `docs/handover/` with a linked `Lessons learned` section and a durable entry in `docs/lessons/` |
| Assessment evidence | Pull request with method, fixtures and result | Assessment record |
| Deployment example | Pull request with reproducible steps | Repository example |
| Governance change | Pull request to this file | Commit history |

## Proposal lifecycle

`draft` → `proposed` → `accepted` → `implemented` → (`superseded` or `withdrawn`).

- A proposal issue states the problem, the affected blocks, the upstream alternative considered and
  the evidence available.
- Acceptance requires at least one reviewer who is not the author for substantive changes.
- Rejection is recorded with the reason. A rejected proposal may return with new evidence.

## Review checklist

- Sources are primary, linked and dated; upstream versions are not invented.
- Licences are verified per edition; terminology content rights are separate from software licences.
- Evidence tier is stated; unknown and failed are acceptable, overclaiming is not.
- No patient data, credentials or confidential material.
- Accessibility impact is considered for interfaces and authoring.
- Clinical safety impact is considered where care decisions are involved.
- The change does not duplicate an upstream specification or an existing OCC record.

### Research sources

1. One record, one source.
2. Start from the identifier: confirm title, first author, journal and year.
3. Check findings against the abstract or full text, and figures against the source table and
   denominator, or leave the figures out.
4. Record what could not be read (`retrieval: blocked`) without a `verified_at` date.
5. Leave unknown details empty; do not fill them from memory or a secondary summary.
6. Say who drafted the record: a person, or the tool, model and role in `assisted_by`.
7. Set `reviewed` last, with `reviewed_by`, a date and one line on what was checked in `review_note`.

`retrieval` records how much of the source was accessed. `verified_at` is the date of the documented
source verification activity. `review_status` records OCC's approval of the interpretation, not the
quality of the source. Source retrieval does not establish research quality; reading a paper does not
establish clinical validity; citation validation does not establish claim accuracy; AI-assisted review
is not independent human approval; and a successful CI run is not clinical assurance. Do not populate
`reviewed_by` without the reviewer's authorization and do not promote a record automatically. See
`docs/data-format.md` for the full field meanings. Migration and software-research guidance is in
`docs/research/migration-research-guidance.md`.

## Disagreement

- Alternatives belong in the ADR or proposal, including the option not chosen.
- A disputed record stays visible with a `disputed` note; it is not silently removed.
- Where reviewers cannot agree, the maintainer decides and records the dissent.
- Unresolved questions are listed for upstream communities rather than resolved by assertion.

## Versioning and deprecation

- Data formats carry `schema_version`; breaking changes require a migration note and a compatibility statement.
- Requirements use `proposed`, `accepted`, `superseded`, `withdrawn`.
- A superseded record keeps its identifier and links to its replacement.
- Deprecated pages remain reachable and state what replaced them.

## Conflicts of interest

Contributors disclose employment, funding or commercial interest relevant to a record. A reviewer with
a direct commercial interest in a software record recuses from that decision.

## Participation

- GitHub issues and pull requests are the default channel; no new account system.
- Asynchronous review is the norm; meetings are optional and minuted if decisions are made.
- Patients, caregivers, clinicians, accessibility specialists, public-health staff and standards
  communities are invited reviewers, not a rubber stamp.
- The process itself must be accessible: plain language, clear labels, no hidden criteria.

## Upstream-first and divergence

A local divergence from an upstream standard or project needs an owner, a reason and a removal
condition. Contribution upstream is preferred to permanent local deviation.

## Limits

This process does not provide certification, legal advice, clinical approval or procurement authority.
It does not yet define a maintainer election, a moderation policy or a legal home for the project.
