# Phase 1A/1B: a clearer entrance to Open Care Commons

> **Historical PR #168 review record.** This report and its observation
> (`0777a732…`) were merged as part of PR #168 (`6fb00e6a`) without a recorded
> preservation decision. Its comparison remains archived; for the current
> proposed state see the [Phase 1A/1B close-out](../phase-1a-1b-closeout/README.md).

Status: **historical record, merged and published**, 2026-12-20. PR:
[#168](https://github.com/mgifford/occ/pull/168). Branch:
`content-design/phase-1a-1b`. Starting main: `3bfa8a8`
(`Merge pull request #160 from mgifford/content-design/phase-0`). The branch was
also merged with the later docs-only main update `8f72e52` (PR #167); that did
not change the generated observation.

This is the bounded Phase 1A home-page introduction and Phase 1B
existing-institution adoption pathway. It is not a site-wide rewrite, navigation
redesign, search redesign or Phase 1C work. This page records the review state
before the later close-out repair; no baseline was promoted with PR #168.

## Result in one page

The home page now opens with **Better connected care. More choice for everyone.**,
plain-language purpose text, the primary action to
[`adoption.html#adoption-entry`](../../../adoption.html#adoption-entry), a
secondary journey link and a visible architecture text link. The technical
diagram that used to fill the hero remains in place **after** that introduction
and action.

New sections explain the lifelong-information principle, four institutional
entry contexts, six outcomes to work towards, open-source limits, and responsible
AI. Each links to the existing authoritative material rather than replacing it.

The adoption page now opens with **Modernize one useful service at a time.**,
plain-language copy, a short terminology orientation and early routes to
`#starting-points`, `#first-step-pathway`, `#transition`,
`#strangler-fig-overview` and `#data-first`. The three existing starting points
move directly under that introduction. A four-step first-step pathway, an
illustrative community follow-up example and a "what should we investigate
first?" link list follow, before the existing terminology and programme detail.
The existing technical guidance is retained below.

## Starting point and preservation state

| Item | Value |
| --- | --- |
| Starting commit | `3bfa8a8f9ff00d8e477b3d8496b5de263a4cba35` |
| Active baseline (unchanged) | `occ-preservation-2026-12-20-main-166` |
| Baseline observation digest | `715c73e855fd23b134b350173bcd048d500a731138fade1dc22ed60a803c4937` |
| Final observation digest | `0777a7324d396c7dc8555ff8f1de2e7b6df118feaf45f1e0ab94529cc1b35dff` |
| Final comparison digest | `0ef0a9571907fb197c07baee9999c745f4673f43f5ec3c442729003e2f9f2477` |
| Final comparison | 234 added, 21 modified, 10 removed, 0 relocated; **31 require review** |

The baseline file and its approval history were not edited. No decision was
added to `preservation-review-decisions.json`, and no baseline approval was
created. The preservation gate therefore remains **open and red**:
`tests/evidence/test_content_preservation.py::test_no_unreviewed_content_changes`
reports 31 items for a maintainer decision. This is the expected review state,
not a successful gate and not something to bypass. The workflow tests no longer
pin the active baseline or require the live comparison to stay unapproved:
isolated fixtures exercise pending review, a valid decision, invalid/stale
decisions, promotion and a legitimately accepted current comparison. A real
maintainer decision can therefore clear the gate without editing a test. The
review-state digest check reads the archived
[Phase 1 comparison snapshot](../preservation-comparisons/phase-1a-1b-review-2026-12-20.json),
not the evolving live comparison.

The removed items are all `page-link` entries: two old hero link labels were
replaced by the approved calls to action, and eight glossary links moved to the
new first occurrence of their acronym. The glossary destinations still exist and
the global occurrence counts are unchanged. There are **no removed anchors, no
removed prose blocks and no removed source, evidence, licensing or contract
entries**. The machine comparison is the authority for block-level details; the
[content change register](content-change-register.md) records the editorial
review.

## Phase 1A: home page

- Changed the H1 to **Better connected care. More choice for everyone.** and
  retained **Care first. Choice always.** as the supporting eyebrow and brand
  statement. Page title and description follow the new introduction.
- Replaced the old acronym-first opening with one consolidated purpose
  paragraph, placed before the actions. The old "Healthcare organizations should
  be able to..." qualification is retained in the
  `#lifelong-information` section. The primary and secondary actions are now
  **Find your institution's starting point**
  → `adoption.html#adoption-entry` and **Explore what better care could look
  like** → `journeys.html`; a text link goes to `architecture.html`.
- Added, in the reviewed order: `#lifelong-information`,
  `#institutional-starting-points`, `#what-institutions-can-work-towards`,
  `#open-source-limits`, and `#responsible-ai`.
- Kept the WHO/ITU reference, architecture, four freedoms, patient problems and
  journeys, six commitments, AI agent route, foundations, ecosystem, and
  feedback sections. Their existing anchors remain.
- The four institutional perspectives link to relevant existing material. They
  are contexts, not four architectures. The Indigenous entry point carries an
  explicit statement about distinct governance rights and no implied consultation
  or endorsement.
- The objectives are qualified as objectives rather than guaranteed outcomes.
  Open source is presented with its limits; AI is connected to structured,
  meaningful, accurate, accessible information and independent evaluation. The
  public MCP knowledge API is explicitly not a source of patient records.

### Primary-action landing assessment

The primary action previously jumped straight to `#starting-points`; the new
`#adoption-entry` was above it and most newcomers would never see it. The home
primary action now targets `adoption.html#adoption-entry`. That landing starts
with the plain-language purpose, the short terminology orientation and a
visible **Follow the four-step pathway** action before the existing three
starting points. Both `#adoption-entry` and `#starting-points` remain, and the
home institutional card and "See three practical starting points" link still
reach `#starting-points` directly. No anchor was removed or renamed.

## Phase 1B: adoption route

- New page title and H1: **Modernize one useful service at a time.** The retained
  **Start small. Keep your options open.** sentiment opens the existing lede.
- Added `#adoption-entry` with the approved primary/secondary routes, a
  short plain-language orientation to openEHR, FHIR and SNOMED CT, and a
  qualification that reading the page does not establish readiness. The
  existing lede containing the EHR/openEHR wording was retained there; the page
  heading now uses a plain-language lede. **Follow the four-step pathway** is
  a visible secondary action beside **Find a starting point**.
- Moved the existing `#starting-points` section from 3.55 to 1.62 viewport heights
  at 1366 × 768. Its original text, cards and anchor are unchanged.
- Added `#first-step-pathway` (identify a problem, understand current systems,
  evaluate one bounded service, validate before expanding) and linked the
  existing transition, migration-readiness, authorization-readiness and
  implementation-playbook detail.
- Introduced the Strangler Fig idea in plain language before its name in the
  early `#strangler-fig-overview` section. Its detailed diagram, text
  alternative and warnings are retained. Added the plain-language data-first
  entry before its existing detailed guidance.
- Added an illustrative community follow-up assessment example using the
  existing OCC example. It is labelled illustrative and explicitly does not
  establish clinical safety, production readiness or lossless migration.
- Added `#what-to-investigate-first` with links to existing guidance for
  readiness, clinical leadership, participation, discovery, procurement,
  migration assurance, authorization, governance, sustainability and
  implementation evidence.
- Moved terminology and programme detail below those practical routes and
  corrected "below" to "above" in the sentence that points at the relocated
  `#starting-points` section.

## Usability and search

See the [usability report](usability-report.md) for every before/after figure.
At 1366 × 768 the complete home primary button moved from 952–1002 px to
678–728 px (bottom at 0.95 of the viewport); at 390 × 844 the whole button
moved from 1079–1129 px to 789–839 px (0.93–0.99). The action fits completely
in the initial viewport at 1366, 1363, 768 and 390 px widths. At 320 × 800 it
still does not fit (902–973 px). Adoption `#starting-points` moved from 3.55 to
1.62 viewports at desktop. Strangler Fig and data-first material moved much
earlier while their detailed destinations remain long-scroll sections. There is
no horizontal document overflow at any measured viewport. The header occupies
45–47% of the mobile initial viewport; its navigation was not changed.

The existing search was not redesigned. The [search evaluation](search-evaluation.md)
records 12 ordinary-language queries: 11 found an expected page in the top eight
results. "Avoid vendor lock-in" found Sandbox and Adoption rather than the
expected home/architecture/software pages; this is recorded as a miss and an
open question, not hidden.

### CI-found 320 px reflow repair

The first GitHub Actions accessibility run found an 8 px horizontal document
overflow on the adoption page at 320 px: its new nested step list had a
min-content width eight pixels wider than the grid column under the runner's
font metrics. The local macOS Chromium had not shown it. The shared CSS now
sets `.steps { grid-template-columns: minmax(0, 1fr); }` and
`.steps li { min-width: 0; }`. Local reflows and the 31-page accessibility suite
pass after that change. The GitHub Actions accessibility workflow also passed
after the fix. Both `test` workflows still fail only on the expected
`test_no_unreviewed_content_changes` gate; the preview deployment and AccessLint
checks pass.

## Verification

- `python3 tools/build.py`: 433 knowledge documents, 5,422 relationships.
- `python3 tools/build_site_search.py`: Pagefind 1.4.0, 30 pages, 30 source hashes.
- `python3 tools/check.py`: 32 pages, 30 Pagefind pages, all local targets resolve.
- `python3 tools/validate_catalogue.py`: 30 blocks, 12 WHO components, 82 software
  records, 5 assessments.
- `python3 tools/validate_schemas.py` (the repository's environment): 226 records
  across 22 schemas.
- `python3 -m unittest discover -s tests/evidence -p 'test_*.py'`: 256 tests ran;
  **255 passed, 0 skipped, 1 expected pending-review failure**, the
  unreviewed-content gate, plus all 18 Phase 1 workflow/content tests passing.
  No other defect remains in this run. The baseline is not pinned by a test
  (no test requires an unapproved live comparison). Do not report this as a
  passing suite until a maintainer records a decision.
- `tests/a11y.mjs`: 31 pages, 0 failures, axe-core 4.14.1 0 violations, reflow,
  skip, focus and site-search checks passed. Automated evidence only.
- `tests/usability.mjs`: 30 page/viewport measurements, no page errors, zero
  horizontal overflow.
- Knowledge search/discovery/evaluation/transition-planner and MCP parity/Worker
  checks: passed locally (the post-change command results are recorded in the
  handover). `node tools/mcp_card.mjs --check` and
  `node tests/agent/shim_test.mjs` also passed.
- **CI sequencing:** both GitHub Actions test jobs stop at the expected evidence
  gate, so their later MCP Worker, discovery-card, parity, knowledge
  search/transition/discovery/evaluation and shim steps are skipped until a
  maintainer decision clears the gate. Their local equivalents all passed; this
  is separately stated so a skipped CI step is not counted as a pass.

## Files and review material

- [Targeted usability report](usability-report.md)
- [Content change register](content-change-register.md)
- [Expert walkthrough](walkthrough.md)
- [Search evaluation](search-evaluation.md) and its [raw JSON](search-evaluation.json)
- [Machine-readable review state](review-state.json)
- [Before measurements](usability-before.json) and [after measurements](usability-after.json)
- [Before screenshots](screenshots/before/) and [after screenshots](screenshots/after/)
- [Preservation comparison](../../../docs/content-design/preservation-comparison.md)
- [Immutable Phase 1A/1B comparison snapshot](../preservation-comparisons/phase-1a-1b-review-2026-12-20.md)
- [Handover](../../handover/2026-12-20-content-design-phase-1a-1b.md)

## Open questions for the next iteration

- Validate the new headline and introduction with actual hospital, clinic,
  regional, Indigenous-community, ministry and procurement participants. The
  walkthrough here is an expert desk review, not representative research.
- Test whether readers understand "electronic health record", "open standards",
  "open source" and "data sovereignty" in the intended context, and whether the
  page still reads clearly at increased text size with a screen reader.
- Decide whether the long-page destinations behind the new early links need
  further progressive-disclosure work in Phase 1C or a later phase; do not do it
  here.
- Decide whether "Avoid vendor lock-in" should have a clearer direct result, and
  whether the existing search's 50-record cap and 20-record display need
  attention later. Search redesign is out of scope for this phase.
- Record a maintainer review decision for the exact comparison (31 items) before
  merging or considering baseline promotion. Do not promote the baseline in this
  change.
