# Registries healthcare profile

Upstream: [`govstack-registries`](https://specs.govstack.global/registries) — variants include
`registries-1.0`, `registries-23q4`, `development`. No version or maturity is asserted.

## Healthcare need

Facilities, workforces and patients need authoritative registers that support care, credentials and
referrals. A generic registry is not a longitudinal clinical record.

## What upstream covers

Authoritative records, identifiers and lifecycle for entities in a registry.

## Added healthcare constraints

- **A registry is not a clinical record** (`OCC-GOVSTACK-REGISTRIES-R001`): health data models and
  clinical access controls are required before clinical use.
- **Patient matching and unmerge** (`OCC-REGISTRY-R001`): duplicate handling must be auditable and
  reversible.
- **Facility and workforce history** (`OCC-FACILITY-R001`): identifiers persist across reorganisation,
  renaming and credential change.
- Registries must expose the provenance and effective dates of each change.

## Security and privacy

- Workforce records contain personal and credential data; access must be role-scoped.
- Facility location data can expose vulnerable services; publication needs review.
- Patient registries must not become a de facto clinical record or a centralised identity database.

## Upstream or local

Registry mechanics and identifier lifecycle belong upstream. Health data models, clinical matching
and credential semantics belong in this profile.

## Evidence

None. GOFR and iHRIS are candidate software only; no registry has been deployed or tested.
