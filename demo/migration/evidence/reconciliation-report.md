# Synthetic legacy migration reconciliation report

Status: executed synthetic experiment, 2026-12-15. Not clinical validation and not a production-readiness assessment.

Tool and dependency versions: experiment_script=1.0.0, python=3.14.5, sqlite=3.53.4.

## Summary

- Source records: 17
- Outcomes: accepted=6, rejected=3, transformed=3, quarantined=4, unsupported=1
- Expected outcomes met: yes
- Records never silently discarded: yes
- Fixture SHA-256: `ee008df3ed07756e8fba8868958227eedf295f81fa91cac305626b0e87023af5`

## Records

| Fixture | Source record | Outcome | Reasons | Target | Clinical review required |
| --- | --- | --- | --- | --- | --- |
| F01 | R001 | accepted | none | urn:occ:composition:bp:R001 | no |
| F02 | R002 | rejected | missing_observed_at | quarantined / unsupported | yes |
| F03 | R003 | transformed | converted_units_kPa_to_mmHg | urn:occ:composition:bp:R003 | yes |
| F04 | R004 | accepted | none | urn:occ:composition:bp:R004 | no |
| F04 | R004 | quarantined | duplicate_reading_id | quarantined / unsupported | yes |
| F05 | R005 | transformed | mapped_local_codes | urn:occ:composition:bp:R005 | yes |
| F06 | R006 | accepted | none | urn:occ:composition:bp:R006 | no |
| F07 | R007 | rejected | missing_required_systolic | quarantined / unsupported | yes |
| F08 | R008 | rejected | invalid_quantity | quarantined / unsupported | yes |
| F09 | R009 | accepted | none | urn:occ:composition:bp:R009 | no |
| F09 | R009C | transformed | historical_correction | urn:occ:composition:bp:R009C | yes |
| F10 | R010A | accepted | none | urn:occ:composition:bp:R010A | no |
| F10 | R010B | accepted | none | urn:occ:composition:bp:R010B | no |
| F11 | R011A | quarantined | conflicting_observation | quarantined / unsupported | yes |
| F11 | R011B | quarantined | conflicting_observation | quarantined / unsupported | yes |
| F12 | R012 | unsupported | unsupported_construct_ambulatory_24h_profile | quarantined / unsupported | yes |
| F13 | R013 | quarantined | incomplete_provenance | quarantined / unsupported | yes |

## Limitations

- This experiment uses synthetic data only.
- Structural validation and deterministic mapping are not clinical correctness.
- Exports are illustrative JSON and are not validated against the openEHR Reference Model, archetypes, FHIR profiles or a CDR.
- No import into the existing EHRbase demonstrator was executed (Docker unavailable).
- No independent reproduction, clinical review or production deployment was performed.
- The contract is hand-authored and is not claimed to conform to ODCS or any published standard.

## Failure and recovery notes

- Duplicate identifiers are quarantined rather than overwriting.
- Rejected, quarantined and unsupported records retain their source values.
- Exports are deterministic; re-running regenerates identical identifiers.
- Interrupted writes, partial commits, replay and rollback against a real CDR are not tested here.
- No production dual-write behaviour is implemented.

Not demonstrated:

- Import into the existing EHRbase demonstrator (requires Docker, which was unavailable).
- Validation by the upstream openEHR on SQL implementation.
- Independent reproduction or clinical review.
- Full openEHR versioning, audit, contributions, access control or repository APIs.
- FHIR profile conformance or terminology server validation.
