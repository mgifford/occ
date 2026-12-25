# Handover: GovStack phase 3 — Document Management research profile and certificate separation

Date: 2026-12-22. Status: in review (unmerged). Branch: `govstack/phase-3-document-management`,
stacked on `govstack/phase-2-wallet` (PR #201), `govstack/phase-1-mappings` (PR #200) and
`govstack/phase-0-sources` (PR #195). PR: [#202](https://github.com/mgifford/occ/pull/202). Worktree: `/tmp/occ-govstack-phase3`.

## What changed

- Added one research block record, `govstack-document-management`, in `data/blocks.json`
  (`classification: research`, `origin: govstack`, `status: upstream-specification`, no
  `software_ids`). It is linked to `docs/profiles/document-management.md`; the Document Management
  source record now carries `block_id: govstack-document-management`. The published GovStack block
  count remains 14: research is excluded in the build count and validator. The visible block count
  sentence now says 31 blocks, 14 GovStack capabilities, 14 healthcare/OCC blocks, 2 research
  candidates and 1 shared baseline.
- Added [`docs/profiles/document-management.md`](../../docs/profiles/document-management.md) and
  the [`combined walkthrough`](../../docs/profiles/document-management-combined-walkthrough.md).
  The profile records the working name, `bb-file-management` repository, v0.6 test branch,
  benchmark commit, URN, maturity evidence, the index/metadata/page disagreement about
  extensions and conformance modules, and that the API covers selected core operations only (no
  issued-document endpoint is invented). It separates the clinical record, issued document
  version, credential and grant; describes the issuing service / requester gateway flow; and marks
  where access is checked and logged.
- Added `provisional_working_labels` for DOC-1 to DOC-9 (all DRAFT / RECOMMENDED at the pinned
  source, blank YAML `id` fields, working labels in comments) with file, line, level and source
  key. Added four mapping rows: GVM-DOC-001 (DOC-4 → OCC-GOVSTACK-WALLET-R001), GVM-DOC-002
  (DOC-5 → OCC-PATIENT-SHARE-R001), GVM-DOC-003 (DOC-6 → OCC-PATIENT-R007), GVM-DOC-004 (DOC-7 →
  OCC-LHR-R002), all partial candidate coverage, proposed and not-tested. Extended the mapping
  validator with the Document Management module/functionality/capability vocabulary and its
  module dependencies.
- Added [`demo/govstack-document-management/`](../../demo/govstack-document-management/README.md):
  18 synthetic, fixed-time actions over the shared Wallet identifiers, a deterministic
  `tools/govstack_document_experiment.py` runner, JSON + Markdown evidence. It covers status
  without content, exact-version release under a requester-scoped grant, denial controls for
  claim-only/no-grant, wrong subject/requester/document, expired/withdrawn grant and clinical
  record read; correction with supersession history; previous-provider retention without future
  access; revocation without recall; and an assisted non-QR status check. Release history records
  requester, grant reference, version and UTC timestamp only; no document content or clinical
  history is logged.
- Added `tests/evidence/test_govstack_document_experiment.py` (15 tests) and extended
  `test_govstack_mappings.py` (20 tests). The report checker is asserted to fail for a
  wrong-version leak or a denied action recorded as a release. Updated the mapping guide,
  data-format, roadmap, `llms.txt`, source/provenance wording and generated catalogue/pages/Pagefind.
  G31 remains open; no product assessment, requirement, WHO trace or independent-reproduction
  claim changed.

## Verification

Run from `/tmp/occ-govstack-phase3` on 2026-12-22:

- `python3 tools/govstack_document_experiment.py` — 18/18 actions matched; decision counts:
  10 deny, 2 release, 2 status-only, 1 correction-recorded, 1 grant-revoked,
  2 retained-copy-allowed; consistency errors 0; release history 3 entries (one initial history).
- `python3 tools/govstack_document_experiment.py --check` — committed evidence equals a fresh run.
- `python3 -m unittest tests.evidence.test_govstack_document_experiment -v` — 15 passed.
- `python3 -m unittest tests.evidence.test_govstack_mappings -v` — 20 passed.
- `python3 tools/validate_catalogue.py` — passed: 31 blocks (14 published GovStack), 12 WHO
  components, 82 software records, 7 assessments.
- `python3 tools/validate_schemas.py` — 232 records across 25 schemas passed.
- `python3 tools/build.py`, `python3 tools/build_site_search.py`, `python3 tools/check.py` — passed
  (32 pages; Pagefind 30 pages; all local targets resolve).
- `python3 -m unittest discover -s tests/evidence -p 'test_*.py'` — 405 tests, 2 expected
  content-preservation failures (baseline not promoted; 35 review items on the stacked branch).
- Node discovery/Worker/parity/search/eval/transition-planner tests were re-run after phase 1 and
  pass on the same generated data; no MCP contract change was introduced by phase 3.

Not run: browser/axe/Playwright suites, screen-reader/keyboard/language/assisted manual scripts,
clinical or terminology review. Accessibility is represented only by a channel choice; no
accessibility, wallet, document-service or trust-network validation is claimed.

## Outstanding

- A named reviewer must review the research block, profile, working labels, four candidate
  mappings and the simulation. No mapping is accepted; every row is proposed, not-reviewed and
  not-tested.
- G21, G24, G25 and G31 remain open. No DMS implementation, cryptographic checksum, signature,
  status list, API or independent reproduction was exercised. No retention period was invented.
- Accessibility, language and assisted routes were not tested with people or assistive
  technology. Preservation baseline approval is outstanding.

## Lessons learned

- Keep the clinical record, issued document version, credential and grant separate; preserve
  blank DOC labels; exclude research from the published count; ledger releases and separate
  revocation from recall. See
  [the durable lesson](../lessons/govstack-document-credential-separation.md).

## Related records

- [#182](https://github.com/mgifford/occ/issues/182) — phase 3; #179–#181 are its base.
- [Document Management profile](../../docs/profiles/document-management.md),
  [combined walkthrough](../../docs/profiles/document-management-combined-walkthrough.md) and
  [simulation](../../demo/govstack-document-management/README.md).
- #183–#185 remain open.
