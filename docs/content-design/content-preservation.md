# Content preservation baseline and comparison

Phase 0.1 separates three things that the original manifest combined:

| Artifact | Role | Normal regeneration |
| --- | --- | --- |
| [`preservation-baseline.json`](preservation-baseline.json) | The active approved snapshot (`occ-preservation-2026-12-31-document-management-1-0-rc`), which supersedes the earlier archived baselines. | **Never rewritten** by the inventory command. |
| [`preservation-observation.json`](preservation-observation.json) | The content observed in the current checkout. | Rewritten by `tools/content_inventory.py`. |
| [`preservation-comparison.json`](preservation-comparison.json) and [`.md`](preservation-comparison.md) | Added, removed, modified and relocated content, with review flags. | Rewritten from baseline and observation. |

On 2026-12-25, after the GovStack phase 0–5 PRs merged, Mike Gifford approved the
post-GovStack-series observation as `occ-preservation-2026-12-25-govstack-series` during PR #205
review. The comparison covered 310 additions, 40 modified items, 0 removals and 0 relocations.
The explicit approval is
[`baseline-approvals/2026-12-25-govstack-series.json`](baseline-approvals/2026-12-25-govstack-series.json).

On 2026-12-29 Mike Gifford approved the glossary official-sources observation as
`occ-preservation-2026-12-29-glossary-official-sources` for PR #209. The comparison covered 312
additions, 21 modified items, 0 removals and 0 relocations. It is archived at
[`preservation-comparisons/glossary-sources-2026-12-29.json`](preservation-comparisons/glossary-sources-2026-12-29.json);
the explicit approval is
[`baseline-approvals/2026-12-29-glossary-official-sources.json`](baseline-approvals/2026-12-29-glossary-official-sources.json).

PR #210 merged on 2026-12-29 before its comparison was approved, so the preservation test failed on
`main` until this follow-up. Mike Gifford then approved the observation as
`occ-preservation-2026-12-29-link-behavior`: 418 additions, 172 modified items, 91 removals and
0 relocations. The comparison is archived at
[`preservation-comparisons/link-behavior-2026-12-29.json`](preservation-comparisons/link-behavior-2026-12-29.json);
the explicit approval is
[`baseline-approvals/2026-12-29-link-behavior.json`](baseline-approvals/2026-12-29-link-behavior.json).

PR #212 also merged before its comparison was approved. On 2026-12-30 Mike Gifford approved the
observation as `occ-preservation-2026-12-30-names-and-diagram-links`: 159 additions, 56 modified
items, 36 removals and 0 relocations. The comparison is archived at
[`preservation-comparisons/names-and-diagram-links-2026-12-30.json`](preservation-comparisons/names-and-diagram-links-2026-12-30.json);
the explicit approval is
[`baseline-approvals/2026-12-30-names-and-diagram-links.json`](baseline-approvals/2026-12-30-names-and-diagram-links.json).

PR #216 merged before its comparison was approved as well. On 2026-12-30 Mike Gifford approved the
observation as `occ-preservation-2026-12-30-broken-link-replacements`: 10 additions, 25 modified items,
7 removals and 0 relocations. The comparison is archived at
[`preservation-comparisons/broken-link-replacements-2026-12-30.json`](preservation-comparisons/broken-link-replacements-2026-12-30.json);
the explicit approval is
[`baseline-approvals/2026-12-30-broken-link-replacements.json`](baseline-approvals/2026-12-30-broken-link-replacements.json).

On 2026-12-31 Mike Gifford approved the PR #218 observation before merging, as
`occ-preservation-2026-12-31-document-management-1-0-rc`: 15 additions, 13 modified items, 2 removals and
0 relocations. The comparison is archived at
[`preservation-comparisons/document-management-1-0-rc-2026-12-31.json`](preservation-comparisons/document-management-1-0-rc-2026-12-31.json);
the explicit approval is
[`baseline-approvals/2026-12-31-document-management-1-0-rc.json`](baseline-approvals/2026-12-31-document-management-1-0-rc.json).

