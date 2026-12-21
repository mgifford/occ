# Phase 1C: hierarchical global navigation

Date: 2026-12-21. Status: **approved by Mike Gifford on 2026-12-21 for merge
review at commit 0f04c7e5**; merge is currently blocked by a conflicting
updated main, not merged, and the active preservation baseline was not promoted.
Starting main: `b917b278`.
PR: [#171](https://github.com/mgifford/occ/pull/171) (no longer draft; approval
recorded, but GitHub reports merge conflict after main advanced).
Implementation commit: `b05d262effe819eca8c5c14e09a9f5407adc0a55`.
Approval record: [`preservation-review-decisions.json`](../preservation-review-decisions.json),
decision id `phase-1c-navigation-refined-final-2026-12-21`.

This is the approved review state. It supersedes the initial draft state but
does not supersede the approved baseline. Its additional work is limited to the
review findings: mobile control order, focus management, terminology, explicit
page relationships and stronger regression evidence.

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
- `assets/navigation.js` is a 6.0 kB, dependency-free progressive enhancement.
  It adds disclosures and mobile Menu behaviour only after the controls and
  handlers are ready. Before that, or if the script fails, every destination is
  visible in the document's normal list flow.
- Desktop and mobile use the same markup. Desktop (above 1199 CSS px) shows one
  compact row in DOM, visual and Tab order: identity, Search, the five primary
  choices and the existing colour-theme controls. At 1199 CSS px and below, a
  `.nav-controls` row keeps Menu and Search together above the expandable
  hierarchy even when Menu or a group is open. The hierarchy is in normal flow
  and the theme controls appear at the end of the expanded mobile menu.
- Current page links use `aria-current="page"`; nested patient-journey pages
  keep `aria-current="true"` on **Patient journeys**. The containing group gets
  a distinct class and a screen-reader-only “current section” note, not
  page-level current semantics on its disclosure button.
- The header is neither fixed nor sticky. Mobile navigation is not a modal or
  overlay and does not lock scrolling. Dropdowns use the page's existing
  colours, a visible chevron and text weight/underline as well as colour.
- The reviewed labels are applied in one place: `NAVIGATION` in
  `tools/build.py`. The six accepted/rejected recommendations and their
  destination-page evidence are in
  [`terminology-review.md`](terminology-review.md). Page H1s, URLs, anchors and
  acronyms in substantive technical documentation were not changed.
