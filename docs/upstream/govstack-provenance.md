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

## 2026-12-22 beta-preview recheck

The findings above remain the dated record for the published pages. On 2026-12-22 OCC rechecked the
GovStack beta preview at <https://beta.specs.govstack.global/>. The preview says that its pages are
built from the specification repositories and may change before release; it points to
`specs.govstack.global` as the published site. A preview is therefore recorded as a draft, not as the
published reference.

| Specification | Declared version | Ref | Displayed revision | Content snapshot |
| --- | --- | --- | --- | --- |
| Specification Framework | 1.0-draft.1 | `development` | `c125e243` | `78089ee02661` |
| Wallet | 2.0-draft | `feat/v2.0` | `180a420b` | `d449abdd1662` |
| Document Management | 0.6-draft | `v0.6` | `3785bbd1` | `34097f5946e1` |

The tabular values appear in the page footers. Each beta-index entry links to the full commit behind
its short revision: `c125e243fbe3b5eb28523f05681f5ff9b6bcbcb3`,
`180a420b565cb785eb07bff69355031f704dc878` and
`3785bbd16cd5dbb4099058fdf29ea0db27bf8c52`. The visible 12-character snapshot is the prefix of a
full sha256 held in the element's `title` attribute. Neither value is a digest of a downloaded source
file.

The machine-readable record is [`data/govstack-sources.json`](../../data/govstack-sources.json), with
[`schemas/govstack-sources.schema.json`](../../schemas/govstack-sources.schema.json) and offline
validation in [`tools/govstack_sources.py`](../../tools/govstack_sources.py). One entry is keyed by
specification, channel and revision. It records the canonical page, preview URL, repository, ref,
full commit, displayed revision, snapshot, declared version, URN, release date, maturity, licence,
checked date, retrieval method, reviewed-bytes digest, review status and limitations. The Wallet
entry carries `block_id: govstack-wallet`. The framework entry has no block. The Document
Management entry links to the `govstack-document-management` research record added for the phase 3
healthcare profile; that record is classification `research`, is not counted as a published
GovStack block and claims no software implementation.

The register distinguishes `present`, `missing`, `unknown` and `explicitly-absent` observations.
For example, the page says release date is "Not assigned" (explicitly absent), the Wallet and
Specification Framework pages state no maturity (unknown), and no licence file or statement was
found for the Specification Framework at the pinned commit (missing). Document Management's
`metadata.yml` declares maturity `1`; OCC records the value without interpreting its scale.

Recorded disagreements are not resolved silently:

- The beta index shows seven-character short revisions (`c125e24`, `180a420`, `3785bbd`) while
  the page footers show eight (`c125e243`, `180a420b`, `3785bbd1`). Both resolve to the same full
  commits above; the register stores the footer value as `displayed_revision` and the full commit
  from the index link as `immutable_commit`.
- The Document Management index summary calls it a "Test draft, not yet migrated to a core and
  extensions"; the preview page metadata box says "Extensions: None declared"; the page introduction
  and `metadata.yml` at `3785bbd` declare three `conformance_modules`: File Management (CORE),
  Working Document Collaboration (EXTENSION) and Records Management (EXTENSION).
- The Document Management preview URL is `/bb/document-management/` while its repository is
  `bb-file-management` and its canonical URL is `/document-management/`.

### 2026-12-30 published page check

Only the addresses and displayed versions were checked. The content was not compared or reviewed.

| Specification | Published page | Version shown | Version OCC reviewed |
| --- | --- | --- | --- |
| Specification Framework | None found; the recorded address returns 404 | — | 1.0-draft.1 preview |
| Wallet | <https://specs.govstack.global/wallet>; `/bb-wallet/` returns 404 | 1.2.0 | 2.0-draft preview |
| Document Management | <https://specs.govstack.global/document-management> | 1.0-rc | 0.6-draft preview |

The reviewed baseline and its mappings are unchanged.

The following remain unknown and are residual work in gap G13: the version served by each published
(non-preview) page other than Wallet and Document Management, the other 13 GovStack building blocks' revisions, the framework's licence, and
most release dates and maturity statements. The register is a static baseline: builds and tests do
not fetch or rewrite it, and a later change monitor must write candidates separately and preserve
this reviewed record when retrieval fails.

The [GovStack revision monitor](govstack-monitor.md) now implements the candidate check: it keeps
this reviewed baseline fixed, writes candidates separately, treats fetch failures as failures, and
requires a reviewed PR to advance or roll back a pin. Gap G13 stays open: comparison detection is
not a verified version or maturity statement for every published block.
