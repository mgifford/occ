# Phase 1A/1B usability report

Captured: 2026-12-20. Starting main: `3bfa8a8`. This is a repeatable layout
diagnostic, not a comprehension test, user study or accessibility conformance
claim. It reuses and extends `tests/usability.mjs`; the raw measurements are in
[`usability-before.json`](usability-before.json) and
[`usability-after.json`](usability-after.json).

## Method

The existing five-viewport set, semantic selectors and Chromium 159.0.8154.6
remain in use. The script was extended with selectors for the new sections and
links, environment-selectable JSON and screenshot locations, and capture of both
`index.html` and `adoption.html` at every viewport. It was run against a local
server from the dedicated worktree (port 8347; 8137 was already occupied). The
"before" run used the starting main state; the "after" run used the final build.
No selector was changed to hide a regression.

All values below are top-edge position in px, followed by the same position in
initial viewport heights. A value below 1.00 means the top edge is within the
initial viewport.

## Before → after

| Signal | 1366 × 768 | 1363 × 936 | 768 × 1024 | 390 × 844 | 320 × 800 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Home primary action | 952 (1.24) → **648 (0.84)** | 952 (1.02) → **647 (0.69)** | 789 (0.77) → **600 (0.59)** | 1079 (1.28) → **760 (0.90)** | 1223 (1.53) → **846 (1.06)** |
| Home H1 | 476 (0.62) → **382 (0.50)** | 476 (0.51) → **382 (0.41)** | 420 (0.41) → **406 (0.40)** | 562 (0.67) → **499 (0.59)** | 584 (0.73) → **522 (0.65)** |
| Home new lifelong-principle section | — → **1473 (1.92)** | — → **1472 (1.57)** | — → **1443 (1.41)** | — → **2033 (2.41)** | — → **2311 (2.89)** |
| Home new institutional starting points | — → **2078 (2.71)** | — → **2077 (2.22)** | — → **1939 (1.89)** | — → **2845 (3.37)** | — → **3263 (4.08)** |
| Home old “Search OCC” text link | 8381 (10.91) → 12505 (16.28) | 8378 (8.95) → 12500 (13.35) | 9614 (9.39) → 13324 (13.01) | 13941 (16.52) → 19915 (23.60) | 16480 (20.60) → 23539 (29.42) |
| Header Search link | 159 (0.21) → **159 (0.21)** | 159 (0.17) → **159 (0.17)** | 205 (0.20) → **205 (0.20)** | 321 (0.38) → **321 (0.38)** | 344 (0.43) → **344 (0.43)** |
| Adoption entry section | — → **679 (0.88)** | — → **679 (0.73)** | — → **702 (0.69)** | — → **921 (1.09)** | — → **1043 (1.30)** |
| Adoption “Three ways to begin” (`#starting-points`) | 2724 (3.55) → **1200 (1.56)** | 2724 (2.91) → **1200 (1.28)** | 2351 (2.30) → **1170 (1.14)** | 3001 (3.56) → **1708 (2.02)** | 3419 (4.27) → **1953 (2.44)** |
| Adoption first-step pathway | — → **2040 (2.66)** | — → **2039 (2.18)** | — → **2538 (2.48)** | — → **3509 (4.16)** | — → **4276 (5.34)** |
| Strangler Fig section (`#strangler-fig-overview`) | 7360 (9.58) → **4363 (5.68)** | 7358 (7.86) → **4362 (4.66)** | 7531 (7.35) → **5005 (4.89)** | 9666 (11.45) → **7511 (8.90)** | 11396 (14.24) → **9479 (11.85)** |
| Data-first section (`#data-first`) | 10016 (13.04) → **7196 (9.37)** | 10014 (10.70) → **7195 (7.69)** | 9783 (9.55) → **7461 (7.29)** | 12580 (14.91) → **10707 (12.69)** | 14751 (18.44) → **13201 (16.50)** |

## What moved, and what did not

- At 1366 × 768 the home primary action is now 304 px higher and fully
  within the initial viewport (648 px of 768). At 390 × 844 it is 319 px higher
  and within the viewport (760 px of 844). At 320 × 800 it remains below the
  initial viewport at 846 px; the 379 px header is the main constraint.
- Adoption `#starting-points` moved 1,524 px up at 1366 px. At every viewport it
  is now more than a third closer to the top than the Phase 0 baseline.
- The new links at the top of `adoption.html` are at 984–1045 px
  (1.28–1.36 viewports) at 1366 × 768; their destinations are at 1200 px
  (`#starting-points`, 1.56), 4363 px (`#strangler-fig-overview`, 5.68) and
  7196 px (`#data-first`, 9.37). At 390 × 844 the links are at 1361–1544 px
  (1.61–1.83) and the three destinations are at 1708, 7511 and 10707 px.
  The link is therefore genuinely early, but the detailed destinations remain
  long-scroll sections. This is a navigation aid, not a claim that the full
  guidance fits in one screen.
- The early link to `#transition` is at 984 px (1.28 viewports) on the same
  desktop viewport, while that destination is 11751 px down (15.30 viewports).
  On mobile it is at 1422 px and the destination is at 17967 px. The new
  summary tells people what lies behind the link; it does not replace the
  long existing transition section.
- The additional home text link "Explore the technical architecture" is at
  808 px (1.05 viewports) at 1366 × 768 and is visible within the initial
  viewport at 1363 × 936 and 768 × 1024 (0.86 and 0.74 viewports). It is below
  the fold at 390 × 844 (1.21) and 320 × 800 (1.50). The primary action precedes it.
- The legacy home “Search OCC” text link is now much lower because the new
  explanatory content precedes it. The header Search link is unchanged at
  159 px on desktop and 321 px on mobile and remains in the initial viewport.
  Both Pagefind and structured knowledge search remain available.
- At 1366 × 768 the document height is 13,957 px for the home page (was 9,834)
  and 39,504 px for adoption (was 34,517). All original sections remain; the
  added orientation and pathway content accounts for the longer pages.
- Every measured page at every viewport has 0 px horizontal document overflow;
  no page errors were recorded.

## Interpretation and limits

The measurements show earlier placement and larger initial-viewport presence;
they do not prove that people understand the wording, trust it, or can complete
a task faster. The 320 px and mobile viewport results remain constrained by the
unchanged 15-item, multi-line header. No comprehension or usability study with
patients, clinicians, Indigenous communities or procurement staff has been run.
This report makes no WCAG conformance claim.

## Screenshots

Full initial-viewport screenshots for both pages at all five viewports are in
[`screenshots/before/`](screenshots/before/) and
[`screenshots/after/`](screenshots/after/). File names use the page and
viewport ID; both directories contain the same 10 page/viewport pairs plus the
existing software mobile capture. The exact URLs and browser state are in the
two JSON files.
