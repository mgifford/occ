# Content-design Phase 0 lessons

Recorded: 2026-12-19. These lessons come from the content-design baseline and the
small corrections in the [Phase 0 handover](../handover/2026-12-19-content-design-phase-0.md).
They describe practice for later phases; they are not findings about patients,
clinicians or any institution.

1. **Measure a reproducible baseline before restructuring.** Record the date,
   commit, snapshot, browser and exact counting method with the numbers. A word
   count is not a quality target. The [inventory method](../content-design/content-inventory.md#counting-method)
   makes the same HTML produce the same result.
2. **Preserve content, not just identifiers.** Pages, fragments, record IDs, prose,
   table rows, structured fields, source references and evidence qualifications can
   disappear independently. The [preservation baseline and observation](../content-design/content-preservation.md)
   and their tests check the same public surface that readers and agents use.
3. **A baseline must be renewable by a reviewed change.** Additions should pass.
   Deliberate corrections update the manifest in the same pull request with a
   reason. A test that forbids every change becomes a reason to delete the test.
   See [content preservation](../content-design/content-preservation.md).
4. **Fix the vocabulary or generator, not the generated pages.** Three HTML pages
   called WHO SMART Guidelines by the SMART on FHIR expansion. The root cause was
   one ambiguous glossary term applied by the first-use generator. The fix added a
   distinct term and a context guard, then regenerated. See
   [editorial issues](../content-design/editorial-issues.md#1-verified-terminology-issue-who-smart-guidelines).
5. **Derive a register's count from its authoritative data and validate the
   relationship.** G14's seven-record count and list did not follow the 16 unknown
   license records in `data/software.json`. Updating the backlog alone would let it
   drift again. `tools/validate_catalogue.py` now checks G14 against the software
   records; the evidence and next action for each record remain in the backlog.
6. **An evidence file is not discoverable evidence.** The newer synthetic migration,
   ITS-SQL and ANC work existed in `demo/` and handovers but was absent or uneven
   on public entry pages. Record the gap before adding a marketing summary; do not
   promote a synthetic result into clinical validation. See
   [editorial issues](../content-design/editorial-issues.md#4-modern-experiment-evidence-is-not-reflected-in-enough-public-entry-points).
7. **Usability measurements are diagnostic, not compliance.** The Playwright
   baseline records scroll and layout positions at five viewports. It is separate
   from the accessibility suite and makes no WCAG conformance claim. See
   [usability baseline](../content-design/usability-baseline.md).
8. **Apply the repository close-out in the same change.** The baseline, the
   corrections, the handover and these lessons are one reviewable Phase 0 change.
   Do not let a merged change wait for a later reconstruction of what was learned.

## Phase 0.1 lessons: observe substantive content

Recorded: 2026-12-20. The detailed record is the
[Phase 0.1 handover](../handover/2026-12-20-content-design-phase-0-1.md).

1. **Never let the inventory generator write the approved baseline.** A single
   command that refreshes both an observation and its comparison target can hide
   the very loss it is meant to detect. Keep the historical baseline immutable to
   normal regeneration, and make promotion a separate, documented act.
2. **Protect the content, not just the identifier.** Keep hashes and short excerpts
   for ordered prose blocks, table rows, alt text, structured fields, source
   values and contracts. A surviving heading, anchor, URL or record ID says
   nothing about whether the paragraph below it still exists.
3. **Separate actual targets from references to them.** A link is evidence of an
   intention, not evidence that the target exists. A declared redirect is not a
   redirect unless a public HTML response implements it and the destination works.
4. **Compare whole record fields, not a hand-picked list of qualification names.**
   Evidence boundaries live in fields such as implementation evidence, offline
   limitations, source references, licensing metadata and assessment results.
   Missing one of those is not a cosmetic omission.
5. **Tie review decisions to an exact observation.** A general “reviewed” note
   must not approve every future edit. Bind the decision to baseline and
   observation digests, require a reason, and expect a new decision after any
   change. Additions and formatting changes can remain frictionless.
6. **Make the first comparison explicit.** Say which baseline is being compared
   with which main state, and acknowledge current-main changes as their own
   reviewed decision rather than silently rolling them into the historical
   baseline.
7. **Use isolated negative controls as the specification.** Removing a paragraph,
   table row, limitation, source, anchor, linked document or MCP destination must
   fail in a copy or temporary fixture, not in the real site. Also test additions,
   formatting-only changes and documented corrections so the safeguard does not
   become a ban on maintenance.

## Phase 0.1 follow-up lessons: routine maintenance

Recorded: 2026-12-20 after the Phase 0.1 review.

1. **A baseline that never advances stops protecting accumulated work.** Keep the
   historical snapshot, but promote a reviewed current observation through the
   explicit approval workflow when accepted changes become the new normal.
   Otherwise content added after the old snapshot can later be removed without
   showing as a loss.
2. **Protect volatile destinations without freezing volatile content.** An MCP
   resource ID and destination path are contractual; a monthly software-health
   snapshot is not. Compare stable resource contents, but let declared volatile
   snapshot bytes refresh without failing the preservation gate.
3. **Every scheduled rebuild must rebuild the derived artefacts its checks
   require.** When Pagefind is part of `tools/check.py`, the snapshot workflow
   must run `build_site_search.py` after `build.py`, then refresh the preservation
   observation/comparison, before checking. The workflow should include the
   comparison in review, never approve it.
4. **A compatibility anchor needs a real public target.** Keeping a link to a
   removed ID in a report is not enough. Restore the public element (here
   `search.html#knowledge-query`) so the deep link resolves, even if the old
   control itself is gone.
5. **A reviewed branch can still fall behind main.** After PR #160 was reviewed,
   main gained PR #166 (OpiCalc HMS), which also changed generated files. Merge
   current main before the final check, review the new comparison as its own
   upstream change, and promote the refreshed state so accepted additions are
   protected. Do not hand-edit a conflicted generated file to make CI green.
