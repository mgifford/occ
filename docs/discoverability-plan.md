# Search and answer-engine discoverability (SEO/AEO)

Status: partially implemented, 2026-12-05.

## Goal

Make OCC easy to find and cite accurately by search engines and answer engines, without misleading
snippets, cloaking or keyword stuffing. AEO here means **Answer Engine Optimization**: clear,
structured, source-backed answers that an AI assistant can quote with a URL.

## Implemented

- Canonical URLs and Open Graph/Twitter metadata on every page.
- WebSite/WebPage/CollectionPage JSON-LD with name, description, URL and language.
- Sitemap generated from all indexable root pages; robots.txt points to it.
- JSON-LD, canonical and sitemap consistency checked in `tools/check.py`.

Search Console verification, snippet/citation sampling and crawler policy remain.

## Scope

- Semantic HTML, one `h1` per page, descriptive titles and meta descriptions.
- Canonical URLs, Open Graph/Twitter metadata, `lang`, and stable anchors.
- JSON-LD for genuine entities: `WebSite`, `Organization`, `SoftwareApplication`/`SoftwareSourceCode`
  where the page is about software, `Dataset` for the catalogue, `Article`/`TechArticle` for research.
  Use `FAQPage` only for visible, genuine FAQs; never mark up invented questions.
- `sitemap.xml`, `robots.txt`, `llms.txt`, and a clear "last updated" signal.
- Answer-first summaries on key pages, with links to primary sources and explicit limitations.
- Internal linking between concept, requirement, gap, software and evidence records.
- Fast, lightweight pages; no new runtime dependency or tracking.
- Check structured data with a validator and test how pages appear in search/answer previews.

## Non-goals

- Paid search, tracking pixels, analytics or user profiling.
- Hidden text, doorway pages, cloaking, or AI-generated filler pages.
- Claiming clinical validation, endorsement or conformance to improve ranking.
- Fabricated reviews, ratings, FAQs or author credentials.

## Acceptance evidence

1. Every public page has a unique title, meta description, canonical URL and `h1`.
2. JSON-LD validates and matches visible content.
3. `sitemap.xml` covers every page; `robots.txt` and `llms.txt` are current.
4. A sample of pages produces accurate search snippets and assistant citations.
5. Accessibility and reflow remain unchanged.
6. A short record lists what was changed, what was tested, and what remains unknown.
7. No tracking, cloaking or invented structured data is introduced.

## Dependencies and sequencing

- After the manual accessibility/visual/patient review and a content freeze; URLs and page copy should
  not change during markup work.
- Search Console or other webmaster accounts are owner-supplied; do not add verification files or
  analytics without approval.
- Answer-engine behaviour is not controllable or guaranteed; record observations, not promises.
