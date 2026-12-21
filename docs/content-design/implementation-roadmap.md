# Prioritized implementation roadmap

Status: **working roadmap updated for the Phase 1D.1 Adoption page-navigation pilot in review**, 2026-12-21.
Nothing below is authorised by being listed. Phase 1A and 1B were implemented
and published through PR #168; their preservation close-out and baseline
promotion are approved. Main's 2026-12-21 assessment-programme, CaboLabs LHR
results, HAPI FHIR exchange and FerroEHR LHR reviews promoted their respective
baselines. The OpenCR registry review and then the Snowstorm/X-Road review
promoted their respective baselines; the current active baseline is
`occ-preservation-2026-12-21-snowstorm-xroad` (main `2c2c29af`). Phase 1C
navigation was merged as `b8e2b4c5` in PR #171. The separate Phase 1D.1
Adoption page-navigation pilot is implemented for review after merging that
main; it is not approved, merged or published.

## Phase status

| Phase | Status |
| --- | --- |
| Phase 0 | Complete — inventory, baseline, provisional needs and ownership work. |
| Phase 0.1 | Complete — preservation model, review decisions and explicit baseline approval. |
| Phase 1A | Implemented and published — home-page introduction. |
| Phase 1B | Implemented and published — existing-institution adoption pathway. |
| Phase 1A/1B preservation close-out | **Complete** — approved by Mike Gifford on 2026-12-20; baseline `occ-preservation-2026-12-20-main-168` promoted. |
| Phase 1C | **Complete — merged as `b8e2b4c5` in PR #171 and baseline `occ-preservation-2026-12-21-phase-1c-navigation` promoted** — hierarchical global navigation and supporting evidence. |
| Phase 1D.1 | **Implemented for maintainer review — draft PR; not approved, merged or published and no baseline promotion** — Adoption page-navigation pilot. |

The sequence starts with decisions and small, reversible improvements. It delays
navigation, page relocation, case-study publication and broad copy changes until
there is evidence and human review. Evidence qualifications, stable URLs and
accessibility are release conditions, not follow-up tasks.

Phase 1A/1B delivered the P2 terminology and practical-entry wording and the P5
bounded Adoption entry. Those rows remain below as the historical priority
sequence. P4 is now complete as Phase 1C: the navigation was merged as
`b8e2b4c5` and its reviewed preservation comparison became the active baseline.

Phase 1D.1 is a separate, bounded pilot for in-page navigation on Adoption:
task-oriented shortcuts, a complete native-disclosure contents list and three
contextual guidance asides. It is implemented for maintainer review in a draft
pull request; it merged main `2c2c29af` and refreshed its comparison against
the active Snowstorm/X-Road baseline. That observation/comparison still needs
a digest-bound decision. Phase 1D.2 and Phase 1D.3 are not started or
authorised.

## Priority order

