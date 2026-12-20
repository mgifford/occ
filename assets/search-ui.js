import { createSearchEngine } from './knowledge-search.js';

const form = document.querySelector('.search-form');
const input = document.querySelector('#site-query');
const status = document.querySelector('#search-status');
const results = document.querySelector('#search-results');
const pageRegion = document.querySelector('#page-results');
const pageList = document.querySelector('#page-results-list');
const pageNote = document.querySelector('#page-results-note');
const knowledgeRegion = document.querySelector('#knowledge-results');
const knowledgeList = document.querySelector('#knowledge-results-list');
const knowledgeNote = document.querySelector('#knowledge-results-note');

const PAGE_LIMIT = 8;
const PAGE_SUB_LIMIT = 4;
const RECORD_LIMIT = 20;
const RECORD_SEARCH_LIMIT = 50;

let enginePromise;
let pagefindPromise;
let latestSearch = 0;

function engine() {
  if (!enginePromise) {
    enginePromise = fetch('api/search-index.json', { headers: { Accept: 'application/json' } })
      .then(r => { if (!r.ok) throw new Error('search index unavailable'); return r.json(); })
      .then(createSearchEngine)
      .catch(error => { enginePromise = null; throw error; });
  }
  return enginePromise;
}

function pagefind() {
  if (!pagefindPromise) {
    const moduleUrl = new URL('../pagefind/pagefind.js', import.meta.url).href;
    pagefindPromise = import(moduleUrl)
      .then(async pf => {
        // Result URLs are site-root relative. Add the current site path so
        // /occ/search.html works on GitHub Pages and /search.html works locally.
        await pf.options({ baseUrl: new URL('./', window.location.href).pathname, excerptLength: 32 });
        return pf;
      })
      .catch(error => { pagefindPromise = null; throw error; });
  }
  return pagefindPromise;
}

function element(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function snippet(html) {
  const p = element('p', 'search-snippet');
  // Pagefind escapes page text before adding <mark> around matched words.
  p.innerHTML = html || '';
  return p;
}

function headingLink(href, title) {
  const h = element('h3');
  const a = element('a', null, title);
  a.href = href;
  h.append(a);
  return h;
}

function clearResults() {
  pageList.replaceChildren();
  knowledgeList.replaceChildren();
  pageRegion.hidden = true;
  knowledgeRegion.hidden = true;
  pageNote.hidden = true;
  knowledgeNote.hidden = true;
}

function renderPages(pageData) {
  pageList.replaceChildren();
  pageRegion.hidden = false;
  pageNote.hidden = pageData.total <= pageData.data.length;
  if (!pageNote.hidden) {
    pageNote.textContent = `Showing the first ${pageData.data.length} of ${pageData.total} pages.`;
  }
  for (const page of pageData.data) {
    const li = element('li', 'search-result');
    const title = page.meta?.title || page.sub_results?.[0]?.title || page.url;
    li.append(headingLink(page.url, title));
    li.append(snippet(page.excerpt));

    const allSections = (page.sub_results || []).filter(s => s.anchor);
    const sections = allSections.slice(0, PAGE_SUB_LIMIT);
    if (sections.length) {
      const details = element('details', 'search-subresults');
      const count = allSections.length > sections.length
        ? `${sections.length} of ${allSections.length}`
        : `${sections.length}`;
      details.append(element('summary', null, `Matching sections (${count})`));
      const ul = element('ul');
      for (const section of sections) {
        const item = element('li');
        const a = element('a', null, section.title || 'Matching section');
        a.href = section.url;
        item.append(a, snippet(section.excerpt));
        ul.append(item);
      }
      details.append(ul);
      li.append(details);
    }
    pageList.append(li);
  }
}

function renderKnowledge(knowledgeData) {
  knowledgeList.replaceChildren();
  knowledgeRegion.hidden = false;
  knowledgeNote.hidden = knowledgeData.total <= knowledgeData.results.length;
  if (!knowledgeNote.hidden) {
    knowledgeNote.textContent = `Showing the first ${knowledgeData.results.length} of ${knowledgeData.total} knowledge records.`;
  }
  for (const result of knowledgeData.results) {
    const li = element('li', 'search-result');
    li.append(element('p', 'search-kind', result.collection));
    li.append(headingLink(result.url, result.title));
    li.append(element('p', 'search-snippet', result.snippet));
    const terms = result.explanation?.matched_terms || [];
    li.append(element('p', 'small', `Matched: ${terms.join(', ') || 'phrase'}`));
    knowledgeList.append(li);
  }
}

async function searchPages(query) {
  const pf = await pagefind();
  const search = await pf.search(query);
  const total = search.results.length;
  const data = await Promise.all(search.results.slice(0, PAGE_LIMIT).map(r => r.data()));
  return { total, data };
}

async function searchKnowledge(query) {
  const searchEngine = await engine();
  const all = searchEngine.search(query, { limit: RECORD_SEARCH_LIMIT });
  return { total: all.length, results: all.slice(0, RECORD_LIMIT) };
}

function plural(count, noun) {
  return `${count} ${noun}${count === 1 ? '' : 's'}`;
}

async function run(rawQuery) {
  const query = rawQuery.trim();
  const searchNumber = ++latestSearch;
  const url = new URL(window.location.href);
  if (query) url.searchParams.set('q', query); else url.searchParams.delete('q');
  history.replaceState(null, '', url);

  if (!query) {
    clearResults();
    status.textContent = 'Enter a query to search.';
    results.setAttribute('aria-busy', 'false');
    return;
  }

  status.textContent = `Searching for “${query}”…`;
  results.setAttribute('aria-busy', 'true');
  const [knowledge, pages] = await Promise.allSettled([searchKnowledge(query), searchPages(query)]);
  if (searchNumber !== latestSearch) return;
  results.setAttribute('aria-busy', 'false');

  const knowledgeData = knowledge.status === 'fulfilled' ? knowledge.value : null;
  const pageData = pages.status === 'fulfilled' ? pages.value : null;
  if (!knowledgeData && !pageData) {
    clearResults();
    status.textContent = 'Search is temporarily unavailable. Try again, or use the static knowledge search index or API.';
    return;
  }

  clearResults();
  if (knowledgeData?.results.length) renderKnowledge(knowledgeData);
  if (pageData?.data.length) renderPages(pageData);

  const total = (knowledgeData?.total || 0) + (pageData?.total || 0);
  const counts = [];
  if (pageData) counts.push(plural(pageData.total, 'page result'));
  if (knowledgeData) counts.push(plural(knowledgeData.total, 'knowledge record'));
  if (!total) {
    status.textContent = `No matches for “${query}”. Try fewer or different words; no unrelated records are shown.`;
  } else {
    status.textContent = `${plural(total, 'result')} for “${query}”: ${counts.join(' and ')}.`;
  }
  if (!knowledgeData) status.textContent += ' Knowledge-record search is unavailable.';
  if (!pageData) status.textContent += ' Page search is unavailable.';
}

form?.addEventListener('submit', event => {
  event.preventDefault();
  run(input.value);
});

input?.addEventListener('input', () => {
  if (!input.value.trim()) run('');
});

const initial = new URLSearchParams(window.location.search).get('q') || '';
if (initial) {
  input.value = initial;
  run(initial);
}
