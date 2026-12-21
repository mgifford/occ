# Phase 1D.1 Adoption navigation change register

Date: 2026-12-21. Initial starting main:
`9efa24a1e65a7fe66a2f4ef30241c2369b06859a` (PR #187); refreshed after
merging main `2c2c29af` (PR #189).
Status: **complete — reviewed, merged as `18543da7` in PR #188, and the reviewed
observation promoted as the active baseline.**

## Preservation state

- Approved review baseline: `occ-preservation-2026-12-21-snowstorm-xroad`
- Promoted active baseline: `occ-preservation-2026-12-21-phase-1d1-adoption-navigation`
- Baseline observation:
  `48726cdf58ab0e0ee45e0b9be4a9d1cbe0708811cfedf724bc6b3b5118edaa91`
- Candidate observation:
  `dfd87b8fd28ec628d74905cc3fdb64e697274339ddb8edc001de2a5443f7c652`
- Candidate comparison:
  `4d2c77694c63e296c2fed4d5ec177512cc28635fd11c9d7ac057615848b167a9`
- Summary: **79 added, 7 modified, 0 removed, 0 relocated; 7 review items accepted**
- Immutable candidate snapshot:
  [`phase-1d1-adoption-navigation-snowstorm-review-2026-12-21.json`](../preservation-comparisons/phase-1d1-adoption-navigation-snowstorm-review-2026-12-21.json),
  [`.md`](../preservation-comparisons/phase-1d1-adoption-navigation-snowstorm-review-2026-12-21.md) and
  [observation](../preservation-comparisons/phase-1d1-adoption-navigation-snowstorm-review-2026-12-21.observation.json)
- Earlier snapshot, now superseded: the initial OpenCR-baseline comparison
  (`bca584886c9d88d75cf99a475f46d9aaaac2fecb7891cb71d55e1af46486cb24` /
  `c56e5b944ce8eb48efe09e47059ee4ccdbe0935fc910099c4a4d8039c4862a5c`) is
  retained for history but is not an approval candidate.
- Decision record: **accepted** — `phase-1d1-adoption-navigation-snowstorm-final-2026-12-21`
  archived at
  [`preservation-comparisons/phase-1d1-adoption-navigation-2026-12-21.decisions.json`](../preservation-comparisons/phase-1d1-adoption-navigation-2026-12-21.decisions.json),
  explicitly approved by Mike Gifford on 2026-12-21 for this exact observation
  and comparison. It accepted all seven review items. The active decision list
  is empty after promotion.
- Baseline promotion: **complete** after PR #188 merged as `18543da7`; see
  [`baseline-approvals/2026-12-21-phase-1d1-adoption-navigation.json`](../baseline-approvals/2026-12-21-phase-1d1-adoption-navigation.json).
  The promoted observation and comparison are empty. The previous Snowstorm/X-Road
  baseline is archived under `preservation-baselines/`.

## Intentional changes

| ID | Change | Evidence | What is needed / why | Review state |
| --- | --- | --- | --- | --- |
| A-01 | New local `nav.page-contents#adoption-contents` in `adoption-entry`, after the existing intro and terminology notes | generated `adoption.html`; browser suite | One named local landmark; separate from global `Main navigation`; native disclosure; no JavaScript | Reviewed and accepted |
| A-02 | Two always-visible primary links: Find a starting point → `#starting-points`; Follow the four-step pathway → `#first-step-pathway` | `ADOPTION_PRIMARY_LINKS` in `tools/build.py` | Reuses existing Phase 1B labels and destinations; no second shortcut row | Links are added page-link entries; reviewed and accepted |
| A-03 | Six topic links inside native closed `details`: the three remaining Phase 1B shortcuts plus three new task aids (readiness, procurement, implementation) | `ADOPTION_TOPIC_LINKS`; `tests/page_navigation_test.mjs` | Helper only; old three labels/destinations retained. New labels are navigation aids, not renamed headings. | New links are added page-link entries; reviewed and accepted |
| A-04 | Complete 25-link contents list derived from generated section IDs and h2 text | `section_navigation_items()`, `render_page_contents()`; independent structural test | Every top-level section exactly once in document order; no second heading list; no hard-coded count; all targets resolve once | 25 added page links; reviewed and accepted |
| A-05 | New generic helpers `section_navigation_items`, `render_section_links`, `render_page_contents`, `related_guidance`, `append_section_guidance` | `tools/build.py` | Reusable across pages; only Adoption calls them in this pilot; fails on unknown shortcut target or duplicate section ids | New page text only; reviewed and accepted |
| A-06 | Three `related-guidance` asides with six verified links at readiness, modular procurement and implementation playbook | `design-decisions.md`; `tests/evidence/test_phase1d1_adoption_navigation.py` | Small contextual next steps; six existing destinations, one new fragment reference (`software.html#software-filters`) | Six added page links; reviewed and accepted |
| A-07 | New IDs `adoption-contents`, `readiness-related-guidance`, `procurement-related-guidance`, `playbook-related-guidance` | comparison anchor additions | Needed for the local landmark and unique aside labels; no existing ID renamed or removed | Four added anchors; reviewed and accepted |
| A-08 | Scoped `.page-contents` and `.related-guidance` CSS | `assets/site.css` appended block | Tokens, responsive 48rem two-column shortcut layout, 44 px summary target, native marker, focus styles inherited, forced-colours border rules | **1 linked-resource modification — reviewed and accepted** |
| A-09 | Pagefind 1.4.0 rebuild | `tools/build_site_search.py`; `pagefind/pagefind-entry.json`; source manifest | HTML changed; 30 pages remain. Only `adoption.html` source hash changed. New-only title/summary/new labels, the field label, complete list and guidance asides use `data-pagefind-ignore`; the five reused shortcut labels remain indexable. 12-query eval: 11/12 both, one ordering shift (Adoption 5→7 for “Clinical data portability”) | **1 linked-resource modification — reviewed and accepted** |
| A-10 | Test and workflow additions: `tests/page_navigation_test.mjs`, `tests/page_navigation_metrics.mjs`, `tests/page_navigation_screenshots.mjs`, `tests/page_navigation_walkthrough.mjs`, evidence tests, `a11y.yml` step | files in this PR | Reproducible automated browser, structural, layout, screenshot and task evidence; no production dependency | Review/test files only |
| A-11 | Review evidence directory and handover/lesson | this directory; `docs/handover/2026-12-21-content-design-phase-1d1-adoption-navigation.md`; `docs/lessons/content-design-phase-1d1.md` | Durable review package and close-out; pilot only; merged and baseline promoted | Documentation only |

## What explains the 7 "modified" entries

No paragraph, section, anchor, record ID, contract, URL or qualification was
removed or relocated. The 7 review items are:

1–5. **Five text-block kind changes.** The five original shortcut labels remain
verbatim, in their original relative order, and still target the same hrefs.
They were direct link text in the old `.actions` `<div>`, and are now link text
inside `<li>` elements in the new navigation. The content-preservation block
collector classifies those blocks as `li` instead of `text`, so its sequence
matcher reports five `modified` prose slots at
`adoption.html#adoption-entry::text#4` through `#8`. These are not word edits:
the page-link comparison has **no removed page-link** and only added entries.
The labels remain visible to users and screen readers.
6. **`assets/site.css`** is modified by the disclosed new scoped rules.
7. **`pagefind/pagefind-entry.json`** is modified by the index rebuild (its
   language hash changed; page count remains 30). Only `adoption.html` changed
   in `pagefind/source-manifest.json`.

## Actual additions

- **4 anchors:** `adoption-contents` plus the three guidance-title IDs.
- **1 new fragment reference:** `software.html#software-filters`.
- **34 page links:** 25 entries in the complete list, 3 new task shortcuts
  (`#migration-readiness`, `#modular-acquisition-packages`,
  `#an-incremental-implementation-playbook`) and the 6 contextual links.
  The five original shortcut page links remain present and are not counted as
  removed or added.
- **40 prose blocks:** visible title, summary, labels and the six contextual
  link labels, plus the 25 complete-list labels which are new text blocks in
  `adoption-entry` (they repeat headings' words but not their heading blocks).
- **No removed or relocated content**, no removed or duplicated anchor target,
  and no change in any record ID, API/MCP contract or other page’s generated
  content.

## Content boundaries kept

- No change to H1, intro paragraphs, definition/qualification text, section
  sequence, source citations, data, canonical URLs, structured records,
  `api/*.json`, MCP contracts, `data/*.json` or the global navigation.
- No new runtime dependency or JavaScript; links work without JavaScript.
- The page-head breadcrumb was reviewed and intentionally left unchanged. The
  shared helper and the rationale are recorded in
  [design-decisions.md](design-decisions.md#breadcrumb-review).
- The reviewed observation was promoted only after PR #188 merged as
  `18543da7`; no later phase work was started.
