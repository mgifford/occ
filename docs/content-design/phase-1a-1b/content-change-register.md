# Phase 1A/1B content change register

Status: **historical PR #168 review record; decision not recorded**, 2026-12-20. Baseline:
`occ-preservation-2026-12-20-main-166`. Observed state:
`0777a7324d396c7dc8555ff8f1de2e7b6df118feaf45f1e0ab94529cc1b35dff`.

> This is the **historical PR #168 review record**. The current proposed state
> is documented in the [Phase 1A/1B close-out](../phase-1a-1b-closeout/README.md)
> and its [change register](../phase-1a-1b-closeout/change-register.md).

The full block-level comparison is
[`phase-1a-1b-review-2026-12-20.md`](../preservation-comparisons/phase-1a-1b-review-2026-12-20.md);
the machine record is
[`phase-1a-1b-review-2026-12-20.json`](../preservation-comparisons/phase-1a-1b-review-2026-12-20.json).

The comparison reports **234 additions, 21 modifications, 10 removals and 0
relocations; 31 entries require review**. The gate is intentionally unresolved
at this revision:
this PR adds no review decision and does not change the baseline.

Fingerprints are the first 12 hex characters of the before → after block hash.
All substantive original sections remain; there are no removed anchors or
removed prose blocks. The ten removals are replacement link-label entries and
first-use glossary links; the glossary anchors still exist and their site-wide
occurrence counts are unchanged.

## Substantive editorial changes

| ID | Original page and anchor | Original excerpt / fingerprint | Change type | Updated page and anchor | Explanation | All substantive information retained? | Qualification or citation changed? | Needs human review? |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| H-01 | `index.html#__section-1` | eyebrow `0bd3cc3029b3`; H1 `d9c532a7012c`; paragraphs `f135db7e593f`, `0c806ca1ceea`; CTA labels `327bb918da13`, `ad03a9a23e37` | editorial revision | `index.html#__section-1` | Approved headline, one consolidated purpose paragraph before the actions, and the revised CTA labels. The primary action now targets `adoption.html#adoption-entry`; `#starting-points` remains and is still linked from the institutional context and another home link. "Care first. Choice always." remains the eyebrow and brand. WHO/ITU and openEHR context remains in its existing sections; the old "Healthcare organizations..." qualification moved to H-02. | Yes — moved/context material retained, no WHO citation removed | No | Yes |
| H-02 | not present | new section, no prior fingerprint | addition | `index.html#lifelong-information` | States the lifelong-information principle, retains the previous "Healthcare organizations should be able to..." qualification, and says federation does not imply open access or one central database. | New explanatory summary; underlying detail retained | No | Yes |
| H-03 | not present | new section | addition | `index.html#institutional-starting-points` | Four institutional contexts, each linking to existing material. The Indigenous context states distinct rights and no implied consultation/endorsement. | New explanatory summary; no separate architecture page | No | Yes |
| H-04 | not present | new section | addition | `index.html#what-institutions-can-work-towards` | Six objectives link to existing continuity, interoperability, sovereignty, assurance, AI and accessibility material. Labeled objectives, not guarantees. | New explanatory summary; existing six commitments retained | No | Yes |
| H-05 | not present | new section | addition | `index.html#open-source-limits` | Balanced open-source explanation with security, community, accessibility, standards, proprietary interoperability and maintenance limits. | New explanatory summary; catalogue and evidence remain canonical | No | Yes |
| H-06 | not present | new section | addition | `index.html#responsible-ai` | Connects AI readiness to reliable clinical information and lists structure, meaning, accuracy, authorized access and independent evaluation as distinct questions. | New explanatory summary; existing optional-AI/ MCP wording retained | No | Yes |
| H-07 | `index.html` | section order was `Your care` → WHO → four freedoms → fragmentation → four questions → architecture | relocation | `index.html` | New purpose/objectives lead; problem and journeys follow; architecture and WHO context later. All section text and anchors preserved. | Yes — whole sections moved without deletion | No | Yes |
| H-08 | `index.html#who-reference-architecture` and `index.html#six-commitments` | `4dcc81c2124d`, `6912c2d53634` | rendering-only | same anchors | First-use expansions of DPI-H and MCP moved to the first occurrence in the new copy; same glossary targets. | Yes — text is unchanged apart from generated expansion links | No | Yes, gate acknowledgement |
| A-01 | `adoption.html#__pagehead` | "Start small. Keep your options open." / `4f1bd416c3d2`; `397ee9d78827` | editorial revision | `adoption.html#__pagehead` | New H1 "Modernize one useful service at a time." and a shorter plain-language lede. The old EHR/openEHR lede is retained in A-02; original detail below is unchanged. | Yes — old lede retained; original detail below | No | Yes |
| A-02 | not present | new section | addition | `adoption.html#adoption-entry` | Plain-language introduction, short terminology orientation linking existing standards, relocated old lede, primary action to `#starting-points`, early links to first-step, transition, Strangler Fig and data-first, and a readiness qualification. | New summary; existing detail retained | No | Yes |
| A-03 | `adoption.html#starting-points` | `section` text and cards unchanged | relocation | `adoption.html#starting-points` | Existing three starts moved directly below the short introduction (earlier by about 1.6 viewport heights at desktop). | Yes — exact text and anchor preserved | No | Yes |
| A-04 | not present | new section | addition | `adoption.html#first-step-pathway` | Four-step first-step pathway: identify a problem, understand current systems, evaluate one bounded service, validate before expansion; linked directly from the introduction and to existing detail. | New summary; no replacement for playbook | No | Yes |
| A-05 | `adoption.html#strangler-fig-overview` | `0eb512ddd5ef` H2; `22d689ba9042` intro | editorial revision | `adoption.html#strangler-fig-overview` | Plain idea before the term; the old heading phrase is retained in the introduction. Existing diagram, description and warnings follow. | Yes — all detailed text and references remain | No | Yes |
| A-06 | `adoption.html#data-first` | `51eca6c599b0` | editorial revision | `adoption.html#data-first` | Adds the approved plain-language explanation of data-first as an alternative starting point; existing distinction, cautions and limits remain. | Yes — existing text kept after the new opening | No | Yes |
| A-07 | not present | new section | addition | `adoption.html#illustrative-starting-point` | Reuses the existing community follow-up assessment example as a clearly illustrative seven-step possibility; links existing experiment material and disclaims clinical/production evidence. | New illustration; no claim of completed implementation | No | Yes |
| A-08 | not present | new section | addition | `adoption.html#what-to-investigate-first` | Concise links to existing readiness, leadership, participation, discovery, procurement, assurance, authorization, governance, sustainability and implementation-evidence guidance. | New navigation summary; no duplicate checklist | No | Yes |
| A-09 | `adoption.html` | sections were terminology → five pathways → starting points → transition … | relocation | `adoption.html` | Moves practical routes and detail before terminology/programme detail; moves WHO note after them. All original sections and anchors remain. | Yes — whole sections moved without deletion | No | Yes |
| A-10 | `adoption.html#five-programme-pathways` | `a62e53ba465f` | editorial revision | same anchor | "three practical starting points below" → "above" because the same section moved above this sentence. | Yes — relative word only | No | Yes |
| A-11 | `adoption.html#__document`, `#terminology-adoption-pathways`, `#five-programme-pathways`, `#data-first`, `index.html#who-reference-architecture`, `index.html#six-commitments` | 7 block fingerprints in comparison | rendering-only | same anchors | First-use expansions of OCC, FHIR, SNOMED CT, API, DPI-H and MCP moved to their new first occurrence (the EHR link moved inside A-01/A-02). Same glossary targets remain; no content claim changed. | Yes — generated expansion links only | No | Yes, gate acknowledgement |

