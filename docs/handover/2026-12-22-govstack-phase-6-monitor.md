# Handover: GovStack phase 6 — revision monitor and reviewed read-only MCP mapping

Date: 2026-12-22. Status: in review (unmerged). Branch: `govstack/phase-6-monitor`, stacked on
`govstack/phase-5-procurement` (PR #204), #203, #202, #201, #200 and #195. PR: [#205](https://github.com/mgifford/occ/pull/205). Worktree: `/tmp/occ-govstack-phase5`.

## What changed

- Added [`data/govstack-monitor.json`](../../data/govstack-monitor.json),
  [`data/govstack-monitor-baseline.json`](../../data/govstack-monitor-baseline.json) and
  [`tools/govstack_monitor.py`](../../tools/govstack_monitor.py). The reviewed baseline covers
  Framework c125e243, Wallet 180a420b (102 requirement items) and Document Management 3785bbd1
  (150 requirement items) with modules, dependencies, capabilities, levels, statuses and locators.
  Source keys are repository/specification/channel/revision scoped. Comparison detects added,
  removed, changed, moved and unresolved requirements, module/dependency changes and metadata
  changes while normalising whitespace. Fetch failures are separate and never become removals.
- Added an explicit-only refresh path with a host allow-list, timeout, response-size limit, bounded
  retries, conditional ETag/Last-Modified requests and a state cache. It reads only the configured
  raw metadata, requirement files and commit endpoints; it never executes retrieved material.
  `--dry-run --fixture` and the committed example use no network.
- Added digest suppression, managed-section issue handling, bot-only close after a successful
  unchanged comparison, and a mockable issue client (no real issues or network in tests). Added
  [`.github/workflows/govstack-monitor.yml`](../../.github/workflows/govstack-monitor.yml) with
  weekly and manual triggers, one concurrency group, `contents: read` and `issues: write`, gated by
  the independent repository variable `OCC_GOVSTACK_MONITOR`.
- Added [`docs/upstream/govstack-monitor.md`](../../docs/upstream/govstack-monitor.md) documenting
  the commands, disable switch, reviewed PR pin-advance process and rollback. Added the offline
  one-change fixture and [dry-run report](../../demo/govstack-monitor/dry-run-one-requirement-change.md).
- Extended the shared MCP service with one narrow `get_govstack_mapping` operation (23 tools, 20
  resources unchanged). It supports OCC requirement → source, source → journeys and evidence, and
  reviewed source comparisons; returns source URL, edition, revision, module, mapping status,
  evidence scope and unresolved limitations; rejects unknown arguments and URL values; returns
  explicit `state: "unknown"` for missing data. It reads only the reviewed catalogue projection,
  never monitor candidates. Added the scoped denial answer, evaluation fixture
  `tests/mcp/govstack_mapping_eval.json`, an example response and Worker/parity coverage.
- Added 14 offline monitor tests and updated MCP contract tests/card/counters. Updated data-format,
  provenance, MCP docs, roadmap, `llms.txt`, lesson and handover.

## Verification (run from `/tmp/occ-govstack-phase5`)

- `python3 tools/govstack_monitor.py --check-baseline` — 3 reviewed snapshots valid.
- `python3 -m unittest tests.evidence.test_govstack_monitor -q` — 14 passed.
- `python3 tools/build.py`, `python3 tools/build_site_search.py`, `python3 tools/check.py` — passed
  (32 pages, 30 Pagefind pages).
- `python3 tools/validate_catalogue.py` — passed; `validate_schemas.py` — 233 records / 26 schemas.
- `node workers/occ-mcp/test.mjs` — 23 tools; passed. `node tools/mcp_card.mjs --check` — passed.
  `node tests/mcp/parity_test.mjs` — 23 tools, 20 resources, 65 calls, 8 check groups, passed.
  `node tests/knowledge/search_test.mjs` and `eval_test.mjs` — passed.
- Full evidence suite — 447 tests. Before the 2026-12-25 reviewer approval, 2 content-preservation
  failures were pending. After Mike Gifford explicitly approved the
  `occ-preservation-2026-12-25-govstack-series` baseline, both passed and the full suite passed.
- The historical Phase 1D.1 review-state test now compares its archived promoted snapshot, not the
  later active baseline; this preserves its meaning after the 2026-12-25 promotion.
- `tools/skills_manifest.py --check` — shared file hashes refreshed for the changed
  `docs/data-format.md` and `docs/roadmap.md`.
- A bounded live `--refresh --dry-run` ran against only the configured public URLs on 2026-12-22:
  Wallet and Document Management matched; Framework's branch was at `426fcdc84585` instead of the
  reviewed `c125e243fbe3` (reported as a source change with review next step). The default
  `data/govstack-monitor-baseline.json` was not changed and no issue was written.

## Outstanding

- No monitor candidate has been adopted. Framework has a live candidate revision for human review.
- Reviewer approved the preservation baseline on 2026-12-25: 310 additions, 40 modifications, 0 removals
  and 0 relocations.
- The scheduled workflow requires `OCC_GOVSTACK_MONITOR=enabled`; it is not enabled or dispatched
  here. No issue was created; no deployment or check_live was performed. The deployed Worker/MCP
  endpoint still needs a normal later deployment to serve `get_govstack_mapping` (stdio reads the
  local build immediately).
- Source register G13 and all other gaps remain open. On 2026-12-25 Mike Gifford explicitly
  approved the post-GovStack-series preservation baseline (`occ-preservation-2026-12-25-govstack-series`);
  the approval is [`baseline-approvals/2026-12-25-govstack-series.json`](../content-design/baseline-approvals/2026-12-25-govstack-series.json).
  No real patient data or upstream contact occurred.
- Re-run the workflow once after the stack is merged to observe the first live candidate report.
  Workflow uses PyYAML for explicit refresh; static build, tests and MCP do not need it.

## Lessons learned

- Candidate observation is not adoption; source-scoped keys, failures separated from removals,
  reviewed baseline only, reviewed PR pin advance and rollback, bounded fetches, managed issue
  digests, and same reviewed local projection through stdio and Worker. See
  [the durable lesson](../lessons/govstack-revision-monitor.md).

## Related

- [#185](https://github.com/mgifford/occ/issues/185) — phase 6; #179–#184 are its base.
- [Monitor design](../upstream/govstack-monitor.md), [dry run](../../demo/govstack-monitor/dry-run-one-requirement-change.md)
  and [reviewed MCP example](../mcp/govstack-mapping-example.json).
- G13 remains open. G29/G31 remain open from earlier phases.
