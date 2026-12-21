# Phase 1C navigation map

Date: 2026-12-21. Status: **implemented for review**.

The source is the `NAVIGATION` structure in `tools/build.py`. This is a
destination-preserving reorganisation of the global header; page titles,
canonical URLs and existing anchors are unchanged.

## Current hierarchy

| Primary choice | Destination label | URL |
| --- | --- | --- |
| Understand OCC | Vision | `index.html` |
|  | Patient journeys | `journeys.html` |
|  | Glossary | `glossary.html` |
|  | Community | `community.html` |
| Get started | Get started (direct link) | `adoption.html` |
| Architecture | Architecture overview | `architecture.html` |
|  | Building blocks | `building-blocks.html` |
|  | WHO DPI-H alignment | `who-dpi-h.html` |
| Software & tools | Software catalogue | `software.html` |
|  | Organizations | `organizations.html` |
|  | Sandbox | `sandbox.html` |
| Research & evidence | Research | `research.html` |
|  | Assurance | `assurance.html` |
|  | Gaps and opportunities | `gaps.html` |
| Search | Search (direct, always-visible link) | `search.html` |

Five top-level choices are primary navigation (four disclosure groups and the
direct Get started link); Search is the separate persistent link. All fifteen
original destinations are present in the generated navigation exactly once.

## Old flat order to new hierarchy

The previous `NAV` order was: Vision, Journeys, Adoption, Architecture, WHO
DPI-H alignment, Research, Building blocks, Software, Organizations, Sandbox,
Assurance, Gaps, Community, Glossary, Search.

| Old label | Old URL | New group/location | New link label | New URL |
| --- | --- | --- | --- | --- |
| Vision | `index.html` | Understand OCC | Vision | `index.html` |
| Journeys | `journeys.html` | Understand OCC | Patient journeys | `journeys.html` |
| Adoption | `adoption.html` | Direct | Get started | `adoption.html` |
| Architecture | `architecture.html` | Architecture | Architecture overview | `architecture.html` |
| WHO DPI-H alignment | `who-dpi-h.html` | Architecture | WHO DPI-H alignment | `who-dpi-h.html` |
| Research | `research.html` | Research & evidence | Research | `research.html` |
| Building blocks | `building-blocks.html` | Architecture | Building blocks | `building-blocks.html` |
| Software | `software.html` | Software & tools | Software catalogue | `software.html` |
| Organizations | `organizations.html` | Software & tools | Organizations | `organizations.html` |
| Sandbox | `sandbox.html` | Software & tools | Sandbox | `sandbox.html` |
| Assurance | `assurance.html` | Research & evidence | Assurance | `assurance.html` |
| Gaps | `gaps.html` | Research & evidence | Gaps and opportunities | `gaps.html` |
| Community | `community.html` | Understand OCC | Community | `community.html` |
| Glossary | `glossary.html` | Understand OCC | Glossary | `glossary.html` |
| Search | `search.html` | Direct persistent link | Search | `search.html` |

The visible labels in the old `NAV` list were sometimes shorter than page
titles. This table uses the labels actually rendered before Phase 1C; the new
labels follow the approved naming in the Phase 1C brief. No link destination
changed.

## Interaction counts

Counts below exclude the act of reading the page after it loads. A desktop
group disclosure costs one activation to open plus one activation of the
destination link; a direct top-level link costs one activation. On mobile the
Menu activation is an additional step.

| Destination | Desktop | Mobile |
| --- | ---: | ---: |
| Vision, Patient journeys, Glossary, Community | 2 | 3 |
| Get started | 1 | 2 (Menu → Get started; no group needed) |
| Architecture overview, Building blocks, WHO DPI-H alignment | 2 | 3 |
| Software catalogue, Organizations, Sandbox | 2 | 3 |
| Research, Assurance, Gaps and opportunities | 2 | 3 |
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

## Adding a future destination

Add an entry to `NAVIGATION` with a stable id, label and path (or add a child to
an existing group). Use an existing group wherever possible. Do not add an
empty group, a placeholder page, a third global dropdown level or a second
navigation implementation. Apply the six entry criteria in the
[Phase 1C report](README.md#information-architecture) before adding a link.
