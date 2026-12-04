# Consent healthcare profile

Upstream: [`govstack-consent`](https://specs.govstack.global/consent) — variants include `consent-1.0`,
`consent-23q4`, `consent-23q4.1`, `consent-development`. No version or maturity is asserted.

## Healthcare need

People need to understand and control how their health information is shared, including through
guardians and across organisations, while clinicians need a lawful basis for care.

## What upstream covers

Recording, evaluating and enforcing consent decisions for data sharing.

## Added healthcare constraints

- **Clinical consent detail** (`OCC-GOVSTACK-CONSENT-R001`): purpose, guardian or proxy, withdrawal
  and provenance must be recorded where clinical sharing depends on consent.
- Consent is not the only lawful basis for clinical processing; emergency and statutory obligations
  must be modelled separately.
- Withdrawal must propagate to caches, queues and downstream recipients within a stated period.
- Consent interfaces must be accessible and available through assisted, non-digital channels.

## Security and privacy

- Consent records reveal sensitive relationships; access must be restricted and audited.
- Revocation must not silently delete the audit trail of past disclosures.
- Guardianship disputes need an escalation path, not an automatic grant.

## Upstream or local

The consent decision model belongs upstream. Clinical purpose, guardianship and clinical provenance
belong in this healthcare profile.

## Evidence

None. No consent service has been integrated or tested.