The original identifier-only manifest remains archived at
[`preservation-baselines/phase-0-2026-12-19-manifest-v1.json`](preservation-baselines/phase-0-2026-12-19-manifest-v1.json).
After the Phase 0.1 review, the richer `occ-preservation-2026-12-19` baseline was
retained at
[`preservation-baselines/occ-preservation-2026-12-19.json`](preservation-baselines/occ-preservation-2026-12-19.json).
The next snapshot, `occ-preservation-2026-12-20`, was promoted through the
explicit approval in
[`baseline-approvals/2026-12-20-phase-0-1-follow-up.json`](baseline-approvals/2026-12-20-phase-0-1-follow-up.json).
It incorporated the already-reviewed main search changes and the restored
historical search anchor. After PR #166 (OpiCalc HMS) merged to main and PR #160
was refreshed, `occ-preservation-2026-12-20-main-166` was promoted through the
explicit approval in
[`baseline-approvals/2026-12-20-main-166.json`](baseline-approvals/2026-12-20-main-166.json).
After the Phase 1A/1B close-out review, the active
`occ-preservation-2026-12-20-main-168` baseline was promoted through
[`baseline-approvals/2026-12-20-phase-1a-1b-closeout.json`](baseline-approvals/2026-12-20-phase-1a-1b-closeout.json).
All earlier snapshots remain under `preservation-baselines/`. On 2026-12-21 the
assessment-programme review promoted `occ-preservation-2026-12-21-assessment-programme`
through
[`baseline-approvals/2026-12-21-assessment-programme.json`](baseline-approvals/2026-12-21-assessment-programme.json).
It replaced the blanket unevaluated limitation with neutral assessment state and routes
for all 82 software records; no public anchor was removed. On 2026-12-21 the CaboLabs LHR
results review promoted `occ-preservation-2026-12-21-cabolabs-lhr-results` through
[`baseline-approvals/2026-12-21-cabolabs-lhr-results.json`](baseline-approvals/2026-12-21-cabolabs-lhr-results.json).
It recorded the first two scoped automated results and their supporting review without removing
a page or anchor. On 2026-12-21 the HAPI FHIR exchange review promoted
`occ-preservation-2026-12-21-hapi-fhir-exchange` through
[`baseline-approvals/2026-12-21-hapi-fhir-exchange.json`](baseline-approvals/2026-12-21-hapi-fhir-exchange.json).
It recorded the exchange-kit pass, updating the count to three local automated results, without
removing a page or anchor. On 2026-12-21 the FerroEHR LHR and reproduction review promoted
`occ-preservation-2026-12-21-ferroehr-lhr` through
[`baseline-approvals/2026-12-21-ferroehr-lhr.json`](baseline-approvals/2026-12-21-ferroehr-lhr.json).
It recorded the FerroEHR pass and its disclosed adapter fixture delta, updated the count to four
local automated results and added the independent reproduction brief, without removing a page or
anchor. After PR #171 merged as `b8e2b4c5`, the Phase 1C navigation review promoted
`occ-preservation-2026-12-21-phase-1c-navigation` through
[`baseline-approvals/2026-12-21-phase-1c-navigation.json`](baseline-approvals/2026-12-21-phase-1c-navigation.json).
It records the accepted 157-anchor and stylesheet-change review.

On 2026-12-21 the OpenCR registry review promoted `occ-preservation-2026-12-21-opencr-registry`
through [`baseline-approvals/2026-12-21-opencr-registry.json`](baseline-approvals/2026-12-21-opencr-registry.json).
It recorded the OpenCR partial result and its missing merge AuditEvent, corrected the MIT licence and
reduced G14 from 16 to 15 records. The G14 anchor moved from the old count-based title to
`#unresolved-licensing-evidence-parked-for-15-records`; no other anchor was removed.

