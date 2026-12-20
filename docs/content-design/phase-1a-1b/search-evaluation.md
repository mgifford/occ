# Phase 1A/1B search evaluation

Date: 2026-12-20. This is a bounded expert inspection of the **existing**
whole-site search after the Phase 1A/1B copy was generated and Pagefind was
rebuilt. It is not a user study, controlled relevance benchmark or accessibility
conformance test. Search was not redesigned.

`tests/phase1_search_eval.mjs` loaded `search.html` in Chromium at 1366 × 900 for
each query, used the ordinary visible search form, waited for Pagefind and the
structured index, and recorded the actual result titles and paths. The complete
results are in [`search-evaluation.json`](search-evaluation.json). "Expected page"
was a predeclared existing destination for the query; "yes" means it appeared in
the first eight page results, not that it was first or that relevance is proven.

| Query | Page results | First three page destinations | Knowledge results shown | Expected page in top eight? |
| --- | ---: | --- | ---: | --- |
| Modernize an existing hospital system | 5 | adoption.html; index.html; assurance.html | 20 | yes |
| Replace part of an EHR | 8 | research.html; assurance.html; sandbox.html | 20 | yes |
| Open standards for healthcare | 8 | software.html; building-blocks.html; adoption.html | 20 | yes |
| Community-supported healthcare software | 1 | index.html | 20 | yes |
| Patient-centred health information | 8 | index.html; architecture.html; adoption.html | 20 | yes |
| Lifelong health records | 8 | architecture.html; gaps.html; journeys.html | 20 | yes |
| Strangler Fig | 2 | adoption.html; sandbox.html | 5 | yes |
| Data-first modernization | 2 | adoption.html; sandbox.html | 20 | yes |
| Clinical data portability | 8 | adoption.html; architecture.html; building-blocks.html | 20 | yes |
| Health information for AI | 8 | glossary.html; architecture.html; adoption.html | 20 | yes |
| Indigenous data sovereignty | 3 | index.html; adoption.html; assurance.html | 6 | yes |
| Avoid vendor lock-in | 2 | sandbox.html; adoption.html | 20 | **no** |

## Findings

- Eleven of twelve queries returned at least one of the predeclared expected
  destinations in the first eight page results. The new home content appears for
  community-supported software, patient-centred information, Indigenous data
  sovereignty and the AI/health-information query (at position 7 for the last).
  Adoption is present for modernization, transition, Strangler Fig and
  data-first queries.
- **Miss:** "Avoid vendor lock-in" returned only `sandbox.html` and
  `adoption.html` as page results. Both discuss changing dependencies or
  substitution, so they are not irrelevant, but the query did not surface the
  new open-source home section, the architecture explanation or the software
  catalogue as expected. This is a search-relevance question for a later phase,
  not a reason to add keyword stuffing or redesign search here.
- "Replace part of an EHR" puts adoption seventh and research first. It met the
  broad "expected destination in top eight" check but still shows that lexical
  search can surface research and assurance before the practical route. A future
  search phase should test whether this is a useful ranking for that phrasing.
- Pagefind reports up to 50 knowledge matches in its status; the current page
  renders 20 at a time and does not offer expand-all. That pre-existing limit
  was not changed. The recorded `knowledge_result_count` is the number rendered
  (20 at most); the status text holds the total reported by the engine.
- The search form, grouped results, section sub-results and blank/clear states
  still work; this is also exercised by `tests/a11y.mjs`.

## Limits

Single-run lexical search, one browser, one viewport and one query set chosen by
the reviewer. No ranking statistics, nontechnical-user test, language variants
or external search service were used. The next step is task-based testing with
real potential users and a separate decision about search improvements. Do not
infer ordinary-language understanding from these result counts.
