# Handover: scoped research-programme integration

Date: 2026-12-16. Repository: `mgifford/occ`. Scope: the first coherent slice of the 2026-12-16 research
package integration — agenda, source reconciliation, methods, two working papers and discovery. This is
not the full research hub described in the package's `INSTALL-PROMPT.md`.

## 1. What was added

- [`data/research-programme.json`](../../data/research-programme.json) with 20 proposed questions,
  6 working-paper records (2 published, 4 explicit stubs), 53 cited contextual references, 3 methods
  records and a `pending_elements` register for unincorporated figures, claims queue, crosswalks, AEO
  answer-quality evaluation and implementation guidance.
- [`schemas/research-programme.schema.json`](../../schemas/research-programme.schema.json).
- [`research.html`](../../research.html): proposed questions, working-paper records, methods, source
  register, experiment/protocol link and explicit limits.
- [`docs/research/continuity-without-permanent-access.md`](../research/continuity-without-permanent-access.md)
  and [`docs/research/reproducible-evidence.md`](../research/reproducible-evidence.md): the two working
  papers published as proposed Markdown texts. The other four papers remain planning records.
- [`docs/research/research-protocol.md`](../research/research-protocol.md),
  [`docs/research/review-and-corrections.md`](../research/review-and-corrections.md) and
  [`docs/research/collaboration-plan.md`](../research/collaboration-plan.md): proposed editorial policy.
- [`docs/research/research-package-reconciliation.md`](../research/research-package-reconciliation.md):
  what was integrated, the source-handle mapping, what was not duplicated or not integrated, and
  what needs human review.
- `data/research-programme.json` is indexed by [`tools/knowledge.py`](../../tools/knowledge.py) as
  research agenda, publication, reference and method documents, with typed relationships to existing
  OCC records.
- [`workers/occ-mcp/src/service.js`](../../workers/occ-mcp/src/service.js): contract `0.6.0` adds
  `occ://research-programme`, research search kinds and `get_research` resolution for `OCC-RQ-*`,
  `OCC-WP-*`, `OCC-REF-*`, method IDs and `overview`. No new server or tool was added.
- 10 research retrieval regression cases derived from the package's AEO set in
  [`tests/knowledge/eval.json`](../../tests/knowledge/eval.json).

## 2. Reused, not duplicated

- `data/research.json` remains the one-source empirical research collection. Programme references link
  to its existing records (for example `OCC-REF-027` to `catalonia-openehr-implementation` and
  `OCC-REF-028` to `patient-information-continuity`) rather than creating a second evidence registry.
- Existing blocks, requirements, gaps, software, journeys, migration questions, governance questions and
  the bounded authorization experiment remain canonical. Questions link to IDs; they do not copy records.
- `data/governance.json` and [`demo/authorization/`](../../demo/authorization/README.md) already cover
  part of the proposed `OCC-AUTH-01` protocol. `OCC-RQ-P01` links to them instead of creating a second
  experiment. The governance experiment now records `protocol_id: OCC-AUTH-01` and
  `research_question_ids: ["OCC-RQ-P01"]`.
- Existing site generator, Markdown documentation convention, search, MCP read-only contract, evidence
  review gates and licensing were reused.
- OLN remains the external knowledge-discovery layer. This integration did not modify OLN, add an OLN
  crawler or invent OLN record identifiers.

## 3. Deliberately not integrated yet

- Four working papers (`OCC-WP-01`, `OCC-WP-02`, `OCC-WP-04`, `OCC-WP-05`) remain unpublished planning
  records pending review. They are explicit stubs with titles, summaries, linked questions and
  provenance; their full text is not published. The other unincorporated source-package elements are
  tracked in `pending_elements` on `research.html#source-pending`, not silently dropped.
- The source package's seven figures and image renderer were not imported. The two published papers
  retain textual equivalents and state that the source SVGs are not yet integrated. No stale snapshot
  counts were copied onto the site as current metrics.
- The package's proposed AEO cases are used only as deterministic retrieval coverage cases. They are
  not measured answer-quality, clinical or legal evaluations.
- The package's `INSTALL-PROMPT.md` and `ACCEPTANCE.md` were treated as proposals; no wholesale install
  was attempted.
- No external collaboration, outreach, funding or partnership was created or implied.

## 4. Source verification

- Archive SHA-256 recorded in the data:
  `d42af2def2acb36d3d88470b69362ebe6207f1e6e9c12dcdddfb8ed8f89ae18f`.
- Package validator (run before integration): passed structural checks for 20 questions, 6 papers,
  53 sources, 486 proposed relationships, 14 figures, links, metadata and snapshot counts. It reported
  that this was structural only — no independent fact review, live link check or OCC installation test.
- `SHA256SUMS`: all files matched.
- The integrated references were checked against live HTTP on 2026-12-16. After correcting one stale
  EQUATOR/Gripp2 URL, the results were 50 OK and 3 blocked-or-rate-limited (not treated as broken).
  Retrieval status in the source register is separate from this live-link check.
- The archive was drafted against OCC main `8f2ed23`. It was reconciled with current main and with the
  patient-centred governance release, new requirements and authorization experiment.
- Most sources were consulted as excerpts, not full text. This is recorded per reference and remains
  the main evidential limitation.

## 5. Decisions made

- One canonical research programme file, with questions/publications/references/methods as separate
  object arrays, and one schema. No second empirical evidence collection was created.
- Archive handles `S01`–`S53` were mapped to canonical `OCC-REF-001`–`OCC-REF-053`; both are retained
  in the source register. The two published papers use the canonical identifiers.
- Only two papers are published now, both as proposed Markdown under `docs/research/`. The other four
  remain metadata-only planning records.
- The authorization experiment is linked as a partial synthetic exercise of `OCC-AUTH-01`, not as a
  completed study or a second protocol.
