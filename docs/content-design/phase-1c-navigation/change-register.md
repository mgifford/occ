# Phase 1C navigation change register

Date: 2026-12-21. Status: **pending maintainer review; not an approval**.

## Review state

- Active approved baseline: `occ-preservation-2026-12-20-main-168`
- Proposed observation: `b4320cf458f28dd70897ef4c4ece0e7b34b1426b5dece19f31b52d6c796868b2`
- Proposed comparison: `9ebd3a4c28085773ef9734c5cd8163ab6c1fe95d1725bbcd0b0c9f84bf7bf28b`
- Summary: **155 added, 1 modified, 0 removed, 0 relocated; 1 requires review**
- Immutable observation/comparison:
  [`phase-1c-navigation-2026-12-21.observation.json`](../preservation-comparisons/phase-1c-navigation-2026-12-21.observation.json),
  [`.json`](../preservation-comparisons/phase-1c-navigation-2026-12-21.json) and
  [`.md`](../preservation-comparisons/phase-1c-navigation-2026-12-21.md)
- Decision file: no Phase 1C decision is recorded. The baseline was not promoted.

## Intentional changes

| ID | Change | Evidence | Explanation | Needs review? |
| --- | --- | --- | --- | --- |
| N-01 | 155 added anchor targets | 31 sitemap pages × 5: `primary-navigation` and four `nav-group-*` ids | Stable IDs make every `aria-controls` reference valid and unique within its page. These are additions inside the shared header, not replacements for existing content anchors. | Additions only; no decision required by the current gate |
| N-02 | `assets/site.css` modified | linked-resource hash | New scoped navigation rules, disclosure styling, 1199 px mobile breakpoint, and compact header spacing. It preserves the earlier `.steps` direct-child rule and reflow guard. | **Yes — the one pending gate item** |
| N-03 | Shared navigation markup in all generated pages | generated HTML; `tools/build.py` `NAVIGATION`, `navigation_html()` | Replaces flat list with nested disclosure groups, one direct Get started link, one persistent Search link, current-section class and current-page state. Navigation is outside `<main>`; no prose, page URL, canonical metadata or main page link changed. | Covered by review of the navigation contract and the one CSS entry |
| N-04 | `assets/navigation.js` added | source review + `tests/navigation_test.mjs` | Small local progressive-enhancement script. No dependency, no tracking, no client-generated destination set. Without JS or on script failure all links are visible in the fallback markup. | Reviewed in source and browser tests |
| N-05 | `pagefind/source-manifest.json` regenerated | generated artifact | Index source hashes follow the generated HTML; page search content/URLs/ranking did not change because the shared header is outside indexed main content. | Generated only |

The observation intentionally does not hash inline or external script content;
the new `assets/navigation.js` source is reviewed and exercised by the browser
suite rather than hidden from the change record.

No page, public destination, prior anchor, prose block, table, record,
qualification, source citation, license, API operation, MCP resource or search
result URL was removed. No content was moved. The home H1
**Better connected care. More choice for everyone.** and the primary action to
`adoption.html#adoption-entry` remain unchanged.

## Comparison boundary and decision requested

The baseline is the approved Phase 1A/1B close-out state, not an assumed old
baseline. The comparison adds only the five per-page control IDs and modifies
the stylesheet. I did not alter the comparison algorithm or the review gate.

A fully identified maintainer decision bound to the observation and comparison
digests above is required before any change to the baseline. This PR is a draft
and does not merge or promote it. If the state is accepted, a separate explicit
baseline approval may follow using the documented workflow; no such approval
has been written.

## Navigation contract

All 15 original destinations remain available in a single source:
[`tools/build.py`](../../../tools/build.py) `NAVIGATION`; their old-to-new mapping
is in [`navigation-map.md`](navigation-map.md). Current-page state is
`aria-current="page"` on the actual page; nested journey detail pages retain
`aria-current="true"` on Patient journeys. Group buttons do not receive
page-level current semantics. The current group has a distinct class and a
screen-reader-only current-section marker.

The generated section landmarks, page titles, canonical links, footer links,
skip link and main content were not changed. The new navigation is outside
`<main>` and is not indexed as main content.
