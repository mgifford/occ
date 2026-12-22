# GovStack document, credential and grant separation lessons

Date: 2026-12-22. Evidence:
[GovStack phase 3 Document Management handover](../handover/2026-12-22-govstack-phase-3-document-management.md),
[issue #182](https://github.com/mgifford/occ/issues/182) and
[`demo/govstack-document-management/`](../../demo/govstack-document-management/README.md).

1. **Keep four entities distinct.** The clinical record, an issued document version, the credential
   and the requester grant have different owners and decisions. A document identifier, checksum,
   machine-readable code or successful claim check is not a grant. A Document Management service
   must not talk to a wallet directly and must not serve the longitudinal record.
2. **Working labels stay working labels.** On the v0.6 Document Management test branch, DOC-1 to
   DOC-9 are YAML comments with blank `id` fields. Record every label with its level, DRAFT
   status, file, line and source key. Never turn one into an official-looking upstream id. Use
   `provisional: true` in live mapping rows and record the unmapped labels too.
3. **Keep a research candidate out of the published count.** Add one block record with
   `classification: research`, no software ids and its own profile; exclude research from the
   GovStack block count and say so. Preserve the source disagreement about extensions /
   conformance modules and the maturity number instead of resolving it.
4. **Test a state ledger, not only an isolated response.** A denied request must not appear in the
   release history; a permitted release must name the exact version, requester, grant and UTC
   time. A correction creates a new version and supersedes the old; a previous provider can retain
   an already released artefact but cannot read later versions; revoking a grant ends future
   release and is not recall. Wrong-version and denied-as-release mutations must fail.
5. **Log metadata, not payload.** Release history contains requester, grant reference, UTC time
   and version, never document content or clinical history. Use fixed clocks and content hashes
   rather than copying clinical text.
6. **An alternate channel is not an accessibility test.** The assisted/non-QR route is a simulation
   choice. The manual scripts remain unexecuted and no accessibility claim follows from a
   synthetic pass.