On 2026-12-21 the Snowstorm/X-Road review promoted `occ-preservation-2026-12-21-snowstorm-xroad`
through [`baseline-approvals/2026-12-21-snowstorm-xroad.json`](baseline-approvals/2026-12-21-snowstorm-xroad.json).
It records the Snowstorm pass and X-Road partial result, completing local automated results for all
seven first-wave records, without removing a page or anchor.

```zsh
python3 tools/build.py
python3 tools/content_inventory.py
python3 -m unittest tests.evidence.test_content_preservation \
  tests.evidence.test_content_preservation_negative_controls -v
```

The inventory command writes the inventory, observation and comparison. It does
**not** write the baseline. The observation has no Git commit field, no wall-clock
timestamp and no absolute checkout path. Running it on another checkout with the
same generated content produces the same observation digest.

## Updated coverage matrix

After the approved Phase 1A/1B close-out promotion, the active baseline and
observation matched again. After the 2026-12-21 assessment-programme, CaboLabs,
HAPI FHIR exchange, FerroEHR LHR and Phase 1C navigation baseline promotions, the
Phase 1C navigation is merged and its reviewed comparison has been promoted.
The new baseline includes 157 new navigation anchors (including two related-page
descriptions) and one modified linked resource, `assets/site.css`; the regenerated
comparison is empty. After PR #188 merged as `18543da7`, the reviewed Phase 1D.1
observation was promoted as `occ-preservation-2026-12-21-phase-1d1-adoption-navigation`;
its 79 additions and seven modified review items are recorded below, and the
regenerated comparison is empty. The counts below describe the coverage model and its Phase 0.1 scale; they are
coverage signals, not quality scores. Current generated counts are in the
inventory and observation files.

| Content surface | Baseline → current | What is now inventoried and compared |
| --- | ---: | --- |
| HTML pages / sitemap pages | 32 → 32 / 31 → 31 | Paths, indexability and canonical URLs |
| Actual HTML anchor targets | 1,820 | IDs observed in the HTML, separately from link destinations |
| Fragment references | 4,524 | Every local link/knowledge URL that points to an ID, plus newly broken references |
| Content sections | 323 | Page/anchor identity and ordered prose blocks |
| Prose/heading/list/caption blocks | 15,422 | Kind, normalized text hash, word count and short excerpt; sequence comparison |
| Tables / table rows | 108 / 1,039 | Table caption and row-cell hashes; added/removed rows are explicit findings |
| Image text alternatives | 44 | Main-content image source and exact `alt` value |
| SVG title/description metadata | 41 | Title, description, `aria-label` and role for the base illustration/diagram/journey SVGs |
| Structured records / fields | 618 / 11,022 | Knowledge records plus assessments, glossary, illustrations and expanded WHO records |
| Evidence-qualified records / fields | 513 / 2,976 | Evidence, review, source, limitation, licensing, risk, maturity, result and related fields |
| Source-reference values | 949 | Refs extracted from source/reference/citation-style fields and URLs in records |
| Licensing records | 82 | Classification, SPDX expression, license URL, scope, verification date and limitations |
| Assessment result records | 5 | Type, result, evidence type, assessor, date, limitations and acceptance criteria |
| Linked resource files | 100 | Repository-relative path and exact SHA-256 for linked documents, downloads, styles, scripts and assets |
| Linked JSON files | 23 | Linked machine-readable resources |
| Public JSON content hashes | 40 | Non-volatile public JSON files; snapshot-score files remain referenced but not frozen |
| Local page links | 4,068 | Section, link text and href in main content |
| Public API operations | 26 | OpenAPI operation names and a hash of each operation contract |
| MCP resources | 20 | Resource IDs and declared destination paths; stable destination content hashes are checked separately from volatile snapshots |
| MCP tools | 22 | Tool names and hashes of the complete public tool definitions |
| Contract source files | 6 | MCP service, server card, OpenAPI, tool card and both search scripts |
| Stable record IDs / search IDs | 433 / 433 | All records remain indexed; record URLs are compared separately |
| Typed relationships | 5,422 | Every `from|type|to` edge |

