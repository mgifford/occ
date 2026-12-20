# Handover: whole-site search with Pagefind

Date: 2026-12-19. Scope: whole-site page search for the static OCC site, the existing
knowledge-record search page and its browser coverage. Status: unmerged on branch
`feat/site-search`; draft PR [#161](https://github.com/mgifford/occ/pull/161).

## What changed

- [`search.html`](../../search.html) now has one query field and two separately labelled result
  groups: **Pages** (Pagefind over rendered page text) and **Knowledge records** (the existing
  deterministic lexical engine). The `?q=` URL is shared. The status region announces a count for
  each group, and says which source is unavailable if one fails.
- [`assets/search-ui.js`](../../assets/search-ui.js) runs both searches in parallel, cancels stale
  updates, and renders Pagefind page links with up to four matching section links in a collapsed
  `<details>` list. Knowledge results keep their matched-term explanations. Pagefind's `baseUrl`
  is derived from the current page directory so result links work at `/occ/` on GitHub Pages.
- [`assets/site.css`](../../assets/site.css) styles the grouped results, highlighted terms,
  collapsible section matches and forced-colors treatment. Highlight text uses a fixed dark ink on
  the theme's lime so it remains readable in light and dark modes.
- [`tools/build.py`](../../tools/build.py) adds `data-pagefind-body` to `<main>` on the 30 indexable
  pages; the search page and `404.html` are deliberately excluded. Heading permalinks carry
  `data-pagefind-ignore`, so their hidden "Permalink to…" text no longer appears in excerpts. The
  footer link now says "Search the site".
- [`tools/build_site_search.py`](../../tools/build_site_search.py) deletes the old bundle and runs the
  pinned Pagefind 1.4.0 CLI over the generated HTML. [`pagefind/`](../../pagefind/) is the committed
  generated bundle: 30 pages and about 1.1 MB, including `source-manifest.json` with the SHA-256
  of each indexed HTML page. `npx`/Node is needed only for this optional post-build step; the
  Python build and hosted site remain dependency-free.
- [`tests/a11y.mjs`](../../tests/a11y.mjs) now submits a query and checks page and record groups,
  section links, the empty state, clearing the URL query, axe in light and dark modes (with section
  details open), and 320 CSS-pixel reflow.
- [`tools/check.py`](../../tools/check.py) checks the Pagefind body markers, metadata page count
  and the source-page SHA-256 manifest. The first CI run showed that the Pagefind bundle itself
  differs by platform (its WebAssembly and index-chunk hashes differed between macOS and Linux),
  so the workflows check the platform-neutral manifest and the browser test rather than diffing
  the binary bundle.
- Added [`docs/site-search.md`](../site-search.md), licence texts under
  [`docs/licenses/`](../licenses/), and updated the third-party notices, attribution register,
  README and knowledge-search cross-reference.

No architecture decision record was added: this is an additive client-side page index. The
knowledge API, MCP contract, data sources and static hosting model are unchanged.

## Verification

- `python3 tools/build.py` → 432 knowledge documents and 5,384 relationships; no errors.
- `python3 tools/check.py` → 32 pages checked, 30 Pagefind pages indexed, all local targets resolve.
- `npm_config_cache=/tmp/npm-cache python3 tools/build_site_search.py` → Pagefind 1.4.0 indexed 30
  pages and wrote 30 source hashes. Two local builds produced identical output. Rebuilding after
  a deliberate stale file confirmed the script removes the old bundle. The first remote CI run
  found that macOS and Linux Pagefind builds differ byte-for-byte; the manifest check replaced
  the byte diff.
- In Chromium, `search.html?q=four%20freedoms` returned 2 page results and 7 knowledge records; the
  first page linked to `/` with section links such as `/#freedom-for-the-person`. The empty state,
  submission, URL clearing and a simulated `/occ/` subpath (all links prefixed correctly) passed.
- `BASE_URL=http://127.0.0.1:8137 node tests/a11y.mjs` → 31 pages, 0 failures; `site search ok ·
  pages 2 · records 7 · axe 0/0 · reflow 0px · empty true · clear true`.
- To re-run: `python3 tools/build.py`, `python3 tools/build_site_search.py`, then the knowledge,
  MCP, unit and browser checks listed in the repository README.
- Not tested: manual screen-reader use, Firefox/Safari, and a live GitHub Pages deployment after
  merge.

## Outstanding

- Draft PR #161 is open. Review the copy, the grouped result presentation and the licence wording.
- Human review is still needed for a real screen-reader pass and another browser engine.
- The live `/occ/search.html` result URLs should be confirmed once the branch deploys.
- No navigation restructure was attempted: the footer label changed, but the 14-item main
  navigation was left unchanged in line with the content-design Phase 0 observations.
- The existing knowledge-record ranking, MCP tools and API are unchanged. Page search adds page
  and section matches; it does not replace structured-field search or add synonyms to Pagefind.

## Lessons learned

The durable lessons are recorded in
[docs/lessons/2026-12.md](../lessons/2026-12.md#whole-site-search-and-generated-index-scope-2026-12-19).
In short:

- A record index is not a site search; label complementary page and record results separately.
- Scope the indexed HTML and exclude permalink screen-reader text or every excerpt repeats it.
- Set Pagefind's base URL for a project Pages subpath and test at `/occ/search.html`.
- Delete the output directory before rebuilding, and check source-page hashes in CI rather than
  byte-diffing Pagefind's platform-dependent bundle.
- Keep the standard-library build intact: make the optional index a pinned post-build step.

## Related records

- [Site search method and rebuild instructions](../site-search.md)
- [Knowledge search, relationships and API](../knowledge-search.md)
- [Third-party notices](../../THIRD-PARTY-NOTICES.md)
- [Attribution register A6](../attribution.md#a6--pagefind-whole-site-page-search)
- [December 2026 lessons](../lessons/2026-12.md)
- [Pagefind 1.4.0](https://github.com/Pagefind/pagefind/releases/tag/v1.4.0)
- Existing site examples reviewed: [ACCESSIBILITY.md search](https://mgifford.github.io/ACCESSIBILITY.md/search.html)
  and [dpg-dpi-govstack-map](https://mgifford.github.io/dpg-dpi-govstack-map/)
