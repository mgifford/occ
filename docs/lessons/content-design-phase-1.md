# Content-design Phase 1A/1B lessons

Date: 2026-12-20. Evidence: [Phase 1A/1B close-out handover](../handover/2026-12-20-content-design-phase-1a-1b-closeout.md),
[Phase 1A/1B handover](../handover/2026-12-20-content-design-phase-1a-1b.md),
[content change register](../content-design/phase-1a-1b/content-change-register.md)
and [usability report](../content-design/phase-1a-1b/usability-report.md).

1. **Lead with purpose and reach the action early.** A new visitor should meet
   the institution's problem and possible action before a standard's name or a
   detailed architecture diagram. Move the full explanation later or behind a
   link; do not delete it. Measure the primary action at the real viewport
   rather than assuming a shorter paragraph fixed the page.
2. **Measure an entry link and its destination separately.** A link near the top
   can still point 15 viewports down. Report both positions; call the summary a
   route, not a replacement for the detail.
3. **Reuse existing examples without promoting them.** An illustrative
   community follow-up pathway can help a reader see a first increment only when
   it remains labelled illustrative and its claims stay below the synthetic
   evidence boundary. Do not inherit clinical validation from a plausible story.
4. **Moving a section can change generated heading IDs.** Glossary first-use
   expansion changed "Extend your existing EHR" to an expanded heading when it
   became the first use. That would have silently removed
   `#extend-your-existing-ehr`. Keep the earlier first use (here in the
   introduction) and verify the anchor inventory, not just the text.
5. **Do not confuse a passing build with editorial approval.** The exact
   comparison had 32 review items. The gate failed as designed; the correct
   action was to return the comparison and the content change register to the
   maintainer, not to approve the baseline or weaken a test.
6. **Check reflow on the CI font metrics, not only a local macOS pass.** The new
   nested step list looked fine locally but was 8 px wider than 320 px on the
   GitHub Linux runner. A grid track needs `minmax(0, 1fr)` and its items need
   `min-width: 0`; use CI as another rendering environment, not noise.
7. **Test the review workflow with fixtures, not the live approval state.** A
   test that requires today's comparison to stay unapproved, or pins the current
   baseline ID, makes a legitimate future approval look like a regression. Test
   pending, valid, stale/invalid and promotion behavior on isolated inputs so a
   real maintainer decision can clear the normal gate.
8. **Scope component counters to direct children and inspect nested computed
   styles.** A `.steps li` descendant selector leaks step cards and counters into
   nested candidate questions, turning Step 2 into 06; axe may not flag the
   visual and semantic noise. Scope the counter/card rules to `.steps > li`,
   remove duplicate authored numbers and test the rendered computed markers at
   desktop, mobile, dark and forced-colours settings.
9. **A merge is not a preservation decision.** Check the decision file and
   post-merge CI after a PR lands, keep the reviewed snapshot immutable and
   report later changes as a separate delta. A legitimate decision and baseline
   promotion remain explicit, named human actions.
