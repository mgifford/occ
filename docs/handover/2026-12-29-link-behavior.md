# Handover: source links and external link marking

Date: 2026-12-29. Status: merged in
[#210](https://github.com/mgifford/occ/pull/210). Follows
[#209](https://github.com/mgifford/occ/pull/209), which added the source data.

## What changed

- **Source links.** The first suitable mention of a standard, terminology, specification or
  organization on a page is followed by a link to its official source. Each glossary entry shows its
  source once. The build adds 142 links across the pages.
- **External links.** Every link that leaves the site has one inline SVG icon with the text alternative
  "external site". `tools/links.py` holds both rules; the [style guide](../style-guide.md#links)
  describes them.
- **Clearer link text on `software.html`.** "Visit" and "Yes" now show the destination and carry the
  project name for people who hear links out of context.
- **Same tab.** The 14 DPG and OHS links that opened a new tab no longer do.
- **Fix:** 32 evidence links on `architecture.html` were shown as raw HTML text. They are links now.
- `404.html` is not generated, so its two external links were marked by hand.

## Decisions (Mike Gifford, 2026-12-29)

- `software.html` gets an icon on every external link, not one group for each record.
- A mention inside a longer name, or in a software record, gets no source link. Not every page needs
  one for WCAG.
- There are no exceptions to the external rule. The repository on GitHub and the OLN site are external.
- No sentence explains the icon, because people generally recognize it. This replaces the
  original request for one.

## Verification

- `tests/evidence/test_links.py` covers the rules and all 32 pages.
- Building twice gives identical output.
- axe, keyboard, 320 px reflow, dark mode and enlarged text: no failures in the three CI browser suites.
- No icon was separated from its word at 320, 768 or 1280 px. Forced colors and print were checked
  by eye on one journey page.
- HTML size: 3,009,176 bytes before, 3,291,147 after.
- Mike Gifford approved the content-preservation comparison on 2026-12-29, after the merge. It was
  promoted as `occ-preservation-2026-12-29-link-behavior`
  ([approval](../content-design/baseline-approvals/2026-12-29-link-behavior.json)).
- **Not tested: any screen reader.** Names were read from the browser's accessibility tree only.

## Outstanding

- Test the icon and the "Visit" and "Yes" links with a screen reader.
- Names without an acronym were decided later that day: see
  [names and accessibility statement](2026-12-29-names-and-accessibility-statement.md), which also
  fixes a layout fault from this change.

## Lessons learned

- Test generated links on every page and by their spoken name — [full entry](../lessons/2026-12.md#test-generated-links-on-every-page-and-by-their-spoken-name-2026-12-29)

## Related records

- [Glossary official sources](2026-12-29-glossary-official-sources.md)
- [Glossary and first-use definitions](../glossary.md)
