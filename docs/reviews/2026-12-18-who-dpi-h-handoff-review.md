# WHO DPI-H handoff review

Reviewed: 2026-12-18. Source package: `OCC-WHO-DPI-H-handoff.zip`, 13 files.
Work branch: `feat/who-dpi-h-alignment`, based on `main` at `7bb5d84`.

This note records what was checked before changing the site, the corrections made to the handoff's public copy, and what remains proposed. It is not a WHO review or an endorsement.

## What the package asks for

The package asks OCC to publish the connection between its proposal and the WHO/ITU Digital Public Infrastructure for Health (DPI-H) Draft V1.0: a homepage introduction, a generated alignment page, canonical goal and component data, a source register, structured discovery, an accessible diagram and evidence-boundary tests. It correctly keeps WHO guidance, OCC choices and implementation evidence separate. It also says the full Appendix C review remains open and that deployment and external communications stay with the owner.

## Checks against the repository and sources

| Check | Result |
| --- | --- |
| Handoff requirements snapshot | 61 items, identical to `data/requirements.json` at review start. |
| Handoff WHO component snapshot | 12 records, identical to `data/who-dpi-h.json` at review start (`ee5ec41...`). |
| Handoff blocks snapshot | Differs from current `data/blocks.json`: only CARE (`care-ohc`) and Open Hospital (`open-hospital`) software candidate additions changed since the snapshot. No WHO mapping changed. Current data was treated as canonical. |
| WHO PDF | Retrieved; 254 pages as the copy says; WHO/ITU draft, 2026-07-08 document metadata; SHA-256 recorded in `data/who-dpi-h-sources.json`. |
| WHO online folio | Reachable; edition not verified. It is a separate source record and is not labelled Draft V1.0. |
| WHO/ITU authorship | PDF executive summary and online folio identify joint WHO and ITU development. The package's copy repeatedly says only "WHO". Corrected in site copy; source notes explain the limit. |
| Goal wording | The seven labels in the package are shortened paraphrases. Some drop "health". Source phrases are stored and the public page labels the labels as paraphrases. |
| Goal assessment | `Strong`, `Partial` and `Limited` are editorial readings, not WHO ratings or measured results. The page labels them as OCC editorial judgments and uses no composite score. |
| Origin attribution | The claim that conversations informed OCC comes from the OCC creator and was not independently verified. Public copy names only “a core architect of the WHO’s DPI-H initiative”; the individual’s name, title, announcement link and source record were removed as unnecessary detail. No quotation or endorsement is attributed. |
| Component names | WHO section 3.5.3.1 calls one entry "Client Registry for Health"; OCC data retains the existing slug/name and stores `source_name`. |
| OCC identifiers cited by the package | All resolve in the current requirements data. |
| Existing guidance | No `AGENTS.md` or `ACCESSIBILITY.md` was present. README, ADRs, style guide, assurance guidance and CI workflows were reviewed. |
| Local health check | `python3 tools/build.py`, `tools/check.py`, `tools/validate_catalogue.py` and schema validation passed after the change. Node worker, knowledge and MCP tests passed as recorded in the final session report. |

## Corrections and decisions