- `get_research` was extended instead of adding a new MCP tool. The new resource and search kinds are
  additive and backward-compatible.
- The research page is a single page with headings/anchors for questions, papers, methods, source
  register and protocol. No new application or JavaScript was added.
- AEO cases were converted into retrieval coverage cases only after the new records existed. Where a
  query retrieved equally relevant existing OCC records instead of the originally expected package
  record, the expectation accepts those records rather than forcing an artificial ranking.

## 6. Decisions that remain provisional

- No named human has adopted the research protocol, review/correction process or collaboration plan.
- The 20 questions and 6 paper records remain `proposed`; authors and reviewers are deliberately
  unassigned.
- The 53 references are bibliographic leads; most were not read in full and some are prior-turn
  excerpts.
- The two published papers' conclusions, wording and claims need domain review before being described
  as reviewed.
- Whether to publish the other four papers, integrate figures and import any additional package
  material remains a maintainer decision.
- The package's snapshot counts are historical; future visuals must be regenerated from current data.

## 7. Tests and checks

| Command | Result |
| --- | --- |
| `python3 tools/build.py` | Passed; 417 knowledge documents, 5,107 relationships, 0 orphaned references. |
| `python3 tools/check.py` | Passed; 31 HTML pages, all local targets resolve. |
| `python3 tools/validate_catalogue.py` | Passed; research question, publication, reference, method, experiment and OCC links resolve. |
| `local/venv/bin/python tools/validate_schemas.py` | Passed; 200 records across 17 schemas. |
| `python3 -m unittest discover -s tests/evidence -p 'test_*.py'` | Passed; 152 tests including `test_research_programme.py`. |
| `node workers/occ-mcp/test.mjs` | Passed; 21 tools, 19 resources; research agenda/publication checks. |
| `node tools/mcp_card.mjs --check` | Passed; card matches source contract 0.6.0. |
| `node tests/mcp/parity_test.mjs` | Passed; 21 tools, 19 resources, 49 calls, 8 check groups. |
| `node tests/knowledge/eval_test.mjs` | Passed; 25 health cases, 17 governance cases, 10 research cases. |
| `node tests/knowledge/search_test.mjs` | Passed. |
| `node tests/knowledge/transition_planner_test.mjs` | Passed. |
| `node tests/knowledge/discovery_test.mjs` | Passed; 78 software cards. |
| `node tests/agent/shim_test.mjs` | Passed. |
| Browser accessibility suite | Passed; 30 pages, 0 failures, axe-core 4.14.1. |

No automated test failure remains. The browser accessibility suite is not a WCAG conformance evaluation;
manual assistive-technology testing is still required.

## 8. Deployment and live state

This integration changes the MCP contract to `0.6.0` and regenerates `.well-known/mcp.json`. PR #137
merged and published the card; the Worker was then deployed from `feat/research-programme` with
workflow dispatch run 49962175552 (the first dispatch, run 49962159650, was cancelled by concurrency).
The live check passed:

```text
Worker occ-knowledge 0.6.0 · 21 tools · 19 resources · fingerprint d2ff41c68e50
Live check passed.
```

The stub/pending-elements commit was pushed after PR #137 merged, so PR #138 brought it to `main`
and republished the research data. The final live check after both deployments reported:

```text
site snapshot 2026-12-16 fingerprint e9d62588ee6b
Worker occ-knowledge 0.6.0 · 21 tools · 19 resources · fingerprint e9d62588ee6b
Live check passed.
```

For future releases, deploy the Worker before the card, make sure Pages serves the data file the
Worker fetches, and run `python3 tools/check_live.py` after both.

## 9. Maintenance costs and further human review

- Maintain one more canonical data file, schema, page, four knowledge collections and a small number
  of research tests. No new runtime service, database, external dependency, cloud resource or MCP
  server was added.
- Re-check reference URLs, retrieval status, standard versions and package source claims periodically.
- Human review is required for the editorial policy, the 20 questions, the two published papers, the
  remaining four papers and any use of the AEO cases for answer evaluation.
- Review of the source package's figures and environment claims before integration.
- Review of any statements about WHO, OpenHIE, GovStack, OHS, GDHF or other organizations to ensure
  no unintended endorsement claim.
- Clinical, legal, accessibility and security review of the programme as a whole.

## 10. Files

- Data and schema: [`data/research-programme.json`](../../data/research-programme.json), [`schemas/research-programme.schema.json`](../../schemas/research-programme.schema.json)
- Page: [`research.html`](../../research.html)
- Methods and papers: [`docs/research/research-protocol.md`](../research/research-protocol.md), [`docs/research/review-and-corrections.md`](../research/review-and-corrections.md), [`docs/research/collaboration-plan.md`](../research/collaboration-plan.md), [`docs/research/continuity-without-permanent-access.md`](../research/continuity-without-permanent-access.md), [`docs/research/reproducible-evidence.md`](../research/reproducible-evidence.md), [`docs/research/research-package-reconciliation.md`](../research/research-package-reconciliation.md)
- Tests: [`tests/evidence/test_research_programme.py`](../../tests/evidence/test_research_programme.py), [`tests/knowledge/eval.json`](../../tests/knowledge/eval.json)
- MCP: [`workers/occ-mcp/src/service.js`](../../workers/occ-mcp/src/service.js), [`docs/mcp/contract.md`](../mcp/contract.md), [`docs/mcp/evaluation-results.md`](../mcp/evaluation-results.md)
- Existing linked records: [`data/research.json`](../../data/research.json), [`data/governance.json`](../../data/governance.json), [`data/gaps.json`](../../data/gaps.json), [`data/requirements.json`](../../data/requirements.json), [`demo/authorization/README.md`](../../demo/authorization/README.md)
