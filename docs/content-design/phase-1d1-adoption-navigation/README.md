# Phase 1D.1: Adoption page navigation pilot

Date: 2026-12-21. Status: **complete — approved, merged as `18543da7` in PR
[#188](https://github.com/mgifford/occ/pull/188), and baseline
`occ-preservation-2026-12-21-phase-1d1-adoption-navigation` promoted.**
Starting main: `9efa24a1e65a7fe66a2f4ef30241c2369b06859a`.
Implementation branch: `content-design/phase-1d1-adoption-navigation`.
Candidate commit: `8b84ec395cfa2d5c2458fa22d09989a84b0756cb`. PR: [#188](https://github.com/mgifford/occ/pull/188) (merged).
Main merged for the refreshed review: `2c2c29af` (PR [#189](https://github.com/mgifford/occ/pull/189)).

This is a bounded pilot on [the Adoption page](../../../adoption.html), not a
general redesign of page navigation. It adds local task-oriented shortcuts, a
complete expandable table of contents derived from the generated major
sections, and three small contextual guidance asides. The page introduction,
section sequence, H1, breadcrumb, global navigation and substantive technical
guidance remain in place.

## Starting state and scope

The starting main was `9efa24a1` (PR #187). Its active preservation baseline was
`occ-preservation-2026-12-21-opencr-registry`; the baseline observation and
current observation were both
`ca55ecbdd157469caec8309733d1e6cf5980301b960f57b0af250e84a286403b`,
and the comparison was empty.

Main later advanced to `2c2c29af` (PR #189, the Snowstorm/X-Road assessment)
and promoted `occ-preservation-2026-12-21-snowstorm-xroad`. This branch merged
that main, retained its content and regenerated this review against the new
active baseline. The earlier OpenCR-baseline snapshot is retained as a
superseded record and is not the approval target.

The verified starting Adoption page has **25 top-level sections**, following
the historical inventory in the brief. The baseline also has a History links
panel and local page links; the existing Phase 1B shortcuts were:

- Find a starting point → `#starting-points`
- Follow the four-step pathway → `#first-step-pathway`
- See an incremental transition → `#transition`
- Explore the Strangler Fig approach → `#strangler-fig-overview`
- Explore data-first modernization → `#data-first`

See [section-inventory.md](section-inventory.md) for the full list and
[section-inventory.json](section-inventory.json) for the machine-readable
baseline IDs, heading IDs, links and Pagefind facts.

Out of scope, and unchanged here: global navigation, home-page content, the
catalogue, the architecture page, content relocation or removal, search
ranking, structured/API/MCP contracts and new runtime dependencies. Phase
1D.2 and 1D.3 were not started.

## What changed

- The Adoption entry now contains one extra `<nav aria-label="On this page">`
  landmark, `#adoption-contents`, at the point previously occupied by the
  five-button shortcut row. It is after the existing introductory explanation
  and terminology notes, so no existing paragraph or section was reordered.
- Two primary shortcuts stay visible without expanding anything: **Find a
  starting point** and **Follow the four-step pathway**.
- A native closed `<details>` labelled **More topics and all sections**
  contains the other three Phase 1B shortcuts plus three new task aids
  (**Assess institutional readiness**, **Plan procurement**, **Prepare for
  implementation**) and a complete 25-entry **All sections** list.
- The complete list is derived from the generated top-level section `id` and
  `h2` text in document order by generic helpers in `tools/build.py`:
  `section_navigation_items()`, `render_section_links()` and
  `render_page_contents()`. There is no separately maintained Adoption heading
  list.
- Three `related-guidance` asides add six links at natural decision points:
  readiness/assurance/standards, procurement/capabilities/candidate software,
  and implementation evidence/patient journeys.
- The new component uses existing colour, focus and theme tokens, with responsive
  styling scoped to `.page-contents` and `.related-guidance`.
- New-only navigation chrome (the title, disclosure summary and three new task
  labels) and the complete duplicated contents list use
  `data-pagefind-ignore`; the five pre-existing shortcut labels and existing
  introductory content remain indexable. Pagefind 1.4.0 still indexes 30
  pages. The 12-query evaluation has the same 11/12 top-eight success count
  before and after (the same miss: “Avoid vendor lock-in”), but one ordering
  change is recorded: “Clinical data portability” moves `adoption.html` from
  position 5 to 7. No search algorithm, weighting or configuration changed.

The existing single-crumb `Home / Adoption` breadcrumb is retained unchanged.
Making it a named landmark and ordered list would change the shared page-head
helper across every page and is left as a separate template decision, not a
local pilot change.

## Approved review and promoted baseline

Current review baseline: `occ-preservation-2026-12-21-snowstorm-xroad`

- Baseline observation: `48726cdf58ab0e0ee45e0b9be4a9d1cbe0708811cfedf724bc6b3b5118edaa91`
- Observation: `dfd87b8fd28ec628d74905cc3fdb64e697274339ddb8edc001de2a5443f7c652`
- Comparison: `4d2c77694c63e296c2fed4d5ec177512cc28635fd11c9d7ac057615848b167a9`
- **79 added, 7 modified, 0 removed, 0 relocated; 7 review items accepted**

The seven review items are:

- **5 modified text blocks** in `adoption-entry`: the five former shortcut link
  labels keep the same wording, link target and order but are now list-item
  children in the navigation. That moves their structural block kind from
  `text` to `li`; no words or links were removed. The page-link comparison adds
  only new links and removes none.
- **`assets/site.css` modified**: the disclosed scoped component styles.
- **`pagefind/pagefind-entry.json` modified**: the Pagefind 1.4.0 language hash
  changed after the rebuilt index; the page count remains 30. Only
  `adoption.html` changed in the Pagefind source manifest.

The other additions are 4 new anchor IDs (`adoption-contents` plus the three
guidance label IDs), one new fragment reference
(`software.html#software-filters`), 34 new page links (25 complete contents
links, 3 new task shortcuts, 6 contextual links) and 40 new prose blocks
(navigation labels and the contextual guidance). No anchor, record ID, API/MCP
contract, link destination or substantive paragraph was removed or relocated.

Mike Gifford explicitly approved this exact observation/comparison on
2026-12-21, selecting “Approve this exact comparison” in the review session.
The accepted decision is
`phase-1d1-adoption-navigation-snowstorm-final-2026-12-21`, archived at
[`preservation-comparisons/phase-1d1-adoption-navigation-2026-12-21.decisions.json`](../preservation-comparisons/phase-1d1-adoption-navigation-2026-12-21.decisions.json).
It accepts the seven items above, including the five documented block-kind
changes. PR #188 was merged as `18543da7` on 2026-12-21 and the reviewed
observation was then promoted as the active baseline
`occ-preservation-2026-12-21-phase-1d1-adoption-navigation` through
[`baseline-approvals/2026-12-21-phase-1d1-adoption-navigation.json`](../baseline-approvals/2026-12-21-phase-1d1-adoption-navigation.json).
The promoted comparison is empty. The previous Snowstorm/X-Road baseline is
archived at
[`preservation-baselines/occ-preservation-2026-12-21-snowstorm-xroad.json`](../preservation-baselines/occ-preservation-2026-12-21-snowstorm-xroad.json).
The active decision list is empty after promotion.
Approved review snapshot: [comparison](../preservation-comparisons/phase-1d1-adoption-navigation-snowstorm-review-2026-12-21.md)
([JSON](../preservation-comparisons/phase-1d1-adoption-navigation-snowstorm-review-2026-12-21.json),
[observation](../preservation-comparisons/phase-1d1-adoption-navigation-snowstorm-review-2026-12-21.observation.json)).
The [initial OpenCR-baseline snapshot](../preservation-comparisons/phase-1d1-adoption-navigation-2026-12-21.json)
is superseded and is not an approval candidate.

## Verification summary

- `python3 tools/build.py`, `tools/check.py`, `tools/validate_catalogue.py` and
  the schema validation pass; Pagefind regenerated 30 pages.
- Evidence suite: **344 tests, 344 passed, 0 failures** after the digest-bound
  review decision was recorded; `test_no_unreviewed_content_changes` now
  passes.
- `tests/page_navigation_test.mjs`: **105 checks, 0 failures**, axe-core
  4.14.1 zero violations in light and dark; forced-colours emulation and the
  no-JavaScript/script-failure states are checked separately.
- Existing `tests/navigation_test.mjs`: **689 checks, 0 failures**;
  `tests/a11y.mjs`: 31 pages, 0 failures; existing `tests/usability.mjs` and
  `tests/phase1_search_eval.mjs` rerun before and after.
- CI on approved head `b0cad297`: all checks pass — Accessibility tests
  (including the 105-check page-navigation suite), both MCP smoke tests,
  Deploy Worker and AccessLint. After merge, main `18543da7` passed MCP smoke,
  Accessibility, Deploy Worker and Deploy to GitHub Pages.
- Detailed measurements: [usability report](usability-report.md),
  [task walkthrough](task-walkthrough.md), [manual review](manual-review.md),
  [design decisions](design-decisions.md) and [change register](change-register.md).

This is automated browser evidence and an expert desk review, not user
research. VoiceOver, NVDA, TalkBack, physical touch, real browser zoom,
real-OS high contrast and representative participant research remain untested;
[issue #173](https://github.com/mgifford/occ/issues/173) tracks that work.

## Review outcome

Mike Gifford approved the refreshed observation/comparison before merge on
2026-12-21. The proposed first shortcut is 55 px later in the closed page than
the old action row at the top of the page because the local navigation adds a
visible title and disclosure affordance; direct arrival via the home CTA puts
the navigation and first shortcut in view at 1366×768 and 390×844, but not
fully at 320×800. The complete list and contextual links are also part of the
reviewed evidence. The PR is merged and the reviewed observation is now the
active preservation baseline; no later phase is authorised.
