# Phase 1D.1 design decisions

Date: 2026-12-21. Scope: first Adoption-page navigation pilot only. These are
design decisions for review, not a claim of user validation.

## Placement and navigation

1. **Keep the existing information order.** The new local navigation replaces
   the five-button `.actions` row at the same point in `adoption-entry`: after
   the existing introduction and terminology notes, before the note about how
   to read the detailed guidance. No paragraph or section was moved. This keeps
   the document's substantive order intact and avoids introducing automatic
   paragraph relocations in the preservation comparison.
2. **Use the nav landmark for the two visible starting points.** “Find a
   starting point” and “Follow the four-step pathway” are ordinary links in
   `ul.page-contents-primary`. They are available without opening a disclosure.
   The previous three shortcuts remain first in the expanded topic list, in
   their original wording and destination; three further task labels follow.
   There is one shortcut set, not a new row duplicating the old buttons.
3. **Use native details, not an ARIA menu.** The secondary shortcuts and the
   whole contents list sit in a native `<details><summary>More topics and all
   sections</summary>…</details>`. It is closed by default, works without
   JavaScript, and has no custom `aria-expanded`, focus trap, Escape handling,
   hover dependency or scrolling panel.
4. **Keep the local navigation short and non-sticky.** The component stays in
   normal flow. It is not a sticky sidebar, fixed height scroller, floating
   table of contents or smooth-scroll widget. No scroll listener or focus
   manipulation was added: browsers retain their normal fragment navigation,
   and the browser tests check where Tab lands afterwards.
5. **Put the visible title in the local landmark.** The accessible name is
   `On this page`; the visible `<p class="page-contents-title">` carries the
   same words. The page `<h1>` remains unique. Section `h2` headings were not
   duplicated as headings in the navigation. The 25 labels are ordinary links.
6. **Do not put `aria-expanded` on `summary` or ARIA menu roles anywhere.**
   Native disclosure state is exposed by the browser.

## One source for the complete section list

`section_navigation_items()` reads the generated top-level section IDs and
their visible `h2` text in order. `render_page_contents()` receives that list
and renders every entry exactly once in `ul.page-contents-all`.
`ADOPTION_PRIMARY_LINKS` and `ADOPTION_TOPIC_LINKS` are deliberately small
explicit label overrides for task language; the renderer also rejects any
shortcut whose ID is not among the generated major sections.

The helper is generic (`render_section_links`, `render_page_contents`,
`related_guidance`, `append_section_guidance`) rather than a copied
Adoption-only block. `tests/evidence/test_phase1d1_adoption_navigation.py`
independently parses `adoption.html` and compares the complete list with all
25 actual top-level sections in order. It does not derive expected values from
the helper.

No hard-coded section count appears in the control. The count is derived from
the list at render time.

## Responsive layout and component boundaries

The CSS is scoped to `.page-contents` and `.related-guidance`. It uses existing
`--line`, `--teal`, `--paper`, `--muted`, `--ink` and focus tokens so light,
dark and forced-colours states keep using the site's existing colours and focus
outline. The primary and topic lists use two columns from `48rem`; the complete
list remains one reading-order sequence. The details summary has a 44 px
minimum height and a visible native marker. No colour is the only state cue.

The trial deliberately does not introduce a fixed-height panel or a new small
control with its own disclosure logic.

## Contextual guidance

Three `related-guidance` asides were placed at the end of:

| Section | Aside title | Links |
| --- | --- | --- |
| `#migration-readiness` | Put readiness in context | Understand how the standards fit together → `architecture.html#standards-and-their-responsibilities`; Review migration assurance → `assurance.html#migration-assurance` |
| `#modular-acquisition-packages` | Move from requirements to capabilities and software | Understand capabilities → `building-blocks.html`; Explore candidate software → `software.html#software-filters` |
| `#an-incremental-implementation-playbook` | Connect plans with evidence and care journeys | Review evidence strength → `assurance.html#evidence-strength`; Explore patient journeys → `journeys.html` |

All six destinations and their fragment targets were checked against the
generated destination pages. They are placed far enough after the earlier
`what-to-investigate-first` link list to provide a next-step prompt without
repeating an adjacent list. The asides are labelled by their visible unique
titles with `aria-labelledby`, and each is a separate `<aside>`.

## Breadcrumb review

The current `p.crumb` is `Home / Adoption`: the Home link is a real link and
the current page is plain text. It is a compact single-level breadcrumb, not
a separate interactive menu. It was reviewed and intentionally left unchanged
in this pilot because changing it would alter the shared `head()` helper for
every page, outside the Adoption-only scope. A future site-wide change should
decide whether to wrap it in a named `<nav aria-label="Breadcrumb">` with an
ordered list while preserving the same visible text.

## Pagefind

The global search implementation, `data-pagefind-body` boundary, URLs and
Pagefind 1.4.0 build command were not changed. New-only navigation copy and
the repeated lists carry `data-pagefind-ignore`: the “On this page” title, the
disclosure summary, the three new task labels, the “All sections” label and
the complete 25-entry list. The complete list would duplicate all 25 headings
in the search index.

The five pre-existing shortcut labels are *not* ignored. Three of them were
already indexed introductory link text, and the brief explicitly says not to
unintentionally change indexing of existing introductory links. Keeping those
five labels in the index preserves that signal while the new copy and the
large duplicate list are excluded.

The Pagefind source manifest changes for `adoption.html` only and its page
count remains 30. The 12-query evaluation keeps 11/12 expected destinations in
the top eight, with the same single miss (“Avoid vendor lock-in”). One
ordering change is recorded after the navigation is added: for “Clinical data
portability”, Adoption moves from position 5 to 7 and remains in the top
eight. No search algorithm, weighting, query or configuration was changed;
this is an index-content effect disclosed for review.

## Deliberate non-changes

- No global navigation, home-page copy, catalogue, architecture, API, MCP or
  structured data changes.
- No new JavaScript, package, font, network request or runtime dependency.
- No removal or rewriting of qualifications, clinical claims or technical
  guidance.
- The exact approved observation became the active baseline only after PR #188
  merged; the approval, merge and post-merge promotion are recorded in
  [review-state.json](review-state.json).
- Phase 1D.2 and Phase 1D.3 are not started.
