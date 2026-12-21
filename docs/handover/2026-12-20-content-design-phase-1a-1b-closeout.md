# Handover: Phase 1A/1B close-out

Date: 2026-12-20. Status: **complete — approved and baseline promoted**.
Branch: `content-design/phase-1-close-out`. Draft PR:
[#169](https://github.com/mgifford/occ/pull/169).

This is a new close-out record. The
[Phase 1A/1B handover](2026-12-20-content-design-phase-1a-1b.md) remains the
historical record of the published, merged PR #168 work. Neither record replaces
the other.

## What changed

- Corrected the shared `.steps` styling in `assets/site.css`: the base
  counter/card selector and the two dark-theme selectors now target
  `.steps > li`; the number marker is `.steps > li::before`. The earlier
  grid/min-width reflow guard remains for nested `li` elements.
- Removed the four duplicate authored `Step 1:`–`Step 4:` prefixes from the
  Phase 1B pathway markup in `tools/build.py` and regenerated `adoption.html`.
  The ordered list still has four direct `<li>` children, and each nested
  `ul.candidates` remains an ordinary bulleted list.
- Added the browser regression `tests/phase1_closeout_test.mjs`. It checks
  computed counters, pseudo-element content, nested padding and ordinary nested
  list markers in light desktop/mobile, dark desktop and forced-colours mobile.
  The before run failed all four contexts; the after run passed. Its JSON
  evidence and before/after screenshots are under
  `docs/content-design/phase-1a-1b-closeout/`.
- Added `tests/evidence/test_phase_1_closeout.py` for direct-child CSS scoping,
  absence of authored numbering and the four-step nested structure; updated the
  Phase 1 content test to stop looking for the old duplicate labels.
- Added the close-out records:
  [README](../content-design/phase-1a-1b-closeout/README.md),
  [change register](../content-design/phase-1a-1b-closeout/change-register.md),
  [review state](../content-design/phase-1a-1b-closeout/review-state.json),
  closeout delta, measurements, search evaluation and screenshots.
- Updated the content-design README and roadmap to distinguish Phase 0/0.1
  (complete), Phase 1A/1B (implemented and published), preservation close-out
  (complete after approval) and Phase 1C (not approved for implementation). Marked the
  Phase 1A/1B report/register and earlier handovers as historical records.
- Preserved the merged PR #168 review snapshot, previous baseline snapshots and
  all public anchors. No navigation, search or Phase 1C implementation changed.
  No new explanatory copy was added; the only content edits removed duplicated
  step labels.

## Preservation state and baseline history

- Current active baseline: `occ-preservation-2026-12-20-main-168`, approved by
  Mike Gifford on 2026-12-20 and promoted. The previous baseline
  `occ-preservation-2026-12-20-main-166` is archived; earlier
  `occ-preservation-2026-12-19`, `occ-preservation-2026-12-20` and Phase 0
  snapshots remain archived.
- Archived PR #168 review: observation
  `0777a7324d396c7dc8555ff8f1de2e7b6df118feaf45f1e0ab94529cc1b35dff`,
  comparison
  `0ef0a9571907fb197c07baee9999c745f4673f43f5ec3c442729003e2f9f2477`,
  234 added / 21 modified / 10 removed / 31 review items. No decision was
  recorded before or by the merge; the merged main MCP smoke test stopped at the
  gate.
- Close-out delta from the archive: 0 added / 0 removed / 6 modified / 0
  relocated; 4 prose blocks and 2 linked resources (`assets/site.css`,
  `pagefind/pagefind-entry.json`), all requiring review. See
  [change register](../content-design/phase-1a-1b-closeout/change-register.md)
  and `closeout-delta.json`.
- Final approved state: observation
  `b8f95c0461903d15460ea93f0299623329a6f1d2fc8386f1c50ca97b05f14ef4`,
  comparison
  `603744dab85062b26211195c1306b6e5dd6a59a01416b86acd485d2df6290dbf`,
  234 added / 21 modified / 10 removed / 31 review items. The promoted
  baseline is `occ-preservation-2026-12-20-main-168`.
- The decision `phase-1a-1b-closeout-2026-12-20` and the baseline approval
  `2026-12-20-phase-1a-1b-closeout.json` are recorded; the active decision list
  was cleared after promotion. The final and archived snapshots remain immutable
  under `docs/content-design/preservation-comparisons/`.

## Verification

| Check | Result |
| --- | --- |
| `python3 tools/build.py` | Passed; 433 knowledge documents and 5,422 relationships. |
| Pagefind build | 30 pages and 30 source hashes. |
| `python3 tools/content_inventory.py` | Regenerated observation/comparison; after approval the comparison is empty and the previous baseline is archived. |
| `python3 tools/check.py` | 32 pages, 30 Pagefind pages, all local targets resolve. |
| `python3 tools/validate_catalogue.py` | 30 blocks, 12 WHO components, 82 software records, 5 assessments. |
| Schema validation | 226 records across 22 schemas. |
| Evidence suite | **259 tests: all passed, 0 skipped, 0 failures.** |
| MCP / search / planner | Worker, discovery card, parity, knowledge search, software discovery, evaluation, transition planner and shim passed locally. |
| `tests/a11y.mjs` | 31 pages, 0 failures, axe-core 4.14.1, 0 violations; dark and reflow checks included. Automated only. |
| `tests/usability.mjs` | 30 page/viewport measurements, 0 page errors, 0 horizontal overflow at five viewports. |
| `tests/phase1_closeout_test.mjs` | Before failed all four contexts; after passed desktop/mobile light, desktop dark and mobile forced-colours. |
| Search evaluation | 11/12 expected top-eight results; "Avoid vendor lock-in" remains the recorded miss. |

The approving decision cleared the evidence gate. At approval commit `b2d9b99c`
both GitHub Actions test jobs pass all 259 evidence tests and then execute the
previously skipped MCP Worker, discovery-card, parity, knowledge search,
software discovery, evaluation, transition-planner and shim steps.
Accessibility, preview deployment and AccessLint also pass. No CI step remains
skipped after the decision.
No physical mobile, manual screen-reader, zoom or forced-colours test was run.
The 320 px primary action still ends at 973 px; navigation remains 15 items and
379 px tall on mobile.

## Outstanding

- PR #169 remains subject to normal review and merge. It was not merged
  automatically.
- Phase 1C is a proposed navigation/information-architecture exploration only;
  it is not approved for implementation. Issue #139 remains independent.

## Lessons learned

- Scope component counters to direct children and test computed nested-list
  markers, not only axe results; duplicate authored numbers can hide behind
  otherwise-valid ordered semantics.
- A merged PR is not a recorded preservation decision; check the decision file
  and the post-merge CI result, keep historical snapshots immutable, and report
  the delta from the reviewed snapshot separately from the final state.

See the durable entries in
[`docs/lessons/content-design-phase-1.md`](../lessons/content-design-phase-1.md).

## Related records

- [Close-out report](../content-design/phase-1a-1b-closeout/README.md)
- [Content change register](../content-design/phase-1a-1b-closeout/change-register.md)
- [Review state](../content-design/phase-1a-1b-closeout/review-state.json)
- [Archived PR #168 comparison](../content-design/preservation-comparisons/phase-1a-1b-review-2026-12-20.md)
- [Final approved comparison](../content-design/preservation-comparisons/phase-1a-1b-closeout-2026-12-20.md)
- [Content-design status and roadmap](../content-design/README.md)
- [Phase 1A/1B historical handover](2026-12-20-content-design-phase-1a-1b.md)
