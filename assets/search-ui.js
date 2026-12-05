import { createSearchEngine } from './knowledge-search.js';

const form = document.querySelector('.search-form');
const input = document.querySelector('#knowledge-query');
const status = document.querySelector('#search-status');
const list = document.querySelector('#search-results');
let enginePromise;

function engine() {
  if (!enginePromise) {
    enginePromise = fetch('api/search-index.json', { headers: { Accept: 'application/json' } })
      .then(r => { if (!r.ok) throw new Error('search index unavailable'); return r.json(); })
      .then(createSearchEngine);
  }
  return enginePromise;
}

function render(query, results, total = results.length) {
  list.replaceChildren();
  if (!query.trim()) {
    status.textContent = 'Enter a query to search.';
    return;
  }
  if (!results.length) {
    status.textContent = `No matches for “${query}”. Try fewer or different words; no unrelated records are shown.`;
    return;
  }
  status.textContent = `${total} result${total === 1 ? '' : 's'} for “${query}”.` + (total > results.length ? ` Showing the first ${results.length}.` : '');
  const ul = document.createElement('ul');
  ul.className = 'search-results';
  for (const r of results) {
    const li = document.createElement('li');
    const kind = document.createElement('p');
    kind.className = 'small search-kind';
    kind.textContent = r.collection;
    const h = document.createElement('h2');
    const a = document.createElement('a');
    a.href = r.url;
    a.textContent = r.title;
    h.append(a);
    const p = document.createElement('p');
    p.textContent = r.snippet;
    const meta = document.createElement('p');
    meta.className = 'small';
    meta.textContent = `Matched: ${(r.explanation?.matched_terms || []).join(', ') || 'phrase'}`;
    li.append(kind, h, p, meta);
    ul.append(li);
  }
  list.append(ul);
}

async function run(query) {
  try {
    const e = await engine();
    const all = e.search(query, { limit: 50 });
    render(query, all.slice(0, 20), all.length);
  } catch (err) {
    status.textContent = 'Search is temporarily unavailable. Use the static search index or API instead.';
  }
}

form?.addEventListener('submit', event => {
  event.preventDefault();
  const q = input.value.trim();
  const url = new URL(window.location.href);
  if (q) url.searchParams.set('q', q); else url.searchParams.delete('q');
  history.replaceState(null, '', url);
  run(q);
});

const initial = new URLSearchParams(window.location.search).get('q') || '';
if (initial) { input.value = initial; run(initial); }
