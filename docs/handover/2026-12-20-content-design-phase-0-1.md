# Handover: Phase 0.1 preservation safeguards

Date: 2026-12-20. Scope: strengthen PR #160's content preservation before any
content reorganization. Status: **draft for review, not merged or deployed**.
Branch: `content-design/phase-0`. PR: [#160](https://github.com/mgifford/occ/pull/160).

## What changed

### Baseline, observation and comparison are separate

- Preserved the approved Phase 0 identifier manifest unchanged as
  [`preservation-baselines/phase-0-2026-12-19-manifest-v1.json`](../content-design/preservation-baselines/phase-0-2026-12-19-manifest-v1.json).
- Established the richer, immutable historical baseline
  [`preservation-baseline.json`](../content-design/preservation-baseline.json),
  identified as `occ-preservation-2026-12-19`.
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
  baseline before writing a new one. No such promotion was performed here.

### Substantive coverage

The observation now covers ordered prose/heading/list/caption blocks, tables and
rows, image alt text and SVG title/description, structured record fields across
knowledge and supplementary canonical records, evidence-qualified fields, source
references, licensing details, assessment results, linked resource hashes, public
JSON hashes, local page links, API operation contracts, MCP resource destinations
and destinations' file hashes, MCP tool contracts and contract source files.

The coverage matrix and limitations are in
[content-preservation.md](../content-design/content-preservation.md#updated-coverage-matrix).
It records 323 content sections, 15,383 baseline blocks, 108 tables with 1,038
rows, 44 image alternatives, 41 SVG text-alternative sets, 617 structured records
with 11,006 fields, 512 records with 2,971 evidence-qualified fields, 946 source
reference values and 99 linked resource files before the merged-main additions.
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
- MCP resources protect both URIs and destinations: declared path, target-file
  digest and the service contract source.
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

The branch merges current main through `42f3395` after PR #161 (whole-site
Pagefind search, `e5cd3db`), the documentation close-out `0a5751b`, and PR #164
(the header Search link). The first comparison is therefore **approved Phase 0
baseline → current main**, not a comparison with a rewritten baseline.

It reports 17 additions, 6 removals, 8 modifications and 0 relocations. The 14
review items are confined to the already-merged search work: old search-page copy
and controls were replaced, the new search UI links and Pagefind resource were
added, related link metadata changed and the search/CSS contract files changed.
No substantive evidence or other content loss was identified. The exact changes
are recorded in [preservation-comparison.md](../content-design/preservation-comparison.md);
the decision `main-site-search-pr-161` in
[preservation-review-decisions.json](../content-design/preservation-review-decisions.json)
accepts those exact digests and records PR #161 as the approval basis. It is not
a general approval for future changes. PR #164 adds a Search link to the shared
header outside `<main>`; it leaves the observation digest and content comparison
unchanged and is recorded separately by the
`main-header-search-navigation-pr-164` decision.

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

- No Page 1 redesign, navigation change, content relocation or deletion.
- No new runtime dependency; no tracking, analytics or new remote call.
- No evidence requirement weakened and no new clinical validation or conformance
  claim.
- No baseline promotion; the Phase 0 baseline remains the historical reference.
- No merge or production deployment. PR #160 remains a draft.
- Current main was merged to resolve the conflict; its Pagefind search change
  remains as merged and is recorded separately in the review decision.

## Verification

Run on 2026-12-20 in the isolated `content-design/phase-0` worktree:

| Command | Result |
| --- | --- |
| `python3 tools/build.py` | Regenerated HTML/API from merged sources. |
| `python3 tools/build_site_search.py` (with writable npm cache) | Pagefind 1.4.0 indexed 30 pages and wrote 30 source hashes. |
| `python3 tools/content_inventory.py` | Wrote inventory, observation and comparison; baseline unchanged. |
| `python3 tools/check.py` | 32 pages, 30 Pagefind pages, all local targets resolve. |
| `python3 tools/validate_catalogue.py` | Passed; 30 blocks, 12 WHO components, 81 software records, 5 assessments. |
| `local/venv/bin/python tools/validate_schemas.py` | Passed: 225 records across 22 schemas. |
| `python3 -m unittest discover -s tests/evidence -p 'test_*.py'` | Passed: 235 tests, including 29 preservation and negative-control tests. |
| `node tests/knowledge/search_test.mjs` | 18 cases, 6 baselines, 6 boolean and 2 negative queries passed. |
| `node tests/knowledge/discovery_test.mjs` | 81 cards, 18 controls, 6 organizations passed. |
| `node tests/knowledge/eval_test.mjs` | 25 health, 17 governance and 10 research cases; 14 research records with limits; collection status consistent. |
| `node tests/knowledge/transition_planner_test.mjs` | 8 example patterns, 24 rules; browser output matches the published plan. |
| `node tests/mcp/parity_test.mjs` | 22 tools, 20 resources, 56 tool calls and 8 check groups; local stdio and Worker responses are identical. |
| `node workers/occ-mcp/test.mjs` | 22 tools; technical, search, related and API checks passed. |
| `BASE_URL=http://127.0.0.1:8142 node tests/a11y.mjs` | 31 pages, 0 failures; axe-core 4.14.1: 0 violations; reflow, skip and focus checks passed; site search and software catalogue checks passed. Automated evidence only. |
| `BASE_URL=http://127.0.0.1:8142 node tests/usability.mjs` | 30 page/viewport measurements; 0 page errors; 0 px maximum horizontal overflow; refreshed after the main merge. |

## Outstanding

- **Maintainer approval is requested before proceeding.** This is a review stop
  point; no Phase 1 work or baseline promotion has begun.
- The comparison still cannot judge meaning, claim support, plain language,
  accessibility or whether a license permits a use. Those are named human
  editorial reviews, not automation outcomes.
- No external URLs were fetched for this change and no manual screen-reader or
  accessibility conformance claim is added.
- The merged-main change is accepted by a review decision bound to its exact
  observation; it does not promote the baseline. A later baseline promotion needs
  its own explicit approval file.

## Lessons learned

The durable lessons are in
[`docs/lessons/content-design-phase-0.md`](../lessons/content-design-phase-0.md#phase-01-lessons-observe-substantive-content).
In short:

- normal regeneration must never overwrite the approved baseline;
- hash substantive content as well as identifiers, and distinguish actual anchor
  targets from references;
- bind review decisions to an exact observation and exact justification;
- isolated negative controls should include both regressions and legitimate ways
  to change content.

## Related records

- [Content preservation model and coverage matrix](../content-design/content-preservation.md)
- [Preservation baseline](../content-design/preservation-baseline.json),
  [observation](../content-design/preservation-observation.json) and
  [comparison](../content-design/preservation-comparison.md)
- [Review decision for the merged main search change](../content-design/preservation-review-decisions.json)
- [Phase 0 handover](2026-12-19-content-design-phase-0.md)
- [Content-design workstream index](../content-design/README.md)
