# Handover: Phase 1D.1 Adoption page-navigation pilot

Date: 2026-12-21. Status: **complete — approved, merged as `18543da7` in PR
#188, and the reviewed observation promoted as
`occ-preservation-2026-12-21-phase-1d1-adoption-navigation`**.
PR: [#188](https://github.com/mgifford/occ/pull/188). Branch:
`content-design/phase-1d1-adoption-navigation`. Starting main:
`9efa24a1e65a7fe66a2f4ef30241c2369b06859a`. Candidate commit:
`8b84ec395cfa2d5c2458fa22d09989a84b0756cb`. Main merged for the refreshed
review: `2c2c29af` (PR #189, Snowstorm/X-Road assessment).

## What changed

- Added one local `<nav aria-label="On this page">` (`#adoption-contents`) to
  `adoption-entry`, at the position formerly occupied by the five-button
  shortcut row. Two task shortcuts stay visible; a native closed `<details>`
  contains six topic shortcuts and a complete 25-section contents list.
- Added reusable `section_navigation_items()`, `render_section_links()`,
  `render_page_contents()`, `related_guidance()` and
  `append_section_guidance()` helpers to `tools/build.py`. The complete list
  comes from the generated top-level section IDs and `h2` text in document
  order, not from a second heading table.
- Added three scoped `.related-guidance` asides at readiness, modular
  procurement and the implementation playbook, with six validated existing
  destinations.
- Scoped `.page-contents` and `.related-guidance` styles in `assets/site.css`;
  reused theme/focus tokens, responsive two-column shortcut rows from 48rem, a
  44 px disclosure target, native disclosure marker and forced-colours rules.
- Added `tests/page_navigation_test.mjs`, the independent
  `tests/evidence/test_phase1d1_adoption_navigation.py`, plus metrics,
  screenshot, task-walkthrough scripts and an `a11y.yml` CI step. Extended
  `tests/usability.mjs` only so the same measurement can read the new shortcut
  list.
- Updated the content-design index, roadmap, preservation guide and archive;
  added the pilot evidence directory, this handover and the new lessons file.

No global navigation, home-page copy, catalogue, architecture text, structured
data, API/MCP contract, source citation, qualification, route or section order
was changed. The shared `p.crumb` was reviewed but deliberately left unchanged
because making it a named ordered list would alter every page. No new runtime
dependency or JavaScript was added. Phase 1D.2 and 1D.3 were not started.

## Verification

- `python3 tools/build.py` rebuilt the generated pages. Pagefind 1.4.0 rebuilt
  30 pages; only `adoption.html` changed in its source manifest.
- `python3 tools/check.py`: 32 pages checked, all local targets resolve.
  Catalogue validation: 30 blocks, 12 WHO components, 82 software records,
  7 assessments. Schema validation: 229 records across 23 schemas.
- Evidence suite: **344 tests, 344 passed, 0 failures** after the digest-bound
  review decision was recorded; `test_no_unreviewed_content_changes` now
  passes.
- `tests/page_navigation_test.mjs`: **105 checks, 0 failures**, axe-core 4.14.1
  zero violations in light/dark; forced colours, text spacing, 200% root text,
  no-JavaScript, script failure, `/occ/`, direct links, Back/Forward and the
  home CTA were exercised.
- Existing `tests/navigation_test.mjs`: **689 checks, 0 failures**.
  Existing `tests/a11y.mjs`: 31 pages, 0 failures, axe-core 0 violations.
- MCP Worker/card/parity, knowledge search/discovery/evaluation, transition
  planner and evaluation shim all passed. The 12-query search evaluation keeps
  11/12 expected destinations in the top eight before and after (same single
  miss, “Avoid vendor lock-in”); Adoption moves 5→7 for “Clinical data
  portability” after the navigation is added, still in the top eight. No
  search algorithm, weighting or configuration changed.
- Usability: five established viewports, 0 horizontal overflow before and after;
  actual positions and the visible-choice/expanded-height comparison are in
  [the usability report](../content-design/phase-1d1-adoption-navigation/usability-report.md).
- CI on approved head `b0cad297`: all checks pass — Accessibility tests
  (including the page-navigation suite), both MCP smoke tests, Deploy Worker
  and AccessLint. After merge, main `18543da7` passed MCP smoke, Accessibility,
  Deploy Worker and Deploy to GitHub Pages.
- `tests/page_navigation_walkthrough.mjs`: 10/10 expert tasks reached from both
  the home page and direct arrival; 10/10 without search; all ten task queries
  returned `adoption.html` in Pagefind page results.

No additional manual accessibility testing was performed. VoiceOver, NVDA,
TalkBack, physical touch, real browser zoom and real-OS forced colours remain
unperformed and are still tracked in [issue #173](https://github.com/mgifford/occ/issues/173).

## Preservation state

- Reviewed baseline: `occ-preservation-2026-12-21-snowstorm-xroad`
- Promoted active baseline: `occ-preservation-2026-12-21-phase-1d1-adoption-navigation`
- Baseline observation: `48726cdf58ab0e0ee45e0b9be4a9d1cbe0708811cfedf724bc6b3b5118edaa91`
- Candidate observation: `dfd87b8fd28ec628d74905cc3fdb64e697274339ddb8edc001de2a5443f7c652`
- Candidate comparison: `4d2c77694c63e296c2fed4d5ec177512cc28635fd11c9d7ac057615848b167a9`
- **79 added, 7 modified, 0 removed, 0 relocated; 7 review items accepted**

Mike Gifford explicitly accepted this exact observation/comparison on
2026-12-21. The accepted decision is
`phase-1d1-adoption-navigation-snowstorm-final-2026-12-21`, archived at
[`preservation-comparisons/phase-1d1-adoption-navigation-2026-12-21.decisions.json`](../content-design/preservation-comparisons/phase-1d1-adoption-navigation-2026-12-21.decisions.json).
The 7 review items are five link-label blocks whose semantic kind changed from
`text` to `li` (same words, order and hrefs), the scoped stylesheet, and the
rebuilt Pagefind entry. No anchor, record ID, source link or substantive
paragraph was removed or relocated. The exact refreshed
snapshot is
[`phase-1d1-adoption-navigation-snowstorm-review-2026-12-21.json`](../content-design/preservation-comparisons/phase-1d1-adoption-navigation-snowstorm-review-2026-12-21.json).
The earlier OpenCR-baseline snapshot is retained but superseded, not an
approval candidate.

## Outstanding

- The exact comparison is approved, PR #188 merged as `18543da7`, and the
  baseline promotion is complete. The merge is recorded in
  [`baseline-approvals/2026-12-21-phase-1d1-adoption-navigation.json`](../content-design/baseline-approvals/2026-12-21-phase-1d1-adoption-navigation.json).
- Keep the measured placement trade-off on record: the local navigation is after the
  existing introduction; the first primary shortcut is 55 px later at page top
  than the old action row at 1366×768 (still no above-fold fit there), but the
  existing home CTA puts the navigation and first shortcut in view at
  1366×768, 1363×936, 768×1024 and 390×844.
- Keep the two possible task wrong turns on record: the visible “Assess institutional
  readiness” topic leads to migration readiness rather than authorization
  readiness; “Plan procurement” leads to modular acquisition packages rather
  than either named procurement section. Both accurate destinations are in the
  complete list.
- Arrange the remaining manual accessibility checks; no automated result is a
  WCAG conformance claim.
- Do not start 1D.2/1D.3 without a new maintainer decision.

## Lessons learned

- Derive the complete contents list from generated section metadata, keep
  existing shortcut text indexed while excluding only duplicate navigation
  text, report block-kind changes honestly, and measure actual arrival positions
  after scroll settles. See the full
  [Phase 1D.1 lessons](../lessons/content-design-phase-1d1.md), linked from
  the [lessons index](../lessons/README.md).

## Related records

- [Pilot report](../content-design/phase-1d1-adoption-navigation/README.md)
- [Section inventory](../content-design/phase-1d1-adoption-navigation/section-inventory.md)
- [Navigation map](../content-design/phase-1d1-adoption-navigation/navigation-map.md)
- [Design decisions](../content-design/phase-1d1-adoption-navigation/design-decisions.md)
- [Usability report](../content-design/phase-1d1-adoption-navigation/usability-report.md)
- [Manual review](../content-design/phase-1d1-adoption-navigation/manual-review.md)
- [Change register](../content-design/phase-1d1-adoption-navigation/change-register.md)
- [Review state](../content-design/phase-1d1-adoption-navigation/review-state.json)
- [Durable lessons](../lessons/content-design-phase-1d1.md)
- [Session wrap-up, 2026-12-22](2026-12-22-content-design-phase-1d1-session-wrap-up.md)
