# Synthetic Document Management issued-certificate simulation

Status: executed synthetic simulation, 2026-12-22. Not a wallet,
Document Management, clinical, accessibility or trust-network validation.

- Synthetic only: **true**
- Clinical validation claimed: **false**
- Wallet validation claimed: **false**
- Document Management validation claimed: **false**
- Accessibility validation claimed: **false**
- Trust-network validation claimed: **false**
- Fixture SHA-256: `b1cecb2dc7bb31c49d780425474b99aa07bb96036061fce366c6c4e288339fa5`
- Policy version: `1.0.0`

## Actions

The runner applies 18 synthetic actions one at a time in fixed time order. It uses
`synthetic-child-001`, credential
`synthetic-immunization-credential-001`, certificate
`synthetic-immunization-certificate-001`, issued document version
`synthetic-certificate-version-001`, clinical record
`synthetic-immunization-record-001` and grant
`synthetic-document-grant-001`.

18 of 18 actions matched their
expectations. Decisions: {"correction-recorded": 1, "deny": 10, "grant-revoked": 1, "release": 2, "retained-copy-allowed": 2, "status-only": 2}.

| Action | Input | Decision | Reasons | Pass |
| --- | --- | --- | --- | --- |
| DOC-ACTION-001 | Authorised school status check | status-only | authorised-status-check | yes |
| DOC-ACTION-002 | Authorised school fetches version 1 with its grant | release | grant-valid | yes |
| DOC-ACTION-003 | Successful claim check has no grant: document read is denied | deny | no-matching-grant | yes |
| DOC-ACTION-004 | Wrong subject | deny | subject-mismatch | yes |
| DOC-ACTION-005 | Wrong requester | deny | requester-mismatch | yes |
| DOC-ACTION-006 | Different document | deny | document-version-mismatch | yes |
| DOC-ACTION-007 | Expired grant | deny | grant-expired | yes |
| DOC-ACTION-008 | Withdrawn grant | deny | grant-withdrawn | yes |
| DOC-ACTION-009 | Attempt to read the underlying clinical record | deny | clinical-record-separate-authorization | yes |
| DOC-ACTION-010 | Assisted non-QR status check | status-only | authorised-status-check | yes |
| DOC-ACTION-011 | Correct the certificate and supersede version 1 | correction-recorded | correction-recorded | yes |
| DOC-ACTION-012 | Old superseded version cannot be silently reused as current | deny | superseded-version-not-current | yes |
| DOC-ACTION-013 | Authorised school fetches the corrected version 2 | release | grant-valid | yes |
| DOC-ACTION-014 | Previous provider retains the historical artefact | retained-copy-allowed | previously-released-copy | yes |
| DOC-ACTION-015 | Previous provider cannot fetch future version 2 | deny | no-matching-grant | yes |
| DOC-ACTION-016 | Revoke grant 2 for future access | grant-revoked | grant-revoked-recorded | yes |
| DOC-ACTION-017 | Revoked grant cannot fetch after revocation | deny | grant-revoked | yes |
| DOC-ACTION-018 | Retained copy still exists after future-access revocation | retained-copy-allowed | previously-released-copy | yes |

## Release history

Only permitted releases appear below. Denied and non-release actions are absent. No document
content is stored in the log; the table records metadata only. The section heading and column
names are semantic, but no accessibility test has been run.

| Released at (UTC) | Requester | Grant reference | Document version | Release ID |
| --- | --- | --- | --- | --- |
| 2026-08-15T09:00:00Z | synthetic-previous-clinic-001 | synthetic-document-grant-previous-001 | synthetic-certificate-version-001 | REL-0001 |
| 2026-10-15T12:01:00Z | synthetic-school-verifier-001 | synthetic-document-grant-001 | synthetic-certificate-version-001 | REL-0002 |
| 2026-10-15T12:12:00Z | synthetic-school-verifier-001 | synthetic-document-grant-002 | synthetic-certificate-version-002 | REL-0003 |

## Retained copies

- synthetic-previous-clinic-001 holds synthetic-certificate-version-001 from REL-0001 (not recalled)

## What is not demonstrated

- A wallet, trust network, credential cryptography, status-list or issuer signature implementation
- A real document management service, production API, retention period or legal rule
- Clinical validation or clinical safety
- Accessibility, assistive-technology, language or user testing
- Independent reproduction or product conformance

## Limitations

- Synthetic fixture and local state model only. No wallet, credential, issuer, trust network, document management service, API, phone, QR code, accessible interface or clinical record system was exercised.
- The fixed synthetic time sequence and grant times are test data, not a retention period, legal rule or clinical policy.
- The model checks requester, subject, exact document version and grant state. It does not establish identity proofing, cryptographic signatures, checksum implementation, real revocation propagation or legal authority.
- The release history is a metadata table. It is not an accessibility test or a subject-facing interface.
- Revoking a grant stops future service releases; it does not and cannot recall a copy already downloaded.
- No full clinical history or document content is logged. Only identifiers, decisions, hashes and metadata are recorded.

The machine-readable result is `document-access-report.json`; the fixture is `../fixtures.json`.
The local command is `python3 tools/govstack_document_experiment.py`.
