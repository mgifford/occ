# OCC knowledge search, relationships and API

Status: implemented 2026-12-05. Lexical and deterministic; not clinical validation.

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
- `tools/knowledge.py` generates `api/knowledge.json`, `api/search-index.json`, static collection
  endpoints, `api/related.json` and `api/openapi.json`.
- `assets/knowledge-search.js` is shared by the Worker and browser. It does Unicode normalization,
  case folding, punctuation/hyphen normalization, simple singular/plural stemming, spelling
  variants, acronym expansion, phrase boosts, token matching and deterministic ranking.
- The Worker loads `api/knowledge.json`; it does not maintain a second corpus.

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

Research, journeys, blocks, gaps and software have page anchors. Requirements now have a canonical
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
- `/api/related.json`
- `/api/search-index.json`
- `/api/knowledge.json`
- `/api/tools.json`
- `/openapi.json`

Dynamic (Cloudflare Worker):

- `/api/search?q=patient+experience&kind=research&limit=5`
- `/api/related?id=research:caregiver-delegation&depth=1&limit=20`
- `/api/summary`
- `/api/knowledge`

GitHub Pages cannot execute a query endpoint; the static search index supports client-side search
and the Worker provides the dynamic GET endpoint. This is documented rather than pretending a static
file can answer arbitrary queries.

## Evidence limits

- Lexical search does not understand negation or clinical inference.
- `verified_at` records a source/metadata check, not independent verification of every claim. `review_status` is the human review state; `published` is the publication date. OCC does not have a separate claim-level verification date, so the limits and counterevidence fields remain authoritative.
- Review status, findings, limitations and counterevidence remain separate fields.
- The system does not convert associations into causal claims or infer equivalence between openEHR,
  FHIR and SNOMED CT.
- Some records synthesise several publications but expose one canonical source URL; claim-level source
  mapping remains incomplete and is not implied by `verified_at`.
- Relationship inference is labelled and bounded; absence of an edge is not evidence of absence.
