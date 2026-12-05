# Procurement and implementation guidance

Status: draft, 2026-12-04. This is technical guidance for interoperable procurement. It is not legal
advice and does not claim compliance with any jurisdiction's procurement rules.

## Procure capabilities, not a monolith

Buy independently replaceable services that share contracts, not one platform that owns the clinical
model, integration layer and data. A supplier may offer several services; the contract should still
allow each to be replaced.

## Requirements and the evidence to request

Each row references an OCC requirement and the evidence tier that would support a claim. Evidence
tiers are defined in `docs/data-format.md`; a vendor claim alone is the weakest tier.

| Requirement | Ask for | Evidence tier expected |
| --- | --- | --- |
| `OCC-LHR-R001` openEHR foundation | Proof the record is openEHR-based; repository substitution plan | Documented capability + substitution test |
| `OCC-LHR-R002` versioned corrections | Demonstration that corrections create new retrievable versions | Automated test |
| `OCC-EXCHANGE-R001` versioned FHIR profiles | Profile versions, mapping specification and declared loss | Automated test + manual review |
| `OCC-TERMINOLOGY-R001` content licensing | Licence per edition, territory and distribution rights | Documented evidence |
| `OCC-POPULATION-R001` aggregate reporting | Identifier-free aggregate payload and suppression rules | Automated test |
| `OCC-IDENTITY-R001` patient matching | Duplicate, unmatched and emergency pathways | Manual assessment + test |
| `OCC-WORKSPACE-R001` accessibility | WCAG 2.2 AA report plus keyboard and screen-reader results | Manual assessment (not a scanner) |
| `OCC-OFFLINE-R001` reconciliation | Conflict fixtures and human resolution record | Automated test |
| `OCC-GOVSTACK-IDENTITY-R001` authorization | Clinical role and purpose enforcement | Automated test |
| `OCC-AI-R001` AI independence | Workflow run with AI disabled | Deployment demonstration |

Do not accept a catalogue listing, a logo or a self-assessment as a substitute for the evidence named.

## Contract clauses to consider

1. **Open standards.** openEHR for the clinical record; versioned FHIR profiles for exchange; declared
   mapping loss. No proprietary clinical model as the system of record.
2. **Data portability.** Export of complete clinical history, versions, provenance, templates,
   terminology bindings and audit in documented formats, tested before award and at exit.
3. **Documented APIs.** Published OpenAPI or equivalent, versioning policy and deprecation notice period.
4. **Licensing.** SPDX identifier per component; terminology content licences stated separately;
   no hidden commercial edition required for the contracted function.
5. **Accessibility.** WCAG 2.2 AA, ATAG-informed authoring where staff create content, and assisted
   channels that do not require a smartphone.
6. **Independent testing.** Right to run and publish conformance, substitution and security tests;
   access to test fixtures and environments.
7. **Migration and exit.** Defined export, parallel-run, rollback and knowledge-transfer obligations,
   with named staff and funded time.
8. **Security maintenance.** Vulnerability handling, patch timelines and supported-version policy.
9. **Upstream contribution.** Funded maintainer time and contributions to the projects the service
   depends on; avoid permanent OCC-specific forks.
10. **Operational transparency.** Monitoring, incident reporting, backup and recovery evidence,
    including a tested restore.

## Evaluation design

- Evaluate the service and the supplier separately. A strong product does not prove a supplier can
  operate, maintain or exit safely.
- Use scenario-based demonstrations with synthetic data, not slideware.
- Require the same fixtures for every bidder so results are comparable.
- Record evidence against stable requirement IDs, not prose scores.
- Publish limitations as well as passes; a failed requirement is information, not a disqualification
  unless it is clinically or legally critical.

## Common failure modes

- A proprietary integration layer becomes the real lock-in.
- Terminology content rights are assumed from software licensing.
- Accessibility is assessed by an automated scan only.
- The exit plan is written but never tested.
- A single supplier owns the clinical model, the repository and the integration layer.
- The buyer cannot run an independent test because no fixtures or environment are provided.

## Open contracting

The [Open Contracting Partnership resources](https://www.open-contracting.org/resources/) are a useful
reference for transparency, disclosure and contract monitoring. Relevant practices include:

- publish contract information across the lifecycle — planning, tender, award, contract, implementation
  and completion — rather than only the award notice;
- use the Open Contracting Data Standard (OCDS) where open, comparable contract data is required;
- disclose ownership, conflicts and subcontracting arrangements where law and policy permit;
- monitor delivery against the contract, not only the bid;
- publish red flags, variations and performance evidence so oversight is possible.

OCC does not implement OCDS, does not claim compliance with any open-contracting standard, and is not
endorsed by the Open Contracting Partnership. Treat the resources as guidance to adapt to local law and
procurement practice. The OCC requirement and evidence tables above remain the technical core.

## References

- `adoption.html` and `assurance.html` on the OCC site
- `data/requirements.json`
- `docs/data-format.md` (evidence tiers)
- `docs/profiles/` (identity, consent, registries, mediation)
- `docs/exchange/alternatives.md`
- [Open Contracting Partnership resources](https://www.open-contracting.org/resources/) (external guidance)
