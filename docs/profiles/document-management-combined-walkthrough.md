# Combined Wallet → Document Management walkthrough (synthetic)

Status: a description of the two local synthetic simulations. It is not a wallet, Document
Management, clinical, accessibility or trust-network test.

The shared fictional identifiers are `synthetic-child-001`, credential
`synthetic-immunization-credential-001`, certificate `synthetic-immunization-certificate-001`,
issued version `synthetic-certificate-version-001`, clinical record
`synthetic-immunization-record-001` and grant `synthetic-document-grant-001`.

1. **The school checks the claim — Wallet case 001.** The school verifier requests
   `vaccination_status` from the child's credential. `WALLET-CASE-001` permits only the minimum
   claim (`fields_actually_disclosed: ["vaccination_status"]`). This check does not call the
   Document Management service and does not read the clinical record.
2. **The claim check alone does not open a document — DOC-ACTION-003.** With the same claim
   confirmed but no grant, a document release request is denied as `no-matching-grant` and returns
   no content. The successful claim check is not a document grant.
3. **A real grant must exist — DOC-ACTION-002.** The school presents a valid
   requester-specific, document-specific, time-limited grant for version 1. The service releases
   exactly version 1 and records requester, grant reference and UTC timestamp.
4. **Separate checks stay separate — DOC-ACTION-004 to DOC-ACTION-009.** The model denies wrong
   subject, wrong requester, different document, expired grant, withdrawn grant and an attempt to
   read the clinical record directly. A status check (`DOC-ACTION-001`) returns only
   `issuance_status` and no content.
5. **Correct the certificate — DOC-ACTION-011.** Version 2 is created, version 1 is marked
   superseded and both remain in the document history. `DOC-012` denies the old version as current;
   `DOC-013` releases version 2 only under its matching grant.
6. **Retention is not future access — DOC-ACTION-014 and 015.** A previous provider can retain a
   previously released historical copy of version 1, but cannot fetch version 2. No new release is
   recorded for retaining the copy.
7. **Revocation is not recall — DOC-ACTION-016 to 018.** Revoking the version 2 grant causes later
   fetches to be denied; the already downloaded copy of version 1 still exists and is marked not
   recalled. A denial is never written as a release.
8. **Accessible non-QR alternative — WALLET-CASE-016 and DOC-ACTION-010.** The Wallet helper case
   uses an assisted channel for an inaccessible screen presentation, and the DMS status check uses
   the assisted channel to return the same status without content. This represents only a channel
   choice: no keyboard, screen-reader, language or user test was run. See
   [`wallet-manual-checks.md`](wallet-manual-checks.md). The status check remains metadata-only
   and follows the same minimum-claim constraint.

The expected and actual observations are in
[`demo/govstack-wallet/evidence/wallet-decision-report.json`](../../demo/govstack-wallet/evidence/wallet-decision-report.json)
and
[`demo/govstack-document-management/evidence/document-access-report.json`](../../demo/govstack-document-management/evidence/document-access-report.json).
Each report links its cases to journey stage(s), mapping row(s) and/or explicit gaps. Run:

```zsh
python3 tools/govstack_wallet_experiment.py --check
python3 tools/govstack_document_experiment.py --check
```
