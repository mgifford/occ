# Phase 1C navigation change register

Date: 2026-12-21. Status: **approved by Mike Gifford on 2026-12-21 for merge
review after merging HAPI FHIR main; not merged and no baseline promotion by
this work**.

## Review state

- Active baseline after merging main: `occ-preservation-2026-12-21-hapi-fhir-exchange`
- Post-merge review-candidate observation: `bb9fbd19ae5900c28a4e7e1690a6f756a96d32961ca30ac167950b0ccd7db0f9`
- Post-merge review-candidate comparison: `91fb680bc80fb16ef4bc0e8e9fd440ba4141a47dcaf9662216eebeea0615c2d6`
- Summary: **157 added, 2 modified, 0 removed, 0 relocated; both review items accepted**
- Immutable observation/comparison:
  [`phase-1c-navigation-hapi-review-2026-12-21.observation.json`](../preservation-comparisons/phase-1c-navigation-hapi-review-2026-12-21.observation.json),
  [`.json`](../preservation-comparisons/phase-1c-navigation-hapi-review-2026-12-21.json) and
  [`.md`](../preservation-comparisons/phase-1c-navigation-hapi-review-2026-12-21.md)
- The prior approved state (`1845a073…` / `0323fb8b…`, baseline
  `occ-preservation-2026-12-20-main-168`) remains recorded in
  [`preservation-comparisons/phase-1c-navigation-0f04c7e5.decisions.json`](../preservation-comparisons/phase-1c-navigation-0f04c7e5.decisions.json)
  and [`review-state-0f04-approved.json`](review-state-0f04-approved.json).
  Merging main changed the active baseline, so that decision does not match or
  cover this comparison.
- The CaboLabs-baseline approval (`phase-1c-navigation-cabolabs-final-2026-12-21`;
  `6bf3009a…` / `9650cb07…`) is archived at
  [`preservation-comparisons/phase-1c-navigation-cabolabs-final-2026-12-21.decisions.json`](../preservation-comparisons/phase-1c-navigation-cabolabs-final-2026-12-21.decisions.json)
  and [`review-state-cabolabs-approved.json`](review-state-cabolabs-approved.json).
  It is bound to an earlier baseline and does not cover this comparison.
- The initial-draft snapshots (`b4320cf4…`, `9ebd3a4c…`) remain archived
  under `phase-1c-navigation-2026-12-21.*`; they are superseded as review
  candidates, were never approved and never changed the baseline.
- The first refined attempt (`32a05caf…`, `46cedd58…`) is superseded by this
  CI-fixed snapshot. GitHub Actions found a 19 px document overflow at 320 px
  with both text spacing and 200% root text on Linux font metrics. Wrapping now
  inherits from `body`, and the local plus CI checks are repeated. The earlier
  snapshot remains archived as `phase-1c-navigation-refined-2026-12-21.*` and
  was never approved.
- Decision file: the active
  [`preservation-review-decisions.json`](../preservation-review-decisions.json)
  contains the fresh accepted decision `phase-1c-navigation-hapi-final-2026-12-21`,
  bound to the exact observation and comparison above, in addition to main's
  `hapi-fhir-exchange-pagefind-2026-12-21` decision. The earlier decisions are
  archived separately. The baseline was not promoted by this work.

## Intentional changes

