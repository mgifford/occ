# Phase 1D.1 Adoption page-navigation lessons

Date: 2026-12-21. Evidence:
[Phase 1D.1 pilot](../content-design/phase-1d1-adoption-navigation/README.md),
[handover](../handover/2026-12-21-content-design-phase-1d1-adoption-navigation.md)
and [page-navigation test](../../tests/page_navigation_test.mjs).

1. **Derive a complete contents list from generated section metadata, not a
   hand-maintained outline.** Read the actual top-level section IDs and `h2`
   text; use a second independent test to compare that list with the rendered
   page. A second label list grows wrong silently, and comparing a helper with
   itself proves nothing.
2. **Keep primary task links visible and put the long list behind native
   disclosure.** Two task shortcuts stay visible; the complete list is one
   native `<details>` with no custom `aria-expanded`, no menu role, no focus
   trap and no JavaScript. It works in the same shape without script.
3. **`data-pagefind-ignore` should cover new navigation copy and the duplicate
   list, not the old link text it replaces.** Ignoring the whole local
   navigation would also remove previously indexed introductory shortcut
   labels. Apply the exclusion to the new-only navigation chrome, the
   25-entry duplicate list and the new contextual asides; leave reused shortcut
   text in the index and compare the search evaluation before and after.
4. **Treat a changed block kind as a preservation review item, not as lost
   content.** Moving five link labels from direct text inside a `<div>` to
   `<li>` changes the block kind the comparison collects; it does not change
   their words, order or href. Report those five modified slots explicitly,
   verify there are no removed link entries, and do not hide the semantic
   change behind an “all additions” claim.
5. **Measure visibility where the reader arrives, after scrolling settles.**
   Smooth scroll makes immediate `getBoundingClientRect()` checks look failed
   or falsely visible. Poll for the intended target/in-view state and wait for
   scroll stability; record both initial page-top positions and the existing
   home-page link arrival separately. A page-top shortcut can be below the fold
   while the real home CTA route shows it comfortably.
6. **Keep a bounded pilot within its page boundary.** A shared page-head
   breadcrumb semantic change would touch every page. Review it, document the
   decision and the future path, but leave it alone when the authorised scope
   is one Adoption pilot. Do not add sticky, floating or scroll-script
   navigation to solve a local discoverability problem.
7. **An approval is bound to its exact baseline and observation.** While this
   PR waited, main advanced through PR #189 and the active baseline changed
   from OpenCR to Snowstorm/X-Road. The earlier comparison was retained as
   superseded and the new observation was explicitly approved again. Do not
   carry an acceptance across a changed baseline or observation.
8. **After merge, verify the merged tree and make baseline promotion explicit.**
   PR #188 merged as `18543da7`; the merged tree reproduced the approved
   observation exactly. The separate post-merge close-out recorded the
   baseline approval, archived the previous baseline and accepted decision,
   cleared the active decision list and regenerated an empty comparison. A
   merge alone did not promote the baseline.
9. **Resolve generated conflicts by regenerating from merged source.** When
   main advanced through PR #189, the conflicts included generated inventory,
   comparison and Pagefind files plus one narrative section. Merge the source
   and rerun the build, search build and inventory instead of hand-unioning
   counts, hashes or binary index files. Re-anchor the review to the new
   baseline and re-approve the resulting exact observation.
10. **Re-check the PR state before pushing after checks turn green.** A
    maintainer can merge as soon as the checks turn green. A docs-only status
    commit pushed to the old branch after PR #188 merged did not land in main;
    its content was superseded by the post-merge close-out. If the PR is
    already merged, start a fresh branch from main for follow-up work rather
    than pushing to the merged branch.