The prose word signal is about 121,900 words across blocks; it deliberately excludes
form controls, table cells (tracked separately) and other non-prose UI text. The
inventory's 138,047-word main-content measure uses its own documented, broader
tokenisation. These are different measures and should not be compared as one
number. The generated `content-inventory.json` remains the descriptive snapshot;
the preservation observation is a comparison instrument.

### What the automation can detect

- a paragraph, list item, heading, caption or other text block removed from a
  section even when the section ID and heading remain;
- a block changed in place, or the same normalized block appearing in a new
  section (reported as relocated);
- a table, table caption or table row removed or edited;
- an image `alt` change, SVG title/description change, or linked asset content
  change;
- a structured field, source reference, license field, assessment result,
  limitation, review note, scope or other evidence-qualified field removed or
  materially changed;
- a removed page, anchor, record ID, record URL, canonical URL, search record,
  typed relationship, public JSON file, API operation or local link;
- a broken fragment reference that is not backed by an actual HTML ID;
- an MCP resource that changes its destination file, a stable destination file
  whose bytes change, a tool signature change or a changed contract source. The
  destination path and resource ID stay protected for volatile snapshot
  resources, while their declared volatile bytes may refresh without failing
  the gate;
- a linked document, download or other linked resource removed or edited;
- a new observation being passed off as the baseline, or a baseline whose
  identity/digest no longer matches.

White space and inline markup formatting do not create a change: text is
normalized before hashing and malformed direct text is normalized as a block.
Additions are reported but do not require a review decision.

### What still requires human editorial review

The comparison cannot decide whether a revised sentence preserves the intended
meaning, whether a limitation is still strong enough, whether a source supports
the claim it is attached to, or whether a moved paragraph belongs in its new
context. It does not fetch external URLs, validate clinical accuracy, judge plain
language, readability or accessibility, or prove that a license permits an
intended use. A paraphrase is generally a modified block, not an automatically
recognised relocation; only identical normalized content matches as relocated.
It also cannot tell whether a new or rewritten statement is editorially better
than the old one. Those decisions remain with the named human reviewers.

### Phase 1A/1B review and close-out state

PR #168 was merged as `6fb00e6a` without recording a decision at that time. The
archived comparison reviewed for that PR has observation
`0777a7324d396c7dc8555ff8f1de2e7b6df118feaf45f1e0ab94529cc1b35dff` and
comparison
`0ef0a9571907fb197c07baee9999c745f4673f43f5ec3c442729003e2f9f2477`
(234 added, 21 modified, 10 removed, 0 relocated, 31 reviewed items). Its
immutable records remain in
[`preservation-comparisons/phase-1a-1b-review-2026-12-20.json`](preservation-comparisons/phase-1a-1b-review-2026-12-20.json).

The [Phase 1A/1B close-out report](phase-1a-1b-closeout/README.md) repairs the
four duplicate authored step labels and the leaked nested-list CSS counters.
The delta from the archive is 0 added, 0 removed, 6 modified and 0 relocated.
The final approved observation is
`b8f95c0461903d15460ea93f0299623329a6f1d2fc8386f1c50ca97b05f14ef4`
with comparison
`603744dab85062b26211195c1306b6e5dd6a59a01416b86acd485d2df6290dbf`;
the full item list is in the [close-out change register](phase-1a-1b-closeout/change-register.md).
Its immutable approved-state snapshot is
[`preservation-comparisons/phase-1a-1b-closeout-2026-12-20.json`](preservation-comparisons/phase-1a-1b-closeout-2026-12-20.json).

