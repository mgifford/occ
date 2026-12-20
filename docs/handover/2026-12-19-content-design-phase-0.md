# Handover: content-design Phase 0 baseline

Date: 2026-12-19. Scope: Open Care Commons content-design preparation. Status: **in
review, not merged or deployed**. Branch: `content-design/phase-0`.
PR: [#160](https://github.com/mgifford/occ/pull/160), draft.

## What changed

### New dedicated workstream

Added [`docs/content-design/README.md`](../content-design/README.md) and 11 linked
workstream documents:

- [baseline](../content-design/baseline.md) — date, base commit, deployment identity,
  data snapshot/fingerprint, commands, counts, word-count method and limits;
- [content inventory](../content-design/content-inventory.md) — all 32 HTML files,
  all 16 knowledge collections/432 records and eight experiment records;
- [initial user needs](../content-design/user-needs.md) — six provisional audiences,
  explicitly not completed user research;
- [usability baseline](../content-design/usability-baseline.md) — six pages at five
  viewports with task positions and layout evidence;
- [editorial issues](../content-design/editorial-issues.md) — terminology,
  licensing, evidence visibility, date and attribution findings;
- [content preservation](../content-design/content-preservation.md) — manifest
  coverage, regression checks and approved-change process;
- [canonical ownership](../content-design/canonical-ownership.md) — preferred homes
  and current appearances for 15 topics;
- [content lifecycle](../content-design/content-lifecycle.md) — what existing
  record fields support and the smallest proposals for later;
- [modernization workstream](../content-design/modernization-workstream.md) —
  existing Strangler Fig/data-first material and five future case-study briefs;
- [implementation roadmap](../content-design/implementation-roadmap.md) — prioritized
  work with dependencies, acceptance evidence and a review gate;
- [confirmed corrections](../content-design/confirmed-corrections.md) — the small
  factual changes kept separate from baseline work.

Added three derived data artefacts:

- [`content-inventory.json`](../content-design/content-inventory.json) — 32 page
  records, 16 structured collections, 432 record summaries and eight experiment
  summaries;
- the Phase 0 preservation manifest (now retained at
  [`preservation-baselines/phase-0-2026-12-19-manifest-v1.json`](../content-design/preservation-baselines/phase-0-2026-12-19-manifest-v1.json)) —
  pages, URLs, fragments, record/search IDs, relationship edges, qualifications,
  public JSON/API operations and MCP resources/tools;
- [`usability-baseline.json`](../content-design/usability-baseline.json) — 30
  page/viewport measurements.

These are generated snapshots, not new canonical content databases.

### Reproducible tooling and checks

- Added [`tools/content_inventory.py`](../../tools/content_inventory.py), a
  standard-library generator that reads generated HTML, the knowledge index and
  public interfaces. It defines the word-count method and the preservation surface.
- Added [`tests/evidence/test_content_preservation.py`](../../tests/evidence/test_content_preservation.py),
  with 13 checks for removed pages, broken existing deep links, canonical URL
  changes, removed record/search IDs, orphaned records, removed relationships,
  weakened evidence statuses/limitations, removed public JSON/API operations,
  removed MCP resources/tools and SMART terminology separation.
- Added [`tests/usability.mjs`](../../tests/usability.mjs), which reuses the existing
  Playwright installation and writes the reproducible usability JSON. It does not
  alter the site's dependency surface.
- Extended `tools/validate_catalogue.py` so G14 must match the set and count of all
  unknown-license software records.
- Updated the [documentation map](../README.md), [root README](../../README.md) and
  [lessons index](../lessons/README.md) with links to the workstream.

### Confirmed factual corrections

These were regenerated from canonical sources; no generated HTML was hand-edited.
See [confirmed-corrections.md](../content-design/confirmed-corrections.md) for the
full before/after and evidence.

- G14 now names and lists all **16** unknown-license records, not seven. The
  [license backlog](../software/licence-backlog.md), roadmap and `llms.txt` count
  were reconciled. No license was assigned.
- WHO SMART Guidelines now has a separate glossary sense and uses the WHO expansion
  “Standards-based, Machine-readable, Adaptive, Requirements-based and Testable”.
  The SMART on FHIR entry and `glossary.html#smart` anchor are retained. The
  generator now refuses to apply generic SMART expansion before “Guidelines”.
- The Sandbox page now reflects the executed, bounded 2026-12-15 openEHR-on-SQL
  DuckDB experiment and its limits.
- One openEHR governance assessment now acknowledges the separate synthetic
  authorization-continuity experiment without presenting it as openEHR access-control
  or interoperability evidence.
- Two `docs/data-format.md` statements that called the assessment collection empty
  were corrected to five proposed, not-tested plans.

### Deliberate omissions

- No content was deleted or relocated.
- No public URL, anchor, record ID or evidence qualification was removed.
- No brand, navigation, framework, schema or visual design was changed.
- No new ADR is needed because no OCC architectural decision changed. The
  openEHR/FHIR/authorization boundary and evidence model remain as recorded.
- No new tracking, analytics or remote runtime dependency was added.
- No manual accessibility, clinical or user-research claim was created.

## Verification

Run on 2026-12-19 after the final build, from the repository root. The existing
default `python3` did not have `jsonschema`; schema validation was run with the
existing local environment that has it (`local/venv/bin/python`).

| Check | Result |
| --- | --- |
| `python3 tools/build.py` run twice, then `python3 tools/content_inventory.py` and the usability rerun | Generated HTML, API, inventory, manifest and usability JSON hashes were identical across the repeat. Knowledge index: 432 documents, 5,384 relationships, 0 orphaned references. |
| `python3 tools/check.py` | Passed: 32 generated pages, 30 unique capabilities, 33 linked gaps, illustrations and 27 SVG assets; all local targets resolve. |
| `python3 tools/validate_catalogue.py` | Passed: 30 blocks (14 GovStack), 12 WHO components, 81 software records, 5 assessments; G14 count/list guard passes. |
| `local/venv/bin/python tools/validate_schemas.py` | Passed: 225 records across 22 schemas. The default `python3` environment has no `jsonschema`; no dependency was added to the site or repository runtime. |
| `python3 -m unittest discover -s tests/evidence -p 'test_*.py'` | **219 tests passed** (206 prior tests plus 13 preservation tests). |
| `BASE_URL=http://127.0.0.1:8137 node tests/a11y.mjs` | 31 pages, 0 failures; axe 4.14.1 reported 0 violations in closed/expanded/dark states, reflow/skip/focus checks passed, software catalogue 81/81 health panels. This is automated evidence, not conformance. |
| `BASE_URL=http://127.0.0.1:8137 node tests/usability.mjs` | 30 page/viewport measurements completed with no page errors and 0 px horizontal overflow; six pages at five viewports. |
| `node tests/knowledge/search_test.mjs` | 18 cases, 6 baselines, 6 boolean and 2 negative queries passed. |
| `node tests/knowledge/discovery_test.mjs` | Passed: 81 cards, 18 controls, 6 organizations. |
| `node tests/knowledge/eval_test.mjs` | Passed: 25 health, 17 governance and 10 research cases; 14 research records carry limits; collection status consistent. |
| `node tests/knowledge/transition_planner_test.mjs` | Passed: 8 example patterns, 24 rules; browser output matches the published plan. |
| `node tests/mcp/parity_test.mjs` | Passed: 22 tools, 20 resources, 56 tool calls, 8 check groups; local stdio and Worker responses identical. |
| `node workers/occ-mcp/test.mjs` | Passed: 22 tools, technical/search/related/API checks. |

The local server was already running on port 8137 for the browser suites. Local
verification did not dispatch remote workflows. Opening draft PR #160 triggered the
normal pull-request CI: Accessibility tests, the test checks and the existing
Deploy Worker workflow. That workflow uploaded a preview Worker version (version
`62d2f4e5-4235-44ec-a7aa-3e2d6fef51ec`); it did not deploy to production. No merge
or public-site deployment occurred. Reading the existing Pages run and live
`api/summary.json` was read-only and is recorded in
[baseline.md](../content-design/baseline.md#deployment-and-snapshot-identity).

## Outstanding

- **Human review required:** the six audience needs and page ownership/type metadata
  are provisional. Do not turn them into validated findings or a brief for a
  redesign.
- **First decision:** choose the next bounded phase from the
  [implementation roadmap](../content-design/implementation-roadmap.md#first-decision-after-review).
  Phase 1 has not been initiated.
- **Accessibility and sustainability statements:** `ACCESSIBILITY.md` and
  `SUSTAINABILITY.md` are incomplete starter templates. A named owner with manual
  evidence is needed; do not invent a conformance status, contacts or measurements.
- **Evidence visibility:** the newer migration, ITS-SQL and ANC evidence is unevenly
  reflected in public entry points; ANC has no generated-page route at all. Any
  later summary must keep synthetic, preflight, formal assessment and clinical
  validation separate.
- **Terminology and duplication:** the broader plain-language changes and the
  Community Health naming decision are deferred. The ownership map proposes a
  process, not a bulk rewrite.
- **Lifecycle:** optional reviewer/scope/due and deprecation fields need a named
  owner and a real workflow before schema changes; no field or name was invented.
- **Manual accessibility review remains outstanding.** The automated suite passed,
  but it cannot establish screen-reader, keyboard-only, forced-colors, print or
  natural-language usability.
- Do not merge or deploy this change without the maintainer's approval.

## Lessons learned

The durable record is
[`docs/lessons/content-design-phase-0.md`](../lessons/content-design-phase-0.md).
The main lessons are:

- Measure a reproducible baseline before restructuring; record the counting method
  with the number, because word counts are not quality targets.
- Preserve page, fragment, record, search, relationship and qualification identities
  together, and make the baseline renewable by a reviewed change rather than an
  immutable prohibition on maintenance.
- Fix the vocabulary or generator at the source, not three generated pages.
- Derive a register's count/references from its canonical data and validate that
  relationship so it cannot silently go stale.
- Evidence that exists in a demo or handover is not discoverable evidence on the
  public site; record that gap before writing any promotional summary.
- A usability diagnostic is not a WCAG conformance test, and a synthetic pass is
  not clinical validation.

## Related records

- [Content-design workstream index](../content-design/README.md)
- [Baseline and measurements](../content-design/baseline.md)
- [Preservation baseline](../content-design/content-preservation.md)
- [Editorial issues](../content-design/editorial-issues.md)
- [Confirmed corrections](../content-design/confirmed-corrections.md)
- [Implementation roadmap](../content-design/implementation-roadmap.md)
- [Lessons: content-design Phase 0](../lessons/content-design-phase-0.md)
- [Root guidance](../../README.md), [documentation map](../README.md) and
  [contributing guide](../../CONTRIBUTING.md)
