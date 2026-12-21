# Phase 1C navigation map

Date: 2026-12-21. Status: **implemented for review**.

The source is the `NAVIGATION` structure in `tools/build.py`. This is a
destination-preserving reorganisation of the global header; page titles,
canonical URLs and existing anchors are unchanged.

## Current hierarchy

| Primary choice | Destination label | URL |
| --- | --- | --- |
| Understand OCC | What is OCC? | `index.html` |
|  | Patient journeys | `journeys.html` |
|  | Glossary | `glossary.html` |
|  | Community | `community.html` |
| Get started | Get started (direct link) | `adoption.html` |
| Architecture | Architecture overview | `architecture.html` |
|  | Building blocks | `building-blocks.html` |
|  | WHO health infrastructure alignment | `who-dpi-h.html` |
| Software & tools | Software catalogue | `software.html` |
|  | Software organizations | `organizations.html` |
|  | Explore scenarios | `sandbox.html` |
| Research & evidence | Research questions and evidence | `research.html` |
|  | Assurance and evidence | `assurance.html` |
|  | Gaps and opportunities | `gaps.html` |
| Search | Search (direct, always-visible link) | `search.html` |

Five top-level choices are primary navigation (four disclosure groups and the
direct Get started link); Search is the separate persistent link. All fifteen
original destinations are present in the generated navigation exactly once.

Search is now rendered in the `.nav-controls` row before the expandable
`.nav-list`. That DOM order is also the visual and keyboard order: on a wide
screen it reads identity → Search → the five primary choices; on a narrow
screen it reads identity → Menu + Search → expanded navigation. Search therefore
never appears below the opened navigation content.

## Old flat order to new hierarchy

The previous `NAV` order was: Vision, Journeys, Adoption, Architecture, WHO
DPI-H alignment, Research, Building blocks, Software, Organizations, Sandbox,
Assurance, Gaps, Community, Glossary, Search.

| Old label | Old URL | New group/location | New link label | New URL |
| --- | --- | --- | --- | --- |
| Vision | `index.html` | Understand OCC | What is OCC? | `index.html` |
| Journeys | `journeys.html` | Understand OCC | Patient journeys | `journeys.html` |
| Adoption | `adoption.html` | Direct | Get started | `adoption.html` |
| Architecture | `architecture.html` | Architecture | Architecture overview | `architecture.html` |
| WHO DPI-H alignment | `who-dpi-h.html` | Architecture | WHO health infrastructure alignment | `who-dpi-h.html` |
| Research | `research.html` | Research & evidence | Research questions and evidence | `research.html` |
| Building blocks | `building-blocks.html` | Architecture | Building blocks | `building-blocks.html` |
| Software | `software.html` | Software & tools | Software catalogue | `software.html` |
| Organizations | `organizations.html` | Software & tools | Software organizations | `organizations.html` |
| Sandbox | `sandbox.html` | Software & tools | Explore scenarios | `sandbox.html` |
| Assurance | `assurance.html` | Research & evidence | Assurance and evidence | `assurance.html` |
| Gaps | `gaps.html` | Research & evidence | Gaps and opportunities | `gaps.html` |
| Community | `community.html` | Understand OCC | Community | `community.html` |
| Glossary | `glossary.html` | Understand OCC | Glossary | `glossary.html` |
| Search | `search.html` | Direct persistent link | Search | `search.html` |

The visible labels in the old `NAV` list were sometimes shorter than page
titles. This table uses the labels actually rendered before Phase 1C. The
accepted and rejected wording recommendations, and the reasons for choosing the
labels above, are recorded in
[`terminology-review.md`](terminology-review.md). No link destination changed.

## Interaction counts

Counts below exclude the act of reading the page after it loads. A desktop
group disclosure costs one activation to open plus one activation of the
destination link; a direct top-level link costs one activation. On mobile the
Menu activation is an additional step.

