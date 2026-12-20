# OCC site search

Status: implemented 2026-12-19. Page search uses Pagefind 1.4.0 (MIT).
The deterministic knowledge-record search is documented in
[knowledge-search.md](knowledge-search.md).

## What is searched

[`search.html`](../search.html) has one query field and two separately labelled result groups:

| Group | Index | Covers |
| --- | --- | --- |
| Pages | Pagefind bundle in `pagefind/` | Rendered `<main>` text from the generated HTML pages: headings, section anchors, body text, captions and image alternative text. At the 2026-12-19 snapshot this is 30 pages, including the 14 journey detail pages. `search.html` and `404.html` are deliberately excluded. |
| Knowledge records | [`api/search-index.json`](../api/search-index.json) | 432 structured records and their weighted fields, controlled vocabulary, spelling, acronym and plural handling, and deterministic ranking. |

The two groups are not merged and their scores are not compared. The status message gives a count
for each group. The page index does not cover JSON data files or Markdown source files that are not
served as HTML pages; the knowledge index and API remain the route to structured records and their
limitations.

Search runs in the browser against static files on the same site. It calls no external search
service or model, sets no analytics and makes no network request outside the site. The query is
stored in the page URL's `q` parameter so a search can be bookmarked or shared.

**Search is linked from the shared primary header navigation on every generated page.** On
`search.html` the link has `aria-current="page"`. The footer keeps its "Search the site" link as a
secondary entry point.

## Query behaviour

- Plain words search both indexes. Pagefind applies its own matching and ranking to Pages.
- Boolean syntax is documented for knowledge records only: `"exact phrase"`, `&` for AND, `|` for
  OR, `-term` to exclude, and stable record IDs. See [knowledge-search.md](knowledge-search.md).
- Empty results are reported; records are not added to fill a page.
- A Pagefind page result links to the page and may show up to four matching section links in a
  collapsible list. The list links to the generated heading anchors.
- The current query is replaced in the URL's `q` parameter with `history.replaceState`; it does
  not add a browser-history entry.

## Rebuild the page index

The committed `pagefind/` bundle is what GitHub Pages serves. After changing any generated page:

```zsh
python3 tools/build.py
python3 tools/build_site_search.py
```

`tools/build_site_search.py` needs Node and `npx`; the ordinary Python build and the published
site do not. It deletes the old bundle first because Pagefind leaves stale files in an existing
output directory, then runs the pinned CLI:

```zsh
npx --yes pagefind@1.4.0 --site . --output-subdir pagefind --force-language en --quiet
```

The script also writes `pagefind/source-manifest.json`, the SHA-256 of every generated HTML page
that carries `data-pagefind-body`. Commit the regenerated directory. `tools/check.py` compares the
manifest with the current generated HTML and fails when the page index was not rebuilt after a
content change.

Pagefind's compiled output is not byte-identical across operating systems: the same HTML produced
different WebAssembly and index-chunk hashes on macOS and Linux in CI on 2026-12-19. CI therefore
checks the platform-neutral source manifest plus the browser search behaviour, not a byte diff of
the bundle. Rebuild the whole bundle on one machine; do not mix files from different
generations or platforms.

## How the index is scoped

- `tools/build.py` adds `data-pagefind-body` to `<main>` on generated pages, so navigation, the
  draft bar and the footer are not indexed.
- Heading permalinks carry `data-pagefind-ignore`, so their visually hidden "Permalink to…" text is
  not indexed. Before that exclusion, every result excerpt repeated it.
- `search.html` is generated without `data-pagefind-body`; `404.html` is hand-written and also has
  none, so Pagefind skips both.
- `assets/search-ui.js` imports `../pagefind/pagefind.js` relative to the module and sets Pagefind's
  `baseUrl` to the current directory. Result links therefore work at `/search.html` locally and at
  `/occ/search.html` on GitHub Pages.
- If either index fails to load, results from the other are still shown and the status message says
  which search is unavailable.

## Why Pagefind rather than copying the other mgifford.github.io examples

The existing public sites use Lunr.js: [ACCESSIBILITY.md](https://mgifford.github.io/ACCESSIBILITY.md/)
loads a Lunr index in the browser, and
[dpg-dpi-govstack-map](https://mgifford.github.io/dpg-dpi-govstack-map/) pre-builds a serialized
Lunr index. OCC's knowledge search already shares a deterministic engine with its MCP Worker and
its search evaluation set, so replacing that would lose tested record-field behaviour. Pagefind
adds an index of the rendered pages without changing the record engine, and emits a chunked index
that is loaded only as needed rather than sending every page's text to the browser up front.

The Pagefind JavaScript, WebAssembly and CSS files in `pagefind/` are an included third-party
work under the MIT licence. The upstream licence texts are in
[`docs/licenses/pagefind-LICENSE.txt`](licenses/pagefind-LICENSE.txt) and
[`docs/licenses/pagefind-LICENSE-vscode-ripgrep.txt`](licenses/pagefind-LICENSE-vscode-ripgrep.txt);
see [`THIRD-PARTY-NOTICES.md`](../THIRD-PARTY-NOTICES.md) and the attribution register.

## Verification and limits

`tests/a11y.mjs` submits a query and checks the grouped page and knowledge results, section links,
the empty state, URL clearing, axe results in light and dark modes, and 320 CSS-pixel reflow. The
other pages keep their closed/expanded/dark axe checks. This is automated browser evidence, not a
manual screen-reader or assistive-technology test; those remain outstanding. The index records no
patient data, but it is a convenience layer, not the authoritative catalogue or a clinical source.
