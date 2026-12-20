# Phase 0 baseline

Captured: **2026-12-19** (America/Toronto); updated for the merged-main observation
on **2026-12-20**.
Base commit: **`7dce0ce0c691e1ae302b3128c9180cc3263d55e8`**.
Work branch: **`content-design/phase-0`**.
Current main merged into the branch: through **`c871356`** (after PR #161, PR
#164, the docs-only PR #165 and PR #166).
Active approved baseline: **`occ-preservation-2026-12-20-main-166`**, superseding
the archived baselines `occ-preservation-2026-12-20` and
`occ-preservation-2026-12-19`.

The count and measurement baseline was taken on this branch's working tree, after
the small confirmed corrections listed in [confirmed-corrections.md](confirmed-corrections.md).
The base commit records the state from which the Phase 0 change set started.

## Deployment and snapshot identity

The public site is served by GitHub Pages from `main`. At capture time the most recent
successful Pages deployment was run
[`50553515553`](https://github.com/mgifford/occ/actions/runs/50553515553), for
`7dce0ce0c691e1ae302b3128c9180cc3263d55e8`, created
2026-12-19T23:25:06Z and completed 2026-12-19T23:26:06Z. The site has no separate
release tag or semantic version for the deployment; the run and commit identify it.

The public discussion-draft label is **v0.3**, dated 4 December 2026 in the site
footer. That is a document label, not a deployment timestamp or the date of the most
recent editorial review.

| Identity | Value |
| --- | --- |
| Observed live data snapshot at the Phase 0 capture | `2026-12-19` |
| Observed live data fingerprint at the Phase 0 capture | `52c341c1c167` |
| Current repository data snapshot | `2026-12-20` |
| Current local build fingerprint after the Phase 0.1 refresh | `35949868d9bd` |
| Live `api/summary.json` | `https://mgifford.github.io/occ/api/summary.json` |

At the Phase 0 capture, the live fingerprint differed because the branch contained
confirmed factual corrections to canonical data. That observation was read only to
identify the deployed state at the time. The current repository snapshot and
fingerprint above reflect the refreshed active baseline after main's PR #166.

## Environment and commands

Baseline environment: Python 3.14.5, Node.js 22.23.5 and Playwright Chromium
159.0.8154.6. The site generator itself uses the Python standard library; Playwright,
axe-core and the Pagefind rebuild path introduced on main are development tools.

### Build and reproduce

```zsh
python3 tools/build.py
python3 tools/build_site_search.py
python3 tools/content_inventory.py
```

`build.py` regenerates the HTML, API files and consolidated catalogue. The
`build_site_search.py` step is required after generated pages change; it uses the
existing Node/npx development path and pins Pagefind 1.4.0. `content_inventory.py`
derives the inventory, current observation and comparison from the generated outputs
and the public knowledge index. It does not edit canonical content or the approved
historical baseline.

The generator is deterministic: running `build.py` again should leave no tracked
generated files changed. CI enforces that with a git diff after rebuilding.

### Existing verification

```zsh
python3 tools/check.py
python3 tools/validate_catalogue.py
python3 tools/validate_schemas.py
python3 -m unittest discover -s tests/evidence -p 'test_*.py'
```

`validate_schemas.py` needs the optional `jsonschema` package. If it is unavailable,
the command reports that it skipped schema validation; use an environment with the
package before recording a full pass.

The existing browser and contract checks are:

```zsh
python3 -m http.server 8137
BASE_URL=http://127.0.0.1:8137 node tests/a11y.mjs
BASE_URL=http://127.0.0.1:8137 node tests/usability.mjs
node tests/knowledge/search_test.mjs
node tests/knowledge/discovery_test.mjs
node tests/knowledge/eval_test.mjs
node tests/knowledge/transition_planner_test.mjs
node tests/mcp/parity_test.mjs
node workers/occ-mcp/test.mjs
```

The HTTP server command is a separate long-running process. Stop it after the
browser checks. The MCP parity and worker tests use local fixtures or a stubbed
fetch; they do not deploy the Worker or call a remote workflow.

## Current counts

The [inventory JSON](content-inventory.json) is the complete machine-readable
baseline. Its counts and the public `api/knowledge.json` snapshot agree.

| Item | Current count | Canonical source or rule |
| --- | ---: | --- |
| Generated HTML files | 32 | 17 top-level indexable pages, 14 journey detail pages and `404.html` |
| Indexable HTML pages in the sitemap | 31 | `sitemap.xml`; 404 is excluded |
| Top-level indexable pages | 17 | Excludes the 404 utility page |
| Journey detail pages | 14 | `journeys/*.html`, generated from `data/journeys.json` |
| Knowledge/search documents | 433 | `api/knowledge.json`; same IDs in `api/search-index.json` |
| Typed knowledge relationships | 5,422 | `api/knowledge.json` edges |
| Building blocks | 30 | `data/blocks.json` |
| Software records | 82 | `data/software.json` |
| Requirements | 67 | `data/requirements.json` |
| Patient journeys | 16 | `data/journeys.json`; 14 have illustrated detail pages |
| Gaps | 33 | `data/gaps.json` |
| Transition patterns | 13 | `data/transitions.json` |
| Migration research questions | 12 | `data/transitions.json` |
| Organizations | 6 | `data/organizations.json` |
| Research records | 14 | `data/research.json` |
| Proposed research questions | 20 | `data/research-programme.json` |
| Working papers | 6 | 2 published; 4 not-published stubs in `data/research-programme.json` |
| Research references | 53 | `data/research-programme.json` |
| Assessment records | 5 | `data/assessments.json`; all `proposed-test`, `not-tested` |
| WHO DPI-H components | 12 | `data/who-dpi-h.json`; Draft V1.0 candidate mappings |
| WHO DPI-H goals | 7 | `data/who-dpi-h-goals.json` |
| MCP tools | 22 | `api/tools.json` and the shared contract |
| MCP resources | 20 | resource identifiers in `workers/occ-mcp/src/service.js` |

The knowledge index has 16 collections. Its collection counts and all 433 record IDs
are in [content-inventory.json](content-inventory.json). The assessment plans,
synthetic experiments and their evidence are separate records; see
[content-inventory.md](content-inventory.md#assessments-and-experiments).

## Word-count baseline

The Phase 0 method is deliberately simple and reproducible from generated HTML:
count text nodes inside `<main>` after excluding scripts, styles, SVG/MathML and
elements marked `hidden` or `aria-hidden="true"`. Include headings, lists, tables,
figure captions, labels, screen-reader-only text and closed disclosure content.
Do not count text inserted by browser JavaScript, image alt attributes or SVG
`<title>`/`<desc>` duplicates. Hyphenated and apostrophe-joined words count once.
The full definition is in `counting_method` in the inventory JSON.

| Measure | Historical observation in the brief | Phase 0 approved measurement |
| --- | ---: | ---: |
| Top-level indexable page content | About 138,907 words across 17 pages | **137,576 words across 17 pages** |
| Software catalogue page | About 48,905 words | **47,624 words** |
| All indexable pages, including journey details | Not stated | **146,024 words across 31 pages** |
| Details/disclosure text included above | Not stated | **17,862 words in `software.html`**; per-page values are in the inventory |

On 2026-12-20 the branch was merged with current main, including the whole-site
search change in PR #161 and the pending OpiCalc HMS record in PR #166. The
historical Phase 0 table above stays at its original values. The current
observation records **138,047** words on the 17 top-level pages, **146,495**
words across the 31 indexable pages, **48,074** words on `software.html`, and 128
words on `search.html` (previously 110, including the restored compatibility
target). The active baseline is `occ-preservation-2026-12-20-main-166`; earlier
baselines remain archived. The initial comparison is recorded in
[content-preservation.md](content-preservation.md#initial-comparison-with-current-main).

The historical figures are observations supplied in the Phase 0 brief, not a stored
repository assertion. They are not targets and are not used as pass/fail thresholds.
The historical counting method is not recorded, so the small differences cannot be
attributed to a specific edit. They are reported to show that the independent
recalculation was performed.

## Known limitations

- The inventory's audience, purpose, page-type, related-page and navigation fields
  are initial editorial classifications marked `review_status: pending`; they are
  not validated through content-team or user review.
- Word counts measure generated HTML text, not reading time, reading level, quality
  or user comprehension. JavaScript-created result text is not counted.
- The usability baseline is a local Chromium layout diagnostic. It is not a WCAG
  conformance test, assistive-technology review or substitute for user research.
- No manual screen-reader, keyboard-only, forced-colors, print or reflow review was
  completed by this Phase 0 work. The existing automated suite remains the source
  for its own narrower claims.
- The approved preservation baseline is a historical snapshot and normal inventory
  regeneration never writes it. Review decisions accept an exact observation;
  promoting a new baseline is a separate, explicitly approved command. Neither is a
  permanent prohibition on maintenance.
- `ACCESSIBILITY.md` and `SUSTAINABILITY.md` are still starter templates containing
  instructions and TODOs rather than a completed project statement. That is
  recorded as an editorial issue, not silently filled with invented contacts or
  measurements.
- Some long-lived `docs/roadmap.md` summary counts predate the current data (for
  example, its status paragraph describes an earlier tool/resource count). They are
  historical planning notes; the generated inventory is the current count source.

## Related records

- [Content inventory and counting method](content-inventory.md)
- [Preservation baseline](preservation-baseline.json),
  [current observation](preservation-observation.json) and
  [comparison](preservation-comparison.md)
- [Usability baseline](usability-baseline.md)
- [Phase 0.1 handover](../handover/2026-12-20-content-design-phase-0-1.md)
- [Original content-design brief decisions and handover](../handover/2026-12-19-content-design-phase-0.md)
