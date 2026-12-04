# GovStack specification provenance (checked 2026-12-04)

## Question

Can OCC pin a precise GovStack specification version, publication date and maturity for each of the
fourteen building blocks?

## Method

1. Inspected `GovStackWorkingGroup/specifications`, `specification-framework` and `govstack-registry`
   through the GitHub API: default branches, tags, and the full repository tree.
2. Parsed `https://specs.govstack.global/llms.txt` for versioned page paths per block.
3. Read the published release-notes page for the current publication cycle.

## Findings

- The specifications repository has **no tags and no version manifest**. Its tree contains
  `building-blocks/`, `technical-specifications/`, `release-notes/` and GitBook configuration, but no
  per-block metadata file.
- `specification-framework` and `govstack-registry` also have no tags.
- The documentation site exposes an unversioned “current” page per block plus named variant paths.

| Block | Published variant paths |
| --- | --- |
| Cloud Infrastructure | `cloud-infrastructure-development` |
| Consent | `consent-1.0`, `consent-23q4`, `consent-23q4.1`, `consent-development` |
| Digital Registries | `registries-1.0`, `registries-23q4`, `development` |
| E-Marketplace | `emarketplace-development` |
| E-Signature | `esignature-1.0`, `esignature-development` |
| GIS | `gis-development` |
| Identity | `identity-1.0`, `identity-1.0.1`, `identity-23q4`, `identity-23q4.1`, `identity-development` |
| Information Mediator | `mediator-1.0`, `mediator-23q4`, `mediator-development` |
| Messaging | `messaging-1.0`, `messaging-23q4`, `messaging-development` |
| Payments | `payments-1.0`, `payments-23q4`, `payments-development` |
| Registration | `registration-1.0`, `registration-1.0.1`, `registration-development` |
| Scheduler | `scheduler-1.0`, `scheduler-1.0.1`, `scheduler-development` |
| Wallet | `1.1.0`, `wallet-1.0.0`, `wallet-1.0.0-rc`, `wallet-development` |
| Workflow | `workflow-1.0`, `workflow-1.0.1`, `workflow-development` |

## Decision

OCC records `version: null` and `maturity: unknown`, pins the current page with `checked_at`, and
stores the published variant paths as `upstream_variants`. This is a dated decision, not a claim
that the specifications are unversioned upstream.

## Consequence

Gap G13 remains open. A precise conformance claim is impossible until GovStack publishes a
machine-readable version/maturity statement. The catalogue can still reference the authoritative page.

## Question for GovStack

Is there a supported way to resolve “current” to an exact published version, and can a version
manifest be published for external catalogues to consume mechanically?
