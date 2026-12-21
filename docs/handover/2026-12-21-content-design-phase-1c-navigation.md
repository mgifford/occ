# Handover: Phase 1C hierarchical navigation

Date: 2026-12-21. Status: **updated comparison prepared for fresh maintainer
review after merging main; previous approval covers only the pre-merge baseline;
not merged and no baseline promotion by this work**. Branch:
`content-design/phase-1c-navigation`. Starting main: `b917b278`; merged main:
`7bb3570b`. PR: [#171](https://github.com/mgifford/occ/pull/171) (no longer
draft; conflict resolved; awaited decision is for the updated comparison).

This is the post-main-merge review submission. It keeps the same Phase 1C
information architecture and all five primary choices; it does not start
Phase 1D.

## Main update and fresh comparison

After the 0f04c7e5 approval, main advanced to `1a04c2e7` (PR #172) and then
`7bb3570b` (PR #174). The assessment-programme and CaboLabs LHR results reviews
promoted `occ-preservation-2026-12-21-assessment-programme` and then
`occ-preservation-2026-12-21-cabolabs-lhr-results`. This branch merges the
latest main and resolves the conflict; it did not promote a baseline.

The updated comparison is:

- observation `6bf3009ad50ebc4c5aca00e786d9bcfdbfbfc76955d58574131aa78f01c6114a`
- comparison `9650cb075856b806fb35758d31e70dbf181e42c48ba4f9abc19f8e7ab33f7f16`
- **157 added, 2 modified, 0 removed, 0 relocated; 2 require review**

The navigation delta has the same 157 anchor keys and the same `assets/site.css`
change as the earlier approved comparison. The other modified resource is the
one-line `llms.txt` documentation summary correction already accepted on main.
The baseline and digests changed because main now includes the assessment
programme and CaboLabs results. The earlier approval
(`1845a073…` / `0323fb8b…`, baseline
`occ-preservation-2026-12-20-main-168`, decision
`phase-1c-navigation-refined-final-2026-12-21`) remains recorded only for that
pre-merge state. No decision has been recorded for this updated comparison.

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
`0f04c7e5` on 2026-12-21; the decision is recorded in
[`preservation-review-decisions.json`](../content-design/preservation-review-decisions.json).
That approval is bound to the pre-merge baseline and does not cover the updated
comparison. The PR is not merged.

## Verification

| Command / check | Result |
| --- | --- |
| `python3 tools/build.py` | Passed; 433 knowledge documents, 5,270 relationships. |
| `python3 tools/build_site_search.py` | Pagefind 1.4.0; 30 pages and 30 source hashes. |
| `python3 tools/content_inventory.py` | Wrote the post-main-merge observation/comparison against the active CaboLabs LHR results baseline. |
| `python3 tools/check.py` | Passed; 32 pages, 30 Pagefind pages, all local targets resolve. |
| `python3 tools/validate_catalogue.py` | Passed; 30 blocks, 12 WHO components, 82 software records, 6 assessments. |
| `python3 tools/validate_schemas.py` | Passed; 228 records across 23 schemas. |
| `python3 -m unittest discover -s tests/evidence -p 'test_*.py'` | **307 tests: 306 passed, 0 skipped, 1 expected pending-review failure**. The prior decision is bound to the pre-merge baseline, so the fresh comparison is awaiting a new decision. |
| `node tests/navigation_test.mjs` | **689 checks, 0 failures**, axe-core 0 violations in light/dark/mobile states; forced-colours usability separately confirmed. Includes real Tab order, all four groups, 1198–1201 breakpoints, text-stress and `/occ/`. |
| `node tests/a11y.mjs` | 31 pages, 0 failures, axe-core 4.14.1 0 violations; reflow, skip, focus and site-search checks pass. |
| `node tests/usability.mjs` | 30 page/viewport measurements; closed and expanded navigation measured; 0 page errors, 0 horizontal overflow. |
| `node tests/phase1_closeout_test.mjs` | Step numbering still passes in 4 presentation contexts. |
| MCP Worker, MCP card, parity, knowledge search, software discovery, knowledge evaluation, transition planner and shim | All passed. |
| `phase1_search_eval.mjs` | 12 queries recorded; 11 expected destinations in the top eight; “Avoid vendor lock-in” remains the known miss. |

After merging main, the evidence suite has one failure: the preservation gate
correctly does not apply the pre-merge decision to the updated baseline and
digests. All other 306 tests pass. A fresh digest-bound decision is required.

At approval head `744fb609`, the push-triggered `MCP smoke test` passed its
full job, including the previously skipped MCP, knowledge search, transition
planner, software discovery, evaluation and shim checks. The pull_request
workflows did not run for that head because main advanced to `1a04c2e7`
(PR #172, assessment programme and new baseline `occ-preservation-2026-12-21-assessment-programme`).
GitHub reports the PR `CONFLICTING`, with conflicts in the content-design README
and the preservation/Pagefind records. This approval remains bound to the old
baseline and exact 0f04 digests; updating the base would require a fresh
maintainer decision.

## Outstanding

- Mike Gifford's digest-bound approval is recorded. The PR is returned for final
  merge review but GitHub currently blocks it as `CONFLICTING` with updated
  main. Do not merge without that final maintainer authorisation or silently
  regrade the observation against the new baseline. No baseline promotion or
  publication has occurred.
- Complete the manual checks that were not available: VoiceOver/Safari,
  VoiceOver/iOS, NVDA, TalkBack, physical touch and real 200%/400% browser
  zoom. Automated text-spacing and 200% root-text checks passed at 320, 390 and
  768 px, but are partial proxies, not a WCAG conformance claim. Issue
  [#173](https://github.com/mgifford/occ/issues/173) tracks the outstanding
  manual checks; no additional manual accessibility testing was performed in
  this approval pass.
- No baseline promotion, merge or publication. Contextual links, breadcrumbs
  and page-level contents remain future audit candidates, not this phase's
  implementation.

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
