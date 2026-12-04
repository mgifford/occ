# Upstream collaboration proposals

Status: draft, 2026-12-04. **None of these has been submitted.** They are issue-ready proposals with a
concrete ask and an offer, not general feedback. Review before posting; open them in the relevant
community, not as OCC requirements.

## GovStack

| Topic | Ask | OCC offer | Channel |
| --- | --- | --- | --- |
| Version manifest | Publish a machine-readable per-block version, date and maturity statement | The provenance method and catalogue consumer in `docs/upstream/govstack-provenance.md` | Specification repository issue |
| Sector profiles | Guidance on how a health profile references upstream requirements without forking | Four healthcare profile notes in `docs/profiles/` | Working group discussion |
| Testing participation | How a healthcare implementation can join testing and publish evidence | A reproducible EHRbase fixture and evidence model | Testing community |
| AI skills | Whether GovStack skills can support sector architecture work | OCC skills separated from upstream knowledge | AI skills repository |

## openEHR and EHRbase

| Topic | Ask | OCC offer | Channel |
| --- | --- | --- | --- |
| Identity and consent integration | Document established patterns for external identity and consent decisions | Healthcare profile requirements and a demo harness | EHRbase discussion/issue |
| Update contract | Document the object-UUID plus `If-Match` update contract with an example | A worked correction example with version evidence | EHRbase documentation issue |
| Operations | Publish a supported backup, restore and rollback procedure | Draft procedure and the gaps found in `ehrbase-operations.md` | EHRbase documentation issue |
| FHIR boundary | Clarify recommended facade or mapping patterns | Mapping example labelled as OCC-owned, not server output | openEHR/EHRbase discussion |

## DHIS2

| Topic | Ask | OCC offer | Channel |
| --- | --- | --- | --- |
| Clinical-to-aggregate | Document patterns for deriving indicators from clinical repositories | Aggregate contract and data-minimisation rules | DHIS2 community |
| Corrections and audit | Guidance on repeat submissions and correction history | Planned correction test after DHIS2 execution | DHIS2 documentation issue |
| Metadata bootstrap | A reusable example for data element, org unit, data set and validation rule | Planned Compose profile and script | DHIS2 community |

## OLN

| Topic | Ask | OCC offer | Channel |
| --- | --- | --- | --- |
| Catalogue sharing | Whether OCC's structured catalogue can be a shared OLN resource without duplicating narratives | Canonical JSON with IDs, sources and limitations | OLN repository issue |

## Rules for posting

1. Do not claim OCC endorsement, conformance or clinical readiness.
2. Link the primary evidence; do not paste internal speculation.
3. Ask one answerable question per issue and state what OCC will do with the answer.
4. Record the issue URL and response in this file once opened.
5. If a community declines, record the outcome and the local divergence owner.
