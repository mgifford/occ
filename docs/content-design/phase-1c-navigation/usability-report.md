# Phase 1C navigation usability report

Date: 2026-12-21. Starting main: `b917b278`. This is a repeatable layout
diagnostic and desk walkthrough, not a comprehension test, user study or WCAG
conformance claim. The raw measurements are
[`usability-before.json`](usability-before.json) and
[`usability-after.json`](usability-after.json).

## Method

The five established viewports and the existing `tests/usability.mjs` were used
unchanged in size: 1366×768, 1363×936, 768×1024, 390×844 and 320×800. The
before state was served from a separate checkout at `b917b278` on port 8361;
the candidate was served from the Phase 1C worktree on port 8360. The same
updated script and Chromium 159.0.8154.6 ran against both. Historical Phase
0/1A/1B usability files were not overwritten.

The script now records the masthead height, the absolute top of `<main>`
(including the draft notice before it), the home headline and primary action,
Search position, visible top-level choices, visible and total destination
links, navigation rows, horizontal overflow, and closed/expanded navigation
state. It opens the first desktop group, or the mobile Menu and first group, for
the expanded measurement. It does not count a display-hidden link as visible.
The refinement also records whether Search is visible, above the open list, and
on the same vertical centre as the Menu button. The navigation suite covers all
three narrow widths under WCAG text spacing, 200% root text size and both
combined, plus the 1198/1199/1200/1201 breakpoint edges.

All values below are pixels unless stated. `fully within` means the complete
primary button, including its bottom edge, fits in the initial viewport.

## Before → after

| Viewport | Masthead | Content before main | Home headline | Complete primary action | Search top | Rows |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1366×768 | 246.7 → **73.1** | 284 → **111** | 382 → **208** | 678–728 → **504–554**, fully within → fully within | 159 → **52** | 2 → **1** |
| 1363×936 | 246.7 → **73.1** | 284 → **111** | 382 → **208** | 678–728 → **504–554**, fully within → fully within | 159 → **52** | 2 → **1** |
| 768×1024 | 292.9 → **113.1** | 330 → **151** | 406 → **226** | 661–711 → **481–531**, fully within → fully within | 205 → **94** | 3 → **1** |
| 390×844 | 379 → **113.1** | 447 → **181** | 492 → **226** | 789–839 → **523–573**, fully within → fully within | 321 → **125** | 5 → **1** |
| 320×800 | 379 → **113.1** | 469 → **203** | 514 → **249** | 902–973 → **636–707**, not within → **fully within** | 344 → **147** | 5 → **1** |

The proposed targets are met: desktop masthead is about 73 px (target ≤170);
closed mobile masthead is 113 px (target ≤200); Search is visible without
expanding at every width; the complete home action fits at all five widths; and
horizontal overflow is 0 px in every measured closed state. The 320 px win is
not achieved by shrinking text or hiding content: the same type scale and all
destinations remain.

## Visible choices and available destinations

| Viewport | Visible primary choices before → after | Visible destination links before → after | Total destinations | Search visible before → after |
| --- | ---: | ---: | ---: | --- |
| 1366×768 | 15 → **5** | 15 → **2** (Search, Get started; closed groups) | 15 → 15 | yes → **yes** |
| 1363×936 | 15 → **5** | 15 → **2** | 15 → 15 | yes → **yes** |
| 768×1024 | 15 → **0** (Menu closed) | 15 → **1** (Search) | 15 → 15 | yes → **yes** |
| 390×844 | 15 → **0** (Menu closed) | 15 → **1** (Search) | 15 → 15 | yes → **yes** |
| 320×800 | 15 → **0** (Menu closed) | 15 → **1** (Search) | 15 → 15 | yes → **yes** |

After opening mobile Menu without expanding a group, five primary choices are
visible and the visible destination-link count is two (Search and Get started,
in DOM/visual order). Search is in a `.nav-controls` row with Menu, above the
list; opening any group does not move it below that list. At 768, 390 and 320
widths its top edge stays 94.4, 124.6 and 146.8 px respectively in the
closed, Menu-open and group-open measured states.
After opening one group, it is six for the first group (four children plus
Get started and Search). The remaining destinations are available through their
own one group disclosure. Expanded navigation has 0 px horizontal overflow and
0 px submenu viewport overflow at all five widths.

## Expert desk task walkthrough

These were deterministic walks through the generated navigation and visible
page links from the home page. They did not use site search. This is an expert
desk check, not timed usability testing or user research.

| User and task | Actual navigation route | Desktop interactions | Mobile interactions |
| --- | --- | ---: | ---: |
| Hospital administrator: improve an existing EHR incrementally | **Get started** → `adoption.html` → "Follow the four-step pathway" → `#first-step-pathway` | 2 | 3 |
| Health authority: shared-infrastructure architecture and local authority | **Architecture → Architecture overview** → read `#federate-authority-and-information` and `#local-adaptations-must-remain-possible` | 2 | 3 |
| Indigenous health organization: governance and sovereignty information | **Understand OCC → Community** → read "People and communities" and the CARE/OCAP sources at `#sources` | 2 | 3 |
| Technical architect: building-block specifications and standards alignment | **Architecture → Building blocks** and the same group's **WHO health infrastructure alignment** | 2 per destination | 3 per destination |
| Procurement officer: software catalogue and evidence requirements | **Software & tools → Software catalogue**; separately **Research & evidence → Assurance and evidence** | 2 per destination | 3 per destination |
| Researcher: research questions, evidence and known gaps | **Research & evidence → Research questions and evidence**, **Assurance and evidence**, or **Gaps and opportunities** | 2 per destination | 3 per destination |
| New visitor: purpose and patient journeys | **Understand OCC → What is OCC?**, then **Patient journeys** from the same group | 2 per destination | 3 per destination |
| Returning visitor: search and glossary quickly | **Search** directly; **Understand OCC → Glossary** | 1 and 2 | 1 and 3 |

All routes match the central navigation model. The global **Get started** link
points to `adoption.html` with no fragment. It does **not** point at
`adoption.html#adoption-entry`; that anchor is the target of the separate
home-page primary action **Find your institution's starting point**. Both reach
the same institutional adoption page through different entry points, and neither
title nor link target was changed.

The direct Get started link is reachable on mobile after opening Menu without
expanding another group (Menu → actual Tab goes to Search → Understand OCC →
Get started). Search is reachable without opening Menu at one interaction.

## Interpretation and limits

The masthead is materially smaller and the main content starts much earlier.
The biggest measured change is the mobile/320 px removal of repeated header
wrapping; all original destinations remain in the hierarchy. The new interaction
cost is one extra disclosure activation for grouped destinations, which is the
intended trade-off for reducing visible choice overload and improving grouping.

This does not prove that people understand the group labels or find their task
faster. No participant testing, screen-reader study, physical-device check or
real browser-zoom check was run. The automated 200% root-text test is a
text-enlargement proxy, not a substitute for 200% and 400% browser zoom. See
[`manual-review.md`](manual-review.md) for the completed/outstanding manual
checklist. The 15 original destinations remain available on every generated
main page; the navigation does not add a new page or move content.
