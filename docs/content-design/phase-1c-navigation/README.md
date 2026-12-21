# Phase 1C: hierarchical global navigation

Date: 2026-12-21. Status: **approved by Mike Gifford on 2026-12-21 for merge
review after merging main**; the earlier approval was bound to the pre-merge
baseline. The PR is not merged and this work has not promoted the active
baseline. Starting main: `b917b278`; merged main: `7bb3570b`.
PR: [#171](https://github.com/mgifford/occ/pull/171) (no longer draft; the
post-merge comparison is approved).
Implementation commit: `b05d262effe819eca8c5c14e09a9f5407adc0a55`.
Approval record: [`preservation-review-decisions.json`](../preservation-review-decisions.json),
decision id `phase-1c-navigation-cabolabs-final-2026-12-21`. The earlier
pre-merge approval is archived at
[`preservation-comparisons/phase-1c-navigation-0f04c7e5.decisions.json`](../preservation-comparisons/phase-1c-navigation-0f04c7e5.decisions.json).

This is the post-merge approved review state. The navigation implementation and the
identified navigation delta are unchanged, but merging main changed the
preservation baseline and therefore the observation/comparison digests. Mike
Gifford approved the updated comparison on 2026-12-21; the prior pre-merge
approval remains historical. The review work is limited to mobile control
order, focus management, terminology, explicit page relationships and stronger
regression evidence.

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

## Preservation review — approved for merge review after the main update

This branch includes current `main` at `7bb3570b` (PR #174). Main promoted
`occ-preservation-2026-12-21-cabolabs-lhr-results` after the assessment-programme
baseline; that CaboLabs baseline is now active. This Phase 1C work did not
promote or edit it. Earlier baselines remain archived.

The comparison against the updated baseline is:

- observation `6bf3009ad50ebc4c5aca00e786d9bcfdbfbfc76955d58574131aa78f01c6114a`
- comparison `9650cb075856b806fb35758d31e70dbf181e42c48ba4f9abc19f8e7ab33f7f16`
- **157 added entries, 2 modified entries, 0 removed, 0 relocated; both
  review items accepted**

The navigation delta is unchanged in identity from the previously reviewed
state: the same 157 additive anchors and the same `assets/site.css`
modification, with no removed or relocated content. Each of the 31 sitemap
pages gains five navigation-control IDs; two related pages add one
`nav-related-page-note` description target each. No page link, prose block,
table, record, qualification, citation, API/MCP contract or canonical URL
changed. The second review item is `llms.txt`, the one-line documentation
summary correction already accepted on main as
`cabolabs-lhr-results-doc-summary-2026-12-21`; the merged observation is
different, so that earlier digest-bound decision did not clear this combined
review on its own. The new decision below covers both review items.

Mike Gifford approved this post-merge comparison on 2026-12-21. The accepted
decision is recorded in
[`preservation-review-decisions.json`](../preservation-review-decisions.json)
as `phase-1c-navigation-cabolabs-final-2026-12-21`, bound to the observation
and comparison above; it explicitly includes the inherited `llms.txt`
correction.

He had previously approved the pre-merge comparison on 2026-12-21 as
reviewed at commit `0f04c7e5` (decision id
`phase-1c-navigation-refined-final-2026-12-21`; observation
`1845a073…`; comparison `0323fb8b…`). That decision remains recorded and is
bound to the previous baseline. It does **not** cover the updated observation
or comparison above. The prior approved review state is retained at
[`review-state-0f04-approved.json`](review-state-0f04-approved.json).

The post-merge artifacts are under
[`preservation-comparisons/phase-1c-navigation-cabolabs-review-2026-12-21.observation.json`](../preservation-comparisons/phase-1c-navigation-cabolabs-review-2026-12-21.observation.json),
[`.json`](../preservation-comparisons/phase-1c-navigation-cabolabs-review-2026-12-21.json) and
[`.md`](../preservation-comparisons/phase-1c-navigation-cabolabs-review-2026-12-21.md), with
[`review-state.json`](review-state.json) and
[`change-register.md`](change-register.md). The previous snapshots remain
archived under their dated files. **The updated comparison is approved; the
baseline has not been promoted and the PR has not been merged.**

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
evidence suite passes all **307 tests**; the fresh decision clears the
preservation gate for the updated observation and comparison.

At the conflict-resolved CaboLabs head `a0bb5faa`, the pull-request
Accessibility tests and Deploy Worker workflows pass. The push and
pull-request MCP smoke-test workflows stop only at
`test_no_unreviewed_content_changes` after **307 tests**, because the fresh
decision for the updated comparison is not yet recorded. Their later MCP,
search and planner steps therefore remain skipped. GitHub reports the PR
mergeable but its checks `UNSTABLE` for that reason.

## Manual review and limits

[`manual-review.md`](manual-review.md) records the completed automated/browser
checks, including actual Tab-order walks, every disclosure group, the
1198–1201 breakpoint edge, enlarged text and text-spacing injection, repeated
no-JavaScript/script-failure paths and the /occ/ base path. It explicitly
separates partially completed checks and leaves VoiceOver, NVDA, TalkBack,
physical touch and real 200%/400% browser zoom unperformed. No screen-reader or
representative-user research is claimed. No additional manual accessibility
testing was performed for this review update; the outstanding checks are tracked in
[issue #173](https://github.com/mgifford/occ/issues/173).

## Review status

Mike Gifford accepted the navigation UX, the refined 6.0 kB local script and
the updated post-merge comparison (157 additions and two modified linked
resources) at the digests above. The previous pre-merge acceptance is
historical; the fresh digest-bound decision is recorded. The PR is not merged
and no baseline has been promoted by this work. The proposed exploration
boundary after this PR remains: contextual links, breadcrumbs and page-level
contents can be audited separately; no next phase is authorised here.
