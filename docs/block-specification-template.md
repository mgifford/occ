# OCC building block specification template

Every building block record should be explainable through these twenty sections. Some are record
fields; some are prose linked from the record. Normative requirements carry stable identifiers;
everything else is informative.

## Requirement identifiers

Format: `OCC-<BLOCK>-R<NNN>` — for example `OCC-LHR-R001`.

- One statement per requirement.
- `type`: `normative` or `informative`.
- OCC normative requirements require `why_occ_specific` explaining why an upstream requirement is insufficient.
- Upstream requirements are referenced by URL and version, never restated as new OCC requirements.
- `verification` names the evidence that would satisfy the requirement.
- Status: `proposed`, `accepted`, `superseded` or `withdrawn`.

## The twenty sections

| # | Section | Where it lives | Notes |
| --- | --- | --- | --- |
| 1 | Purpose | `purpose` | One paragraph; no vendor names. |
| 2 | Scope | `role`, `known_gap` | State what is explicitly out of scope. |
| 3 | Patient and healthcare needs | `healthcare_application.summary` | Tie to a journey where possible. |
| 4 | Functional capabilities | `capability_contract` | Behaviour, not product features. |
| 5 | Existing standards | `specifications` | Organisation, URL, version, maturity, `checked_at`. |
| 6 | GovStack alignment | `classification`, `related_blocks` | Direct reuse, profile, extension, native, cross-cutting or research. |
| 7 | Required interfaces | `capability_contract` | APIs and profiles; mark lossy mappings. |
| 8 | Data responsibilities | `purpose`, `known_gap` | Who is authoritative for which data. |
| 9 | Dependencies | `related_blocks` | No implied runtime topology. |
| 10 | Cross-functional requirements | site architecture section | Accessibility, privacy, safety, sustainability, resilience. |
| 11 | Security and privacy | `healthcare_application.additional_requirements` | Purpose limitation, minimum data, audit. |
| 12 | Clinical safety | `acceptance_tests`, requirements | Human review and safe failure states. |
| 13 | Accessibility | requirements | WCAG 2.2 AA; ATAG where authoring is involved. |
| 14 | Candidate software | `software_ids` | Licences and limitations stay on the software record. |
| 15 | Conformance testing | `acceptance_tests`, assessments | Distinguish automated, manual and independent evidence. |
| 16 | Implementation guidance | docs and software records | Deployment, backup, recovery. |
| 17 | Incremental adoption | journeys and adoption page | Entry points, retained systems, rollback. |
| 18 | Known limitations | `known_gap`, gap register | Unknown is a valid, visible state. |
| 19 | Governance and maintenance | ADRs and contribution guide | Who approves model and requirement changes. |
| 20 | References | `sources` | Primary sources; no marketing pages. |

## Rules

1. A healthcare profile is not a new specification unless a gap is demonstrated and recorded.
2. Software records and block records are separate; inclusion is not conformance.
3. Normative requirements must be verifiable; if no method exists, write the requirement as informative or record the evidence gap.
4. Every block declares exactly one GovStack relationship classification.
5. Unknown versions, licences and assessments are published as unknown, with a review date.
6. Prose may explain; only requirements create obligations.
