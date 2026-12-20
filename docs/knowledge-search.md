# OCC knowledge search, relationships and API

Status: implemented 2026-12-05. Lexical and deterministic; not clinical validation.

This page covers the structured knowledge-record search shared with the MCP Worker and API.
The site also searches rendered page text with Pagefind; see [site-search.md](site-search.md) for
the separate page index and how `search.html` shows the two result groups together.

## Confirmed baseline failure

The previous MCP `search` lowercased the whole query and used one substring test over
`id + title + findings` (research) or a short summary (other collections). With `kind=research`,
`"patient experience"` could only match those exact adjacent characters. The research records are
mostly about patient experience without containing that exact phrase. Counts were:

| Query | Results |
| --- | ---: |
| patient | 6 |
| experience | 1 |
| caregiver | 2 |
| burden | 1 |
| patient experience | 0 |
| patient-experience | 0 |

Root cause: **phrase-only substring matching, too few indexed fields, and no tokenization,
normalization, synonym, plural, acronym or ranking layer**. Journeys were not indexed at all.

## Current implementation

- `data/vocabulary.json` is the controlled vocabulary. It contains spelling variants, acronym
  expansions and related concepts. Related concepts are not equivalents.
- `data/journeys.json` is the canonical journey source.
- `data/transitions.json` is the canonical transition-pattern and research-question source; transition patterns and migration research questions are indexed as `transitions` and `migration-questions`.
- `tools/knowledge.py` generates `api/knowledge.json`, `api/search-index.json`, static collection
  endpoints, `api/related.json` and `api/openapi.json`.
- `assets/knowledge-search.js` is shared by the Worker and browser. It does Unicode normalization,
  case folding, punctuation/hyphen normalization, simple singular/plural stemming, spelling
  variants, acronym expansion, phrase boosts, token matching and deterministic ranking.
- The Worker loads `api/knowledge.json`; it does not maintain a second corpus.
- Research documents preserve `retrieval`, `verified_at`, `review_status`, `review_note`, `reviewed_by`,
  `assisted_by` and source identifiers. `quantitative` is omitted from generated public documents until
  a record is `reviewed`. Source access is not research quality, and a citation match is not a claim check.

## Run and query locally

```zsh
cd /Users/mgifford/occ
python3 -m http.server 8199
# http://127.0.0.1:8199/search.html
```

`search.html` loads `api/search-index.json` for the knowledge-record group (and the Pagefind page
index for the Pages group); no server-side process is required. You can also query the deployed
Worker directly:

```zsh
curl -G 'https://occ-mcp.mike-gifford.workers.dev/api/search' \
  --data-urlencode 'q=patient experience' --data-urlencode 'limit=5'
```

### Query syntax

Plain words remain a ranked, forgiving lexical search. Explicit operators are available when you need
precision:

| Syntax | Meaning | Example |
| --- | --- | --- |
| `word word` | Ranked token/phrase matching, not strict AND | `patient experience` |
| `"exact phrase"` | Require the phrase | `"patient experience"` |
| `a & b` | Require both terms/phrases | `caregiver & consent` |
| `a \| b` | Either group | `ATAG \| WCAG` |
| `-term` | Exclude records containing the term | `patient -caregiver` |
| `ID` | Search stable IDs | `G05`, `OCC-LHR-R001` |

`drupal & atag` correctly returns **zero** because OCC has no Drupal record; `atag` alone finds the
accessibility/authoring gap. The engine does not treat natural-language “and” as Boolean, so a query like
“patient care and transfers” remains a ranked query.

### Why the counts differ

- `ATAG WCAG` is a **ranked** query. It may also match vocabulary expansions such as “accessible” or
  “accessibility”; that is why it can return more than the literal pair.
- `ATAG | WCAG` is an **explicit literal OR**. It returns records containing ATAG or WCAG, not their
  broader accessibility synonyms.
- `ATAG & WCAG` is an **explicit literal AND**. At the 2026-12-05 snapshot it returns two records:
  `gaps:G05` and `research:digital-health-inclusion`.
