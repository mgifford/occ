# Handover: broken link replacements

Date: 2026-12-30. Status: merged in
[#216](https://github.com/mgifford/occ/pull/216). Addresses the broken links reported in
[#176](https://github.com/mgifford/occ/issues/176).

## What changed

| Page | Before | Now |
| --- | --- | --- |
| Adoption | ExpandAndContract (404) | [Parallel Change](https://martinfowler.com/bliki/ParallelChange.html), "also known as expand and contract" |
| Adoption | ParallelRun (404) | [Dark Launching](https://martinfowler.com/bliki/DarkLaunching.html), which describes running old and new code together and checking results |
| Building blocks | GovStack Wallet (404) | <https://specs.govstack.global/wallet> |
| Building blocks | GovStack Specification Framework (404) | "no published page found" |
| Building blocks | GovStack Document Management | Same page, which loads again |

- `canonical_url` in the GovStack source register can now be `null`. For the framework, the MCP tools
  therefore return `source_url: null`. `preview_url` still has the address.
- The register notes the versions the published pages showed on 2026-12-30: Wallet 1.2.0 and Document
  Management 1.0-rc. The reviewed versions, pins and mappings are unchanged.
- "References checked" is now 2026-12-30 for the two adoption patterns. All their references loaded.

## Known limits

- Dark Launching covers parallel running as one use of the technique. It is not a page about Parallel Run.
- The published GovStack pages were not reviewed or compared with the previews.

## Approval

#216 merged before its content-preservation comparison was approved, so two tests failed on `main`. Mike
Gifford approved it later on 2026-12-30, and it was promoted as `occ-preservation-2026-12-30-broken-link-replacements`
([approval](../content-design/baseline-approvals/2026-12-30-broken-link-replacements.json)).

## Outstanding

- Decide whether to review Document Management 1.0-rc and Wallet 1.2.0.

## Lessons learned

- A recorded address can move while the record stays valid — [full entry](../lessons/2026-12.md#a-recorded-address-can-move-while-the-record-stays-valid-2026-12-30)
