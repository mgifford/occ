# Procurement and implementation guidance

Status: draft, 2026-12-16. This is technical guidance for interoperable procurement. It is not legal
advice and does not claim compliance with any jurisdiction's procurement rules.

For the connection between these procurement questions and the WHO/ITU DPI-H goals and components, see the [WHO DPI-H alignment](../../who-dpi-h.html) and its [provisional component mappings](../../who-dpi-h.html#components).

For the structured Wallet and Document Management procurement examples, evidence states and
unrun accessibility scripts, see [GovStack procurement evidence](govstack-procurement.md). That
register does not qualify a supplier and does not replace this guidance.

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
| `OCC-IDENTITY-R002` current care relationship | Decision inputs: relationship, purpose, time, jurisdiction; denial for a former provider | Automated test + manual review |
| `OCC-IDENTITY-R003` bounded token and cache lifetime | Documented maximum lifetime; revocation test within the bound | Automated test |
| `OCC-GOVSTACK-CONSENT-R002` revocation propagation | Cache, queue, subscription and issued-token revocation test; residual-risk note | Automated test + manual review |
| `OCC-GOVSTACK-CONSENT-R003` delegation types | Separate scopes, expiry, conflict and age-transition tests | Manual assessment + test |
| `OCC-LHR-R003` continuity is not authorization | Former provider denied newly created records | Automated test |
| `OCC-LHR-R004` retention versus future access | Historical retention available, future access denied | Automated test + legal review |
| `OCC-EXCHANGE-R003` credential verification | Vaccination credential verified without full-record access | Automated test |
| `OCC-EXCHANGE-R004` selective disclosure | Over-broad request rejected or reduced | Automated test |
| `OCC-EXCHANGE-R005` negative tests | Denial, expiry, revocation, wrong-patient and unavailable-service results published | Automated test + manual review |
| `OCC-OFFLINE-R002` bounded offline authorization | Offline scope/expiry and post-event review | Automated test + manual review |
| `OCC-WORKSPACE-R002` accessible permission management | WCAG 2.2 AA evaluation, manual keyboard and assistive-technology testing, disabled-person user evaluation | Manual assessment |
| `OCC-AI-R002` secondary use | Clinical access does not permit training or analytics without a separate basis | Automated test + manual review |
| `OCC-AI-R003` AI lifecycle and oversight | Model/version registry, validation, named oversight, monitoring, incident and withdrawal test | Automated test + manual review |
| `OCC-AI-R004` AI evaluation | Disaggregated bias, multilingual and accessibility results, automation-bias scenario, workforce and environmental impact | Manual assessment |
| `OCC-REGISTRY-R002` identity without documentation | Undocumented or displaced person receives essential care with a local identifier | Manual assessment + test |
| `OCC-GOVSTACK-WALLET-R001` credential verification | Selective disclosure, status check, offline freshness bound; no record access | Automated test |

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
11. **Migration asset rights.** Perpetual rights to reuse and modify models, mappings, data contracts,
    transformation scripts, synthetic fixtures, tests, deployment documentation and recovery
    procedures; defined ownership of derivative works and upstream contribution expectations.
12. **Reversible transition.** A tested rollback or fallback route where technically and clinically
    feasible, with named clinical authority and exit criteria.


## Match the procurement posture to maturity evidence

Software maturity (`docs/software/maturity-pathway.md`) and Community Health are separate signals. Use
the evidence you actually need for the decision, not a single score.

| Posture | Typical maturity evidence | Suitable use | Not sufficient for |
| --- | --- | --- | --- |
| Experimental evaluation or research collaboration | Documented experiments, prototypes, early tests; stage 1–2 | Time-boxed evaluation, research, contributing tests or requirements | Production care, clinical claims, long-term support |
| Limited pilot | Stage 3: repeatable releases, external contribution or credible collaboration, documented support | Bounded pilot with explicit exit, rollback and clinical oversight | Institutional system of record without safeguards |
| Production procurement | Stage 4: demonstrated operational use, support and security arrangements, independent assurance | Contracted production service with portability and exit terms | Assumption of open-source licensing unless verified |
| Long-term shared infrastructure investment | Stage 5: unrestricted open-source licensing, multi-organisation governance, shared funding/support | Shared public infrastructure with governed maintenance | Short-term procurement or vendor-specific extensions |

Warnings to carry into evaluation:

- **Source-available is not open source.** BUSL-1.1 projects can be evaluated and piloted only under
  their actual terms (for example the FerroHEALTH non-commercial production grant); commercial or
  healthcare production use needs a licence. Do not record such software as open source or as stage 5.
- **Self-tests and vendor instruments are not independent assurance.** A conformance run produced by the
  same maintainer, or using an instrument owned by the same maintainer, is self-tested evidence with a
  disclosed conflict of interest. Ask for independent reproduction or a third-party assessment.
- **One maintainer is a concentration risk.** Check MAINTAINERS/CODEOWNERS, bus-factor statements,
  release and security policies, and whether a second organisation can maintain or interpret the code.
- **AI-assisted development is disclosed, not disqualifying.** Evaluate review, tests and accountability
  as for any other code; do not assume independent human review.
- **Ecosystem concentration.** Several records from one organization are not several independent
  maintenance communities. Check shared dependencies (for example the `openehr-*` crates or
  `medblocks-ui`), licence mix and exit/export paths; see
  `docs/reviews/ecosystem-concentration.md`.
- **Data-first validation is not a CDR.** A validated relational projection is not an openEHR clinical
  data repository; require record versioning, audit, access control and clinical reconciliation for the
  system of record.

For the evidence-tier language used in this guidance, see `docs/data-format.md` and the requirements
table above.

## Patient-centred authorization acceptance evidence

The acceptance evidence and negative cases for the requirements above are maintained once in
`data/governance.json` and rendered on `adoption.html#authorization-procurement`. This guidance does not
duplicate the requirement statements. Ask for the following as a minimum:

- **Ending a care relationship:** a former provider cannot retrieve newly created information without a
  new lawful basis; existing subscriptions are terminated or restricted; cached credentials expire
  within the documented limit; the change is audited; legally required historical records remain
  available to authorized custodians.
- **Information portability:** export and exchange use specified open standards and profiles; an
  independently implemented system consumes the result; clinical semantics, provenance and unsupported
  fields are documented; patient-facing copies are accessible.
- **Accessible permission management:** automated accessibility evaluation is reported separately from
  manual keyboard and assistive-technology testing; representative disabled users are involved;
  essential tasks work without a smartphone; barriers are documented and remediated.
- **Institutional independence:** a supplier can be replaced without losing access to clinical
  information or essential operations, demonstrated through documented migration procedures, export
  and import tests, open interfaces and configuration documentation.

Negative cases are not optional. A vendor demonstration that shows only successful exchange does not
establish that inappropriate exchange is prevented. Ask for results covering expired and revoked
authorization, wrong patient, unrelated provider, over-broad request, onward disclosure, stale token,
terminated subscription, compromised credentials, unauthorized delegation, conflicting policy,
unavailable policy service, offline synchronization after revocation and emergency access outside its
permitted conditions. Where a case was not tested, require that it be stated, not omitted.

The experiment in `demo/authorization/` is OCC's own synthetic fixture. It is not a supplier assessment
and must not be submitted as proof that a bidder's product works.

## Modular transition procurement packages

Extend the capability lots above with transition-specific packages. They can be combined or
separated according to market capacity and integration risk. Full package definitions, acceptance
criteria, evidence, ownership, documentation, security, accessibility, supplier-exit and upstream
contribution expectations are in `data/transitions.json` and rendered on `adoption.html`.

| Package | Primary deliverables |
| --- | --- |
| Legacy infrastructure discovery | Schema, interface and data-flow inventory; unknowns and risks register |
| Data access and extraction | Read-only access design; extraction pipeline; audit documentation |
| Clinical modelling | Reviewed templates, terminology bindings and mapping loss |
| Terminology mapping | Reviewed crosswalks, direction and loss records; licence register |
| Data contract development | Versioned machine-readable contracts and executable rules |
| Transformation and validation | Transformation code, validation reports, quarantine handling |
| Standards-based interfaces | Versioned interfaces, mapping loss declaration, authorization design |
| Accessible application modernization | Accessible components and manual accessibility evidence |
| Repository migration | Pinned profile, full-history tests, rollback procedure |
| Historical archival | Preserved record package, retrieval design, retention plan |
| Clinical reconciliation | Reconciliation method, clinical review, correction and escalation |
| Workforce development | Training, competency and local support model |
| Shared maintenance | Funded maintenance, named maintainers, succession plan |

Require the institution to retain sufficient rights to reuse clinical models, mappings, data
contracts, transformation scripts, synthetic fixtures, tests, deployment documentation and recovery
procedures. Do not require publication of confidential patient information, proprietary schemas that
cannot lawfully be disclosed, or sensitive operational details.

Migration contracts should make clinical authority explicit throughout coexistence and should not
imply that structural validation proves clinical correctness. Preserve the existing requirements and
evidence rules above; the additional packages are modular additions, not a replacement procurement
framework.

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