1. **Joint authorship.** Public copy says WHO and ITU; links to the PDF and the joint public-comment page. The page does not attribute the draft to WHO alone.
2. **No new evidence ladder.** Submission 04 proposed an additional 0–6 label scheme. OCC already has evidence tiers and result states on `assurance.html`; publishing another ladder would conflict. The page uses existing OCC tiers and states and will not present the 0–6 proposal as adopted. The proposed labels remain a follow-up to reconcile with the assurance model.
3. **Do not promote block requirements.** Requirements, candidate software, journeys and proposed assessments are derived from a mapped block for discovery. The component records do not copy them as matched requirements. Appendix C entries list specific discovery links and keep `reviewer_status: not-reviewed`.
4. **Appendix C.** A first pass now compares all 63 functional requirements in the three starting Appendix C entries: 21 Lifelong Health Record, 25 Terminology Service and 17 Logical Information Model Repository. Each row has a local ID, source row, paraphrase, relationship, rationale, uncovered parts, reviewer status and evidence. 23 rows propose an existing OCC requirement; 40 are recorded as `unmapped`. All remain `not-reviewed`; no reviewer, approval date or evidence is invented. The other nine components and the governance/background prose stay explicitly unreviewed. Gap G32 records the uncovered requirement coverage.
5. **Scenario probes remain proposals.** The six fictional scenarios and the research backlog in 03 are shown as proposed and tied to existing records. No new journey records or execution results were added.
6. **Source separation.** The Draft V1.0 PDF digest, page count, dates and observations are in `data/who-dpi-h-sources.json`. The online folio remains edition-unverified. No later edition was confirmed.
7. **Spelling.** Public copy uses US spelling where it changed (for example "favors", "centralized", "recognizes", "licenses"). Quoted source phrases and source titles are left as published.
8. **Navigation.** "WHO DPI-H alignment" is linked from the top navigation, footer and contextual notes on architecture, research, adoption, requirements, gaps, assurance, software, building blocks and procurement guidance.
9. **Attribution shortened.** After review, the public copy refers only to “a core architect of the WHO’s DPI-H initiative”. The individual’s name, employer and title, announcement link and source record were removed as unnecessary detail. The claim remains attributed to the OCC creator and is not a quotation or endorsement.

## Requirement-level Appendix C first pass

The follow-up compares the complete functional requirement tables for the three starting components against OCC's existing requirements. Local row IDs (`OCC-WHO-AC-LHR-FR01`, `-TS-`, `-LIMR-`) identify the comparison; source row numbers, official external references where present (for example `SHRF-1`, `TSF-3`, `TSWF-3`), source status (`Required` or `Recommended`), a paraphrase and a locator travel with each row.

The six supported relationship types remain available. In this first pass, rows use `partial`, `specialization` or `unmapped`. A proposed `partial` relationship depends on a named OCC requirement and records only the overlap; it is not a verified match. An `unmapped` row means no existing OCC requirement is currently proposed, not that no implementation can exist. Uncovered requirement coverage is tracked as gap G32, and every row and relationship is `not-reviewed`.

The result shows uneven coverage: 23 of 63 obligations have a proposed OCC requirement candidate and 40 do not. The page and data present that as a coverage finding for review, not a conformance percentage. No editorial aggregate score is calculated.

## Coverage decision follow-up

The next pass adds `data/who-dpi-h-adjudication.json` and six proposed coverage decisions for formerly unmapped Appendix C rows. The decisions connect 15 of the 40 `unmapped` rows to six proposed OCC requirements:

- `OCC-LHR-R006` — individual access and portable export
- `OCC-LHR-R007` — data-quality reconciliation
- `OCC-TERMINOLOGY-R004` — version-aware runtime terminology operations
- `OCC-TERMINOLOGY-R005` — terminology authoring and publication governance
- `OCC-MODELS-R002` — model discovery, access and validation
- `OCC-MODELS-R003` — dependency, impact and change notification

Each decision records the linked review rows, rationale, proposed test method, acceptance criteria, negative cases, owner and reviewer fields. Every decision and new requirement remains `proposed`: reviewer and date are null, evidence is empty and owner is unassigned. A proposed decision is forbidden from claiming a reviewer or evidence. A decided state requires a named reviewer and date. 25 previously unmapped rows remain without a decision.


## Deliberate limits

- No WHO submission, external consultation, deployment or outreach was made.
- No component-level conformance, clinical outcome or independence claim was created.
- No product certification or WHO endorsement is stated.
- No new page was added to the sitemap by hand; the generator includes every indexable HTML page.
- No second repository comparison or migration was executed. The page distinguishes the already executed synthetic legacy migration experiment (2026-12-15, one blood-pressure domain) from the proposed two-repository exercise.
- The page does not claim full WCAG conformance. Automated checks do not replace assistive-technology testing.

## Files added or changed for this work