| Destination | Desktop | Mobile |
| --- | ---: | ---: |
| What is OCC?, Patient journeys, Glossary, Community | 2 | 3 |
| Get started | 1 | 2 (Menu → Get started; no group needed) |
| Architecture overview, Building blocks, WHO health infrastructure alignment | 2 | 3 |
| Software catalogue, Software organizations, Explore scenarios | 2 | 3 |
| Research questions and evidence, Assurance and evidence, Gaps and opportunities | 2 | 3 |
| Search | 1 | 1 (visible while Menu is closed) |

The previous flat navigation reached every destination in one activation but
exposed fifteen choices at once and wrapped to multiple rows. The new structure
keeps all destinations within one group disclosure; it does not hide any
destination in a second-level dropdown.

## State and URL handling

- Current page: `aria-current="page"` on exactly one link for the pages in the
  global navigation; pages not represented in it have no page-level current
  attribute.
- Current section: on a journey detail page, `Patient journeys` keeps
  `aria-current="true"` and its `Understand OCC` group receives the
  `nav-group--current` class plus a screen-reader-only “current section” note.
  Disclosure buttons do not use `aria-current`.
- Nested journey pages receive `../` prefixes from the existing `base` handling
  in `page()`. No root-relative URLs were added.
- The site logo and name still point to the home page. Search still points to
  `search.html` and has `aria-current="page"` there.

## Explicit page relationship model

The canonical `NAVIGATION` data also carries a relationship for every one of the
31 sitemap pages. The generated nav exposes the result on its `data-nav-context`
attribute (`page`, `section`, or `related`) and, where applicable,
`data-nav-group` and `data-nav-parent`. This is deliberately not a second
navigation menu.

| Pages | Relationship | Canonical parent | In the navigation |
| --- | --- | --- | --- |
| All 15 direct destinations | exact page | the page itself | The destination link gets `aria-current="page"`. A grouped link's `li` and its disclosure gain the current group styling. |
| The 14 files under `journeys/` | current section | Understand OCC → Patient journeys (`journeys.html`) | `Patient journeys` gets `aria-current="true"`; `Understand OCC` gets the current-group treatment and a screen-reader-only “current section” marker. No navigation link gets `aria-current="page"`. |
| `requirements.html` | related page, not a main destination | `building-blocks.html` (Architecture → Building blocks) | No link has `aria-current`. The Building blocks link has `data-nav-relation="related"`, an `aria-describedby` note saying this is not a main navigation destination, and its group has related/current context styling. |
| `compare.html` | related page, not a main destination | `architecture.html` (Architecture → Architecture overview) | Same related treatment, attached to Architecture overview. |

There are no other sitemap pages without a `data-nav-context` classification.
The deliberate relationships are:

- **requirements.html → Building blocks**: “Each requirement belongs to a
  building block,” and the requirements register is the register behind the
  building-block catalogue.
- **compare.html → Architecture overview**: the page compares the detailed
  illustration and simple flow-diagram views of architecture concepts; it is
  linked from the architecture sections and is a related explainer, not a
  destination that should take a primary slot.
- **journeys/* → Patient journeys**: the existing section-prefix rule catches
  all 14 journey detail pages without listing them separately.

The relationship is not a fabricated `aria-current="page"` on a link to another
page. A related page has no current navigation destination; only its parent
relationship is described. This also means a future requirements-like page can
be attached to an existing section without adding a primary-navigation item:
give its current destination a `section_prefixes` tuple if it is path-nested,
or add the exact path to that destination's `related_pages` tuple.

## Adding a future destination

Add an entry to `NAVIGATION` with a stable id, label and path (or add a child to
an existing group) only when a page needs to be a primary choice. Use an
existing group wherever possible. Do not add an empty group, a placeholder
page, a third global dropdown level or a second navigation implementation.
Apply the six entry criteria in the
[Phase 1C report](README.md#information-architecture) before adding a link.

For supporting content that should not expand the primary navigation, prefer
`section_prefixes` (a path-contained section) or `related_pages` (a
cross-path related page) on the appropriate existing destination. Record the
new path in this mapping and test that it never receives
`aria-current="page"` unless it is itself a global destination.
