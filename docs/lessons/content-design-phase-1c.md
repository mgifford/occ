# Phase 1C navigation lessons

Date: 2026-12-21. Evidence:
[Phase 1C handover](../handover/2026-12-21-content-design-phase-1c-navigation.md),
[navigation report](../content-design/phase-1c-navigation/README.md) and
[navigation test](../../tests/navigation_test.mjs).

1. **Make progressive enhancement the default state.** Render the hierarchical
   lists and all destination links in HTML. Keep JavaScript-only buttons `hidden`
   until the script has attached its handlers, then add the enhancement class.
   This means a missing or failed script leaves a readable, expanded list of
   real links rather than dead controls or empty navigation.
2. **Measure a responsive menu as a state and a focus problem.** When CSS hides
   the list at a breakpoint, a focused link can be removed from layout before
   the media-query callback runs. Remember the last focused element in the
   navigation and restore focus to the now-visible Menu button or first toggle;
   test resizing in both directions with focus inside the menu.
3. **Keep persistent actions outside the collapsed container.** Search lives
   beside the Menu control, not inside the list hidden at narrow widths. Opening
   the menu must not be a prerequisite for the Search destination.
4. **Do not use desktop centring that lets a flex child overflow to the left.**
   With `justify-content:flex-end`, a too-wide list starts before the nav's own
   left edge and overlaps the brand. Measure the actual bounding boxes at
   1366/1363 px, allow the nav flex item to grow, and keep a wrap fallback.
5. **A navigation change is not only colour or layout.** Test current-page and
   current-section state, `aria-expanded`, `aria-controls`, native button
   activation, tab order, closed-descendant visibility, forced-colours emulation
   and the no-JavaScript/blocked-script fallback. Axe does not prove any of those
   interaction states.
6. **Keep navigation data structural, not duplicated markup.** One ordered
   definition with ids, labels, paths and section matching feeds both desktop
   and mobile. Test the old-to-new destination set and resolved URLs on a nested
   journey page so relative-path regressions are caught.
7. **An additive navigation change still needs a preservation review.** New
   control IDs show up as added anchors, and the shared stylesheet is a modified
   linked resource. Explain those items, archive the exact observation and
   comparison, and leave the gate pending rather than promoting a baseline.
8. **Put persistent controls before a collapsible list in actual DOM order.**
   CSS-only visual reordering makes keyboard order disagree with the screen.
   A `.nav-controls` wrapper containing Menu then Search, followed by the list,
   keeps visual, DOM and Tab order aligned on both sides of the breakpoint.
9. **Check whether focus becomes hidden before restoring it.** A breakpoint
   change should leave focus on Search and other still-visible controls. Open
   the mobile menu (or focus the controlling button) only when the previous
   element would otherwise be lost; Escape should move focus only when it was
   inside the content that just closed.
10. **Model the relationship instead of forcing `aria-current`.** Exact pages,
    path-contained sections and related non-destination pages are different.
    Attach related pages to an existing destination in navigation data and
    describe the relation; do not pretend a link to another page is current.
11. **An approved digest is bound to its baseline and does not travel with a
    merge.** While PR #171 waited, main advanced through the assessment
    programme, CaboLabs, HAPI FHIR exchange and FerroEHR baselines. Each
    earlier approval was archived with its observation; the new comparison
    was regenerated and explicitly approved again. Never carry an acceptance
    across a changed baseline or observation.
12. **After merge, verify the merged tree and make promotion explicit.** PR
    #171 merged as `b8e2b4c5`, and its observation reproduced the approved
    FerroEHR-baseline digest exactly. The post-merge close-out recorded the
    separate baseline approval, archived the previous baseline and the final
    decision, cleared the active decision list, and regenerated an empty
    comparison. A merge alone did not promote the baseline.
