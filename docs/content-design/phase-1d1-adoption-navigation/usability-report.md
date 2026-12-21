# Phase 1D.1 Adoption page-navigation usability report

Date: 2026-12-21. This is a repeatable layout diagnostic and expert desk review,
not user research, a comprehension study or a WCAG conformance claim.

## Compared states and method

- **Before, refreshed with main:** main `2c2c29af` (PR #189), served from the
  isolated checkout at `/tmp/occ-phase1d1-before`; the active baseline is
  `occ-preservation-2026-12-21-snowstorm-xroad`. The initial comparison was
  measured on `9efa24a1`; the Adoption before values below are unchanged from
  that initial run. Main's new Snowstorm/X-Road content changed another page's
  measurements, so the before files were refreshed from merged main.
- **After:** the merged Phase 1D.1 branch. Measurements were recorded from the
  merge commit `65430ae9`; the candidate identity is recorded in
  [review-state.json](review-state.json).
- Browser: Playwright Chromium 159.0.8154.6, 100% device scale and browser
  zoom, light colour scheme, JavaScript enabled, desktop UA at the five
  established viewports.
- The established `tests/usability.mjs` was run against both states with the
  same script; its adoption shortcut selector was widened to read the new
  primary list as well as the legacy actions. Historical files elsewhere were
  not overwritten.
- New pilot-specific measurements are in
  [page-navigation-metrics-before.json](page-navigation-metrics-before.json) and
  [page-navigation-metrics-after.json](page-navigation-metrics-after.json).
  `tests/page_navigation_metrics.mjs` records the actual served byte sizes and
  settles smooth scrolling before direct-arrival measurements.
- Matched screenshots and their manifests are in
  [screenshots/before](screenshots/before/manifest.json) and
  [screenshots/after](screenshots/after/manifest.json). They record the source
  commit, browser and viewport for each image.

All units are CSS pixels except viewport heights and byte sizes. `Fully in
viewport` means the complete link, including its bottom edge, is inside the
initial viewport at scroll position 0.

## Before → after, with the page at the top

| Viewport | Masthead | Main start | Page h1 top | On this page top | First primary shortcut top | Fully in viewport | Visible task choices | Expanded navigation height | Horizontal overflow | Document height |
| --- | ---: | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: |
| 1366×768 | 73.1 → 73.1 | 110.7 → 110.7 | 228.3 → 228.3 | n/a → 845.7 | 852.1 → 907.2 | no → no | 5 → 2 | n/a → 1103.1 | 0 → 0 | 38725 → 39172 |
| 1363×936 | 73.1 → 73.1 | 110.7 → 110.7 | 228.3 → 228.3 | n/a → 845.6 | 852.0 → 907.1 | yes → yes | 5 → 2 | n/a → 1103.1 | 0 → 0 | 38717 → 39164 |
| 768×1024 | 113.1 → 113.1 | 150.6 → 150.6 | 268.2 → 268.2 | n/a → 877.3 | 883.7 → 934.1 | yes → yes | 5 → 2 | n/a → 1093.8 | 0 → 0 | 42161 → 42539 |
| 390×844 | 113.1 → 113.1 | 180.8 → 180.8 | 284.0 → 284.0 | n/a → 1226.6 | 1233.0 → 1280.1 | no → no | 5 → 2 | n/a → 1510.9 | 0 → 0 | 65185 → 65546 |
| 320×800 | 113.1 → 113.1 | 202.9 → 202.9 | 306.2 → 306.2 | n/a → 1438.8 | 1445.2 → 1492.3 | no → no | 5 → 2 | n/a → 1674.0 | 0 → 0 | 79123 → 79442 |

The masthead, main start, h1 position and page h2/section order did not change.
The Adoption page is about 1.1% taller at desktop and 0.6% taller at mobile
after adding all navigation material. That is expected and is not a goal by
itself. Expanded navigation height is the height of the whole page-contents
box after opening **More topics and all sections**, including its 25-entry
complete list; it is a disclosure state, not a permanently occupied area.

The initial closed component presents two visible task links instead of five
buttons. The top of the component moves about 6 px earlier than the old action
row, but its first link is 55 px later at 1366×768 because the visible
“On this page” title and disclosure affordance now precede the links. At
1366×768 it therefore still starts just below the initial fold. The navigation
was placed at the existing shortcut position rather than before the
plain-language introduction so no existing paragraph was reordered.

## Arrival through the existing home-page link

Measured after `index.html` → **Find your institution's starting point** has
settled at `adoption.html#adoption-entry`:

| Viewport | On this page top in viewport | First shortcut top | First shortcut fully in viewport |
| --- | ---: | ---: | --- |
| 1366×768 | 419.7 | 481.2 | yes |
| 1363×936 | 419.6 | 481.1 | yes |
| 768×1024 | 466.3 | 523.1 | yes |
| 390×844 | 744.6 | 798.1 | yes |
| 320×800 | 866.8 | 920.3 | no |

For comparison, the first old shortcut after that same home link was at 426.1,
426.0, 472.7, 751.0 and 873.2 px. The direct route therefore still exposes
the two primary shortcuts early at the common desktop, laptop and mobile sizes;
the 320 px initial viewport does not fully contain them (it did not before
either).

## Interaction cost and visibility

- Before: five shortcut buttons were visible immediately; every existing
  shortcut took one activation. No complete contents list existed for the
  other 20 sections.
- After: the two primary shortcuts are visible and take one activation. Six
  topics and all 25 complete-list links are visible after opening one native
  disclosure, so they take two activations from a fresh view. The disclosure
  remains open for subsequent links during the same page visit.
- After opening the details, there are **33 visible link choices** in the
  local navigation: 2 primary + 6 topics + 25 complete list. The complete list
  includes each of the 25 major sections exactly once.
- No horizontal overflow occurred at the five widths, in closed or expanded
  states, under WCAG text spacing, 200% root text, both combined, or with
  JavaScript disabled. The forced-colours and dark emulations are recorded in
  the page-navigation report and screenshots; they are not a real OS/AT test.

## Weight and runtime dependencies

| Resource | Before | After | Difference |
| --- | ---: | ---: | ---: |
| `adoption.html` | 169,344 B | 173,281 B | +3,937 B (+2.3%) |
| `assets/site.css` | 56,620 B | 58,488 B | +1,868 B (+3.3%) |
| `assets/navigation.js` | 6,008 B | 6,008 B | unchanged |

Both states load the same two scripts (`assets/theme.js`,
`assets/navigation.js`) and one stylesheet. No new runtime dependency, external
request, font, image, tracking or JavaScript was introduced. Pagefind
regenerated its bundle after the HTML change; the page count remains 30.

## Task results and limits

[task-walkthrough.md](task-walkthrough.md) records ten expert desktop routes
from both the home page and direct arrival. **10/10 reached** their expected
section from either start, **10/10** worked without search, and all ten task
queries returned `adoption.html` in actual Pagefind results. Two possible wrong
turns are recorded for review: the visible “Assess institutional readiness”
topic is not the more specific authorization readiness section, and “Plan
procurement” is not the migration or authorization procurement section.

No participant study, time-on-task measurement, screen-reader study, physical
touch-device check or real browser zoom was performed. See
[manual-review.md](manual-review.md) and
[issue #173](https://github.com/mgifford/occ/issues/173).