Mike Gifford explicitly approved this final comparison on 2026-12-20. The
accepted decision is archived at
[`preservation-comparisons/phase-1a-1b-closeout-2026-12-20.decisions.json`](preservation-comparisons/phase-1a-1b-closeout-2026-12-20.decisions.json);
the documented baseline approval is
[`baseline-approvals/2026-12-20-phase-1a-1b-closeout.json`](baseline-approvals/2026-12-20-phase-1a-1b-closeout.json).
The active baseline is now `occ-preservation-2026-12-21-phase-1c-navigation`; the
previous `occ-preservation-2026-12-21-ferroehr-lhr` was archived. Earlier
baseline history is recorded by main's own handover and baseline-approval
records.

### Phase 1C final review and promotion

PR [#171](https://github.com/mgifford/occ/pull/171) merged as `b8e2b4c5` on
2026-12-21 after including main at `892c159f` (PR #177). The reviewed Phase 1C
observation was promoted as the active baseline; the regenerated comparison is
empty.

The promoted review observation is
`0e285fdd2872bab346552428b12269b87bf93f8bb44d707074592bb1bdccefec`
with comparison
`4873f09915f50fe78ac92e786d522a4a856399447d43eeb3c645c566a8076d27`
(157 added anchors, 1 modified linked resource, 0 removed, 0 relocated; the
review item was accepted). The immutable
[FerroEHR-baseline snapshot](preservation-comparisons/phase-1c-navigation-ferroehr-review-2026-12-21.json)
and its [observation](preservation-comparisons/phase-1c-navigation-ferroehr-review-2026-12-21.observation.json)
are archived. The [approved HAPI snapshot](preservation-comparisons/phase-1c-navigation-hapi-review-2026-12-21.json)
and earlier attempts remain archived. The modified resource is `assets/site.css`;
the regenerated search index matches the FerroEHR baseline.

Mike Gifford accepted the pre-merge, CaboLabs and HAPI-baseline comparisons at
their own digests. He also approved this FerroEHR-baseline comparison as
`phase-1c-navigation-ferroehr-final-2026-12-21`, later archived at
[`preservation-comparisons/phase-1c-navigation-2026-12-21.decisions.json`](preservation-comparisons/phase-1c-navigation-2026-12-21.decisions.json).
After merge, the explicit promotion was recorded in
[`baseline-approvals/2026-12-21-phase-1c-navigation.json`](baseline-approvals/2026-12-21-phase-1c-navigation.json),
and the active baseline is now `occ-preservation-2026-12-21-phase-1c-navigation`.
See the [navigation change register](phase-1c-navigation/change-register.md).

The active baseline is now `occ-preservation-2026-12-21-opencr-registry`; the previous
`occ-preservation-2026-12-21-phase-1c-navigation` was archived. The OpenCR comparison is archived at
[`preservation-comparisons/opencr-registry-2026-12-21.json`](preservation-comparisons/opencr-registry-2026-12-21.json);
the regenerated comparison is empty.

The active baseline is now `occ-preservation-2026-12-21-snowstorm-xroad`; the previous
`occ-preservation-2026-12-21-opencr-registry` was archived. The new comparison is archived at
[`preservation-comparisons/snowstorm-xroad-2026-12-21.json`](preservation-comparisons/snowstorm-xroad-2026-12-21.json);
the regenerated comparison is empty.

After PR #188 merged as `18543da7`, the Phase 1D.1 review promoted
`occ-preservation-2026-12-21-phase-1d1-adoption-navigation`; the previous
Snowstorm/X-Road baseline was archived and the regenerated comparison is
empty.

### Phase 1D.1 final review and promotion

The Phase 1D.1 pilot was initially built on main `9efa24a1` against the then-active
`occ-preservation-2026-12-21-opencr-registry` baseline. Main later advanced to
`2c2c29af` (the Snowstorm/X-Road assessment) and promoted
`occ-preservation-2026-12-21-snowstorm-xroad`. This branch merged that main and
refreshed its review against the active snowstorm baseline
(observation `48726cdf58ab0e0ee45e0b9be4a9d1cbe0708811cfedf724bc6b3b5118edaa91`).
The promoted review observation is
`dfd87b8fd28ec628d74905cc3fdb64e697274339ddb8edc001de2a5443f7c652`
with comparison
`4d2c77694c63e296c2fed4d5ec177512cc28635fd11c9d7ac057615848b167a9`:
**79 added, 7 modified, 0 removed, 0 relocated; 7 review items accepted**. The seven
are the five link-label blocks whose structural kind changed from `text` to
`li`, the scoped `assets/site.css` change and the rebuilt
`pagefind/pagefind-entry.json`. No anchor, record or ordinary page text was
removed. The approved comparison is archived at
[`preservation-comparisons/phase-1d1-adoption-navigation-snowstorm-review-2026-12-21.json`](preservation-comparisons/phase-1d1-adoption-navigation-snowstorm-review-2026-12-21.json).
The earlier OpenCR-baseline snapshot is retained as a superseded record, not an
approval candidate.

Mike Gifford explicitly approved this exact observation/comparison on
2026-12-21. The accepted decision is
`phase-1d1-adoption-navigation-snowstorm-final-2026-12-21`, archived at
[`preservation-comparisons/phase-1d1-adoption-navigation-2026-12-21.decisions.json`](preservation-comparisons/phase-1d1-adoption-navigation-2026-12-21.decisions.json).
After PR #188 merged as `18543da7`, the approved observation was promoted
through
[`baseline-approvals/2026-12-21-phase-1d1-adoption-navigation.json`](baseline-approvals/2026-12-21-phase-1d1-adoption-navigation.json).
The active baseline is now
`occ-preservation-2026-12-21-phase-1d1-adoption-navigation`; the previous
Snowstorm/X-Road baseline is archived, the active decision list is empty, and
the regenerated comparison is empty.


## Review decisions and deliberate changes

A comparison needing review is still a report, not a merge gate by itself.
`review_gate()` accepts a change set only when
[`preservation-review-decisions.json`](preservation-review-decisions.json) has a
matching decision with:

- `decision: "accepted"`;
- the same `baseline_id` and `observation_sha256`;
- the matching `comparison_sha256` (when supplied);
- non-empty `approved_by`, `approved_on` and `justification`.

A decision is tied to that exact observation. Any later content edit produces a
different observation digest, so the old acceptance does not silently cover it.
The decisions for the initial comparison are archived in
[`preservation-comparisons/initial-main-2026-12-20.decisions.json`](preservation-comparisons/initial-main-2026-12-20.decisions.json);
they bind to the archived `occ-preservation-2026-12-19` baseline. The decisions
for the subsequent PR #166 refresh are archived in
[`preservation-comparisons/main-166-2026-12-20.decisions.json`](preservation-comparisons/main-166-2026-12-20.decisions.json).
The approved Phase 1A/1B decision is archived after promotion. The pre-merge
Phase 1C decision is archived at
`preservation-comparisons/phase-1c-navigation-0f04c7e5.decisions.json`. The
active decisions list is empty after promotion. The final Phase 1C decision is
archived at `preservation-comparisons/phase-1c-navigation-2026-12-21.decisions.json`.
The earlier CaboLabs Phase 1C decision is archived at
`preservation-comparisons/phase-1c-navigation-cabolabs-final-2026-12-21.decisions.json`.
No decision is bound to the archived PR #168 snapshot itself; the Phase 1A/1B
decision was bound to the final observation.

Changing the baseline is deliberately a separate, explicit operation. A human
reviewer writes a JSON approval containing a new baseline ID, previous baseline
ID, approver, date, justification and the current `observation_sha256`, then
runs the command described in
[`baseline-approvals/README.md`](baseline-approvals/README.md):

```zsh
python3 tools/content_preservation.py \
  --approve-baseline docs/content-design/baseline-approvals/<approval>.json
```

The command rejects a missing/empty approval, an approval for a different
observation and a baseline that fails its identity check. It archives the prior
baseline under `preservation-baselines/` before writing the next one. On
2026-12-20 it promoted `occ-preservation-2026-12-20` using
[`baseline-approvals/2026-12-20-phase-0-1-follow-up.json`](baseline-approvals/2026-12-20-phase-0-1-follow-up.json);
then it promoted `occ-preservation-2026-12-20-main-166` using
[`baseline-approvals/2026-12-20-main-166.json`](baseline-approvals/2026-12-20-main-166.json).
It then promoted `occ-preservation-2026-12-20-main-168` after the Phase 1A/1B
close-out using
[`baseline-approvals/2026-12-20-phase-1a-1b-closeout.json`](baseline-approvals/2026-12-20-phase-1a-1b-closeout.json).
The earlier snapshots remain available under `preservation-baselines/`. The
mechanism is covered by isolated negative-control and promotion tests.

For a normal editorial correction, add an accepted decision with a specific
justification (and update the relevant source/canonical data as appropriate).
Additions and formatting changes need no decision. To intentionally replace the
baseline, use the separate approval workflow after review.

## Initial comparison with current main

The historical `occ-preservation-2026-12-19` baseline was captured before current
main received PR #161 (whole-site Pagefind search, `e5cd3db`), PR #164 (the
header Search link, `42f3395`), the documentation close-out `0a5751b` and PR #165
(`1c4c73e`). Its first comparison against current main was kept while the
changes were reviewed. That report is archived at
[`preservation-comparisons/initial-main-2026-12-20.md`](preservation-comparisons/initial-main-2026-12-20.md)
and [`.json`](preservation-comparisons/initial-main-2026-12-20.json). It recorded
17 additions, 6 removals, 8 modifications and 0 relocations.

The changes were limited to the already-merged search work: the search-page copy
and identifiers, the new Pagefind link, CSS/search-client contract updates and
related link metadata. No substantive evidence loss was identified. After that
review, the historical `search.html#knowledge-query` target was restored and the
reviewed state was promoted with explicit approval to the intermediate
`occ-preservation-2026-12-20` baseline. The initial comparison's decisions are
archived alongside the report. At that point the comparison was empty because
the active baseline and observation matched. This describes that historical
promotion only; the Phase 1A/1B comparison is open.

PR #164 adds the Search link to the shared header outside `<main>`. Because the
preservation observation is scoped to substantive main content and declared
resources, it does not change the observation digest. The archived initial
decisions record that already-merged header-navigation change explicitly; it is
not treated as a main-content change.

### PR #166 refresh

After the Phase 0.1 review, main gained `c871356` (PR #166, the pending OpiCalc
HMS record). The branch merged it, rebuilt the derived outputs, and compared the
result with the then-active `occ-preservation-2026-12-20` baseline. The review
recorded 134 additions, 36 modifications, 8 removals and 0 relocations: the new
record and its generated catalogue, API, search and Pagefind changes, plus four
incidental related-software ranking links. No prior evidence or other content
loss was identified. The report and decision are archived at
[`preservation-comparisons/main-166-2026-12-20.md`](preservation-comparisons/main-166-2026-12-20.md)
and [`.json`](preservation-comparisons/main-166-2026-12-20.json). That accepted
state was promoted to `occ-preservation-2026-12-20-main-166`, and the current
comparison is empty again.

## Redirect declarations

[`preservation-redirects.json`](preservation-redirects.json) currently declares
no redirects. A future declaration is accepted only when the old path exists as
an actual public HTML document with a meta-refresh target and a canonical URL
pointing to the existing destination page. A JSON entry alone, a missing old
file, a missing destination or an HTML stub without the redirect mechanism fails
`validate_redirects`. The tests exercise valid and invalid examples in temporary
directories.

## Relationship to the earlier checks

These checks complement, rather than replace, `tools/check.py`,
`tools/validate_catalogue.py` and the knowledge/MCP contract tests. Those cover
generated local links, headings/alt attributes, catalogue references, schema
consistency, search indexing and MCP parity. The preservation observation protects
the substantive text, structured fields, evidence qualifications, resources and
contracts those ID-oriented checks did not compare.