The remaining two modified items are derived assets: `assets/site.css` (the new
home hero layout rules) and `pagefind/pagefind-entry.json` (Pagefind's generated
entry). They are implementation output, not editorial claims.

## Additions and structural notes

The comparison counts 95 added prose blocks, 67 added page links, 42 added
fragment references, 19 added anchor targets and nine added sections. The nine
new section anchors are:

- `index.html#lifelong-information`
- `index.html#institutional-starting-points`
- `index.html#what-institutions-can-work-towards`
- `index.html#open-source-limits`
- `index.html#responsible-ai`
- `adoption.html#adoption-entry`
- `adoption.html#first-step-pathway`
- `adoption.html#illustrative-starting-point`
- `adoption.html#what-to-investigate-first`

These additions do not require a review decision under the current rules, but
the proposed wording is still explicitly submitted for human editorial review.
The new links point only to existing public pages, anchors or repository
guidance; all were checked by `tools/check.py`. No public page, anchor, record,
relationship, search contract, API operation, MCP destination, evidence
qualification or source citation was removed.

## Human review requested

The maintainer needs to accept the exact comparison and review the wording in
this register. Record any accepted wording in a decision bound to observation
digest `0777a7324d396c7dc8555ff8f1de2e7b6df118feaf45f1e0ab94529cc1b35dff`
and comparison digest
`0ef0a9571907fb197c07baee9999c745f4673f43f5ec3c442729003e2f9f2477`.
Do **not** promote the baseline. If wording changes, regenerate and review a new
observation; the old decision will not cover it.