- `patient -mistakes` excludes any record whose indexed fields contain “mistake”/“mistakes”. Before the
  negation fix, the filter checked only query terms and wrongly kept the patient-errors record.

Each search result reports `Matched:` terms in the UI and `explanation.matched_terms` in the API, so you can
see which side of an OR matched.

Use the collection filter in the MCP tool (`kind`) or the API (`kind=research`) when you want one
collection. Use `get_related`/`/api/related` for graph edges; search alone does not create relationships.

## Before and after (research collection)

| Query | Before | After |
| --- | ---: | ---: |
| patient | 6 | 9 |
| experience | 1 | 1 |
| caregiver | 2 | 3 |
| burden | 1 | 3 |
| patient experience | 0 | 9 |
| patient-experience | 0 | 9 |

`patient` is broad; the higher count is expected because all research records concern patients.
`patient experience` returns nine because the vocabulary expands the concept to person-centred care,
treatment burden and caregiver evidence. Results carry `explanation.matched_terms`,
`matched_fields`, `phrase_match` and `expanded_concepts`.

No result padding is used: a query with no matching terms returns an empty list. Tests include
genuinely unrelated negative queries.

## Stable record URLs

Research, journeys, blocks, gaps, software, transition patterns (`adoption.html#pattern-<id>`) and migration research questions (`gaps.html#rq-<id>`) have page anchors. Requirements now have a canonical
`requirements.html#<id>` record. The API remains the machine-readable fallback. A URL being reachable is
not the same as a claim being verified.

## Relationships

`api/related.json` contains stable global identifiers and typed edges. Forward and reverse edges are
generated from the same source field; they are not maintained by hand.

Examples:

- `research.supports_journey` / `journey.supported_by_research`
- `research.uses_block` / `block.researched_by`
- `requirement.for_block` / `block.has_requirement`
- `software.implements_block` / `block.has_software`
- `gap.candidate_software` / `software.candidate_for_gap` (marked `inferred`)
- `software.has_limitation` / `limitation.of_software`
- `pattern.uses_block` / `block.used_by_pattern`
- `pattern.researched_by` / `question.informs_pattern`
- `question.addresses_gap` / `gap.researched_by_question`

`basis: explicit` means the edge comes from a reviewed source field. `basis: inferred` means the
edge is a derived suggestion and must not be read as a reviewed relationship. The build reports
orphaned references in the manifest (`orphaned_references`).

## API

Static (GitHub Pages):

- `/api/summary.json`
- `/api/journeys.json`
- `/api/research.json`
- `/api/requirements.json`
- `/api/gaps.json`
- `/api/transitions.json`
- `/api/software.json`
- `/api/software-technical.json`
- `/api/technologies.json`
- `/api/collection-status.json`
- `/api/community-health-v2-preview.json`
- `/api/related.json`
- `/api/search-index.json`
- `/api/knowledge.json`
- `/api/tools.json`
- `/api/openapi.json`

Dynamic (Cloudflare Worker):

- `/api/search?q=patient+experience&kind=research&limit=5`
- `/api/related?id=research:caregiver-delegation&depth=1&limit=20`
- `/api/summary`
- `/api/knowledge`

GitHub Pages cannot execute a query endpoint; the static search index supports client-side search
and the Worker provides the dynamic GET endpoint. This is documented rather than pretending a static
file can answer arbitrary queries.

## Evidence limits

- Lexical search does not infer negation from natural language; only the explicit `-term` syntax excludes matches. It does not perform clinical inference.
- `verified_at` records a source/metadata check, not independent verification of every claim. `review_status` is the human review state; `published` is the publication date. OCC does not have a separate claim-level verification date, so the limits and counterevidence fields remain authoritative.
- Review status, findings, limitations and counterevidence remain separate fields.
- The system does not convert associations into causal claims or infer equivalence between openEHR,
  FHIR and SNOMED CT.
- Some records synthesise several publications but expose one canonical source URL; claim-level source
  mapping remains incomplete and is not implied by `verified_at`.
- Relationship inference is labelled and bounded; absence of an edge is not evidence of absence.