- `NAVIGATION` also contains explicit `section_prefixes` and `related_pages`
  relationships. The generated nav records its context as
  `data-nav-context="page|section|related"` (plus group/parent when relevant).
  The mapping is documented in
  [`navigation-map.md`](navigation-map.md#explicit-page-relationship-model).
- Search remains the existing Pagefind and structured-knowledge search. The
  generated search index, result URLs, anchors and ranking are unchanged.

## Information architecture

The five primary choices, in order, are **Understand OCC**, **Get started**,
**Architecture**, **Software & tools**, and **Research & evidence**. Search is
independent and now sits before those choices in DOM, visual and keyboard order
so that it can share the mobile control row; the five primary choices keep
their order. The complete old-to-new mapping, labels and URLs are in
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

The 31 sitemap pages now all have an explicit context: 15 exact destinations,
14 journey detail pages in the **Patient journeys** current section, and two
related pages: `requirements.html` under Architecture → Building blocks and
`compare.html` under Architecture → Architecture overview. Related pages do not
get a fabricated `aria-current="page"`; their parent link carries
`data-nav-relation="related"` and an accessible description. No primary
navigation item was added for them.

## Accessibility and progressive enhancement

The design follows the WAI-ARIA Authoring Practices disclosure-navigation
pattern as guidance only: native buttons, a named navigation landmark, nested
lists, genuine links, `aria-expanded`/`aria-controls`, and ordinary Tab order.
There are no `role="menu"`/`menubar` controls, positive `tabindex` values,
hover-only actions or icon-only controls.

- Desktop groups open by click, touch, Enter or Space. Opening one group closes
  the other. Escape closes an open group; if focus was inside that group it
  returns to the button, otherwise focus on an unrelated control is not moved.
  Clicking or moving focus outside closes the disclosure without leaving focus
  hidden.
- The mobile Menu describes its state (`Menu` / `Close menu`) and controls
  `primary-navigation`. It closes groups before closing. If focus is in the
  content that the menu close hides, focus returns to the visible Menu button;
  focus on the still-visible Search or another visible element is not stolen.
- Resizing across the breakpoint preserves a focus target that remains visible.
  If the focused top-level control or theme control would be hidden in the
  compact layout, the menu opens and keeps it visible; a focused submenu link
  opens with its group. When the mobile Menu button itself is hidden on widening,
  focus moves to the first visible disclosure. Search keeps focus across both
  directions because it remains visible.
- Toggle focus targets are at least 44 px high. Focus-visible outlines use the
  existing theme focus colour. Forced-colours rules use system `Canvas`,
  `CanvasText`, `LinkText` and `Highlight`.
- Page structure, the skip link, focus order and all existing theme controls are
  preserved. Theme controls are hidden while the mobile menu is closed (reducing
  header height) and appear inside the expanded area, not removed.

## Preservation review — approved for merge review

The active approved baseline is still
`occ-preservation-2026-12-20-main-168`. It was not changed.

Mike Gifford approved this exact comparison on 2026-12-21, as reviewed at
commit `0f04c7e51acd331edacf460e01af35cb6fc37c18`, and accepted the 157
additive anchors and the `assets/site.css` modification. The decision is
recorded in
[`preservation-review-decisions.json`](../preservation-review-decisions.json)
with id `phase-1c-navigation-refined-final-2026-12-21`. The baseline has not
been promoted.

The new comparison is:

- observation `1845a073a62b709be6c3b4d810ff0ab73d766dccccc3b965c52d7e58bedb384d`
- comparison `0323fb8b75d863bdf408d52d3b12a57e5769bfe869c406bc68710a119b459593`
- **157 added entries, 1 modified entry, 0 removed, 0 relocated; 1 requires
  review**

The explanation is narrow. Each of the 31 sitemap pages gains five new HTML
anchor targets: the menu list and four group lists. Those are 155 additive
`anchor` entries, not removed or renamed old anchors. Two related pages add one
`nav-related-page-note` description target each, making 157 in total. The one
review item is `assets/site.css` (the new navigation rules, the compact header
overrides, and wrapping for enlarged text). The previous unresolved snapshot
`b4320cf4…` and `9ebd3a4c…` is retained as the initial-draft record; it was
never an approval and is not the current review candidate. A first refined
attempt (`32a05caf…`, `46cedd58…`) was also superseded after CI exposed a
GitHub Actions Linux font-width overflow at 320 px in the combined text-stress
state. That attempt's observation and comparison remain archived; the
body-inherited wrapping rule fixed the finding and produced the candidate
digests above.
There are no changed page links, prose blocks, tables, records, qualifications,
citations, APIs, MCP resources or canonical URLs. The shared navigation sits
outside `<main>` and therefore is not part of indexed main content.

The new `assets/navigation.js` is not part of the preservation observation's
resource-hash model (that model hashes the linked stylesheet but not script
sources); its presence and behaviour are covered by the static and browser
tests. Pagefind's source manifest was regenerated, but page content and hashes
used for search are unchanged.

The exact artifacts are under
[`preservation-comparisons/phase-1c-navigation-refined-final-2026-12-21.observation.json`](../preservation-comparisons/phase-1c-navigation-refined-final-2026-12-21.observation.json),
[`.json`](../preservation-comparisons/phase-1c-navigation-refined-final-2026-12-21.json) and
[`.md`](../preservation-comparisons/phase-1c-navigation-refined-final-2026-12-21.md), with
[`review-state.json`](review-state.json). The change register is
[`change-register.md`](change-register.md). The decision is recorded; no
baseline has been promoted.

## Usability evidence

The [usability report](usability-report.md) uses the same five viewports and
the same instrumentation for the starting main and the candidate. Main results
at 1366×768: masthead **246.7 → 73.1 px**; all content before main **284 → 111
px**; home headline **382 → 208 px**; complete primary action **678–728 →
504–554 px**. At 390×844: masthead **379 → 113.1 px** and the action moves
**789–839 → 523–573 px**. At 320×800 the whole primary action now fits:
**636–707 px** (before 902–973 px did not fit). Search is visible in the closed
mobile header at all five widths; horizontal overflow is 0 px in closed and
expanded states. At 320, 390 and 768 px Search remains above the expanded
navigation and on the Menu control row in the closed, Menu-open and group-open
states. Automated 200% root-text, WCAG text-spacing and combined checks also
show 0 px horizontal overflow and keep the control row; these are proxies, not
real browser-zoom testing. These are layout diagnostics, not comprehension
research.

## Verification

See the dated [handover](../../handover/2026-12-21-content-design-phase-1c-navigation.md)
for commands and results. The browser navigation suite performs 689 contract,
interaction, keyboard/resize/text-stress/responsive and axe checks
([raw report](navigation-test.json)); the
accessibility suite covers 31 pages ([raw report](a11y-after.json)). The
evidence suite passes all **287 tests**; the recorded decision clears the
preservation gate for the approved observation and comparison.

At approval head `744fb609`, the push-triggered `MCP smoke test` passed its full
job, including the previously skipped MCP, knowledge search, transition
planner, software discovery, evaluation and shim steps. The pull_request
workflows did not run for that head: main advanced to `1a04c2e7` (PR #172,
assessment programme and a new baseline) after the approved commit. GitHub
reports the PR `CONFLICTING`, with conflicts in the content-design README and
the preservation/Pagefind records. Resolving those conflicts by replacing the
approved observation would need a fresh maintainer decision; this approval
does not cover that new state.

## Manual review and limits

[`manual-review.md`](manual-review.md) records the completed automated/browser
checks, including actual Tab-order walks, every disclosure group, the
1198–1201 breakpoint edge, enlarged text and text-spacing injection, repeated
no-JavaScript/script-failure paths and the /occ/ base path. It explicitly
separates partially completed checks and leaves VoiceOver, NVDA, TalkBack,
physical touch and real 200%/400% browser zoom unperformed. No screen-reader or
representative-user research is claimed. No additional manual accessibility
testing was performed for this approval; the outstanding checks are tracked in
[issue #173](https://github.com/mgifford/occ/issues/173).

## Review outcome

Mike Gifford accepted the navigation UX, the exact 157-added/1-modified
comparison and the refined 6.0 kB local script at the digests above. The
approval is recorded and the PR is returned for final merge review; it is not
merged and does not promote a new baseline. Merge is currently blocked by the
updated-main conflict described above; resolving that conflict must not silently
replace the approved observation. The proposed exploration boundary after this
PR remains: contextual links, breadcrumbs and page-level contents can be
audited separately; no next phase is authorised here.
