# Adoption page section inventory at the Phase 1D.1 starting point

Date: 2026-12-21. Source: `adoption.html` generated from main
`9efa24a1e65a7fe66a2f4ef30241c2369b06859a`, with active baseline
`occ-preservation-2026-12-21-opencr-registry` and baseline observation
`ca55ecbdd157469caec8309733d1e6cf5980301b960f57b0af250e84a286403b`.
The starting comparison is empty.

This is the inventory at the pilot's starting point. Main later advanced to
`2c2c29af` (PR #189) and promoted `occ-preservation-2026-12-21-snowstorm-xroad`;
the merged branch's refreshed review target and hashes are recorded in
[review-state.json](review-state.json) and the
[refreshed comparison](../preservation-comparisons/phase-1d1-adoption-navigation-snowstorm-review-2026-12-21.md).

The machine-readable source of this inventory is
[section-inventory.json](section-inventory.json). It records every heading
(level, text, explicit ID when present, owning section), every main-content
anchor ID, every main-content link, the baseline state and the Pagefind facts.

## Major section anchors

The 25 top-level sections in actual document order, with the visible `h2`
labels. The `id` lives on the `<section>`; the generated `h2` elements do not
have separate IDs. All 25 IDs below existed before the pilot and were retained.

| # | Existing section ID | Existing h2 label |
| ---: | --- | --- |
| 1 | `adoption-entry` | Find a useful place to begin |
| 2 | `starting-points` | Three ways to begin |
| 3 | `first-step-pathway` | A practical first-step pathway |
| 4 | `strangler-fig-overview` | Keep what works, and replace only what needs to change |
| 5 | `data-first` | Data-first modernization: another entry point |
| 6 | `illustrative-starting-point` | What a first increment could look like |
| 7 | `what-to-investigate-first` | What should our organization investigate first? |
| 8 | `transition` | A practical transition alongside existing systems |
| 9 | `transition-principles` | Transition principles |
| 10 | `terminology-adoption-pathways` | Terminology adoption pathways |
| 11 | `five-programme-pathways` | Five programme pathways |
| 12 | `pattern-library` | Transition pattern library |
| 13 | `migration-readiness` | Migration readiness is an institutional capability |
| 14 | `authorization-readiness` | Institutional readiness for patient-centred authorization |
| 15 | `migration-assets` | Reusable migration assets as shared infrastructure |
| 16 | `dhcf` | Institutional stewardship and the Digital Health Commons Forum |
| 17 | `organize-before-selecting-software` | Organize before selecting software |
| 18 | `modular-acquisition-packages` | Modular acquisition packages |
| 19 | `migration-procurement` | Migration procurement packages |
| 20 | `authorization-procurement` | Procurement requirements for patient-centred authorization |
| 21 | `an-incremental-implementation-playbook` | An incremental implementation playbook |
| 22 | `clinical-leadership-and-the-national-strategy` | Clinical leadership and the national strategy |
| 23 | `require-patient-experience-evidence` | Require patient experience evidence |
| 24 | `supplier-stewardship-require-continuing-evidence` | Supplier stewardship: require continuing evidence |
| 25 | `further-procurement-resources` | Further procurement resources |

The starting page has 353 headings: 1 `h1`, 25 `h2`, 67 `h3` and 260 `h4`.
The `h3` headings have 67 generated IDs; the highest-level `h2` anchor is the
parent section ID listed above. Main content has 106 distinct anchor IDs and no
duplicate ID. There are 309 links in main content: 111 fragment-only, 167 other
local and 31 external; the full link list is in the JSON.

## Existing introductory shortcuts

| Label | Destination |
| --- | --- |
| Find a starting point | `#starting-points` |
| Follow the four-step pathway | `#first-step-pathway` |
| See an incremental transition | `#transition` |
| Explore the Strangler Fig approach | `#strangler-fig-overview` |
| Explore data-first modernization | `#data-first` |

These five labels and destinations remain. The pilot moves them into the
`On this page` navigation rather than displaying both the old button row and a
second copy. The first two stay visible; the other three are in the expanded
topic section.

## Existing heading examples and full identifiers

The `h3` generated IDs are stable, e.g. `extend-your-existing-ehr`,
`application-first-migration`, `data-first-modernization`,
`why-it-can-increase-choice`, `limitations` and `cautions`. The JSON contains
all 67 heading IDs and text. The pilot introduces no change to those IDs and
adds no headings to the page. Newly introduced IDs are only the local
navigation and guidance labels (`adoption-contents`,
`readiness-related-guidance`, `procurement-related-guidance`,
`playbook-related-guidance`).

## Current Pagefind configuration

- `tools/build_site_search.py` runs `npx --yes pagefind@1.4.0 --site ROOT
  --output-subdir pagefind --force-language en --quiet`.
- The generated `<main>` carries `data-pagefind-body` on 30 indexable pages
  (`31` sitemap pages minus the non-indexable page).
- Existing heading permalinks and the existing navigation chrome are outside
  the indexed main content or have `data-pagefind-ignore`.
- After the pilot, the repeated complete contents list and the contextual
  asides are ignored. The reused shortcut text (including the previous
  introductory link labels) is not ignored, preserving its existing indexing.
