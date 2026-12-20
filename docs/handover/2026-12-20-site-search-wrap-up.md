# Site search wrap-up: page search and header navigation

Date: 2026-12-20. Repository: `mgifford/occ`. Status: merged and verified live.

- [PR #161](https://github.com/mgifford/occ/pull/161) — whole-site Pagefind search alongside
  knowledge-record search; merged as `e5cd3db` on 2026-12-20.
- [PR #164](https://github.com/mgifford/occ/pull/164) — Search in the primary header navigation;
  merged as `42f3395` on 2026-12-20.
- [PR #165](https://github.com/mgifford/occ/pull/165) — this post-merge close-out record.

## Current state

- `search.html` searches 30 generated pages and 432 structured knowledge records. Page results
  link to page headings; the knowledge-record engine and MCP/API are unchanged.
- **Search** is the last item in the shared primary header navigation on every generated page,
  including journey detail pages. It has `aria-current="page"` on `search.html`. The footer link
  remains as a secondary entry point.
- The committed `pagefind/` bundle is Pagefind 1.4.0. `pagefind/source-manifest.json` records the
  SHA-256 of each indexed HTML page; `tools/check.py` validates it.
- The Pages workflow completed successfully for both merge commits. The live site serves
  `/occ/search.html` and `/occ/pagefind/` (including the 30-file source manifest).

## Verification

- Local: `python3 tools/build.py`, `python3 tools/build_site_search.py` (Pagefind 1.4.0, 30 pages,
  30 source hashes), `python3 tools/check.py`, 206 evidence tests, the knowledge search,
  discovery and evaluation suites, the MCP Worker and parity suites, and
  `node tests/a11y.mjs` (31 pages, 0 failures).
- Post-merge deployment: the `pages.yml` runs for `e5cd3db` and `42f3395` both completed
  successfully.
- Live HTTP check: `https://mgifford.github.io/occ/search.html` returned 200 with the current
  header Search link; `/occ/pagefind/pagefind.js` returned 200; the live source manifest reports
  Pagefind 1.4.0 and 30 files.
- Live Chromium check with Chrome: `search.html?q=four%20freedoms` showed
  “9 results for ‘four freedoms’: 2 page results and 7 knowledge records”, the header current
  page was Search, the first page link was `/occ/`, and section links were
  `/occ/#freedom-for-the-person` and following. No page errors were recorded.
- Responsive check: 15 nav links at 1280 CSS pixels and 320 CSS pixels; Search visible, no
  horizontal overflow. The 320px header was 379px tall.
- Not tested: a manual screen-reader walkthrough or Firefox/Safari after this change. Automated
  axe and Chromium evidence is not a manual assistive-technology test.

## Outstanding

- Manual assistive-technology and cross-browser checks remain as follow-up work.
- The header now has 15 items and wraps to five navigation rows at 320 CSS pixels. A future
  navigation redesign should keep a visible header entry point for Search.
- No further code changes are pending for site search.

## Cleanup

The merged topic branches `feat/site-search` and `feat/search-navigation` were removed locally and
on `origin` after confirming their PRs were merged. The separate `content-design/phase-0`
worktree was left untouched. Local `main` was updated to `origin/main`.

## Lessons learned

The durable lessons are recorded in [December 2026 lessons](../lessons/2026-12.md):

- [Whole-site search and generated-index scope](../lessons/2026-12.md#whole-site-search-and-generated-index-scope-2026-12-19):
  a record index is not a site search; scope the indexed HTML; set the Pagefind base URL for the
  `/occ/` subpath; check a platform-neutral source manifest rather than byte-diffing Pagefind's
  platform-dependent bundle; keep the standard-library build dependency-free.
- [Site-search header navigation](../lessons/2026-12.md#site-search-header-navigation-2026-12-20):
  a footer link is not enough for discovery; add the entry point to the shared header `NAV` and
  recheck wrapping, focus and reflow.

No additional durable lesson was recorded in this close-out; it confirms the prior records and
the existing deployment-verification practice.

## Related records

- [Whole-site search handover](2026-12-19-site-search.md)
- [Header navigation handover](2026-12-20-search-navigation.md)
- [Site search method and rebuild instructions](../site-search.md)
- [Third-party notices and licence records](../../THIRD-PARTY-NOTICES.md)
- [Attribution register](../attribution.md#a6--pagefind-whole-site-page-search)
