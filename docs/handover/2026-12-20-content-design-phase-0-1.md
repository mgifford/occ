# Handover: Phase 0.1 preservation safeguards

Date: 2026-12-20. Scope: strengthen PR #160's content preservation before any
content reorganization. Status: **final refresh verified; approved to merge**.
Branch: `content-design/phase-0`. PR: [#160](https://github.com/mgifford/occ/pull/160).

## What changed

### Baseline, observation and comparison are separate

- Preserved the approved Phase 0 identifier manifest unchanged as
  [`preservation-baselines/phase-0-2026-12-19-manifest-v1.json`](../content-design/preservation-baselines/phase-0-2026-12-19-manifest-v1.json).
- Established the richer historical baseline as
  `occ-preservation-2026-12-19`, archived at
  [`preservation-baselines/occ-preservation-2026-12-19.json`](../content-design/preservation-baselines/occ-preservation-2026-12-19.json).
- Promoted the reviewed current state to the intermediate
  [`preservation-baseline.json`](../content-design/preservation-baseline.json),
  `occ-preservation-2026-12-20`, through the documented approval at
  [`baseline-approvals/2026-12-20-phase-0-1-follow-up.json`](../content-design/baseline-approvals/2026-12-20-phase-0-1-follow-up.json).
- Refreshed with main's PR #166 (OpiCalc HMS), then promoted the reviewed state to
  the active `occ-preservation-2026-12-20-main-166` baseline through
  [`baseline-approvals/2026-12-20-main-166.json`](../content-design/baseline-approvals/2026-12-20-main-166.json).
  The earlier baselines and archived comparisons remain available.
- Normal `python3 tools/content_inventory.py` now writes
  `preservation-observation.json` and `preservation-comparison.json` / `.md`.
  It does **not** write the baseline.
- The observation has content-only digests. It contains no Git commit SHA,
  wall-clock time or checkout path, so a different checkout with the same
  generated content produces the same digest.
- Baseline promotion is a separate command,
  `python3 tools/content_preservation.py --approve-baseline <file>`. It requires
  the document's `baseline_id`, `approved_by`, `approved_on`, `justification`,
  previous baseline ID and exact `observation_sha256`. It archives the previous
  baseline before writing a new one. Both 2026-12-20 promotions are recorded; the
  earlier baselines and their decisions remain available.

### Substantive coverage

The observation now covers ordered prose/heading/list/caption blocks, tables and
rows, image alt text and SVG title/description, structured record fields across
knowledge and supplementary canonical records, evidence-qualified fields, source
references, licensing details, assessment results, linked resource hashes, public
JSON hashes, local page links, API operation contracts, MCP resource destinations
and destinations' file hashes, MCP tool contracts and contract source files.

The coverage matrix and limitations are in
[content-preservation.md](../content-design/content-preservation.md#updated-coverage-matrix).
It records 323 content sections, 15,422 baseline blocks, 108 tables with 1,039
rows, 44 image alternatives, 41 SVG text-alternative sets, 618 structured records
with 11,022 fields, 513 records with 2,976 evidence-qualified fields, 949 source
reference values and 100 linked resource files.
All are derived from the existing generated output and canonical data; there is
no second content database.

### Corrected checks

- `fragment_targets_by_page` is derived only from actual HTML `id` attributes.
  Link destinations and knowledge URLs are in a separate `fragment_references`.
  A missing actual target is reported separately, including a newly broken
  reference.
- Public redirect declarations are validated against a real old-path HTML
  document with meta-refresh and canonical metadata pointing to an existing
  target. JSON alone is not accepted. `preservation-redirects.json` declares no
  redirects at this time.
- MCP resources protect URIs and destination paths for all resources, and
  content hashes for stable destination files. Volatile snapshot resources such
  as `occ://software-health` may refresh their scored content without failing the
  destination gate; the intended path mapping remains mandatory.
- Evidence qualification coverage now scans all relevant fields rather than a
  fixed list; `offline_limitations`, `independent_implementation_evidence`,
  source fields, licensing information and assessment results are covered.
- Evidence-qualified fields and the full structured field set are compared, so a
  removed limitation, result, license detail or source reference produces a
  review item even when its record ID and status remain.
- Added a separate review-decision file
  (`preservation-review-decisions.json`) tied to the exact baseline and
  observation digests. An accepted decision needs `approved_by`, `approved_on`
  and a written justification.

### Explicit comparison with current main

The branch now merges current main through `c871356` (including PR #161 whole-site
Pagefind search, PR #164 header Search link, the docs-only PR #165 and PR #166
OpiCalc HMS). The historical baseline `occ-preservation-2026-12-19` was compared
with that current main before promotion. The report is archived at
[`preservation-comparisons/initial-main-2026-12-20.md`](../content-design/preservation-comparisons/initial-main-2026-12-20.md)
and `.json`.

That initial comparison recorded 17 additions, 6 removals, 8 modifications and 0
relocations. Its review items were confined to the already-merged search work:
the search-page copy and controls changed, the new Pagefind resource was added,
related link metadata changed and the search/CSS contract files changed. No
substantive evidence loss was identified. Its digest-bound decisions are
archived as
[`initial-main-2026-12-20.decisions.json`](../content-design/preservation-comparisons/initial-main-2026-12-20.decisions.json).

After that review, the historical `search.html#knowledge-query` target was
restored and the reviewed state was explicitly promoted to the intermediate
`occ-preservation-2026-12-20` baseline. That baseline protected content that
entered through the merged search work; it was not limited to the older Phase 0
snapshot. The current
[`preservation-review-decisions.json`](../content-design/preservation-review-decisions.json)
has no active decisions because the baseline and observation match.

### PR #166 refresh and final promotion

After the Phase 0.1 review, main gained PR #166 (OpiCalc HMS, `c871356`). PR #160
was refreshed with that main state. The resulting comparison from the
`occ-preservation-2026-12-20` baseline recorded 134 additions, 36 modifications,
8 removals and 0 relocations (44 review items). They are the new pending,
proprietary, source-visible-only software record and its catalogue, API, search,
resource and Pagefind outputs, plus four incidental related-software ranking
links. No prior evidence or other content loss was identified, and the record
remains pending.

The comparison and its digest-bound decision are archived at
[`preservation-comparisons/main-166-2026-12-20.md`](../content-design/preservation-comparisons/main-166-2026-12-20.md)
and [`.json`](../content-design/preservation-comparisons/main-166-2026-12-20.json).
The reviewed state was then promoted with
[`baseline-approvals/2026-12-20-main-166.json`](../content-design/baseline-approvals/2026-12-20-main-166.json)
to the active `occ-preservation-2026-12-20-main-166` baseline. The previous active
baseline is archived; the current comparison is empty again.

### Routine-maintenance follow-up

- The MCP test no longer freezes volatile snapshot hashes. It requires the
  resource ID and declared destination path for every MCP resource, and requires
  unchanged content hashes only for non-volatile destination files. Refreshing
  `data/software-health.json` under the unchanged `occ://software-health`
  destination is explicitly allowed and has a negative-control test.
- `.github/workflows/snapshot.yml` now sets up Node and runs
  `python3 tools/build.py`, `python3 tools/build_site_search.py`,
  `python3 tools/content_inventory.py` and `python3 tools/check.py`, followed by
  `validate_catalogue.py`. Its generated review PR includes the comparison; the
  PR text says the comparison does not approve substantive changes.
- The generated search page again contains an actual
  `id="knowledge-query"` target, preserving the historical deep link from the
  previous search UI. It is a compatibility target, not the old input control.
- The baseline identity test no longer hardcodes `occ-preservation-2026-12-19`,
  so the promotion workflow works. The active baseline is now
  `occ-preservation-2026-12-20-main-166`.

### Isolated negative controls

Added `tests/evidence/test_content_preservation_negative_controls.py`. All
mutations happen in deep-copied observations or temporary directories; no
published content is modified. The tests prove detection of:

- substantive prose removed while the heading, section anchor and ID remain;
- a removed table row;
- a removed evidence limitation (`fields.offline_limitations`);
- a removed source reference;
- an actual anchor removed while a local reference to it remains (both the
  missing anchor and the new broken reference are reported);
- an MCP resource reassigned from `occ://catalogue` to `data/gaps.json`;
- a removed linked document;
- an attempted accidental replacement of the approved baseline identity, and a
  normal observation write leaving the baseline bytes untouched;
- a baseline promotion with no or mismatched approval.

The same suite confirms that additions do not require review, inline-markup and
whitespace changes produce no change, a documented editorial correction can be
accepted by a digest-bound decision with justification, and only a real public
HTML redirect implementation satisfies the redirect check.

### Scope guardrails

- No Phase 1 redesign, Phase 1 navigation change, content relocation or deletion.
- No new runtime dependency; no tracking, analytics or new remote call.
- No evidence requirement weakened and no new clinical validation or conformance
  claim.
- Two explicitly approved baseline promotions on 2026-12-20; the earlier
  baselines and their decisions remain archived.
- No production deployment. The PR is ready for the approved merge.
- Current main was merged to resolve the conflict; its Pagefind search change
  remains as merged and is recorded separately in the review decision.

## Verification

Run on 2026-12-20 in the isolated `content-design/phase-0` worktree:

| Command | Result |
| --- | --- |
| `python3 tools/build.py` | Regenerated HTML/API from merged sources. |
| `python3 tools/build_site_search.py` (with writable npm cache) | Pagefind 1.4.0 indexed 30 pages and wrote 30 source hashes. |
| `python3 tools/content_inventory.py` | Wrote inventory, observation and comparison without touching the active baseline. Explicit approvals below promoted `occ-preservation-2026-12-20` and then `occ-preservation-2026-12-20-main-166`. |
| `python3 tools/content_preservation.py --approve-baseline docs/content-design/baseline-approvals/2026-12-20-phase-0-1-follow-up.json` | Promoted the reviewed observation to `occ-preservation-2026-12-20`; archived the prior baseline. |
| `python3 tools/content_preservation.py --approve-baseline docs/content-design/baseline-approvals/2026-12-20-main-166.json` | After merging PR #166, promoted the refreshed state to the active `occ-preservation-2026-12-20-main-166` baseline; archived the prior baseline. |
| `python3 tools/check.py` | 32 pages, 30 Pagefind pages, all local targets resolve. |
| `python3 tools/validate_catalogue.py` | Passed; 30 blocks, 12 WHO components, 82 software records, 5 assessments. |
| `local/venv/bin/python tools/validate_schemas.py` | Passed: 226 records across 22 schemas. |
| `python3 -m unittest discover -s tests/evidence -p 'test_*.py'` | Passed: 238 tests, including 32 preservation and negative-control tests. |
| `node tests/knowledge/search_test.mjs` | 18 cases, 6 baselines, 6 boolean and 2 negative queries passed. |
| `node tests/knowledge/discovery_test.mjs` | 82 cards, 18 controls, 6 organizations passed. |
| `node tests/knowledge/eval_test.mjs` | 25 health, 17 governance and 10 research cases; 14 research records with limits; 82 health records; collection status consistent. |
| `node tests/knowledge/transition_planner_test.mjs` | 8 example patterns, 24 rules; browser output matches the published plan. |
| `node tests/mcp/parity_test.mjs` | 22 tools, 20 resources, 56 tool calls and 8 check groups; local stdio and Worker responses are identical. |
| `node workers/occ-mcp/test.mjs` | 22 tools; technical, search, related and API checks passed. |
| `BASE_URL=http://127.0.0.1:8142 node tests/a11y.mjs` | 31 pages, 0 failures; axe-core 4.14.1: 0 violations; reflow, skip and focus checks passed; software catalogue 82/82 health panels; site search passed. Automated evidence only. |
| `BASE_URL=http://127.0.0.1:8142 node tests/usability.mjs` | 30 page/viewport measurements; 0 page errors; 0 px maximum horizontal overflow; refreshed after the PR #166 merge. |

## Outstanding

- **Approved to merge PR #160.** The Phase 0.1 scope is complete; no Phase 1 work
  has begun.
- The comparison still cannot judge meaning, claim support, plain language,
  accessibility or whether a license permits a use. Those are named human
  editorial reviews, not automation outcomes.
- No external URLs were fetched for this change and no manual screen-reader or
  accessibility conformance claim is added.
- The reviewed merged-main state has now been promoted with the latest explicit
  approval file. A later baseline promotion or change to the active baseline
  needs its own approval and must not overwrite the historical archive.

## Lessons learned

The durable lessons are in
[`docs/lessons/content-design-phase-0.md`](../lessons/content-design-phase-0.md#phase-01-lessons-observe-substantive-content).
The maintenance follow-up adds lessons at
[`#phase-01-follow-up-lessons-routine-maintenance`](../lessons/content-design-phase-0.md#phase-01-follow-up-lessons-routine-maintenance).
In short:

- normal regeneration must never overwrite the approved baseline;
- hash substantive content as well as identifiers, and distinguish actual anchor
  targets from references;
- bind review decisions to an exact observation and exact justification;
- isolated negative controls should include both regressions and legitimate ways
  to change content.
- promote a reviewed baseline so accepted additions become protected work, and
  keep volatile resource bytes out of stable-content comparisons.

## Related records

- [Content preservation model and coverage matrix](../content-design/content-preservation.md)
- [Preservation baseline](../content-design/preservation-baseline.json),
  [observation](../content-design/preservation-observation.json) and
  [comparison](../content-design/preservation-comparison.md)
- [Review decisions for the initial main comparison](../content-design/preservation-comparisons/initial-main-2026-12-20.decisions.json)
  and [active decision file](../content-design/preservation-review-decisions.json)
- [Phase 0 handover](2026-12-19-content-design-phase-0.md)
- [Content-design workstream index](../content-design/README.md)
