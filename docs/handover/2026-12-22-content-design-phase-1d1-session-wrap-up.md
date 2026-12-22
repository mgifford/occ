# Handover: Phase 1D.1 content-design session wrap-up

Date: 2026-12-22. Status: **complete and merged.** The Phase 1D.1 Adoption
page-navigation pilot merged in PR [#188](https://github.com/mgifford/occ/pull/188)
as `18543da7`, and its post-merge close-out merged in PR
[#191](https://github.com/mgifford/occ/pull/191) as `7d608179`. Current main at
the time of this snapshot is `7d6081795cc83bf7c879135e616f0c9b4722b27a`.
Scope: the Phase 1D.1 implementation, review, merge and baseline promotion on
2026-12-21. This is a session snapshot, not a new review or authorisation for a
later phase.

## Outcome

- **Implementation:** Adoption now has one local `On this page` landmark with
  two visible primary shortcuts, six secondary task shortcuts in a native
  `<details>`, and a complete 25-section contents list generated from the
  actual section IDs and h2 text. Three contextual guidance asides add six
  validated links. No JavaScript or runtime dependency was added.
- **Merged PRs:** [#188](https://github.com/mgifford/occ/pull/188) merged as
  `18543da7`; the close-out
  [#191](https://github.com/mgifford/occ/pull/191) merged as `7d608179`.
- **Active baseline:**
  `occ-preservation-2026-12-21-phase-1d1-adoption-navigation`.
- **Promoted observation:**
  `dfd87b8fd28ec628d74905cc3fdb64e697274339ddb8edc001de2a5443f7c652`.
- **Post-promotion comparison:** **0 added, 0 modified, 0 removed, 0
  relocated, 0 require review**. The previous
  `occ-preservation-2026-12-21-snowstorm-xroad` baseline is archived.
- **Decision:** `phase-1d1-adoption-navigation-snowstorm-final-2026-12-21` is
  archived at
  [`preservation-comparisons/phase-1d1-adoption-navigation-2026-12-21.decisions.json`](../content-design/preservation-comparisons/phase-1d1-adoption-navigation-2026-12-21.decisions.json);
  the active decision list is empty for the promoted baseline.
- No Phase 1D.2 or 1D.3 work was started.

The approved pre-promotion comparison was **79 added, 7 modified, 0 removed,
0 relocated**: five shortcut-label blocks changed structural kind from `text`
to `li` with the same wording and destinations, `assets/site.css` gained the
scoped component styles, and `pagefind/pagefind-entry.json` was rebuilt. All
seven review items were accepted. Details remain in the
[pilot report](../content-design/phase-1d1-adoption-navigation/README.md) and
[change register](../content-design/phase-1d1-adoption-navigation/change-register.md).

## What changed

- `tools/build.py`: reusable `section_navigation_items()`,
  `render_section_links()`, `render_page_contents()`, `related_guidance()` and
  `append_section_guidance()` helpers; Adoption-only call sites and data.
- `assets/site.css`: scoped `.page-contents` and `.related-guidance` styling.
- `adoption.html`, `pagefind/*`, `docs/content-design/content-inventory.json`,
  observation and comparison: regenerated from source; no hand edits.
- Tests and evidence: `tests/page_navigation_test.mjs`, independent evidence
  tests, metrics/screenshot/walkthrough scripts, and an accessibility workflow
  step.
- Documentation: the Phase 1D.1 report evidence directory, baseline approval,
  archived decision, archived previous baseline, status updates and lessons.
- The earlier main updates were retained through a merge and re-review:
  Snowstorm/X-Road arrived as main `2c2c29af` before the final comparison was
  approved. The earlier OpenCR-baseline snapshot is preserved as superseded.

### One session-hygiene note

After PR #188 was merged, a docs-only status commit `b3b24303` was pushed to
the original implementation branch. It is **not in main**; its push workflow
passed, and PR #191 superseded its status notes. The branch can be deleted
after checking that nothing else needs it. The authoritative final state is
main `7d608179` / PR #191.

## Verification

- On the merged main tree: **344 evidence tests passed, 0 failures**;
  `tools/check.py` passed 32 pages with all local targets resolving.
- Page-navigation suite: **105 checks, 0 failures**, axe-core 4.14.1 zero
  violations in light and dark.
- Existing navigation suite: **689 checks, 0 failures**; existing accessibility
  suite: **31 pages, 0 failures**.
- Catalog validation passed (30 blocks, 12 WHO components, 82 software,
  7 assessments); schema validation passed (229 records across 23 schemas).
- CI before PR #188 merged: all required checks passed on `b0cad297`.
  Close-out PR #191 passed Accessibility (including the page-navigation
  suite), both MCP smoke-test workflows, Deploy Worker and AccessLint.
  After the close-out merge, main `7d608179` passed MCP smoke, Accessibility,
  Deploy Worker and Deploy to GitHub Pages.
- Ten expert task walkthroughs reached the expected section from both home and
  direct arrival; 10/10 worked without search. This is a desk check, not
  participant research.
- The 12-query search evaluation keeps 11/12 top-eight expectations before
  and after, with one recorded ordering shift: Adoption moves 5→7 for
  “Clinical data portability”, still in the top eight. No search algorithm,
  weighting or configuration was changed.

## Outstanding and how to resume

- **Manual accessibility remains untested:** VoiceOver/Safari, NVDA, TalkBack,
  physical touch, real browser zoom and real-OS high contrast are still
  tracked in [issue #173](https://github.com/mgifford/occ/issues/173). The
  automated evidence is not a WCAG conformance claim.
- Keep these known review findings visible:
  - placement after the introduction puts the first primary shortcut 55 px
    later at 1366×768 than the old action row (still below the initial fold);
    the existing home CTA route brings it into view at 1366×768, 1363×936,
    768×1024 and 390×844, not fully at 320×800;
  - “Assess institutional readiness” points to migration readiness, not
    authorization readiness; “Plan procurement” points to modular acquisition
    packages, not either named procurement section. Both correct targets are
    in the complete list.
- Resuming content design requires a new maintainer decision. Do not start
  Phase 1D.2 or 1D.3, promote another baseline, or treat this wrap-up as
  authorisation for a later phase.

## Lessons learned

- **Resolve generated conflicts by regenerating from merged source, not by
  hand-merging snapshot data.** The new Snowstorm/X-Road main changed the
  baseline and the generated comparison/Pagefind files. Merge the source and
  rerun the build, search build and inventory; then re-anchor the review to the
  new baseline. See the
  [Phase 1D.1 lessons](../lessons/content-design-phase-1d1.md), linked from
  the [lessons index](../lessons/README.md).
- **Re-check the PR state before pushing another commit after checks turn
  green.** A maintainer can merge immediately. The docs-only status commit
  pushed to the old branch after PR #188 merged did not land; start a fresh
  branch from main for follow-up work instead.

## Related records

- [Phase 1D.1 pilot report](../content-design/phase-1d1-adoption-navigation/README.md)
- [Phase 1D.1 change register](../content-design/phase-1d1-adoption-navigation/change-register.md)
- [Phase 1D.1 review state](../content-design/phase-1d1-adoption-navigation/review-state.json)
- [Phase 1D.1 handover](2026-12-21-content-design-phase-1d1-adoption-navigation.md)
- [Baseline approval](../content-design/baseline-approvals/2026-12-21-phase-1d1-adoption-navigation.json)
- [Active baseline](../content-design/preservation-baseline.json)
- [Durable Phase 1D.1 lessons](../lessons/content-design-phase-1d1.md)
- [Lessons index](../lessons/README.md)
- [Content-design index](../content-design/README.md)