Canonical data: `data/who-dpi-h.json` (added fields only; ids and block mappings preserved), `data/who-dpi-h-goals.json`, `data/who-dpi-h-review.json`, `data/who-dpi-h-sources.json`, `data/who-dpi-h-adjudication.json`; `data/requirements.json` gained six proposed requirements; `data/gaps.json` gained G32.
Schemas and validation: `schemas/who-*.schema.json`, `tools/who_dpi_h.py`, `tools/validate_schemas.py`, `tools/validate_catalogue.py`, `tools/monitor_sources.py`.
Generator and discovery: `tools/build.py`, `tools/knowledge.py`, `api/who-dpi-h.json`, `who-dpi-h.html`, `api/knowledge.json`, `api/search-index.json`, `api/summary.json`, `api/openapi.json`, `api/related.json`, `sitemap.xml`, `.well-known/mcp.json`, `workers/occ-mcp/src/service.js`.
Diagram: `assets/diagrams/who-dpi-h-alignment.svg` plus its generated `assets/theme/` light and dark variants.
Tests: `tests/evidence/test_who_dpi_h.py`; WHO discovery queries in `tests/knowledge/search_test.mjs`; one added relevant expectation in `tests/knowledge/eval.json`; updated MCP resource count in `tests/mcp/parity_test.mjs`.
Documentation: `docs/data-format.md`, `docs/procurement/guidance.md`, `README.md`, `llms.txt`.

## Checks run

- `python3 tools/build.py` twice: byte-identical; deterministic.
- `python3 tools/check.py`: 32 pages checked, 30 unique capabilities, 32 linked gaps, 27 themed SVG assets; all local targets resolve.
- `python3 tools/validate_catalogue.py`: 30 blocks, 12 WHO components, 80 software records, 5 assessments; alignment references valid.
- `python3 tools/validate_schemas.py` with `jsonschema`: 224 records across 22 schemas passed.
- `git diff --check`: clean.
- `python3 -m unittest discover -s tests/evidence -p 'test_*.py'`: 168 tests passed, including the WHO alignment, requirement-row, decision and attribution regressions.
- `node workers/occ-mcp/test.mjs`: 22 tools, 20 resources, index and goal calls for `get_who_dpi_h` passed.
- `node tests/mcp/parity_test.mjs`: 22 tools, 20 resources, 56 tool calls, 8 check groups; local and Worker responses identical.
- `node tests/knowledge/search_test.mjs`: 18 cases, 6 baselines, 6 boolean, 2 negative queries plus WHO discovery assertions passed.
- `node tests/knowledge/eval_test.mjs`: 25 health, 17 governance and 10 research cases passed after adding relevant existing expectations for WHO alignment.
- `node tests/knowledge/transition_planner_test.mjs`, `discovery_test.mjs`, `tests/agent/shim_test.mjs` and `node tools/mcp_card.mjs --check`: passed.
- `BASE_URL=http://127.0.0.1:8137 node tests/a11y.mjs`: 31 pages, 0 failures, axe-core 4.14.1; new page shows 0 violations in closed, expanded and dark states, reflow, skip-link and focus checks pass.
- Manual browser probes: JavaScript-disabled page still exposes content; forced-colors media query active; reduced-motion query active; print keeps the H1 and hides navigation; 320px viewport has no page overflow and the diagram scrolls inside a 680px-wide focusable region.

The MCP extension keeps 21 existing tools and adds one read-only `get_who_dpi_h` lookup (index, goal, component, Appendix C review, functional requirement review or source by stable id). It also adds the `who-alignment` search kind, the `occ://who-dpi-h` resource and the `api/who-dpi-h.json` snapshot. It has not been deployed in this change.

## Outstanding review

- Independent review of the 63 proposed requirement-level comparisons and the six proposed coverage decisions; completion of Appendix C for the other nine components; review of the governance and background prose.
- Human or specialist review of goal assessments, indicators, scenario probes and the attribution wording.
- Review of the remaining origin-account wording and any future reuse of that account.
- Recheck of the WHO/ITU edition status and links before publication.
- Reconcile the handoff's 0–6 evidence-label proposal with the existing OCC assurance tiers, or leave it unpublished.
- Accessibility review with disabled users and assistive technology; automated checks are not a substitute.
- The Worker and site have not been deployed as part of this work.
