# Search and answer-engine discoverability (SEO/AEO)

Status: partially implemented, updated 2026-12-07. Crawler policy decided; Search Console verification remains owner-supplied.

## Goal

Make OCC easy to find and cite accurately by search engines and answer engines, without misleading
snippets, cloaking or keyword stuffing. AEO here means **Answer Engine Optimization**: clear,
structured, source-backed answers that an AI assistant can quote with a URL.

## Implemented

- Canonical URLs and Open Graph/Twitter metadata on every page.
- WebSite/WebPage/CollectionPage JSON-LD with name, description, URL and language.
- Sitemap generated from all indexable pages, including the 14 illustrated journeys; robots.txt points to it.
- JSON-LD, canonical and sitemap consistency checked in `tools/check.py`.
- Crawler policy (2026-12-07): allow all crawlers, including AI and answer-engine crawlers. The
  wildcard and the explicit AI-crawler groups in `robots.txt` say so. This is a crawling preference,
  not access control, and it does not imply endorsement or accuracy.

Search Console/Bing verification and snippet/citation sampling remain owner-supplied work.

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

## Google Search Console and sitemap submission

Google Search Console is Google's free owner tool for checking how Google indexes and shows the site.
It is not required for crawling, but it is the only way to see Google's own index status, sitemap
processing, query impressions and manual actions.

1. Sign in at https://search.google.com/search-console/ with the account that should own the property.
2. Add a **URL-prefix** property for `https://mgifford.github.io/occ/`. A domain property is not
   available for a `github.io` project site unless you control DNS for the parent domain.
3. Verify ownership with the HTML file or meta-tag method. Commit the verification file or tag to the
   repository root; do not add analytics or tracking.
4. Submit `https://mgifford.github.io/occ/sitemap.xml` under **Sitemaps**.
5. Use **URL Inspection** to request indexing for the homepage, software catalogue, glossary and one
   illustrated journey.
6. Record the verification date, sitemap status, any manual actions and a sample of queries/snippets.
   Do not treat impression counts as evidence of quality or clinical validity.

Bing Webmaster Tools (https://www.bing.com/webmasters) accepts the same sitemap and is worth adding for
coverage. Neither service controls answer-engine citations.

### Snippet sampling

Sample at least ten pages and record: title, description, canonical URL, whether the snippet matches
the visible lede, and any unsupported claim in the snippet. Fix misleading descriptions at the source;
never add hidden text or invented FAQ markup to influence a snippet.
- Answer-engine behaviour is not controllable or guaranteed; record observations, not promises.
