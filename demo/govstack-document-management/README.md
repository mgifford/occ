# Synthetic Document Management issued-certificate simulation

Status: bounded, deterministic, synthetic decision and state model. It is not a Document Management
service, a wallet, a cryptographic implementation, a clinical system, an accessibility test or a
conformance result.

## Purpose

Test the separation between verifying a vaccination claim, fetching one issued certificate version
and reading the longitudinal clinical record. The model uses the shared synthetic identifiers from
the Wallet phase: subject `synthetic-child-001`, credential
`synthetic-immunization-credential-001`, certificate `synthetic-immunization-certificate-001`,
issued document version `synthetic-certificate-version-001`, clinical record
`synthetic-immunization-record-001` and grant `synthetic-document-grant-001`.

The healthcare profile is
[`docs/profiles/document-management.md`](../../docs/profiles/document-management.md). The
combined walkthrough with the Wallet simulation is
[`docs/profiles/document-management-combined-walkthrough.md`](../../docs/profiles/document-management-combined-walkthrough.md).

## Files

- `fixtures.json` — synthetic document versions, grants, initial release history and 18 fixed-time
  actions with separately stated expected results.
- `evidence/document-access-report.json` — machine-readable actual observations, state and release
  history.
- `evidence/document-access-report.md` — matching human-readable report with a metadata-only
  release history table.
- [`tools/govstack_document_experiment.py`](../../tools/govstack_document_experiment.py) — the
  deterministic evaluator and report writer.
- [`tests/evidence/test_govstack_document_experiment.py`](../../tests/evidence/test_govstack_document_experiment.py)
  — offline regression tests.

## What is tested

The runner applies one action at a time in the fixed synthetic time sequence of
`2026-10-15T12:00:00Z` to `2026-10-15T12:17:00Z`. It returns a decision, reasons, whether content
was returned, fields returned, released version and content hash, correction ids and grant state.

- The authorised school checks issuance status and receives only `issuance_status`, no content.
- A successful claim check with no grant cannot fetch a document; with a matching active grant it
  fetches exactly version 1.
- Wrong subject, wrong requester, different document, expired grant, withdrawn grant and a clinical
  record read are denied without content.
- A correction creates version 2, marks version 1 superseded, keeps both in history and denies the
  old version as current.
- A previous provider can retain a released historical copy of version 1 but cannot fetch version
  2. Revoking the version 2 grant stops future fetches and does not recall the downloaded copy.
- An assisted non-QR status check returns the same status-only response. It models a channel
  choice only; no accessibility test was run.

The release history holds only permitted releases and contains requester, grant reference,
document version and UTC timestamp. It stores no document content or clinical payload. A denied
action is never recorded as a release.

## Run and reproduce

From the repository root:

```zsh
python3 tools/govstack_document_experiment.py
python3 tools/govstack_document_experiment.py --check
python3 -m unittest tests.evidence.test_govstack_document_experiment -v
```

The writer is deterministic: fixed synthetic times, no wall clock, a constant report date and a
fixture SHA-256. Only Python's standard library is needed. The tests deliberately add a wrong
version and a denied-as-release row to confirm that `report_errors` fails on both.

## Limits

This is a synthetic state model only. It does not implement the Document Management API, a
cryptographic checksum, issuer signatures, a wallet, a trust network, a status list, a real device
or a clinical workflow. It does not set or imply any retention period and uses no real medical
document. The non-QR/assisted route is modelled but not tested for accessibility. No wallet,
clinical, accessibility or trust-network validation and no product conformance is claimed.
Issued-document endpoints are not invented: the draft API has none.
