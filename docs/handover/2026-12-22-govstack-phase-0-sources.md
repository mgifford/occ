# Handover: GovStack phase 0 — draft source register

Date: 2026-12-22. Status: in review (unmerged). Branch: `govstack/phase-0-sources`, opened from
`origin/main` at `d7b5d834`. PR: [#195](https://github.com/mgifford/occ/pull/195). Worktree: `/tmp/occ-govstack-phase0`.

## What changed

- Added [`data/govstack-sources.json`](../../data/govstack-sources.json), a dated register of the
  three GovStack beta previews rechecked on 2026-12-22: Specification Framework `1.0-draft.1` at
  `c125e243`, Wallet `2.0-draft` at `180a420b` and Document Management `0.6-draft` at `3785bbd1`.
  Each record keeps the local key, optional block link, canonical and preview URLs, repository, ref,
  declared version, URN, full commit, displayed revision, content snapshot, reviewed-bytes digest,
  release date, maturity, licence, checked date, retrieval method, review status, limitations and
  recorded disagreements. The Wallet record carries `block_id: govstack-wallet`; the other two do
  not invent a block.
- Added [`schemas/govstack-sources.schema.json`](../../schemas/govstack-sources.schema.json) and
  [`tools/govstack_sources.py`](../../tools/govstack_sources.py). Observation fields distinguish
  `present`, `missing`, `unknown` and `explicitly-absent` values. The validator rejects duplicate
  keys, unknown block links, missing required fields, malformed revisions or digest prefix
  mismatches, and a draft version on a `published` record. A published page with an explicitly
  absent version is accepted.
- Wired the schema and validator into `tools/validate_schemas.py`,
  `tools/validate_catalogue.py` and the generated `data/catalogue.json` export. Added the accessible
  "GovStack beta preview provenance" table to `building-blocks.html` (with the recorded
  disagreements), plus the register link in `docs/data-format.md` and `llms.txt`.
- Updated gap G13 without closing it: it now says the coverage is partial, records the residual
  work as a structured list rendered on `gaps.html`, and records what remains unknown. `G13`
  keeps its ID. Added the dated 2026-12-22 recheck to
  [`docs/upstream/govstack-provenance.md`](../../docs/upstream/govstack-provenance.md), updated
  the corpus-map row and the P1-1 roadmap progress note.
- Added offline regression tests at
  [`tests/evidence/test_govstack_sources.py`](../../tests/evidence/test_govstack_sources.py) and
  the durable lesson
  [`docs/lessons/govstack-draft-revision-register.md`](../../docs/lessons/govstack-draft-revision-register.md).
- Re-pinned the 52 evaluation cases in `tests/knowledge/eval.json` from snapshot `2026-12-21` to
  `2026-12-22` after the data refresh, and updated the matching instruction in
  `docs/mcp/README.md`.
- Regenerated `data/catalogue.json`, `api/*`, pages and the Pagefind source manifest. The
  preservation observation/comparison was regenerated but the baseline was not promoted.

## Verification

Run from `/tmp/occ-govstack-phase0` on 2026-12-22:

- `python3 -m unittest tests.evidence.test_govstack_sources -v` — 12 tests passed.
- `python3 tools/build.py` run twice — the working diff hashes were identical; output stayed
  deterministic and no network was requested by the source-register code.
- `python3 tools/validate_catalogue.py` — catalogue valid (30 blocks, 12 WHO components, 82
  software records, 7 assessments).
- `python3 tools/validate_schemas.py` (jsonschema installed in a temporary venv) — 230 records
  across 24 schemas passed.
- `python3 tools/build_site_search.py` (npm cache redirected to a writable temporary directory) —
  Pagefind 1.4.0 indexed 30 pages and wrote 30 source hashes.
- `python3 tools/check.py` — 32 pages checked; all local targets resolve.
- `python3 -m unittest discover -s tests/evidence -p 'test_*.py'` — 356 tests ran; all passed
  except the two expected content-preservation assertions below.
- `node workers/occ-mcp/test.mjs`, `node tools/mcp_card.mjs --check`,
  `node tests/mcp/parity_test.mjs`, `node tests/knowledge/search_test.mjs`,
  `node tests/knowledge/eval_test.mjs`, `node tests/knowledge/transition_planner_test.mjs`,
  and `node tests/knowledge/discovery_test.mjs` — all passed after the snapshot re-pin.
- `python3 -m unittest tests.evidence.test_content_preservation -v` — 2 failures expected at
  review time: the new/changed content is unreviewed (32 review items), and API destination hashes
  changed because the generated exports changed. The baseline was not promoted and no approval was
  recorded; a reviewer must make the preservation decision. The baseline promotion is deliberately
  left for review.

Not run: browser/axe/Playwright suites (no HTML structural changes beyond a semantic table and
hidden-before-reveal content; the accessibility workflow runs them), the remote MCP/Worker suites
(no MCP contract change).

## Outstanding

- Human review of the three source records is outstanding; every record has `review_status:
  unreviewed`. No claim of conformance, endorsement, maturity, release or clinical suitability is
  made.
- Published-page versions for the three specifications, the other 13 GovStack building blocks,
  the Specification Framework licence, most release dates and most maturity values remain unknown.
  They are listed as residual work in G13.
- The Document Management index summary, metadata box and `conformance_modules` disagreement is
  recorded, not resolved.
- The preservation baseline/comparison approval is outstanding.

## Lessons learned

- A displayed revision, full commit, snapshot ID, snapshot digest and reviewed-bytes digest are
  distinct facts; keep them separate and preserve the surface that displayed each value. See
  [the durable lesson](../lessons/govstack-draft-revision-register.md).

## Related records

- [#179](https://github.com/mgifford/occ/issues/179) — phase 0.
- [GovStack provenance](../../docs/upstream/govstack-provenance.md) and
  [data-format](../../docs/data-format.md).
- The next phases are #180–#185; none is closed by this change.
