# Handover: Phase 1C hierarchical navigation

Date: 2026-12-21. Status: **complete — approved, merged as `b8e2b4c5` in PR
#171, and baseline `occ-preservation-2026-12-21-phase-1c-navigation` promoted**.
Branch: `content-design/phase-1c-navigation`. Starting main: `b917b278`;
reviewed merged main: `892c159f`. PR: [#171](https://github.com/mgifford/occ/pull/171)
(merged).

This is the final merged Phase 1C record. It keeps the same Phase 1C
information architecture and all five primary choices; it does not start
any later phase.

## Main update and fresh comparison

After the 0f04c7e5 approval, main advanced to `1a04c2e7` (PR #172),
`7bb3570b` (PR #174, CaboLabs), `0af9981d` (PR #175, HAPI FHIR exchange) and
then `892c159f` (PR #177, FerroEHR LHR and reproduction). The FerroEHR review
promoted `occ-preservation-2026-12-21-ferroehr-lhr`. The branch merged the
latest main, and PR #171 merged as `b8e2b4c5`. The reviewed observation was then
promoted as the active baseline `occ-preservation-2026-12-21-phase-1c-navigation`;
the regenerated comparison is empty.

The updated comparison is:

- observation `0e285fdd2872bab346552428b12269b87bf93f8bb44d707074592bb1bdccefec`
- comparison `4873f09915f50fe78ac92e786d522a4a856399447d43eeb3c645c566a8076d27`
- **157 added, 1 modified, 0 removed, 0 relocated; the review item is accepted**

The navigation delta has the same 157 anchor keys and the same `assets/site.css`
change as the earlier approved comparison. The regenerated pagefind index
matches the FerroEHR baseline. The baseline and digests changed because main now
includes the assessment programme, CaboLabs, HAPI FHIR exchange and FerroEHR
results. The earlier approvals (pre-merge `1845a073…` / `0323fb8b…`, CaboLabs
`6bf3009a…` / `9650cb07…`, HAPI `bb9fbd19…` / `91fb680b…`) remain recorded
only for those earlier states. Mike approved this FerroEHR-baseline comparison
on 2026-12-21; the accepted decision is
`phase-1c-navigation-ferroehr-final-2026-12-21`, archived at
[`preservation-comparisons/phase-1c-navigation-2026-12-21.decisions.json`](../content-design/preservation-comparisons/phase-1c-navigation-2026-12-21.decisions.json)
after promotion. The reviewed commit was `50035336`. The baseline approval is at
[`baseline-approvals/2026-12-21-phase-1c-navigation.json`](../content-design/baseline-approvals/2026-12-21-phase-1c-navigation.json).

## What changed

- Replaced the flat `NAV` list with one structured `NAVIGATION` definition in
  `tools/build.py`: four disclosure groups, one direct **Get started** link and
  one direct **Search** link, with stable ids, labels, paths and current/current
  section matching.
- Generated one nested-list navigation from that definition on every page. The
  main navigation landmark, the brand/home link, skip link, canonical metadata,
  footer links and main content are preserved. Nested journey pages keep
  `aria-current="true"` on **Patient journeys**; pages retain exactly one
  `aria-current="page"` when represented in the navigation.
- Added `assets/navigation.js` (about 6.0 kB, local and dependency-free):
  click/touch/Enter/Space disclosure controls, one open desktop group, Escape
  and outside-focus closure, mobile Menu state, focus restoration and
  breakpoint-safe focus handling. Without JavaScript, or if the script fails,
  all destinations are visible links and the JS-only buttons remain hidden.
- Added scoped disclosure and responsive styles in `assets/site.css`, with a
  1199 px breakpoint. At desktop widths the header is one row at 1366/1363 px.
  On mobile/tablet the closed header shows Menu and Search; opening Menu shows
  the same hierarchy in normal flow and the theme controls at its end. Search
  now precedes the list in DOM, visual and Tab order and shares a
  `.nav-controls` row with Menu, so opening the menu or any group never moves
  Search below that content. The header is not fixed or sticky; the mobile menu
  is not an overlay.
- Applied the six reviewed label recommendations (three accepted, three
  rejected with alternatives) in the one `NAVIGATION` definition. Added
  explicit page/section/related context for all 31 sitemap pages: the 15 exact
  destinations, 14 journey detail pages in the Patient journeys section, and
  `requirements.html` and `compare.html` as related pages under Architecture.
- Refined `assets/navigation.js` so Escape and breakpoint changes move focus
  only when the previously focused control would be hidden. Search retains
  focus across responsive changes; related-page parents are described without
  false `aria-current="page"`.
- Added `tests/navigation_test.mjs` (689 browser/contract/keyboard/focus/axe
  checks) and wired it into the existing accessibility workflow. Extended
  `tests/usability.mjs` with visible-choice, destination, disclosure and
  preceding-main/Search-position measurements. Strengthened
  `tests/evidence/test_phase1c_navigation.py`, including page-context checks.
- Added the Phase 1C report, navigation map, usability report, change register,
  manual-review checklist, review state, preserved snapshots and before/after
  screenshots under `docs/content-design/phase-1c-navigation/`.
- Updated the current content-design README, roadmap and preservation guide to
  record the Phase 1C approval for merge review without a baseline promotion.
  Historical Phase 0/0.1/1A/1B records were not rewritten.

The only embedded content edit is the shared navigation. No page copy, URL,
anchor, table, record, qualification, citation, illustration, API, MCP resource,
search ranking or footer link was removed or reorganised. The home H1 and the
primary action to `adoption.html#adoption-entry` remain.

## Earlier approved candidate — superseded as a review comparison by the main update

Implementation commit:
`b05d262effe819eca8c5c14e09a9f5407adc0a55` (before the documentation-only
update that records this section). Its implementation and test files are:
`tools/build.py`, `tools/check.py`, `assets/site.css`, `assets/navigation.js`,
`.github/workflows/a11y.yml`, `tests/navigation_test.mjs`,
`tests/navigation_screenshots.mjs`, `tests/usability.mjs` and
`tests/evidence/test_phase1c_navigation.py`. The generated HTML pages and
`pagefind/source-manifest.json` were regenerated from that source. Mike Gifford
approved the implementation and then-current comparison at reviewed commit
`0f04c7e5` on 2026-12-21. That early approval is archived at
[`preservation-comparisons/phase-1c-navigation-0f04c7e5.decisions.json`](../content-design/preservation-comparisons/phase-1c-navigation-0f04c7e5.decisions.json)
and covers only that pre-merge baseline. The later approvals and merge are
recorded above.

## Verification

| Command / check | Result |
| --- | --- |
| `python3 tools/build.py` | Passed; 433 knowledge documents, 5,270 relationships. |
| `python3 tools/build_site_search.py` | Pagefind 1.4.0; 30 pages and 30 source hashes. |
| `python3 tools/content_inventory.py` | Wrote the post-main-merge observation/comparison against the active FerroEHR LHR baseline. |
| `python3 tools/check.py` | Passed; 32 pages, 30 Pagefind pages, all local targets resolve. |
| `python3 tools/validate_catalogue.py` | Passed; 30 blocks, 12 WHO components, 82 software records, 7 assessments. |
| `python3 tools/validate_schemas.py` | Passed; 229 records across 23 schemas. |
| `python3 -m unittest discover -s tests/evidence -p 'test_*.py'` | **316 tests: 316 passed, 0 skipped**. The fresh decision clears the preservation gate for the FerroEHR-baseline comparison. |
| `node tests/navigation_test.mjs` | **689 checks, 0 failures**, axe-core 0 violations in light/dark/mobile states; forced-colours usability separately confirmed. Includes real Tab order, all four groups, 1198–1201 breakpoints, text-stress and `/occ/`. |
| `node tests/a11y.mjs` | 31 pages, 0 failures, axe-core 4.14.1 0 violations; reflow, skip, focus and site-search checks pass. |
| `node tests/usability.mjs` | 30 page/viewport measurements; closed and expanded navigation measured; 0 page errors, 0 horizontal overflow. |
| `node tests/phase1_closeout_test.mjs` | Step numbering still passes in 4 presentation contexts. |
| MCP Worker, MCP card, parity, knowledge search, software discovery, knowledge evaluation, transition planner and shim | All passed. |
| `phase1_search_eval.mjs` | 12 queries recorded; 11 expected destinations in the top eight; “Avoid vendor lock-in” remains the known miss. |

After merging FerroEHR main, the fresh digest-bound decision clears the
FerroEHR-baseline comparison and the evidence suite passes all 316 tests.

At the approved FerroEHR head `3ea08e6b`, all push and pull-request workflows
pass: Accessibility tests, Deploy Worker, and the push and pull-request MCP
smoke-test workflows. The latter ran the full evidence, MCP Worker/card,
parity, knowledge search, software discovery, evaluation and transition
planner checks (all previously skipped while the fresh decision was pending).
AccessLint also passes. After merge, main head `b8e2b4c5` passed the MCP smoke
test, Accessibility tests, Deploy Worker and Deploy to GitHub Pages push
workflows.

## Outstanding

- The fresh FerroEHR-baseline decision was recorded, PR #171 merged as
  `b8e2b4c5`, and the reviewed observation was promoted as
  `occ-preservation-2026-12-21-phase-1c-navigation`. The merge and promotion
  are complete.
- Complete the manual checks that were not available: VoiceOver/Safari,
  VoiceOver/iOS, NVDA, TalkBack, physical touch and real 200%/400% browser
  zoom. Automated text-spacing and 200% root-text checks passed at 320, 390 and
  768 px, but are partial proxies, not a WCAG conformance claim. Issue
  [#173](https://github.com/mgifford/occ/issues/173) tracks the outstanding
  manual checks; no additional manual accessibility testing was performed in
  this approval pass.
- Contextual links, breadcrumbs and page-level contents remain future audit
  candidates; no next phase is authorised.

## Lessons learned

- Put Menu and Search in their DOM control-row order; do not use CSS reordering.
  Restore focus only when the previously focused element is hidden, and model
  related pages instead of using `aria-current`.

See the durable entries in
[`docs/lessons/content-design-phase-1c.md`](../lessons/content-design-phase-1c.md).

## Related records

- [Phase 1C report](../content-design/phase-1c-navigation/README.md)
- [Navigation map](../content-design/phase-1c-navigation/navigation-map.md)
- [Usability report](../content-design/phase-1c-navigation/usability-report.md)
- [Manual review](../content-design/phase-1c-navigation/manual-review.md)
- [Change register](../content-design/phase-1c-navigation/change-register.md)
- [Review state](../content-design/phase-1c-navigation/review-state.json)
- [Content-design status and roadmap](../content-design/README.md)
- [Durable lessons](../lessons/content-design-phase-1c.md)
