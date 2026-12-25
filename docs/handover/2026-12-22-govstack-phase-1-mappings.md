# Handover: GovStack phase 1 — candidate Wallet requirement mappings

Date: 2026-12-22. Status: in review (unmerged). Branch: `govstack/phase-1-mappings`, stacked on
`govstack/phase-0-sources` (PR [#195](https://github.com/mgifford/occ/pull/195)). PR: [#200](https://github.com/mgifford/occ/pull/200). Worktree: `/tmp/occ-govstack-phase1`.

## What changed

- Added [`data/govstack-mappings.json`](../../data/govstack-mappings.json) as a separate,
  versioned crosswalk. It has seven candidate mapping rows for the existing proposed requirement
  `OCC-GOVSTACK-WALLET-R001` against the Wallet `2.0-draft` preview at
  `govstack-wallet-beta-preview-180a420b`. The rows cover four independently testable checks:
  minimum disclosure, status checking, offline freshness and record-access denial.
  Relationship counts are two `candidate-match`, three `partial-coverage`, one `occ-addition` and
  one `unresolved`. Every row remains `proposed`, `not-reviewed`, `not-tested` and has no evidence.
- Added [`schemas/govstack-mappings.schema.json`](../../schemas/govstack-mappings.schema.json)
  and [`tools/govstack_mappings.py`](../../tools/govstack_mappings.py). The validator checks the
  source key, OCC requirement and its type, journey stages, the pinned Wallet module /
  functionality / capability vocabulary and dependencies, upstream level and status, conditions,
  evidence paths, review state, accepted claims on draft previews or draft requirements, and
  two-way supersession. It also provides sorted lookups from an OCC requirement and from an
  upstream id or provisional working label.
- The draft upstream statements without an id are recorded with a local
  `upstream_working_label` and `provisional: true`: for example
  `show-credential-and-claims-before-presentation` in
  `modules/core/functionalities/presenting-a-credential.md`. Their file, line and source
  revision are kept; no upstream identifier was invented. `GVM-WALLET-005` is the explicit
  unresolved offline-freshness gap, and `GVM-WALLET-006` is the record-access-denial OCC addition.
- Added the generated "GovStack Wallet requirement crosswalk" section to `building-blocks.html`
  (relationship counts reported separately, accessible table, detail disclosures and links to the
  pinned upstream file/lines). Added the `govstack_mappings` export to `data/catalogue.json`.
  Documented the field meanings, missing-value rules, adding a row and supersession in
  [`docs/upstream/govstack-mappings.md`](../../docs/upstream/govstack-mappings.md), with the
  schema and validator listed in `docs/data-format.md` and a link in `llms.txt`.
- Existing OCC requirements, including `OCC-GOVSTACK-WALLET-R001`, are unchanged. GovStack ids
  were not added to `derived_from`; the WHO/ITU Appendix C traces are untouched. No new OCC
  requirement ids were proposed in this phase.
- Added 18 offline tests in
  [`tests/evidence/test_govstack_mappings.py`](../../tests/evidence/test_govstack_mappings.py) and
  the Document Management working-label fixture
  `tests/evidence/fixtures/govstack-mappings/document-working-label.json`. The fixture shows the
  blank `DOC-4` id used provisionally (file, line and working label preserved); it is not part
  of the live mapping register and makes no semantic coverage claim.
- Added the durable lesson
  [`docs/lessons/govstack-mapping-register.md`](../../docs/lessons/govstack-mapping-register.md),
  updated the lessons index, regenerated the catalogue/API/page output and the Pagefind source
  manifest, and regenerated the content observation/comparison without promoting the baseline.

## Verification

Run from `/tmp/occ-govstack-phase1` on 2026-12-22:

- `python3 -m unittest tests.evidence.test_govstack_mappings -v` — 18 tests passed.
- `python3 tools/validate_catalogue.py` — passed.
- `python3 tools/validate_schemas.py` (jsonschema in a temporary venv) — 231 records across 25
  schemas passed.
- `python3 tools/build.py` — passed; the page links resolve via `python3 tools/check.py` (32
  pages).
- `python3 tools/build_site_search.py` (writable temporary npm cache) — Pagefind 1.4.0 indexed
  30 pages.
- `python3 -m unittest discover -s tests/evidence -p 'test_*.py'` — 374 tests, 2 failures, both
  the expected content-preservation gate: the stacked branch has 130 added and 32 modified
  review items with 0 removed, and generated API destination hashes changed. The baseline was
  not promoted and no preservation approval was self-recorded.
- `node workers/occ-mcp/test.mjs`, `node tools/mcp_card.mjs --check`,
  `node tests/mcp/parity_test.mjs`, `node tests/knowledge/search_test.mjs`,
  `node tests/knowledge/eval_test.mjs`, `node tests/knowledge/transition_planner_test.mjs`
  and `node tests/knowledge/discovery_test.mjs` — all run after the phase 0 data refresh; they
  passed there. The mapping change adds a catalogue field only and does not change the MCP
  contract.

Not run: browser/accessibility suites (no contract or interaction change; the new content uses
existing semantic table/details markup).

## Outstanding

- No mapping has been reviewed or accepted; all are `proposed` and `not-tested`. A named reviewer
  must decide whether the candidate matches, partial coverage, OCC addition and unresolved gap are
  right. The upstream Wallet source is a draft preview, so no row can be accepted from it.
- `OCC-GOVSTACK-WALLET-R001` still has its original wording and status. The four checks are
  mapping rows, not new requirement ids or independently verified products.
- Offline freshness remains unresolved (no Wallet requirement bounds the age of a cached status
  check). Record-access denial remains an OCC addition. The preservation baseline/comparison
  approval is outstanding.

## Lessons learned

- Treat a crosswalk as a separate edge register: keep WHO `derived_from` untouched, distinguish
  level, obligation and test outcome, and preserve blank upstream ids as provisional labels rather
  than issuing identifiers. See
  [the durable lesson](../lessons/govstack-mapping-register.md).

## Related records

- [#180](https://github.com/mgifford/occ/issues/180) — phase 1; #179 and PR #195 are its base.
- [Mapping method and missing-value rules](../../docs/upstream/govstack-mappings.md) and
  [source register](../../data/govstack-sources.json).
- #181–#185 remain open; this change does not close them.
