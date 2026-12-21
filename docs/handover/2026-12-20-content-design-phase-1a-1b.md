# Handover: Phase 1A and 1B content design

Date: 2026-12-20. Status: **draft for maintainer review; not merged and not
deployed**. Branch: `content-design/phase-1a-1b` from main `3bfa8a8` (also
merged with the docs-only main update `8f72e52` before push). Scope:
the approved home-page introduction (1A) and existing-institution adoption
pathway (1B). No navigation, search, catalogue or broader information
architecture redesign is included.
PR: [#168](https://github.com/mgifford/occ/pull/168), draft.

## What changed

- Home page: new H1 **Better connected care. More choice for everyone.**, retained
  **Care first. Choice always.** statement, one consolidated plain-language
  purpose paragraph before the actions, primary action to
  `adoption.html#adoption-entry`, secondary action to `journeys.html` and a
  text link to `architecture.html`.
- Home page: new `#lifelong-information`, `#institutional-starting-points`,
  `#what-institutions-can-work-towards`, `#open-source-limits` and
  `#responsible-ai` sections. They link to existing detail, qualify outcomes and
  name the limits of open source and AI. The architecture diagram is after the
  introduction and primary action.
- Primary-action assessment: the home primary action now lands on
  `adoption.html#adoption-entry` so newcomers see the plain-language purpose,
  terminology orientation and visible four-step pathway link. Both
  `#adoption-entry` and `#starting-points` remain, and other home links still
  reach `#starting-points`.
- Adoption page: new H1 **Modernize one useful service at a time.** with the
  retained "Start small. Keep your options open." sentiment and a plain-language
  lede. The old EHR/openEHR lede moved into the intro.
  New `#adoption-entry`, `#first-step-pathway`, `#illustrative-starting-point`
  and `#what-to-investigate-first` sections.
- Adoption intro: a visible **Follow the four-step pathway** action, plus a
  brief plain-language orientation to openEHR, FHIR and SNOMED CT linking the
  existing standards section and glossary. The first-step pathway is linked
  directly from the intro.
- Moved the unchanged `#starting-points` section directly after the introduction.
  Moved the Strangler Fig and data-first guidance before terminology. Added the
  approved plain-language idea before the Strangler Fig name and the approved
  data-first summary; detailed diagrams, warnings, alternatives and references
  remain. Corrected "below" to "above" in the five-programmes sentence.
- No page was added, removed or renamed; all existing public anchors and
  substantive content remain. No structured data, API or MCP contract changed.
- The active preservation baseline was **not** promoted. No review decision was
  added and no approval file was created. The preservation gate has 31 items
  awaiting a maintainer decision at this revision and therefore remains failed
  by design. The review-workflow tests use isolated fixtures and do not require
  the live comparison to remain unapproved or pin the active baseline.

## Preservation review

Starting main `3bfa8a8` had baseline
`occ-preservation-2026-12-20-main-166` and observation
`715c73e855fd23b134b350173bcd048d500a731138fade1dc22ed60a803c4937`.
The final observation is
`0777a7324d396c7dc8555ff8f1de2e7b6df118feaf45f1e0ab94529cc1b35dff`;
the comparison digest is
`0ef0a9571907fb197c07baee9999c745f4673f43f5ec3c442729003e2f9f2477`.

The comparison is 234 additions, 21 modifications, 10 removals and 0 relocations.
The ten removals are page-link label changes and first-use glossary links moved
to their new first occurrence; there are no removed anchors or prose blocks.
The [content change register](../content-design/phase-1a-1b/content-change-register.md)
records every substantive change, its before/after fingerprints and the
qualification review. The [detailed comparison](../content-design/preservation-comparison.md)
is the machine record.

**Expected gate state:** running the full evidence suite gives 256 tests: 255
passed, 0 skipped and one expected failure,
`test_content_preservation.test_no_unreviewed_content_changes`. This is
the intended signal for the 31 pending review items; it is not reported as a
passing suite. A maintainer must review the exact observation and decide. Do
not promote the baseline in this change.

## Verification

| Command | Result |
| --- | --- |
| `python3 tools/build.py` | Passed; 433 knowledge documents and 5,422 relationships. |
| `python3 tools/build_site_search.py` | Pagefind 1.4.0; 30 pages and 30 source hashes. |
| `python3 tools/content_inventory.py` | Wrote inventory, observation and comparison; baseline untouched. |
| `python3 tools/check.py` | Passed; 32 pages, 30 Pagefind pages, all local targets resolve. |
| `python3 tools/validate_catalogue.py` | Passed; 30 blocks, 12 WHO components, 82 software records, 5 assessments. |
| `python3 tools/validate_schemas.py` | Passed; 226 records across 22 schemas (repository environment). |
| `python3 -m unittest discover -s tests/evidence -p 'test_*.py'` | 256 tests; 255 passed, 0 skipped, **one expected failure** for the pending 31-item review gate; no other failure. All 18 new/revised Phase 1 tests pass, including isolated review and promotion fixtures. |
| `node tests/knowledge/search_test.mjs` | 18 cases, 6 baselines, 6 boolean, 2 negative queries passed. |
| `node tests/knowledge/discovery_test.mjs` | 82 cards, 18 controls, 6 organizations passed. |
| `node tests/knowledge/eval_test.mjs` | 25 health, 17 governance, 10 research cases; 82 health records; limits and collection status consistent. |
| `node tests/knowledge/transition_planner_test.mjs` | 8 example patterns, 24 rules; output matches the published plan. |
| `node tests/mcp/parity_test.mjs` | 22 tools, 20 resources, 56 tool calls, 8 check groups; local/Worker parity. |
| `node workers/occ-mcp/test.mjs` | Passed; 22 tools and technical/search/related/API checks. |
| `node tools/mcp_card.mjs --check` | Passed; discovery card matches the tool contract. |
| `node tests/agent/shim_test.mjs` | Passed; 8 tools, 3 known-bad arguments handled as documented. |
| `BASE_URL=http://127.0.0.1:8347 node tests/a11y.mjs` | 31 pages, 0 failures; axe-core 4.14.1 0 violations; reflow, skip, focus and site-search checks. Automated only. |
| `BASE_URL=http://127.0.0.1:8347 node tests/usability.mjs` | 30 page/viewport measurements; 0 page errors; 0 horizontal overflow. Before/after values in the usability report. |
| `BASE_URL=http://127.0.0.1:8347 node tests/phase1_search_eval.mjs` | 12 ordinary-language queries recorded; 11 expected pages in top eight, 1 miss recorded. |

Port 8137 was already in use by an older local process; the worktree server used
port 8347. The before and after runs used the same browser, viewport set and
script. This computer has no physical mobile browser, screen reader, forced-colors
or zoom user test.

The two GitHub Actions test jobs stop at the expected evidence-gate failure, so
the later MCP Worker, discovery-card, parity, knowledge search, planner,
discovery, evaluation and shim steps are skipped in CI until a maintainer
decision clears the gate. All of those local equivalents passed; no skipped CI
step is counted as a pass.

The first GitHub Actions accessibility run found 8 px of horizontal overflow at
320 px on adoption in the new nested step list under the runner's font metrics.
The local macOS Chromium did not reproduce it. A CSS guard makes `.steps` use a
`minmax(0, 1fr)` grid and its `li` items allow shrinking; local a11y and reflow
then pass again, and the GitHub Actions accessibility workflow passed after the
fix. Both test workflows report 256 tests with exactly the expected
`test_no_unreviewed_content_changes` failure. The preview deployment and
AccessLint checks pass.

The review revision removes the old `test_active_baseline_has_not_been_promoted`
assertion (it required an unapproved comparison and pinned the baseline). New
isolated workflow tests cover pending review, valid acceptance, invalid and
stale decisions, the current comparison's acceptability without writing an
approval, and explicit baseline promotion. The real gate still requires the
maintainer's actual decision. The review-state digest check now reads the
immutable archived snapshot
[`phase-1a-1b-review-2026-12-20.json`](../content-design/preservation-comparisons/phase-1a-1b-review-2026-12-20.json),
not the evolving live comparison, so later legitimate approval or promotion
cannot turn this historical record into a test failure.

## Review and open questions

Review the [home/adoption summary](../content-design/phase-1a-1b/README.md),
[usability report](../content-design/phase-1a-1b/usability-report.md),
[walkthrough](../content-design/phase-1a-1b/walkthrough.md) and
[search evaluation](../content-design/phase-1a-1b/search-evaluation.md). The
walkthrough is a provisional expert desk review, not research with clinicians,
patients, Indigenous communities or procurement staff. The unchanged 15-item
header remains the main mobile constraint. The earlier home Search text link
moved down but the header Search link did not. One search query missed its
expected destinations. These are follow-up questions, not reasons to expand this
change into Phase 1C or a navigation/search redesign.

## Lessons learned

Durable lessons are recorded in
[`docs/lessons/content-design-phase-1.md`](../lessons/content-design-phase-1.md)
and the [lessons index](../lessons/README.md). Short version:

- put plain-language purpose before vocabulary and keep the detail through links
  or later sections, not deletion;
- measure a new entry link separately from the destination it points to;
- preserve authored examples and qualifications, and label illustrative material;
- a first-use glossary expansion can change a heading's generated ID when a
  section moves; verify anchors, not just the visible words;
- a build and green automation checks do not override an open preservation gate;
  return the exact comparison for a human decision instead of waiving it.

## Related records

- [Phase 1A/1B report](../content-design/phase-1a-1b/README.md)
- [Content change register](../content-design/phase-1a-1b/content-change-register.md)
- [Usability report](../content-design/phase-1a-1b/usability-report.md)
- [Expert walkthrough](../content-design/phase-1a-1b/walkthrough.md)
- [Search evaluation](../content-design/phase-1a-1b/search-evaluation.md)
- [Preservation comparison](../content-design/preservation-comparison.md)
- [Durable Phase 1 lessons](../lessons/content-design-phase-1.md)
- [Phase 0.1 handover](2026-12-20-content-design-phase-0-1.md)
- No architecture decision changed; this is content and presentation of the
  existing architecture.
