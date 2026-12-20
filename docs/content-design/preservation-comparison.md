# Preservation comparison

- Baseline: `occ-preservation-2026-12-19`
- Observation: `e5c2603d6a36a3f7582ac6378abba019065466cb92b3563c0c43afa784bcb9ab`
- Baseline observation digest: `dbe4ff996625d1b4d0ceabf6e7f1be9fed37273550bc7d0332376b2c9c420b80`

This is a change report for review, not an automatic statement that the
change was approved. Removals, modifications and relocations need a
review decision; additions do not.

| Change | Count |
| --- | ---: |
| Added | 17 |
| Removed | 6 |
| Modified | 8 |
| Relocated | 0 |
| Needs review | 14 |

## By category

| Category | Added | Removed | Modified | Relocated |
| --- | ---: | ---: | ---: | ---: |
| anchor | 10 | 1 | 0 | 0 |
| contract | 0 | 0 | 1 | 0 |
| fragment-reference | 0 | 2 | 0 | 0 |
| linked-json | 1 | 0 | 0 | 0 |
| linked-resource | 1 | 0 | 2 | 0 |
| page-link | 4 | 3 | 0 | 0 |
| prose | 1 | 0 | 5 | 0 |

## Changes

- **added / linked-json** — `json-link:pagefind/pagefind-entry.json`.
- **removed / fragment-reference** — `reference:search.html -> glossary.html#mcp`.
- **removed / fragment-reference** — `reference:search.html -> glossary.html#occ`.
- **removed / anchor** — `search.html:knowledge-query`.
- **added / anchor** — `search.html:knowledge-results`.
- **added / anchor** — `search.html:knowledge-results-heading`.
- **added / anchor** — `search.html:knowledge-results-list`.
- **added / anchor** — `search.html:knowledge-results-note`.
- **added / anchor** — `search.html:page-results`.
- **added / anchor** — `search.html:page-results-heading`.
- **added / anchor** — `search.html:page-results-list`.
- **added / anchor** — `search.html:page-results-note`.
- **added / anchor** — `search.html:search-hint`.
- **added / anchor** — `search.html:site-query`.
- **modified / prose** — `search.html#__pagehead::h1#2`. Before: Search the Open Care Commons (OCC) knowledge base After: Search Open Care Commons Words: 8 → 4.
- **modified / prose** — `search.html#__pagehead::p#3`. Before: Search across the draft using the same deterministic lexical index used by the Model Context Protocol (MCP) server and public Application programming interface  After: Find pages, sections and knowledge records across the draft. Search runs in your browser: the indexes are static files, no external model is used and no patient Words: 37 → 30.
- **modified / prose** — `search.html#search::h2#0`. Before: Search After: Search the site Words: 1 → 3.
- **modified / prose** — `search.html#search::p#1`. Before: The search index covers every knowledge collection and preserves research limitations and counterevidence. After: Page search covers the text of the site. Knowledge-record search covers the structured fields, including synonyms, limitations and counterevidence, used by the  Words: 13 → 26.
- **modified / prose** — `search.html#search::p#3`. Before: Plain words are ranked. Use "exact phrase", & for AND, | for OR, or -term to exclude. Results are lexical matches, not clinical advice; empty results are report After: Both indexes are searched together, and results are grouped because they rank differently. The knowledge-record search supports "exact phrase", & for AND, | for Words: 32 → 30.
- **added / prose** — `search.html#search::p::8b299e6583b0`. After: Knowledge search index (JSON) · Knowledge API · Page search index metadata
- **added / linked-resource** — `pagefind/pagefind-entry.json`.
- **modified / linked-resource** — `assets/site.css`.
- **modified / linked-resource** — `llms.txt`.
- **modified / contract** — `assets/search-ui.js`.
- **removed / page-link** — `search.html::__pagehead::1: API -> glossary.html#api`. Before: glossary.html#api
- **removed / page-link** — `search.html::__pagehead::1: MCP -> glossary.html#mcp`. Before: glossary.html#mcp
- **removed / page-link** — `search.html::__pagehead::1: OCC -> glossary.html#occ`. Before: glossary.html#occ
- **added / page-link** — `search.html::search::1: API -> glossary.html#api`. After: glossary.html#api
- **added / page-link** — `search.html::search::1: Knowledge API -> api/summary.json`. After: api/summary.json
- **added / page-link** — `search.html::search::1: Knowledge search index (JSON) -> api/search-index.json`. After: api/search-index.json
- **added / page-link** — `search.html::search::1: Page search index metadata -> pagefind/pagefind-entry.json`. After: pagefind/pagefind-entry.json

