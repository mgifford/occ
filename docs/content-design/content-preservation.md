# Content preservation baseline and comparison

Phase 0.1 separates three things that the original manifest combined:

| Artifact | Role | Normal regeneration |
| --- | --- | --- |
| [`preservation-baseline.json`](preservation-baseline.json) | The approved Phase 0 historical snapshot (`occ-preservation-2026-12-19`). | **Never rewritten** by the inventory command. |
| [`preservation-observation.json`](preservation-observation.json) | The content observed in the current checkout. | Rewritten by `tools/content_inventory.py`. |
| [`preservation-comparison.json`](preservation-comparison.json) and [`.md`](preservation-comparison.md) | Added, removed, modified and relocated content, with review flags. | Rewritten from baseline and observation. |

The original identifier-only manifest remains an archived historical artefact at
[`preservation-baselines/phase-0-2026-12-19-manifest-v1.json`](preservation-baselines/phase-0-2026-12-19-manifest-v1.json).
The richer active baseline was derived from the same Phase 0 content before the
site-search change was merged. Its `approved_on`, `approved_by` and
`approval_basis` fields identify the review basis. It is not a copy of a current
generation.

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

The counts below are the **approved baseline → current merged-main observation**.
They are coverage signals, not quality scores.

| Content surface | Baseline → current | What is now inventoried and compared |
| --- | ---: | --- |
| HTML pages / sitemap pages | 32 → 32 / 31 → 31 | Paths, indexability and canonical URLs |
| Actual HTML anchor targets | 1,806 → 1,815 | IDs observed in the HTML, separately from link destinations |
| Fragment references | 4,513 → 4,511 | Every local link/knowledge URL that points to an ID, plus newly broken references |
| Content sections | 323 → 323 | Page/anchor identity and ordered prose blocks |
| Prose/heading/list/caption blocks | 15,383 → 15,384 | Kind, normalized text hash, word count and short excerpt; sequence comparison |
| Tables / table rows | 108 → 108 / 1,038 → 1,038 | Table caption and row-cell hashes; added/removed rows are explicit findings |
| Image text alternatives | 44 → 44 | Main-content image source and exact `alt` value |
| SVG title/description metadata | 41 → 41 | Title, description, `aria-label` and role for the base illustration/diagram/journey SVGs |
| Structured records / fields | 617 → 617 / 11,006 → 11,006 | Knowledge records plus assessments, glossary, illustrations and expanded WHO records |
| Evidence-qualified records / fields | 512 → 512 / 2,971 → 2,971 | Evidence, review, source, limitation, licensing, risk, maturity, result and related fields |
| Source-reference values | 946 → 946 | Refs extracted from source/reference/citation-style fields and URLs in records |
| Licensing records | 81 → 81 | Classification, SPDX expression, license URL, scope, verification date and limitations |
| Assessment result records | 5 → 5 | Type, result, evidence type, assessor, date, limitations and acceptance criteria |
| Linked resource files | 99 → 100 | Repository-relative path and exact SHA-256 for linked documents, downloads, styles, scripts and assets |
| Linked JSON files | 22 → 23 | Linked machine-readable resources |
| Public JSON content hashes | 40 → 40 | Non-volatile public JSON files; snapshot-score files remain referenced but not frozen |
| Local page links | 4,052 → 4,053 | Section, link text and href in main content |
| Public API operations | 26 → 26 | OpenAPI operation names and a hash of each operation contract |
| MCP resources | 20 → 20 | Resource IDs, declared destination path and SHA-256 of the destination file |
| MCP tools | 22 → 22 | Tool names and hashes of the complete public tool definitions |
| Contract source files | 6 → 6 | MCP service, server card, OpenAPI, tool card and both search scripts |
| Stable record IDs / search IDs | 432 → 432 / 432 → 432 | All records remain indexed; record URLs are compared separately |
| Typed relationships | 5,384 → 5,384 | Every `from|type|to` edge |

The prose word signal is about 121,900 words across blocks; it deliberately excludes
form controls, table cells (tracked separately) and other non-prose UI text. The
inventory's 137,590-word main-content measure uses its own documented, broader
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
- an MCP resource that changes its destination file, a destination whose bytes
  change, a tool signature change or a changed contract source;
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
The current decision, `main-site-search-pr-161`, accepts only the changes already
merged to main in PR #161.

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
baseline under `preservation-baselines/` before writing the next one. No such
approval was fabricated or applied in this change; the Phase 0 baseline remains
the baseline. The mechanism is covered by isolated negative-control and
promotion tests.

For a normal editorial correction, add an accepted decision with a specific
justification (and update the relevant source/canonical data as appropriate).
Additions and formatting changes need no decision. To intentionally replace the
baseline, use the separate approval workflow after review.

## Initial comparison with current main

The retained baseline was captured on 2026-12-19 before current main received two
later search changes: PR #161 (whole-site Pagefind search, `e5cd3db`) and PR #164
(header Search link, `42f3395`), plus the documentation-close-out commit
`0a5751b`. The branch is merged with current main through `42f3395`. The first
reported content comparison is therefore explicitly **baseline → current main**,
and its 14 review items are all accepted by the `main-site-search-pr-161`
decision.

The initial comparison has 17 additions, 6 removals, 8 modifications and 0
relocations. The changes are limited to the already-merged search work: the
search page copy and identifiers, the new Pagefind link, the CSS/search-client
contract updates, and related link metadata. It does not identify a substantive
loss of evidence or other content. The exact changes are in
[`preservation-comparison.md`](preservation-comparison.md) and the digest-bound
decision above. This is an acknowledgement of a known upstream change, not a
claim that every future change is approved.

PR #164 adds the Search link to the shared header outside `<main>`. Because the
preservation observation is scoped to the substantive main content and declared
resources, it does not change the observation digest or the content comparison.
The separate `main-header-search-navigation-pr-164` decision records that already
merged header-navigation change explicitly; it is not treated as a main-content
change.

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
