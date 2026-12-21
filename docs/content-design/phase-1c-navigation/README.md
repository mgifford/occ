# Phase 1C: hierarchical global navigation

Date: 2026-12-21. Status: **implemented for maintainer review; not approved for
publication, merge or baseline promotion**. Starting main: `b917b278`.
Draft PR: [#171](https://github.com/mgifford/occ/pull/171).

This is the bounded Phase 1C navigation implementation. It replaces the flat
15-link header with four disclosure groups, one direct **Get started** link and
one always-visible **Search** link. It does not redesign the home page, change
page content, change search ranking, introduce a framework or resource
dependency, or start a later phase.

## What changed

- `tools/build.py` now has one structured `NAVIGATION` definition: group ids,
  labels, ordered children, direct links, paths and current-page/current-section
  matching all come from that source. `navigation_html()` renders the same
  semantics for desktop and mobile.
- The generated main navigation is now a nested list under the existing
  `nav[aria-label="Main navigation"]` landmark. Four group buttons have
  `aria-expanded` and `aria-controls`; the direct Get started link and the
  non-expanding Search link remain ordinary links. Group labels are shown when
  JavaScript is unavailable; JavaScript-only buttons start with `hidden`.
- `assets/navigation.js` is a 4.8 kB, dependency-free progressive enhancement.
  It adds disclosures and mobile Menu behaviour only after the controls and
  handlers are ready. Before that, or if the script fails, every destination is
  visible in the document's normal list flow.
- Desktop and mobile use the same markup. Desktop (above 1199 CSS px) shows one
  compact row: identity, the five primary choices and Search, then the existing
  colour-theme controls. At 1199 CSS px and below, a Menu button and Search stay
  visible; the hierarchy opens below the button in normal flow. The theme
  controls become visible at the end of the expanded mobile menu.
- Current page links use `aria-current="page"`; nested patient-journey pages
  keep `aria-current="true"` on **Patient journeys**. The containing group gets
  a distinct class and a screen-reader-only “current section” note, not
  page-level current semantics on its disclosure button.
- The header is neither fixed nor sticky. Mobile navigation is not a modal or
  overlay and does not lock scrolling. Dropdowns use the page's existing
  colours, a visible chevron and text weight/underline as well as colour.
- Search remains the existing Pagefind and structured-knowledge search. The
  generated search index, result URLs, anchors and ranking are unchanged.

## Information architecture

The five primary choices, in order, are **Understand OCC**, **Get started**,
**Architecture**, **Software & tools**, and **Research & evidence**, followed by
**Search**. The complete old-to-new mapping, labels and URLs are in
[`navigation-map.md`](navigation-map.md). All 15 original destinations remain:
no page, URL, anchor, record, evidence qualification or public contract was
removed or renamed.

Entry criteria for future additions are deliberately narrow:

1. the destination represents a distinct user need;
2. an actual maintained destination exists;
3. it has an appropriate canonical location;
4. it does not duplicate another entry;
5. its label is understandable without specialist knowledge;
6. existing sections cannot adequately contain it.

Do not add speculative destinations, a third global dropdown level or a new
top-level group for a single link. The existing hierarchy has room for later
case studies, regional or Indigenous governance guidance, procurement templates,
modernization patterns, implementation guidance, research methods and software
evaluation resources. This phase does not create any of those pages.

Contextual links, page-level tables of contents and breadcrumbs remain in their
current places. A future audit can consider extending them for deeper content;
this PR does not roll out a new page-level navigation system.

## Accessibility and progressive enhancement

The design follows the WAI-ARIA Authoring Practices disclosure-navigation
pattern as guidance only: native buttons, a named navigation landmark, nested
lists, genuine links, `aria-expanded`/`aria-controls`, and ordinary Tab order.
There are no `role="menu"`/`menubar` controls, positive `tabindex` values,
hover-only actions or icon-only controls.

- Desktop groups open by click, touch, Enter or Space. Opening one group closes
  the other. Escape closes an open group and returns focus to its button;
  clicking or moving focus outside closes the disclosure without leaving focus
  hidden.
- The mobile Menu describes its state (`Menu` / `Close menu`) and controls
  `primary-navigation`. It closes groups before closing. Escape moves focus
  from an open group to its button, then from the menu to the Menu button.
  Resizing across the breakpoint either preserves a visible focus target or
  moves focus to the now-visible Menu button/first control.
- Toggle focus targets are at least 44 px high. Focus-visible outlines use the
  existing theme focus colour. Forced-colours rules use system `Canvas`,
  `CanvasText`, `LinkText` and `Highlight`.
- Page structure, the skip link, focus order and all existing theme controls are
  preserved. Theme controls are hidden while the mobile menu is closed (reducing
  header height) and appear inside the expanded area, not removed.

## Preservation review — pending maintainer approval

The active approved baseline is still
`occ-preservation-2026-12-20-main-168`. It was not changed.

The new comparison is:

- observation `b4320cf458f28dd70897ef4c4ece0e7b34b1426b5dece19f31b52d6c796868b2`
- comparison `9ebd3a4c28085773ef9734c5cd8163ab6c1fe95d1725bbcd0b0c9f84bf7bf28b`
- **155 added entries, 1 modified entry, 0 removed, 0 relocated; 1 requires
  review**

The explanation is narrow. Each of the 31 sitemap pages gains five new HTML
anchor targets: the menu list and four group lists. Those are 155 additive
`anchor` entries, not removed or renamed old anchors. The one review item is
`assets/site.css` (the new navigation rules and the compact header overrides).
There are no changed page links, prose blocks, tables, records, qualifications,
citations, APIs, MCP resources or canonical URLs. The shared navigation sits
outside `<main>` and therefore is not part of indexed main content.

The new `assets/navigation.js` is not part of the preservation observation's
resource-hash model (that model hashes the linked stylesheet but not script
sources); its presence and behaviour are covered by the static and browser
tests. Pagefind's source manifest was regenerated, but page content and hashes
used for search are unchanged.

The exact artifacts are under
[`preservation-comparisons/phase-1c-navigation-2026-12-21.observation.json`](../preservation-comparisons/phase-1c-navigation-2026-12-21.observation.json),
[`.json`](../preservation-comparisons/phase-1c-navigation-2026-12-21.json) and
[`.md`](../preservation-comparisons/phase-1c-navigation-2026-12-21.md), with
[`review-state.json`](review-state.json). The change register is
[`change-register.md`](change-register.md). **No decision has been recorded and
no baseline has been promoted.**

## Usability evidence

The [usability report](usability-report.md) uses the same five viewports and
the same instrumentation for the starting main and the candidate. Main results
at 1366×768: masthead **246.7 → 73.1 px**; all content before main **284 → 111
px**; home headline **382 → 208 px**; complete primary action **678–728 →
504–554 px**. At 390×844: masthead **379 → 113.1 px** and the action moves
**789–839 → 523–573 px**. At 320×800 the whole primary action now fits:
**636–707 px** (before 902–973 px did not fit). Search is visible in the closed
mobile header at all five widths; horizontal overflow is 0 px in closed and
expanded states. These are layout diagnostics, not comprehension research.

## Verification

See the dated [handover](../../handover/2026-12-21-content-design-phase-1c-navigation.md)
for commands and results. The browser navigation suite performs 397 contract,
interaction, responsive and axe checks ([raw report](navigation-test.json)); the
accessibility suite covers 31 pages ([raw report](a11y-after.json)). The
preservation test intentionally fails on the one pending CSS review item: no
approval is recorded.

In GitHub Actions the Accessibility workflow passes the 31-page suite and the
wired 397-check navigation suite; AccessLint and the preview deployment pass.
Both MCP smoke-test jobs stop at that expected preservation-gate failure (285
tests), so their later MCP/search/planner steps remain skipped in CI; the same
checks passed locally.

## Manual review and limits

[`manual-review.md`](manual-review.md) records the completed automated/browser
checks and explicitly leaves VoiceOver, NVDA, TalkBack, physical touch devices,
200%/400% zoom and text-spacing checks unperformed. No screen-reader or
representative-user research is claimed.

## Review asked

Please review the navigation UX, the exact 155-added/1-modified comparison and
the new 4.8 kB local script. If accepted, a maintainer decision must be bound
to the observation/comparison digests above before the CSS review gate can
clear. This PR is deliberately not merged and does not promote a new baseline.
The proposed exploration boundary after this PR remains: contextual links,
breadcrumbs and page-level contents can be audited separately; no next phase is
authorised here.
