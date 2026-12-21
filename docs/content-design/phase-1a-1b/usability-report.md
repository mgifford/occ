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
`index.html` and `adoption.html` at every viewport. It was run against local
servers from the dedicated worktree and a temporary starting-main checkout
(port 8347 for after, 8350 for before; 8137 was already occupied). The "before"
run used the starting main state; the "after" run used the final build. No
selector was changed to hide a regression.

All values below are the top edge in px, followed by the same position in
initial viewport heights. A value below 1.00 means the top edge is within the
initial viewport. The JSON also records `bottom_px`, `bottom_viewport_heights`,
`height_px` and `fully_within_initial_viewport`, which is true only when the
**whole** action is inside the initial viewport (`bottom_px <= viewport height`).

## Before → after

| Signal | 1366 × 768 | 1363 × 936 | 768 × 1024 | 390 × 844 | 320 × 800 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Home primary action | 952 (1.24) → **678 (0.88)** | 952 (1.02) → **678 (0.72)** | 789 (0.77) → **661 (0.65)** | 1079 (1.28) → **789 (0.93)** | 1223 (1.53) → **902 (1.13)** |
| Home H1 | 476 (0.62) → **382 (0.50)** | 476 (0.51) → **382 (0.41)** | 420 (0.41) → **406 (0.40)** | 562 (0.67) → **492 (0.58)** | 584 (0.73) → **514 (0.64)** |
| Home new lifelong-principle section | — → **1410 (1.84)** | — → **1410 (1.51)** | — → **1411 (1.38)** | — → **1929 (2.29)** | — → **2181 (2.73)** |
| Home new institutional starting points | — → **2086 (2.72)** | — → **2085 (2.23)** | — → **1977 (1.93)** | — → **2866 (3.40)** | — → **3285 (4.11)** |
| Home old “Search OCC” text link | 8381 (10.91) → 12513 (16.29) | 8378 (8.95) → 12508 (13.36) | 9614 (9.39) → 13362 (13.05) | 13941 (16.52) → 19936 (23.62) | 16480 (20.60) → 23561 (29.45) |
| Header Search link | 159 (0.21) → **159 (0.21)** | 159 (0.17) → **159 (0.17)** | 205 (0.20) → **205 (0.20)** | 321 (0.38) → **321 (0.38)** | 344 (0.43) → **344 (0.43)** |
| Adoption entry section | — → **647 (0.84)** | — → **647 (0.69)** | — → **639 (0.62)** | — → **796 (0.94)** | — → **886 (1.11)** |
| Adoption “Three ways to begin” (`#starting-points`) | 2724 (3.55) → **1242 (1.62)** | 2724 (2.91) → **1241 (1.33)** | 2351 (2.30) → **1332 (1.30)** | 3001 (3.56) → **1907 (2.26)** | 3419 (4.27) → **2183 (2.73)** |
| Adoption first-step pathway | — → **2054 (2.67)** | — → **2054 (2.19)** | — → **2673 (2.61)** | — → **3680 (4.36)** | — → **4452 (5.57)** |
| Strangler Fig section (`#strangler-fig-overview`) | 7360 (9.58) → **4377 (5.70)** | 7358 (7.86) → **4376 (4.68)** | 7531 (7.35) → **5113 (4.99)** | 9666 (11.45) → **7682 (9.10)** | 11396 (14.24) → **9791 (12.24)** |
| Data-first section (`#data-first`) | 10016 (13.04) → **7211 (9.39)** | 10014 (10.70) → **7210 (7.70)** | 9783 (9.55) → **7569 (7.39)** | 12580 (14.91) → **10878 (12.89)** | 14751 (18.44) → **13513 (16.89)** |

### Complete home primary action

The full primary-action button now fits inside the initial viewport at 1366×768,
1363×936, 768×1024 and 390×844:

| Viewport | Before: top–bottom px | After: top–bottom px | Whole action fits after? |
| --- | ---: | ---: | --- |
| 1366 × 768 | 952–1002 | 678–728 | yes (was no) |
| 1363 × 936 | 952–1002 | 678–728 | yes (was no) |
| 768 × 1024 | 789–839 | 661–711 | yes (was yes) |
| 390 × 844 | 1079–1129 | 789–839 | yes (was no) |
| 320 × 800 | 1223–1273 | 902–973 | no (was no) |

## Link position vs destination

The early adoption links are genuinely near the top, but the detailed
destinations remain long-scroll sections:

| At 1366 × 768 | Introductory link | Destination top |
| --- | ---: | ---: |
| Starting points | 1026 (1.34) | 1242 (1.62) |
| Four-step pathway | 1026 (1.34) | 2054 (2.67) |
| Transition | 1026 (1.34) | 11765 (15.32) |
| Strangler Fig | 1026 (1.34) | 4377 (5.70) |
| Data-first | 1087 (1.42) | 7211 (9.39) |

At 390 × 844 the same link tops are 1499, 1560, 1621, 1682 and 1743 px
(1.78–2.07 viewports), and their destinations are at 1907, 3680, 18139, 7682
and 10878 px. The new summary tells people what lies behind each link; it does
not replace the long existing guidance.

## What moved, and what did not

- At 1366 × 768 the home primary action moved 274 px higher; its whole 50 px
  button now fits in the initial viewport (678–728 of 768). At 390 × 844 it
  moved 290 px higher and the whole button fits (789–839 of 844).
- After the landing assessment, the home primary action's `href` is
  `adoption.html#adoption-entry`; `#starting-points` remains in place and is
  still linked from the home institutional context. The entry target itself
  begins at 647 px (0.84 viewports) on desktop and its four-step pathway link
  is visible another 379 px down.
- At 320 × 800 the home primary action moved from 1223 px to 902 px but its
  bottom is 973 px, beyond the 800 px viewport. The unchanged 379 px header is
  the main constraint. The same mobile header remains 45–47% of the initial
  viewport.
- Adoption `#starting-points` moved up 1,482 px at 1366 px. At every viewport it
  is more than a third closer to the top than the Phase 0 baseline.
- The additional home text link "Explore the technical architecture" is at 746 px
  (0.97 viewports) at 1366 × 768; its bottom is 768 px, exactly at the initial
  viewport boundary. It is fully above the fold at 1363 × 936 and 768 × 1024
  (0.80–0.82 and 0.71–0.73), but below at 390 × 844 (1.09–1.11) and 320 × 800
  (1.34–1.36). The primary action precedes it.
- The legacy home “Search OCC” text link is now much lower because the added
  explanatory content precedes it. The header Search link is unchanged at
  159 px on desktop and 321 px on mobile and remains in the initial viewport.
  Both Pagefind and structured knowledge search remain available.
- At 1366 × 768 the document height is 13,965 px for the home page (was 9,834)
  and 39,492 px for adoption (was 34,517). All original sections remain; the
  added orientation and pathway content accounts for the longer pages.
- Every measured page at every viewport has 0 px horizontal document overflow;
  no page errors were recorded.

## Interpretation and limits

The measurements show earlier placement and larger initial-viewport presence;
they do not prove that people understand the wording, trust it, or can complete
a task faster. The 320 px result remains a constraint, as does the unchanged
15-item, multi-line header. No comprehension or usability study with patients,
clinicians, Indigenous communities or procurement staff has been run. This
report makes no WCAG conformance claim.

## Screenshots

Full initial-viewport screenshots for both pages at all five viewports are in
[`screenshots/before/`](screenshots/before/) and
[`screenshots/after/`](screenshots/after/). File names use the page and
viewport ID; both directories contain the same 10 page/viewport pairs plus the
existing software mobile capture. The exact URLs and browser state are in the
two JSON files.
