# Content-design Phase 0 lessons

Recorded: 2026-12-19. These lessons come from the content-design baseline and the
small corrections in the [Phase 0 handover](../handover/2026-12-19-content-design-phase-0.md).
They describe practice for later phases; they are not findings about patients,
clinicians or any institution.

1. **Measure a reproducible baseline before restructuring.** Record the date,
   commit, snapshot, browser and exact counting method with the numbers. A word
   count is not a quality target. The [inventory method](../content-design/content-inventory.md#counting-method)
   makes the same HTML produce the same result.
2. **Preserve content by identity, not just by file count.** Pages, fragments,
   record IDs, URLs, search records, relationships and evidence qualifications can
   disappear independently. The [preservation manifest](../content-design/preservation-manifest.json)
   and its tests check the same public surface that readers and agents use.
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
