# Handover: OpiCalc HMS pending software record

Date: 2026-12-20. Scope: software submission in [issue #163](https://github.com/mgifford/occ/issues/163).
Status: in review on branch `feat/opicalc-hms-record`. PR: [#166](https://github.com/mgifford/occ/pull/166).

## What changed

- Added `opicalc-hms` to `data/software.json` as a pending `application`: a proprietary hosted
  hospital management workspace. `repositories` is an empty list because no public HMS source
  repository was found on 2026-12-20; `standards` is also empty because no public standard or
  interoperability claim was found. Its four capabilities are vendor-documented only.
- The licence is `proprietary` and has no SPDX expression. The record explicitly says it is not
  open source and is not counted as verified open source. The public terms and the "free for now"
  wording are recorded with their limits; customer-specific terms were not reviewed.
- Retained only `workspace`, at `coverage: unknown`, and added the mapping to
  `data/blocks.json`. The review records why `lhr`, `registry`, `benefits`, `workflow`, `products`
  and `facility` were not accepted as submitted.
- Added [`docs/reviews/2026-12-20-opicalc-hms.md`](../reviews/2026-12-20-opicalc-hms.md),
  a durable lesson in [`docs/lessons/2026-12.md`](../lessons/2026-12.md), and links from `README.md`
  and `llms.txt`.
- Fixed `software_card` in `tools/build.py` for schema-valid records that omit optional
  `repositories`, `standards` or `spdx_expression` fields. When SPDX is absent, the card now shows
  the recorded non-open-source classification (for OpiCalc HMS, "Licence: proprietary") instead
  of the misleading "licence not verified".
- Regenerated the health, technical and repository snapshots, the catalogue and API/search
  outputs, the HTML and the Pagefind index. Re-pinned the knowledge evaluation to the
  2026-12-20 snapshot and updated the snapshot date in `docs/mcp/README.md`.

## Verification

- `python3 tools/validate_catalogue.py` → passed: 30 blocks, 12 WHO components, 82 software
  records, 5 assessments.
- `python3 tools/validate_schemas.py` (temporary virtual environment with `jsonschema`) → passed:
  226 records across 22 schemas.
- `python3 tools/build.py` → completed; knowledge index has 433 documents and 5422 relationships,
  with no orphaned references.
- `python3 tools/check.py` → passed: 32 pages, 30 Pagefind pages and no broken local targets.
- `python3 tools/build_site_search.py` → Pagefind 1.4.0 indexed 30 pages and wrote 30 source hashes.
- `python3 -m unittest discover -s tests/evidence -p 'test_*.py'` → 206 tests passed.
- `node tests/knowledge/eval_test.mjs` → 25 health, 17 governance and 10 research cases passed;
  82 health records and collection status consistent.
- `node tests/knowledge/discovery_test.mjs` → 82 cards; `node tests/knowledge/search_test.mjs` →
  18 cases passed; `node tests/knowledge/transition_planner_test.mjs` → passed.
- `node workers/occ-mcp/test.mjs`, `node tools/mcp_card.mjs --check` and
  `node tests/mcp/parity_test.mjs` → passed (22 tools, 20 resources, 56 tool calls).
- Browser suite with a temporary Playwright Chromium → 31 pages, 0 failures; software catalogue
  reported 82/82 health panels, 82 records after clear-all and 0 axe violations.
- In a temporary copy, removing `repositories`, `standards` and `spdx_expression` from the record
  still built successfully and rendered the proprietary licence label.
- Not run: `tools/check_live.py` (the change is not deployed), manual assistive-technology testing,
  or any independent test of the hosted OpiCalc HMS product.

## Outstanding

- The record remains `pending`. It needs an independent human reviewer without a direct
  commercial interest in OpiCalc before any promotion from pending.
- No public OpiCalc HMS source repository was found. Re-check that observation when reviewing or
  promoting the record; a later repository should be recorded with its date and role, not treated
  as an open-source licence.
- Confirm the generated catalogue after merge. No hosted-product testing, customer agreement,
  accessibility, security, clinical safety, portability or compliance evidence was available.

## Lessons learned

Recorded in [December 2026 lessons](../lessons/2026-12.md#proprietary-software-records-and-source-visibility-2026-12-20):
not open source does not mean not catalogued; source visibility is not a licence; and a product
feature list is not block-contract evidence.

## Related records

- [OpiCalc HMS submission review](../reviews/2026-12-20-opicalc-hms.md)
- [Software submission issue #163](https://github.com/mgifford/occ/issues/163)
- [December 2026 lessons](../lessons/2026-12.md)
- [Software catalogue](../software.html)
