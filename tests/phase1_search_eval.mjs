// Bounded expert inspection of the existing whole-site search after Phase 1A/1B.
// This records actual Pagefind results; it does not claim measured user relevance.
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const BASE = (process.env.BASE_URL || 'http://127.0.0.1:8137').replace(/\/$/, '');
const OUTPUT = process.env.SEARCH_EVAL_JSON
  ? path.resolve(process.env.SEARCH_EVAL_JSON)
  : path.join(ROOT, 'docs/content-design/phase-1a-1b/search-evaluation.json');

const QUERIES = [
  { query: 'Modernize an existing hospital system', expected: ['adoption.html'] },
  { query: 'Replace part of an EHR', expected: ['adoption.html'] },
  { query: 'Open standards for healthcare', expected: ['architecture.html', 'index.html'] },
  { query: 'Community-supported healthcare software', expected: ['index.html', 'software.html'] },
  { query: 'Patient-centred health information', expected: ['index.html', 'journeys.html'] },
  { query: 'Lifelong health records', expected: ['architecture.html', 'who-dpi-h.html'] },
  { query: 'Strangler Fig', expected: ['adoption.html'] },
  { query: 'Data-first modernization', expected: ['adoption.html'] },
  { query: 'Clinical data portability', expected: ['architecture.html', 'who-dpi-h.html'] },
  { query: 'Health information for AI', expected: ['index.html', 'architecture.html'] },
  { query: 'Indigenous data sovereignty', expected: ['index.html', 'community.html'] },
  { query: 'Avoid vendor lock-in', expected: ['index.html', 'architecture.html', 'software.html'] },
];

const browser = await chromium.launch();
const context = await browser.newContext({ viewport: { width: 1366, height: 900 } });
const page = await context.newPage();
const errors = [];
const pagePath = href => {
  const pathname = new URL(href).pathname.replace(/^\/occ/, '').replace(/^\//, '');
  return pathname || 'index.html';
};
page.on('pageerror', e => errors.push(`pageerror: ${e.message}`));
page.on('requestfailed', r => {
  if (r.failure()?.errorText !== 'net::ERR_ABORTED') {
    errors.push(`requestfailed: ${r.url()} ${r.failure()?.errorText}`);
  }
});

const results = [];
for (const entry of QUERIES) {
  await page.goto(`${BASE}/search.html`, { waitUntil: 'load' });
  await page.fill('#site-query', entry.query);
  await page.click('.search-form button[type=submit]');
  await page.waitForFunction(
    () => {
      const s = document.querySelector('#search-status')?.textContent || '';
      return s && !s.startsWith('Enter a query to search') && !s.startsWith('Searching');
    },
    null,
    { timeout: 15000 },
  );
  const pageResults = await page.locator('#page-results-list > li h3 a').evaluateAll(as =>
    as.map(a => ({ title: a.textContent.trim(), href: a.href }))
  ).then(rows => rows.map(row => ({ ...row, href: pagePath(row.href) })));
  const knowledgeResults = await page.locator('#knowledge-results-list > li h3 a').evaluateAll(as =>
    as.map(a => ({ title: a.textContent.trim(), href: a.href }))
  ).then(rows => rows.map(row => ({ ...row, href: pagePath(row.href) })));
  const resultPaths = pageResults.map(result => result.href);
  const matchesExpected = entry.expected.some(expected => resultPaths.slice(0, 8).includes(expected));
  results.push({
    query: entry.query,
    expected: entry.expected,
    status: (await page.locator('#search-status').textContent())?.trim(),
    page_result_count: pageResults.length,
    knowledge_result_count: knowledgeResults.length,
    page_results: pageResults,
    knowledge_results: knowledgeResults,
    expected_destination_in_top_eight: matchesExpected,
  });
}

await browser.close();
const report = {
  schema_version: '1.0',
  captured: '2026-12-20',
  method: 'Expert inspection of actual Pagefind results in Chromium at 1366 x 900. Not a user study, relevance benchmark or accessibility test.',
  queries: results,
  expected_destination_in_top_eight: results.filter(x => x.expected_destination_in_top_eight).length,
  errors,
};
fs.writeFileSync(OUTPUT, `${JSON.stringify(report, null, 2)}\n`);
console.log(`Wrote ${path.relative(ROOT, OUTPUT)}; ${report.expected_destination_in_top_eight}/${results.length} query expectations met`);
for (const result of results) {
  console.log(`${result.expected_destination_in_top_eight ? 'ok' : 'MISS'} ${result.query} -> ${result.page_results.slice(0, 3).map(x => x.href).join(', ')}`);
}
