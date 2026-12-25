# Healthcare profiles

Five GovStack building blocks, the Wallet profile and the Document Management research candidate
need healthcare-specific constraints before clinical use. These notes
record what the upstream specification covers, what OCC adds, and what should be contributed upstream.

| Profile | Upstream block | OCC requirements |
| --- | --- | --- |
| [Identity](identity.md) | `govstack-identity` | `OCC-GOVSTACK-IDENTITY-R001`, `OCC-IDENTITY-R001` |
| [Consent](consent.md) | `govstack-consent` | `OCC-GOVSTACK-CONSENT-R001` |
| [Registries](registries.md) | `govstack-registries` | `OCC-GOVSTACK-REGISTRIES-R001`, `OCC-REGISTRY-R001`, `OCC-FACILITY-R001` |
| [Information mediation](information-mediation.md) | `govstack-information-mediator` | `OCC-GOVSTACK-INFORMATION-MEDIATOR-R001`, `OCC-EXCHANGE-R001` |
| [Terminology](terminology.md) | `terminology` (SNOMED CT, LOINC, UCUM, ICD) | `OCC-TERMINOLOGY-R001`, `OCC-TERMINOLOGY-R002`, `OCC-TERMINOLOGY-R003` |
| [Wallet](wallet.md) | `govstack-wallet` | `OCC-GOVSTACK-WALLET-R001` |
| [Wallet manual checks](wallet-manual-checks.md) | — | Manual scripts for disclosure and assisted access; not run |
| [Document Management (research candidate)](document-management.md) | `govstack-document-management` (research) | No dedicated requirement; candidate rows reference existing requirements |
| [Document Management combined walkthrough](document-management-combined-walkthrough.md) | — | Synthetic Wallet → document flow; not a wallet or document-service validation |

## Method

1. Read the upstream page and record its variant paths. No version is asserted where GovStack does
   not publish one (see `docs/upstream/govstack-provenance.md`).
2. Identify the healthcare requirement the generic block does not cover.
3. Map it to an existing OCC requirement rather than creating a duplicate.
4. State security and privacy consequences.
5. Decide whether the gap belongs upstream, in a healthcare profile, or in OCC software guidance.

## Status

Draft, 2026-12-04; Wallet and Document Management research profile added 2026-12-22. No profile
has been tested with an implementation. A profile is a configuration and constraint set, not a
new specification.