| ID | Priority | Proposed work | Why now | Depends on | Acceptance evidence |
| --- | --- | --- | --- | --- | --- |
| P0 | Done in this change | Establish the inventory, preservation manifest, usability baseline, provisional needs, editorial audit, ownership map, lifecycle proposal and modernization inventory. | Gives later work a reviewable baseline and stop point. | — | This change set; baseline and preservation tests pass. |
| P0.1 | Done in this change | Strengthen preservation: separate baseline from observation, compare substantive blocks/tables/fields/references/contracts, require review decisions and explicit baseline approval, and add isolated negative controls. | Identifiers and counts can survive while the information they identify disappears. Safeguards need to be reliable before any later content change. | — | `preservation-baseline.json`, `preservation-observation.json`, comparison and review decision; 32 preservation/negative-control tests. |
| P1 | Review gate before content change | Review the provisional user needs and content principles; assign an owner for accessibility and sustainability statements; choose one small next phase. | Avoids turning an assumption or an unowned policy into a redesign brief. | Maintainer and at least one accessibility/content reviewer | Recorded decisions, named owners and a selected bounded scope. |
| P2 | First likely content increment | Update the wording that introduces practical adoption and terminology: say the care purpose before the acronym; make the first Strangler Fig/first increment message clearer. | The usability baseline shows practical actions far below the top; the terminology audit shows readers meet names before explanations. Small copy changes test the principles without moving the architecture. | P1; protected anchors; plain-language and clinical/procurement review | Before/after screenshots and measurements; no lost anchors/qualifications; reviewed wording. |
| P3 | Make existing practical evidence discoverable | Add a compact, qualified route from introductory evidence content to the executed synthetic checks and formal assessment status; decide where ANC evidence belongs. | Several executed experiments are absent from public entry points, and the ANC preflight is invisible from generated pages. This is a discovery gap, not permission to promote the findings. | P1; content review by evidence owners; no new evidence taxonomy | A clearly labelled evidence entry that distinguishes synthetic, assessed and reviewed status; tests confirm limits and links survive. |
| P4 | Investigate the navigation/header constraint | Prototype ways to reduce the 15-item, multi-row header burden, especially the 379 px header at 390 and 320 px widths. This is research and prototyping, not a committed navigation restructure. | The header occupies about 45–47% of the initial mobile viewport; primary actions remain below it. A real navigation change would affect every page and anchor. | P1; accessibility, keyboard, zoom and screen-reader review | Prototype evidence at all five viewports, accessibility checks, comparison of discoverability and a decision on whether to proceed. |
| P5 | Make the practical Adoption route easier to find | Decide whether the Strangler Fig/incremental pathway needs a short entry near the top of Adoption or a link from the home page. Do not duplicate the pattern library. | Starting points sit 2.30–4.27 viewports down and Strangler Fig guidance 7.35–14.24; the current path begins with a long architecture vocabulary section. | P1; P2; content ownership decision; preservation tests | A reviewed entry proposal with no content relocation until accepted; measured target visibility and no loss of anchors. |
| P6 | Improve software search and filter discovery | Consider a short summary or early link to the catalogue’s search/filter controls, and test the discoverability of the candidate/evidence status. Do not move controls without a prototype. | The software search and filter container begin about 8–11 viewports down at every tested width. The catalogue is long and important to procurement and technical readers. | P1; usability review; accessibility/kb review | Prototype and before/after measurements; no reduction in discoverability or accessibility; relevant search/discovery tests pass. |
| P7 | Clarify lifecycle and date language | Adopt the semantic distinctions in [content-lifecycle.md](content-lifecycle.md); add only optional review fields that a real workflow can populate; improve date labels and deprecation conventions. | Review dates, data snapshots, source checks and build time are different events; several collections lack reviewer/scope metadata. | P1; named data owner; no fabricated names or dates | Updated data-format guidance and only the approved optional schema changes; existing record IDs remain stable. |
| P8 | Complete accessibility and sustainability statements | With a named owner and real manual evidence, replace the starter TODOs in `ACCESSIBILITY.md` and `SUSTAINABILITY.md`. | The files currently contain template instructions and TODOs. Completing them honestly needs human inputs that cannot be invented. | P1; manual accessibility review; policy owner | Approved statements with scope, known limitations and reporting route; no claim of conformance from automated tests. |
| P9 | Reconcile stale documentation snapshots | Update current-state counts in `docs/roadmap.md` or label them clearly as dated; check other long-lived summary claims. Do not rewrite historical handovers. | The roadmap still reports earlier counts (for example 47 software records, 19 tools/15 resources and 61 evidence tests). | P1; baseline reviewed | Current counts link to the inventory or are marked historical; old dated records remain intact. |
| P10 | Canonical ownership cleanup | After the earlier work, shorten only verified duplication and add contextual links to the owner in [canonical-ownership.md](canonical-ownership.md). Resolve the Community Health ambiguity first. | Duplication should be reduced with editorial judgement, not by a bulk delete. The current site has useful contextual repetition. | P1; P2; content review; Community Health naming decision | Reviewed change proposal; canonical ownership documented; no removed unique facts or qualifications. |
| P11 | Modernization case studies | Recruit consenting partners and write bounded cases using the six-decision distinction and migration evidence discipline. | There is no real institution case evidence yet; synthetic fixtures cannot substitute for it. | Partner consent; local clinical/technical ownership; approved workstream | Partner-approved facts, dates, scope, limits, costs, accessibility and evaluation; no implied endorsement or validated strategy. |

## After the Phase 1 close-out

The historical first increment in **P2** was delivered by Phase 1A/1B, along with
the bounded practical-entry route in **P5**. **P4** is now implemented as Phase
1C: a hierarchical global navigation and its before/after evidence. The
implementation is intact; the reviewed comparison was promoted after the merge.
No later phase is authorised, and P3, P6 and the other rows are still
unapproved.

The next phase should not start by moving navigation, rewriting top-level pages or
deleting repeated summaries. Those depend on P1, evidence and design review, and
have higher accessibility and link-stability risk.

## Definition of done for any later change

Every later change should:

- preserve existing URLs, fragments, record IDs and stable evidence text;
- update the canonical source, not generated HTML;
- retain existing qualifications and distinction between proposal, documentation,
  review, test and independent verification;
- record human owners, review scope and open questions where approval is needed;
- pass the build, catalogue, schema, evidence, browser/accessibility and relevant
  search/knowledge/MCP checks for the change;
- run `tools/content_inventory.py` and review the observation/comparison diff; use
  a documented review decision, and use `--approve-baseline` only when a reviewed
  baseline promotion is intended;
- include the dated handover and lessons entry required by repository practice;
- avoid tracking, analytics, remote dependencies, inaccessible patterns or
  unmeasured sustainability claims.

Do not merge, deploy or start a later phase without the maintainer's approval.