| ID | Change | Evidence | Explanation | Needs review? |
| --- | --- | --- | --- | --- |
| N-01 | 157 added anchor targets | 31 sitemap pages × 5 (`primary-navigation` and four `nav-group-*` ids), plus one `nav-related-page-note` each on `requirements.html` and `compare.html` | Stable IDs make every `aria-controls`/`aria-describedby` reference valid and unique within its page. These are additions inside the shared header, not replacements for existing content anchors. | Additions only; no decision required by the current gate |
| N-02 | `assets/site.css` modified | linked-resource hash | New scoped navigation rules, disclosure styling, 1199 px mobile breakpoint, compact header spacing, the shared `.nav-controls` row, related-page emphasis and wrapping for enlarged text. It preserves the earlier `.steps` direct-child rule and reflow guard. | **Yes — accepted by Mike Gifford, 2026-12-21, for the HAPI-baseline comparison** |
| N-03 | Shared navigation markup in all generated pages | generated HTML; `tools/build.py` `NAVIGATION`, `navigation_html()` | Replaces flat list with nested disclosure groups, one direct Get started link, one persistent Search link, a `.nav-controls` wrapper before `.nav-list`, page/section/related context data, current-section class and current-page state. Navigation is outside `<main>`; no prose, page URL, canonical metadata or main page link changed. | Covered by review of the navigation contract and the one CSS entry |
| N-04 | `assets/navigation.js` added and refined | source review + `tests/navigation_test.mjs` | Local progressive-enhancement script. It preserves focus only where a breakpoint or close would hide it, keeps unrelated Search/theme focus, and describes related-page context. No dependency, no tracking, no client-generated destination set. Without JS or on script failure all links are visible in the fallback markup. | Reviewed in source and browser tests |
| N-05 | `pagefind/source-manifest.json` regenerated | generated artifact | Index source hashes follow the generated HTML; page search content/URLs/ranking did not change because the shared header is outside indexed main content. | Generated only |
| N-06 | Navigation labels, Search order and context relationships | `NAVIGATION` in `tools/build.py`; [`terminology-review.md`](terminology-review.md); [`navigation-map.md`](navigation-map.md) | Accepted plain-language labels and rejected over-broad wording; Search is now before the list in DOM/visual/Tab order; requirements and compare gain explicit parents without new primary links. No URL, page title, anchor or technical acronym changed. | Reviewed by page-level navigation tests |
| N-07 | `pagefind/pagefind-entry.json` modified | linked-resource hash; Pagefind 1.4.0 rebuild | The index-entry language hash was regenerated after the HAPI main merge and navigation markup rebuild; the page count remains 30. | **Yes — accepted by Mike Gifford, 2026-12-21, for the HAPI-baseline comparison** |

The observation intentionally does not hash inline or external script content;
the new `assets/navigation.js` source is reviewed and exercised by the browser
suite rather than hidden from the change record.

No page, public destination, prior anchor, prose block, table, record,
qualification, source citation, license, API operation, MCP resource or search
result URL was removed. No content was moved. The home H1
**Better connected care. More choice for everyone.** and the primary action to
`adoption.html#adoption-entry` remain unchanged.

## Comparison boundary and recorded decision

The baseline is now the HAPI FHIR exchange baseline from main. The comparison
adds the same five per-page control IDs and two related page-note IDs, and
modifies the same stylesheet plus the regenerated
`pagefind/pagefind-entry.json` (30 indexed pages). I did not alter the
comparison algorithm or the review gate.

Mike Gifford reviewed the pre-merge digests at commit `0f04c7e5`, later
approved the CaboLabs-baseline comparison, and approved this HAPI-baseline
comparison as `phase-1c-navigation-hapi-final-2026-12-21`. The fresh decision
clears the review gate for both accepted items. This PR is not merged and no
baseline has been promoted by this work.

## Navigation contract

All 15 original destinations remain available in a single source:
[`tools/build.py`](../../../tools/build.py) `NAVIGATION`; their old-to-new mapping
is in [`navigation-map.md`](navigation-map.md). Current-page state is
`aria-current="page"` only when the link's URL is the actual page. Nested
journey detail pages retain `aria-current="true"` on Patient journeys.
`requirements.html` and `compare.html` are related, not current destinations:
their parent links have `data-nav-relation="related"` and an aria description,
with no `aria-current`. Group buttons do not receive page-level current
semantics. The current group has a distinct class and a screen-reader-only
current-section marker.

The generated section landmarks, page titles, canonical links, footer links,
skip link and main content were not changed. The new navigation is outside
`<main>` and is not indexed as main content.
