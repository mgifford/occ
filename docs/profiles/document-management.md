# Document Management healthcare profile — research candidate

Status: research candidate only. No block has been accepted, no software implementation is claimed
and no conformance, clinical, wallet, accessibility or trust-network validation exists.

Working name: Document Management (formerly File Management System), URN `govstack:spec:bb:dms`.
The pinned source is the GovStack beta preview of **draft `0.6-draft`** at source revision
`3785bbd1`, branch `v0.6`, repository `GovStackWorkingGroup/bb-file-management`. The source record is
`govstack-document-management-beta-preview-3785bbd1` in
[`data/govstack-sources.json`](../../data/govstack-sources.json). This is a test draft, not a
released specification. The OCC block record is the research record
[`govstack-document-management`](../../building-blocks.html#govstack-document-management) in
`data/blocks.json`; it is classified `research` and is not counted as a published GovStack block.

## Removed upstream in 1.0-rc

GovStack removed the Issued Document Access section, which this profile is based on, after the 0.6
draft. Checked on 2026-12-31 and not yet reviewed:

- 150 requirements became 134. Sixteen were removed, none were added, no level changed and three
  statements were reworded.
- The [changelog](https://specs.govstack.global/document-management/versions/changelog) says DOC-1 to
  DOC-8 are proposed again in a separate pull request. OCC has not checked its state. DOC-9 was
  dropped as a niche use.
- 1.0-rc has no requirement to record or return whether an issued document is valid, superseded or
  revoked.
- GovStack takes comments from 5 to 20 January 2027.

The rest of this page describes the 0.6 draft and stays as a dated record. The closest 1.0-rc
requirements are in `upstream_changes` in
[`data/govstack-mappings.json`](../../data/govstack-mappings.json) and on the
[Building blocks page](../../building-blocks.html#document-management-1-0-rc). They are candidates,
not mappings.

## Healthcare need

A school, federation or clinician may need to verify a certificate claim. A certificate is not the
same object as the clinical record:

- the **clinical record** belongs in the longitudinal record system and remains structured clinical
  information;
- the **issued document version** is the authoritative artefact held by the issuing document
  service, with its own version, status, identifier and checksum;
- the **credential** is the holder's proof that points at an issued document and its checksum;
- the **grant** is a requester-specific, document-specific, time-limited permission created after a
  holder presentation.

Verifying a claim, fetching a certificate and reading the clinical record require separate
decisions. A document identifier, machine-readable code or successful credential check alone grants
nothing. This follows the `cross-border-childhood-immunization` journey stages 2–3 and gaps G21,
G24, G25 and G31.

## What upstream covers

The draft is divided into three conformance modules (see the pinned `metadata.yml` and
`conformance-modules/`):

| Module | Type | What it covers | Dependency stated in the draft |
| --- | --- | --- | --- |
| File Management | Core | Store and version documents under stable identifiers, metadata/search, access control, sharing, integration/events and usage reporting | None |
| Working Document Collaboration | Extension | Simultaneous editing, collaboration history | Assumes the File Management core |
| Records Management | Extension | Records capture/processes, classification/retention, archival preservation, records audit trail, inter-agency document exchange and issued-document access | Assumes the File Management core |

OCC records the source declarations; it has not verified them. The beta index says "Test draft,
not yet migrated to a core and extensions", the preview page metadata box says
"Extensions: None declared", and the page introduction plus `metadata.yml` declare the three
`conformance_modules` above. The disagreement is preserved in the source record, not resolved
silently. The draft's `metadata.yml` declares maturity `1`; OCC records that stated number without
interpreting it as readiness or quality. The API contract (`api/openapi.yaml`) covers selected
File Management core operations only. It has no issued-document endpoint, and OCC does not invent
one.

## Issued Document Access and provisional DOC labels

`requirements/issued-documents.md` is part of the Records Management extension. Its nine
requirements are all `DRAFT` and `RECOMMENDED` at this revision. The YAML `id` field is blank for
all nine; the comments say the number is issued on acceptance. These are **working labels**, not
issued upstream IDs. They are recorded in `provisional_working_labels` in
[`data/govstack-mappings.json`](../../data/govstack-mappings.json), with their level, status, file,
line and source key.

| Working label | Short subject | Level | Live mapping |
| --- | --- | --- | --- |
| [DOC-1](https://github.com/GovStackWorkingGroup/bb-file-management/blob/3785bbd16cd5dbb4099058fdf29ea0db27bf8c52/requirements/issued-documents.md#L9) | Persistent identifier for an issued document | RECOMMENDED | — |
| [DOC-2](https://github.com/GovStackWorkingGroup/bb-file-management/blob/3785bbd16cd5dbb4099058fdf29ea0db27bf8c52/requirements/issued-documents.md#L18) | Record the data subjects of an issued document | RECOMMENDED | — |
| [DOC-3](https://github.com/GovStackWorkingGroup/bb-file-management/blob/3785bbd16cd5dbb4099058fdf29ea0db27bf8c52/requirements/issued-documents.md#L27) | Checksum and checksum algorithm | RECOMMENDED | — |
| [DOC-4](https://github.com/GovStackWorkingGroup/bb-file-management/blob/3785bbd16cd5dbb4099058fdf29ea0db27bf8c52/requirements/issued-documents.md#L38) | Issuance status without content | RECOMMENDED | GVM-DOC-001 |
| [DOC-5](https://github.com/GovStackWorkingGroup/bb-file-management/blob/3785bbd16cd5dbb4099058fdf29ea0db27bf8c52/requirements/issued-documents.md#L47) | Requester-scoped time-limited grant | RECOMMENDED | GVM-DOC-002 |
| [DOC-6](https://github.com/GovStackWorkingGroup/bb-file-management/blob/3785bbd16cd5dbb4099058fdf29ea0db27bf8c52/requirements/issued-documents.md#L58) | Release history | RECOMMENDED | GVM-DOC-003 |
| [DOC-7](https://github.com/GovStackWorkingGroup/bb-file-management/blob/3785bbd16cd5dbb4099058fdf29ea0db27bf8c52/requirements/issued-documents.md#L67) | Issue, supersession and revocation events | RECOMMENDED | GVM-DOC-004 |
| [DOC-8](https://github.com/GovStackWorkingGroup/bb-file-management/blob/3785bbd16cd5dbb4099058fdf29ea0db27bf8c52/requirements/issued-documents.md#L78) | Downloadable copy with a machine-readable code | RECOMMENDED | — |
| [DOC-9](https://github.com/GovStackWorkingGroup/bb-file-management/blob/3785bbd16cd5dbb4099058fdf29ea0db27bf8c52/requirements/issued-documents.md#L89) | Private self-upload container | RECOMMENDED | — |

Every label is `provisional: true` when a live mapping uses it. No synthetic `DOC-1`-style id is
substituted for an official upstream requirement id. The four first-priority rows map as candidate
traces:

- **GVM-DOC-001** — DOC-4 (status without content) → existing `OCC-GOVSTACK-WALLET-R001`; partial
  coverage. The document service can return issuance status without content.
- **GVM-DOC-002** — DOC-5 (requester-scoped, time-limited grant) → existing
  `OCC-PATIENT-SHARE-R001`; partial coverage. The grant is created by a requester gateway after a
  holder presentation, outside this specification.
- **GVM-DOC-003** — DOC-6 (release history) → existing `OCC-PATIENT-R007`; partial coverage.
- **GVM-DOC-004** — DOC-7 (supersession event) → existing `OCC-LHR-R002`; partial coverage.

All four are `proposed`, `not-reviewed` and `not-tested`. There is no new OCC requirement and no
`derived_from` change. The remaining five provisional labels have no live mapping yet; they are
recorded, not silently promoted.

## Data flow, checks and logs

The issue asks for a data flow with an equivalent text explanation. The text below is the
authoritative description; no diagram is needed.

1. **Clinical source.** The openEHR record (`synthetic-immunization-record-001`) retains the
   structured clinical information. It is not a document in this service and this service cannot
   read it for a document request. FHIR carries exchange data where a separate exchange is
   authorised; a FHIR reference or document code does not convert the clinical record into an
   issued document.
2. **Issue the document.** The issuing service reads the issued record identifier and checksum from
   the Document Management service (DMS) and stores the issued version
   (`synthetic-certificate-version-001`). The DMS holds its content and supersession state.
3. **Issue the credential.** The issuing service puts the identifier and checksum into the holder's
   credential (`synthetic-immunization-credential-001`). The wallet holds the credential, not the
   full document. The DMS never talks to the wallet directly.
4. **Present and verify.** The holder presents the minimum claim. The verifier checks the claim
   through the Wallet profile. This check is not a document grant and never returns document
   content.
5. **Create a grant.** After a holder presentation, the requester gateway creates a grant for one
   requester, one document and one purpose with a start and expiry. The gateway sits between the
   wallet flow and the DMS. The DMS receives a grant reference, not a wallet credential.
6. **Check and log at the DMS.** The DMS checks the exact document version, subject, requester,
   purpose and grant state. On success it releases exactly the granted version and records the
   release with requester, grant reference and UTC timestamp. It returns status without content on
   a status check. A denied request is not recorded as a release. A release log holds identifiers
   and metadata, never the clinical payload or document content.
7. **Read a clinical record?** No. That requires a separate authorisation decision at the
   longitudinal record system; a DMS grant or a successful credential check does not satisfy it.
8. **Correct a document.** A correction creates a new version, marks the prior version superseded
   and retains its history. A superseded version is not silently served as current. A previous
   provider may retain an artefact already released to it; that does not grant access to later
   versions. Revoking a grant ends future releases and does not recall a downloaded copy.

Where access is checked and logged: holder consent and minimum-claim check (wallet), grant creation
(requester gateway), grant/subject/version/state check and release log (DMS), and separate clinical
authorisation (longitudinal record). The synthetic record of these checks is
`demo/govstack-document-management/evidence/document-access-report.json`.

## Synthetic simulation and walkthrough

[`demo/govstack-document-management/`](../../demo/govstack-document-management/README.md) has a
standard-library decision/state simulation with 18 fixed-time actions. It reuses the Wallet-phase
identifiers (`synthetic-child-001`, credential, certificate, issued version, clinical record and
grant). It covers a status-only response with no content; exact-version release under a matching
grant; denial for claim alone, wrong subject, wrong requester, different document, expired or
withdrawn grant and clinical-record read; correction to version 2 with supersession history;
previous-provider retention without future access; revocation of future access without recall; and
an assisted non-QR status check. The expected outputs and actual observations are in
`evidence/document-access-report.{json,md}`; the report has a metadata-only release history.

This is a synthetic decision and state model only. It does not implement a wallet, issuer,
signature, checksum algorithm, DMS API, status list or real trust network. It does not establish
accessibility: the non-QR route is represented as a channel choice only. It uses no real medical
document, invents no retention period and claims no conformance. No wallet, clinical or
accessibility validation is claimed, and no simulated pass was added to a product assessment.

The combined Wallet → Document Management walkthrough is in
[`docs/profiles/document-management-combined-walkthrough.md`](document-management-combined-walkthrough.md).

## Security and privacy

- Never log a full clinical history or document content; record only identifiers, grants, hashes,
  decisions and UTC timestamps.
- A document identifier, checksum or QR code grants no access.
- The DMS does not talk to a wallet or trust a wallet credential in place of a grant.
- Status without content is a separate operation from document release.
- Grant revocation is not recall. A downloaded copy remains with its holder; retention and deletion
  duties are separate legal questions.
- This is a research candidate. Do not describe it as a published GovStack block or a software
  implementation.

## Evidence and open work

The only evidence is a local synthetic model. There is no independent reproduction, DMS
implementation test, cryptographic/checksum test, accessibility test, clinical review or retention
decision. G21, G24, G25 and G31 remain open. The disagreements in the preview source remain
recorded in `data/govstack-sources.json`; the document API has no issued-document operations.
