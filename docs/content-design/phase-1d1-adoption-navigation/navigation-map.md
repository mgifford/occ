# Phase 1D.1 Adoption page navigation map

Date: 2026-12-21. This maps navigation labels to existing Adoption section IDs.
All destinations were checked in the generated page and browser suite.

## Always-visible primary shortcuts

| Navigation label | Destination | Same as existing label? |
| --- | --- | --- |
| Find a starting point | `#starting-points` | yes |
| Follow the four-step pathway | `#first-step-pathway` | yes |

## Expanded task shortcuts

The six labels are inside `<details class="page-contents-details">`; they are
not duplicated as separate visible buttons.

| Navigation label | Destination | Origin |
| --- | --- | --- |
| See an incremental transition | `#transition` | existing Phase 1B label |
| Explore the Strangler Fig approach | `#strangler-fig-overview` | existing Phase 1B label |
| Explore data-first modernization | `#data-first` | existing Phase 1B label |
| Assess institutional readiness | `#migration-readiness` | new task aid |
| Plan procurement | `#modular-acquisition-packages` | new task aid |
| Prepare for implementation | `#an-incremental-implementation-playbook` | new task aid |

## Complete section list

`ul.page-contents-all` contains **all 25** top-level section links in document
order, exactly once. Their IDs and labels are the 25 rows in
[section-inventory.md](section-inventory.md#major-section-anchors); the
independent structural test compares that actual section sequence with the
list. There are no new section destinations, moves, renames or removed IDs.

The complete list uses the existing section ID as the fragment target. The
first entry (`Find a useful place to begin`) links to `#adoption-entry`; the
last (`Further procurement resources`) links to
`#further-procurement-resources`.

## New identifiers in this pilot

| New ID | Purpose |
| --- | --- |
| `adoption-contents` | the one local `<nav aria-label="On this page">` |
| `readiness-related-guidance` | contextual aside's visible title ID |
| `procurement-related-guidance` | contextual aside's visible title ID |
| `playbook-related-guidance` | contextual aside's visible title ID |

These are the four added anchor IDs in the preservation comparison. They do not
rename or replace any prior anchor.

## Contextual guidance

| Decision point | Aside title | Link label | Destination |
| --- | --- | --- | --- |
| `#migration-readiness` | Put readiness in context | Understand how the standards fit together | `architecture.html#standards-and-their-responsibilities` |
| `#migration-readiness` | Put readiness in context | Review migration assurance | `assurance.html#migration-assurance` |
| `#modular-acquisition-packages` | Move from requirements to capabilities and software | Understand capabilities | `building-blocks.html` |
| `#modular-acquisition-packages` | Move from requirements to capabilities and software | Explore candidate software | `software.html#software-filters` |
| `#an-incremental-implementation-playbook` | Connect plans with evidence and care journeys | Review evidence strength | `assurance.html#evidence-strength` |
| `#an-incremental-implementation-playbook` | Connect plans with evidence and care journeys | Explore patient journeys | `journeys.html` |

All six targets were validated in the existing destination pages. They add one
new fragment reference (`software.html#software-filters`); the other five
destinations were already linked from the Adoption page.

## Interaction counts (from the closed initial state)

- A primary shortcut: **1 activation** (the link is visible).
- A secondary shortcut: open the details once, then activate the link
  (**2 activations**; details remains open for further links in the same page
  visit).
- A complete-list-only section: the same **2 activations** via “More topics and
  all sections” → “All sections”.
- From the home-page “Find your institution's starting point” link, add **1
  activation** for the home-page link.

The actual routes, including all ten task walkthroughs, are recorded in
[task-walkthrough.json](task-walkthrough.json) and summarized in
[task-walkthrough.md](task-walkthrough.md).
