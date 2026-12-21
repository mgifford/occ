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
3. **`data-pagefind-ignore` should cover the new duplicate list, not the old
   link text it replaces.** Ignoring the whole local navigation would also
   remove previously indexed introductory shortcut labels. Apply the exclusion
   to the 25-entry duplicate list (and new contextual asides), leave reused
   shortcut text in the index, and compare the search evaluation before and
   after.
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
