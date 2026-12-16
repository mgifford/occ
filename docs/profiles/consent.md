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

- **Revocation propagation** (`OCC-GOVSTACK-CONSENT-R002`): changes must reach caches, queues,
  subscriptions and issued credentials within a documented maximum delay, with residual risk and
  compensating controls recorded where immediate propagation is impossible.
- **Delegation types** (`OCC-GOVSTACK-CONSENT-R003`): viewing, healthcare decisions, granting access,
  appointments and emergency action are distinct authorities and are recorded separately from
  authentication.
- **Retention is not future access** (`OCC-LHR-R003`, `OCC-LHR-R004`): a former provider's lawful
  retention of records it created does not create a right to future information.
- **Accessible controls** (`OCC-WORKSPACE-R002`): permission management must meet WCAG 2.2 AA, use
  grouped scopes and plain language, and provide assisted and non-smartphone routes.

## Security and privacy

- Consent records reveal sensitive relationships; access must be restricted and audited.
- Revocation must not silently delete the audit trail of past disclosures.
- Guardianship disputes need an escalation path, not an automatic grant.

## Upstream or local

The consent decision model belongs upstream. Clinical purpose, guardianship and clinical provenance
belong in this healthcare profile.

## Evidence

None. No consent service has been integrated or tested. `data/governance.json` records dated assessments of FHIR Consent, IHE PCF, ODRL, OAuth/SMART, UMA and verifiable credentials, with enforcement and revocation limits. The synthetic experiment in `demo/authorization/` is a local policy model, not a consent-service test.
