# Synthetic Wallet immunization decision simulation

Status: executed synthetic simulation, 2026-12-22. Not a wallet, clinical,
accessibility or trust-network validation.

- Synthetic only: **true**
- Clinical validation claimed: **false**
- Wallet validation claimed: **false**
- Accessibility validation claimed: **false**
- Trust-network validation claimed: **false**
- Fixture SHA-256: `a22a5ca42da116caff3213017d57e5e68be4fc5860205104fdb1ac17c0560534`
- Policy version: `1.0.0`

## What was tested

The runner applied a deterministic decision model to 16 synthetic inputs. It used the fixed clock
`2026-10-15T12:00:00Z` and an illustrative freshness interval of
3600 seconds. Exactly at the limit is
fresh; one second after it is stale and becomes unknown. The result is 16
of 16 cases matching their expectations.

| Case | Input | Gap links | Decision | Verification | Fields actually disclosed | Pass |
| --- | --- | --- | --- | --- | --- | --- |
| WALLET-CASE-001 | Authorised school requests vaccination status | G26, G31 | permit-minimum-disclosure | positive | vaccination_status | yes |
| WALLET-CASE-002 | Same presentation used for the full health record | G31 | deny | not-positive |  | yes |
| WALLET-CASE-003 | Same presentation used for unrelated insurance data | G26, G31 | deny | not-positive |  | yes |
| WALLET-CASE-004 | Expired credential | G31 | deny | not-positive |  | yes |
| WALLET-CASE-005 | Revoked credential | G31 | deny | not-positive |  | yes |
| WALLET-CASE-006 | Trusted cached status just inside the freshness limit | G29, G31 | permit-minimum-disclosure | positive | vaccination_status | yes |
| WALLET-CASE-007 | Trusted cached status exactly at the freshness limit | G29, G31 | permit-minimum-disclosure | positive | vaccination_status | yes |
| WALLET-CASE-008 | Trusted cached status outside the freshness limit | G29, G31 | unknown | unknown |  | yes |
| WALLET-CASE-009 | Unknown issuer trust | G31 | unknown | unknown |  | yes |
| WALLET-CASE-010 | Status service unavailable | G29, G31 | unknown | unknown |  | yes |
| WALLET-CASE-011 | Former guardian after authority ends | G27, G31 | deny | not-positive |  | yes |
| WALLET-CASE-012 | Guardian authority ends at the age transition | G27, G31 | deny | not-positive |  | yes |
| WALLET-CASE-013 | Young person uses new self-authority after transition | G27, G31 | permit-minimum-disclosure | positive | vaccination_status | yes |
| WALLET-CASE-014 | No smartphone: assisted route is equivalent | G28, G31 | permit-minimum-disclosure | positive | vaccination_status | yes |
| WALLET-CASE-015 | No QR code: paper route is equivalent | G28, G31 | permit-minimum-disclosure | positive | vaccination_status | yes |
| WALLET-CASE-016 | Inaccessible screen presentation: assisted alternative only | G28, G31 | permit-minimum-disclosure | positive | vaccination_status | yes |

## What is not demonstrated

- Wallet implementation or conformance
- Cryptographic trust, issuer signature or status-list validation
- Clinical or clinical-safety validation
- Accessibility or assistive-technology conformance
- Real identity, guardianship, consent or legal authority
- A trust network, production readiness or independent reproduction

## Limitations

- Synthetic fixture and local decision logic only. No wallet, credential, issuer, verifier, trust network, clinical record, phone, QR code or assisted service was exercised.
- The freshness interval and its inclusive boundary are illustrative for this simulation; they are not a clinical, legal or vendor policy.
- The evaluator checks a local authority period, purpose, claim scope and trust flag. It does not evaluate guardianship law, consent, capacity, identity proofing, cryptographic validity or revocation propagation.
- Accessibility is represented only as an alternate channel choice. No keyboard, screen-reader, language, paper or assisted-service test was executed.
- Unknown is an explicit outcome and never an automatic exclusion from care or school. The evaluator does not decide eligibility.
- The report never includes a full clinical history or field values. It records claim names and decision metadata only.

The machine-readable result is `wallet-decision-report.json`; the input and expected results are
`../fixtures.json`. The local command is `python3 tools/govstack_wallet_experiment.py`.
