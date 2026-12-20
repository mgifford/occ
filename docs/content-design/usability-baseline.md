# Usability baseline

Captured: **2026-12-20**. This is a lightweight diagnostic, not a WCAG conformance
test, assistive-technology review, readability test or substitute for user research.
The raw measurements are in [usability-baseline.json](usability-baseline.json).
The measurements were refreshed after merging current main through `c871356`
(including whole-site search, the header Search link and the OpiCalc HMS record)
and supersede the 2026-12-19 draft values.

## Method

`tests/usability.mjs` uses the existing Playwright installation and a local Python
HTTP server. It loads six representative pages — `index.html`, `journeys.html`,
`adoption.html`, `architecture.html`, `software.html` and `search.html` — at five
viewports:

| Viewport | CSS width × height | Purpose |
| --- | ---: | --- |
| Desktop | 1366 × 768 | Common laptop display |
| Laptop | 1363 × 936 | Close equivalent to the previous audit viewport |
| Tablet | 768 × 1024 | Tablet-width layout |
| Mobile | 390 × 844 | Common mobile width |
| Reflow | 320 × 800 | Narrow reflow width |

The browser is Playwright **Chromium 159.0.8154.6**, with device scale factor 1,
100% browser zoom, light color scheme, JavaScript enabled, no touch and a desktop
user agent at the given viewport width. These are viewport emulations, not physical
devices. The site was served from `http://127.0.0.1:8137`.

Reproduce from the repository root:

```zsh
python3 -m http.server 8137
BASE_URL=http://127.0.0.1:8137 node tests/usability.mjs
```

The script uses semantic roles for task controls (for example the search box and
links) and existing stable IDs for structural landmarks such as
`#starting-points`. It uses `innerHeight` before scrolling as the viewport-height
unit. Positions are measured from the top of the document. Four review screenshots
are written to the ignored `tests/results/usability/` directory and are not
committed; the JSON is the durable evidence.

## Task positions

Values are top-edge positions divided by the initial viewport height. Lower is
closer to the top. The table is a diagnosis of the current layout, not a target.

| Signal | 1366 × 768 | 1363 × 936 | 768 × 1024 | 390 × 844 | 320 × 800 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Home first primary call to action | 1.24 | 1.02 | 0.77 | 1.28 | 1.53 |
| Home knowledge-search link | 10.91 | 8.95 | 9.39 | 16.52 | 20.60 |
| Adoption starting points | 3.55 | 2.91 | 2.30 | 3.56 | 4.27 |
| Strangler Fig guidance | 9.58 | 7.86 | 7.35 | 11.45 | 14.24 |
| Software search field | 10.80 | 8.86 | 10.40 | 9.74 | 11.50 |
| Software search-and-filter container | 10.73 | 8.80 | 10.35 | 9.68 | 11.43 |
| Knowledge search field on `search.html` | 1.07 | 0.88 | 0.84 | 1.31 | 1.52 |

The historical observations in the brief were approximately 1.05 viewport heights
for the home primary actions, 3.04 for adoption starting points, 8.05 for Strangler
Fig guidance, 8.49 for software search and 9.46 for home knowledge search. They are
indicative, not assertions; the previous counting method and exact viewport are not
recorded in the repository. The closest current viewport is 1363 × 936, where the
measurements are 1.02, 2.91, 7.86, 8.86 and 8.95 respectively. The purpose is a
repeatable current baseline, not to prove a particular difference from that audit.

The “home knowledge-search link” is the first main-content link to `search.html`
labelled “Search OCC”, not the footer link. The knowledge-search field is a separate
control on `search.html`.

At the initial viewport:

- the home calls to action are fully above the fold only at 768 × 1024; at
  1363 × 936 the first call to action is just below the fold;
- the home knowledge-search link is not in the initial viewport at any tested size;
- adoption starting points and Strangler Fig guidance are not in the initial
  viewport at any tested size;
- software search and its filter container are not in the initial viewport at any
  tested size;
- the dedicated search field is visible initially only at 1363 × 936 and
  768 × 1024.

These are observations about initial discoverability. A keyboard user or a screen
reader may reach a control by another route; automated measurement does not prove
that a control is inaccessible or that a page is nonconforming.

## Layout measurements

The six pages share the same header and primary navigation. There are **15 primary
navigation items** at every width (the extra item is the header Search link added
on main). The navigation wraps to more than one row at every tested width:

| Viewport | Header height | Navigation rows | Horizontal overflow |
| --- | ---: | ---: | ---: |
| 1366 × 768 | 246.7 px | 2 | 0 px |
| 1363 × 936 | 246.7 px | 2 | 0 px |
| 768 × 1024 | 292.9 px | 3 | 0 px |
| 390 × 844 | 379 px | 5 | 0 px |
| 320 × 800 | 379 px | 5 | 0 px |

The header occupies about 45% of the 390 × 844 initial viewport and about 47% of the
320 × 800 viewport. Header height includes the brand, wrapped primary navigation and
the visible theme controls, but not the draft bar above it. This is a notable
discoverability constraint for later review; it is not a new design decision here.

Page length and section count vary substantially:

| Page | Major sections (H2) | Scroll height at 1366 × 768 | At 390 × 844 | At 320 × 800 |
| --- | ---: | ---: | ---: | ---: |
| `index.html` | 12 | 9,834 px | 16,431 px | 19,297 px |
| `journeys.html` | 27 | 30,407 px | 38,925 px | 44,195 px |
| `adoption.html` | 21 | 34,517 px | 57,293 px | 67,150 px |
| `architecture.html` | 18 | 30,945 px | 46,029 px | 53,486 px |
| `software.html` | 5 | 137,869 px | 236,636 px | 296,853 px |
| `search.html` | 3 | 1,556 px | 2,389 px | 2,609 px |

The software length is dominated by the 82 software cards and their disclosure
content; it is why the page-height figure is much larger than the word count alone
might suggest. At 320 px the software page is about 371 viewport heights tall.

**No page had horizontal document overflow at any tested viewport.** The smallest
overflow value was 0 px by the integer measurement in the JSON. This does not by
itself establish WCAG 1.4.10 reflow conformance; the existing accessibility suite
retains its separate reflow measurements and manual review remains outstanding.

## Limits and interpretation

- Only six representative pages were measured. The 14 illustrated journey detail
  pages and all other pages are not in this usability sample.
- One browser engine was used, with JavaScript enabled. No Firefox, Safari, mobile
  browser, screen reader, forced-colors mode, print layout, zoom setting or real
  assistive-technology path is tested here.
- The measurement is static after load. It does not measure interaction, focus
  visibility, task completion, error recovery or reading difficulty.
- The previous audit's exact instrumentation is unavailable, so the historical
  numbers are context only. Do not use this report to attribute a difference to one
  design change.
- No usability or accessibility conformance claim follows from the zero overflow
  value or any other number in this file.

The existing `tests/a11y.mjs` suite remains the automated accessibility check. The
[manual assurance plan](../assurance/manual-review-plan.md) describes the human
review that is still needed. This usability diagnostic adds a repeatable record of
the current information hierarchy and scroll distances for later comparison.

## Related records

- [Baseline](baseline.md)
- [Content inventory](content-inventory.md)
- [Initial user needs](user-needs.md)
