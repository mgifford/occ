# Lessons learned: December 2026 cycle

Status: retrospective, 2026-12-07; a research-source entry was added 2026-12-10 and process lessons on 2026-12-15. This records project lessons, not validated findings about OCC.

## What worked

### Separate the information types

The software catalogue improved when four questions became separate:

- What can the software do?
- Where might it fit in OCC?
- What repository signals are visible?
- What has been assessed?

Keeping capabilities, building-block mappings, Community Health and assurance separate prevented a
strong repository score from looking like clinical, security or accessibility approval.

### Make absence visible

The DPI Ecosystem Atlas comparison showed why `0` is a poor default for missing information. OCC now
shows coverage, names unmeasured signals and uses `Not assessed` for accessibility assessment. Missing
evidence must be named, and any scoring rule for an unknown must be stated.

### Use one reusable component

Building the Community Health panel once and rendering it for every software record was more reliable
than styling individual cards. It made consistency, responsive behaviour, provenance and accessibility
checks possible in one place.

### Generate the static site and test the output

The dependency-free build continued to pay off. The build, catalogue validator, search regressions,
MCP smoke test, axe checks and reflow checks caught real defects:

- duplicate Community Health landmarks;
- low-contrast glossary links on dark diagrams;
- missing keyboard focus on scrollable tables;
- stale health counts and missing assessment acceptance criteria.

### Treat accessibility as part of the work

The anchor links, H3 permalinks, table sorting, skip link, focus states, no-JavaScript behaviour,
forced-colours treatment and glossary definitions improved usability for everyone, not only disabled
people. Automated checks were useful, but the contrast and landmark defects still required interpreting
the rendered page.

### Record review limits

The assessment starter pack now states what has not been done: no environment, fixture, assessor,
date or result. That is more trustworthy than an empty “passed” claim.

## What caused friction

### Long-lived branches

Many branches remained after their PRs merged. Several features were branched from other open features,
so merging one PR made the next one conflict. This cost time and produced a large local branch list.

### Generated files in merge conflicts

HTML, API and catalogue files conflict whenever source data or the generator changes. Resolve the
source, rebuild, then regenerate. Do not hand-merge generated output unless the source cannot be rebuilt.

### Roadmap drift

The roadmap said “45 of 47” after the scoring change had reduced the number to 44. It also lagged behind
the glossary and Community Health work. Counts and progress statements need a check whenever the
underlying snapshot changes.

### Mixing a visual refactor with data research

The catalogue redesign and capability research were both valuable, but combining them in one review
made the diff large. Keep data model, visual component and research batches separate when possible.

### Automatic definitions need context

First-use acronym expansion improves comprehension, but automatic text replacement needs exclusions for
links, code, tags, SVG and existing expansions. The glossary is the authority; the page treatment is a
convenience.

### Research sources can look reviewed (2026-12-10)

Five research records merged several papers under one `url`, one `authors` line and one year, so a
citation could be wrong while the record still read as reviewed. One identifier resolved to a different
paper than the authors named. An Indigenous record credited an anonymous "team", the wrong year and no
country. A caregiver record dated a 2018 study to 2023. All ten records shared one `verified_at` date
although two of the pages had returned bot challenges.

The cause was procedural, not technical. Nothing required one record to mean one source, nothing
required an identifier, and `verified_at` recorded when a record was edited rather than when a source
was read. A validator cannot supply a missing read; a plausible citation can survive every automated
check.

What changed: one source per record; `pmid`, `pmcid`, `retrieval` and a nullable `verified_at` in the
schema; figures published only for reviewed records; `tools/check_citations.py` for identifier-backed
checks; and the seven-step research checklist in `GOVERNANCE.md`, `CONTRIBUTING.md` and
`docs/data-format.md`. A blocked page is recorded as blocked, without a verified date.

### Data invariants live outside the validator (2026-12-15)

The research-source pass was green on every check in its own done-when list, then failed in CI twice.
`tests/knowledge/search_test.mjs` requires `counterevidence` on every research record; two split records
held an empty array, and the generated document omits empty values, so they published with no stated
limit. Fixing that exposed `tests/knowledge/eval_test.mjs`, which still required `verified_at` on every
record even though the new schema allows none for a blocked page.

Three things generalise:

- A schema-valid record is not invariant-valid. Run every step of the MCP workflow for a data-shape
  change, not only the Python suite and the task's own test list.
- An empty array in a source record can be absent from the published document. If a field is part of
  the evidence contract, state the limit rather than leaving it empty.
- Adding the validator rule before correcting the data was worth it: the rule immediately caught three
  blocked records that still carried a date from the previous pass.

Two smaller traps from the same pass. A `review_note` that explained which figures had been removed
republished those figures through the API; keep figures out of notes or out of the published view.
Identifier lookups need conventions: PubMed gives the issue year where Crossref gives the online-first
year, a shortened title does not compare equal to the source title, and a PMCID can resolve to a
different paper than the attribution claims. `tools/check_citations.py` now encodes those.

## Practices to keep

1. Start from a short-lived branch created from current `main`.
2. Rebase or merge `main` before the final push.
3. Keep evidence, capability, community health and assurance claims separate.
4. Never present missing data as a measured zero. Exclude the four unread signals, label an unreadable repository fact `Unknown`, and publish the rule when an unknown still contributes zero to a score.
5. Publish source, date, method and coverage for every scored profile.
6. Add an acceptance criterion before adding a test.
7. Run the smallest meaningful check and record what was not tested.
8. Rebuild generated HTML and API artifacts after every source merge.
9. Update roadmap counts from the generated data, not memory.
10. Delete merged local branches and prune worktrees regularly.
11. Keep accessibility defects and manual review gaps visible.
12. Prefer static HTML, native controls and no new runtime dependency.
13. For a data-shape change, run every step of the MCP workflow; a schema-valid record is not
    invariant-valid.
14. Do not leave a required evidence field as an empty array; the generated document may omit it.
15. Keep figures out of review notes, or keep review notes out of the published view.
16. Check the identifier first: a plausible citation can survive every automated check.

## Cleanup status

- Local merged branches were deleted and remote-tracking branches pruned.
- No extra Git worktrees remain.
- Four pre-existing unmerged local branches were retained for review:
  `feat/glossary-first-use`, `feat/patient-assurance`, `feat/software-health` and `feat/terminology`.
  `feat/seo-aeo-task` was merged but not deleted; remove it after a final check.
- Remote branches were not mass-deleted. Review merged remote branches before removing them.

## Open work

The next real constraints are human and external:

- manual screen-reader and assistive-technology review;
- clinical and terminology review;
- assessor and environment assignment for the five proposed tests;
- Search Console and crawler-policy verification;
- DHIS2 execution;
- seven parked software licences;
- the remaining 19 capability records;
- owner review of the 13 proposed research records: `reviewed_by`, the four blocked sources (NHS,
  AHRQ, OECD, JMIR), and the carried-over findings flagged in `review_note`.

The build phase is substantially complete. The next phase is evidence, review and accountable claims.
