# Phase 1A/1B close-out

Date: 2026-12-20. Status: **complete — approved by Mike Gifford and baseline
promoted**. PR: [#169](https://github.com/mgifford/occ/pull/169).

Phase 1A and Phase 1B are implemented and published through
[PR #168](https://github.com/mgifford/occ/pull/168), merged as `6fb00e6a`.
This close-out repairs the nested-list numbering defect, repeats verification
and records the final preservation approval and baseline promotion. It does not change the header
navigation, rewrite the accepted introductory content or begin Phase 1C.

## 1. The three preservation states

| State | Observation | Comparison | Summary | Review status |
| --- | --- | --- | --- | --- |
| Archived PR #168 review snapshot | `0777a7324d396c7dc8555ff8f1de2e7b6df118feaf45f1e0ab94529cc1b35dff` | `0ef0a9571907fb197c07baee9999c745f4673f43f5ec3c442729003e2f9f2477` | 234 added, 21 modified, 10 removed, 0 relocated; 31 need review | **No decision is bound to this snapshot.** It remains the unchanged PR #168 review record; the later decision is bound to the final observation. |
| Changes introduced by this close-out | Delta from the archived observation; see [change register](change-register.md) and [delta JSON](closeout-delta.json) | 0 added, 0 removed, 6 modified, 0 relocated; 6 need review | Four `li` text blocks in `#first-step-pathway`, `assets/site.css`, generated `pagefind/pagefind-entry.json` | New changes, not covered by the archived snapshot. |
| Final approved state, promoted as `occ-preservation-2026-12-20-main-168` | `b8f95c0461903d15460ea93f0299623329a6f1d2fc8386f1c50ca97b05f14ef4` | `603744dab85062b26211195c1306b6e5dd6a59a01416b86acd485d2df6290dbf` | 234 added, 21 modified, 10 removed, 0 relocated; 31 need review | **Approved by Mike Gifford on 2026-12-20; promoted.** Immutable snapshot: [JSON](../preservation-comparisons/phase-1a-1b-closeout-2026-12-20.json), [Markdown](../preservation-comparisons/phase-1a-1b-closeout-2026-12-20.md). |

The 31 review-item identities are unchanged from the archived comparison, but
the final observation and comparison have different digests because the four
list-item hashes and the CSS/Pagefind linked-resource hashes changed.
[`review-state.json`](review-state.json) records the approval and promotion;
the approved decision is archived at
[`phase-1a-1b-closeout-2026-12-20.decisions.json`](../preservation-comparisons/phase-1a-1b-closeout-2026-12-20.decisions.json).
The active decision list was cleared after promotion, following the earlier
baseline workflow.

### Baseline history and the original main CI

At intake, the active baseline was `occ-preservation-2026-12-20-main-166`. The
PR #168 archive and its earlier Phase 0, Phase 0.1 and PR #166 comparison
artifacts are retained under
[`preservation-comparisons/`](../preservation-comparisons/) and
[`preservation-baselines/`](../preservation-baselines/). Main's merged head is
`6fb00e6a`. On inspection at that merged head, its live observation and
comparison matched the archived PR #168 snapshot exactly (both digests above).

The decision file was empty at intake. Consequently the MCP smoke-test
run on merged main (`50711893692`) stopped at
`test_no_unreviewed_content_changes`; the Accessibility, Pages deployment and
Worker deployment runs passed. No approval was added by the merge. That was an
open review record, not a content defect or an approval failure.

After this close-out was reviewed, Mike Gifford explicitly approved the final
observation and comparison. The decision was recorded and the previous baseline
was archived at
[`preservation-baselines/occ-preservation-2026-12-20-main-166.json`](../preservation-baselines/occ-preservation-2026-12-20-main-166.json).
`occ-preservation-2026-12-20-main-168` is now the active baseline; the
regenerated comparison is empty.

## 2. Nested-list repair and regression coverage

### Root cause

Base `.steps li` and `.steps li::before` rules, plus the two dark-theme
`.steps li` selectors, also matched every nested `ul.candidates li`. That gave
candidate questions step-card padding, a card background and their own
`counter(step, decimal-leading-zero)` markers. The authored `Step 1:` to
`Step 4:` labels also duplicated the decorative counter. On the live page the
first step was `01`, its four questions were `02`–`05`, and Step 2 became
`06`; the final question was numbered `28`.

### Fix

- The base counter/card rules and both dark-theme selectors now scope to
  `.steps > li`; the counter marker is `.steps > li::before`.
- The earlier `.steps { grid-template-columns: minmax(0, 1fr); }` and descendant
  `li { min-width: 0; }` reflow guard is retained (the `min-width` rule is not
  a counter rule).
- The four authored `Step 1:`–`Step 4:` prefixes were removed from
  `tools/build.py`; generated `adoption.html` changed only through the canonical
  build. Each step still uses an ordered-list `<li>`, and nested questions
  remain ordinary `<ul class="candidates">` bullets in the same reading order.
- No JavaScript or new markup was added. Other `.steps` users on
  `software.html`, `sandbox.html`, `gaps.html`, `adoption.html` and elsewhere use
  the same direct-child selector and retain their card treatment.

The before/after screenshots show the full `#first-step-pathway` section:
[desktop before](screenshots/before/first-step-pathway-desktop-light.png),
[desktop after](screenshots/after/first-step-pathway-desktop-light.png),
[mobile before](screenshots/before/first-step-pathway-mobile-light.png),
[mobile after](screenshots/after/first-step-pathway-mobile-light.png), plus
[dark desktop](screenshots/after/first-step-pathway-desktop-dark.png) and
[forced-colours/high-contrast mobile](screenshots/after/first-step-pathway-mobile-forced-colors.png).
Visual inspection at 1366×768 and 390×844 confirmed four top-level numbers
`01`–`04` and plain nested bullets. Dark and forced-colours modes retained
the numbering, reading order and contrast. This is automated/browser evidence,
not a manual screen-reader test.

The targeted `tests/phase1_closeout_test.mjs` run uses Chromium to check the
computed `counterIncrement`, `::before` content, nested-list marker and padding
in light desktop/mobile, dark desktop and forced-colours mobile contexts. The
before run failed in all four contexts on the nested counters and duplicate
labels; the after run passed all four. Its structured evidence is
[numbering-before.json](numbering-before.json) and
[numbering-after.json](numbering-after.json). The static
`tests/evidence/test_phase_1_closeout.py` also locks direct-child scoping,
absence of authored labels and four direct `<li>` children.

The repaired section is also shorter: at 1366×768 its top/bottom moved from
2054/4377 to 2054/3676 px; at 390×844 from 3680/7682 to 3680/6301 px. The
current adoption document height is 38,791 px desktop (was 39,492) and 64,391 px
mobile (was 65,771).

## 3. Usability and accessibility verification

```zsh
python3 tools/build.py
python3 tools/build_site_search.py
python3 tools/content_inventory.py
python3 tools/check.py
python3 tools/validate_catalogue.py
python3 tools/validate_schemas.py
python3 -m unittest discover -s tests/evidence -p 'test_*.py'
```

The full close-out runs the five established viewports with `tests/usability.mjs`
and records the results in [usability-before.json](usability-before.json) and
[usability-after.json](usability-after.json). The home primary action still
targets `adoption.html#adoption-entry`, and the four-step pathway is still
directly linked from the adoption introduction:

- desktop 1366×768: primary action 678–728 px, wholly in viewport; entry 647 px;
  four-step link 1026 px; pathway starts 2054 px;
- mobile 390×844: primary action 789–839 px, wholly in viewport; entry 796 px;
  link 1560 px; pathway starts 3680 px;
- 320×800: primary action 902–973 px, so its bottom remains outside the 800 px
  viewport; horizontal overflow is 0 px.

At 320 px the primary button still fails the complete-fit check, though it is
earlier than the original 1223–1273 px baseline. The header is unchanged at
246.7 px desktop / 379 px mobile and occupies 45–47% of the mobile initial
viewport. No page errors and no horizontal overflow occurred in the five
viewport runs.

`tests/a11y.mjs` passes 31 pages, zero failures, axe-core 4.14.1 zero
violations. The dark-theme and 320 px reflow scans are included. This remains
automated evidence only; no physical mobile, screen-reader, zoom or forced-colors
manual test was run.

## 4. Production verification after approval

- Site build: 433 knowledge documents, 5,422 relationships.
- Pagefind: 30 pages and 30 source hashes.
- Content inventory/observation regenerated; after the approved promotion the
  comparison is empty and the previous baseline is archived.
- Internal links: 32 pages, 30 Pagefind pages, all local targets resolve.
- Catalogue: 30 blocks, 12 WHO components, 82 software records, 5 assessments.
- Schemas: 226 records across 22 schemas.
- Evidence suite: **259 tests — all passed, 0 skipped, 0 failures.**
- MCP Worker, discovery card, local/remote parity, knowledge search, software
  discovery, knowledge evaluation, transition planner and evaluation shim all
  pass. Search evaluation remains 11/12 expected pages in the top eight; "Avoid
  vendor lock-in" remains the recorded miss.

The approval is a named maintainer decision, not an inference from a test pass.
At approval commit `b2d9b99c`, both GitHub Actions test jobs pass all 259
evidence tests and then execute the previously skipped MCP Worker,
discovery-card, parity, knowledge search, software discovery, evaluation,
transition-planner and shim steps. Accessibility, preview deployment and
AccessLint also pass. No CI step remains skipped after the decision.

## 5. Recorded approval and baseline history

On 2026-12-20, Mike Gifford explicitly approved the exact final observation and
comparison for PR #169 in the maintainer response. The accepted decision
`phase-1a-1b-closeout-2026-12-20` was recorded and archived at
[`phase-1a-1b-closeout-2026-12-20.decisions.json`](../preservation-comparisons/phase-1a-1b-closeout-2026-12-20.decisions.json).
The named approval is
[`baseline-approvals/2026-12-20-phase-1a-1b-closeout.json`](../baseline-approvals/2026-12-20-phase-1a-1b-closeout.json).
The documented `--approve-baseline` command archived
`occ-preservation-2026-12-20-main-166` and made
`occ-preservation-2026-12-20-main-168` the active validated baseline. Earlier
`occ-preservation-2026-12-19` and `occ-preservation-2026-12-20` snapshots were
not rewritten. The prior and earlier baselines remain in
`preservation-baselines/`.

## 6. Remaining limitations and proposed Phase 1C scope

Remaining limits: the unchanged 15-item navigation is still 379 px tall on
mobile; the home primary action at 320 px remains 973 px deep; adoption remains a
long entry page (38,791 px desktop, 64,391 px mobile); and comprehension still
needs human research. These limits were not addressed by this close-out.

Proposed Phase 1C is **navigation and information-architecture exploration, not
approved implementation**:

- measure and audit the 15-item header, page-level jump links and their
  keyboard, screen-reader, zoom and narrow-viewport behaviour;
- prototype and test alternative navigation or progressive-disclosure approaches
  with representative readers before any public change;
- report evidence and a go/no-go decision for a bounded follow-up, without
  removing existing anchors or rewriting substantive content.

No prototype or navigation change is included here. Issue #139 remains a
separate clinical, terminology and requirements-review workstream.

## Related records

- [Content change register](change-register.md)
- [Review state](review-state.json)
- [Closeout delta](closeout-delta.json)
- [Search evaluation](search-evaluation.json)
- [Numbering before](numbering-before.json) and [after](numbering-after.json)
- [Archived PR #168 review snapshot](../preservation-comparisons/phase-1a-1b-review-2026-12-20.md)
- [Final proposed comparison snapshot](../preservation-comparisons/phase-1a-1b-closeout-2026-12-20.md)
- [Current content-design status](../README.md), [roadmap](../implementation-roadmap.md)
