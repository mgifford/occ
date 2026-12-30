// Browser-based accessibility checks: axe-core plus keyboard, reflow and focus evidence.
// Runs against a served copy of the site; the site itself stays dependency-free.
import { chromium } from 'playwright';
import { createRequire } from 'node:module';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const require = createRequire(import.meta.url);
const axeSource = fs.readFileSync(require.resolve('axe-core/axe.min.js'), 'utf8');
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const OUT = path.join(ROOT, 'tests/results');
const BASE = process.env.BASE_URL || 'http://127.0.0.1:8137';
const SOFTWARE_COUNT = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/software.json'), 'utf8')).length;
const PAGES = [...fs.readFileSync(path.join(ROOT, 'sitemap.xml'), 'utf8')
  .matchAll(/<loc>https:\/\/mgifford\.github\.io\/occ\/([^<]*)<\/loc>/g)]
  .map(m => {
    const page = m[1].replace(/\.html$/, '');
    return page === '' ? 'index' : page;
  });
const TAGS = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa', 'best-practice'];
const pageUrl = name => `${BASE}/${name === 'index' ? '' : `${name}.html`}`;

fs.mkdirSync(OUT, { recursive: true });
const report = { generated: new Date().toISOString(), base: BASE, axe: require('axe-core/package.json').version, pages: {} };
let failures = 0;

async function axeScan(page) {
  await page.addScriptTag({ content: axeSource });
  const res = await page.evaluate(async tags => window.axe.run(window.document, {
    runOnly: { type: 'tag', values: tags },
    resultTypes: ['violations', 'incomplete'],
  }), TAGS);
  return {
    violations: res.violations.map(v => ({
      id: v.id, impact: v.impact, help: v.help, helpUrl: v.helpUrl,
      nodes: v.nodes.map(n => ({ target: n.target, html: (n.html || '').slice(0, 200), summary: n.failureSummary })),
    })),
    incomplete: res.incomplete.map(v => ({ id: v.id, impact: v.impact, nodes: v.nodes.length })),
  };
}

async function focusCheck(page) {
  return page.evaluate(() => {
    const el = document.activeElement;
    if (!el || el === document.body) return { ok: false, reason: 'focus left the page' };
    const cs = getComputedStyle(el);
    const outline = parseFloat(cs.outlineWidth) || 0;
    const visible = (cs.outlineStyle !== 'none' && outline >= 2) || (cs.boxShadow && cs.boxShadow !== 'none');
    return {
      tag: el.tagName.toLowerCase(),
      name: (el.getAttribute('aria-label') || el.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 60),
      visible,
      outline: `${cs.outlineStyle} ${cs.outlineWidth}`,
    };
  });
}

const browser = await chromium.launch();
const context = await browser.newContext({ viewport: { width: 1280, height: 900 } });

for (const name of PAGES) {
  const url = pageUrl(name);
  const entry = { url, closed: null, expanded: null, reflow: null, keyboard: null, errors: [] };
  const page = await context.newPage();
  page.on('pageerror', e => entry.errors.push(`pageerror: ${e.message}`));
  page.on('requestfailed', r => entry.errors.push(`requestfailed: ${r.url()} ${r.failure()?.errorText}`));

  await page.goto(url, { waitUntil: 'load' });
  await page.waitForTimeout(100);
  entry.closed = await axeScan(page);

  await page.$$eval('details', ds => ds.forEach(d => { d.open = true; }));
  await page.waitForTimeout(100);
  entry.expanded = await axeScan(page);

  await page.emulateMedia({ colorScheme: 'dark' });
  await page.goto(url, { waitUntil: 'load' });
  await page.waitForTimeout(100);
  entry.dark = await axeScan(page);
  await page.emulateMedia({ colorScheme: 'light' });

  await page.setViewportSize({ width: 320, height: 800 });
  await page.waitForTimeout(150);
  const measure = () => page.evaluate(() => {
    const html = document.documentElement;
    const vw = window.innerWidth;
    const offenders = [...document.querySelectorAll('*')].map(el => ({ el, r: el.getBoundingClientRect() }))
      .filter(x => x.r.width > 0 && (x.r.right > vw + 1 || x.r.width > vw + 1))
      .sort((a, b) => b.r.right - a.r.right)
      .slice(0, 5)
      .map(x => ({ tag: x.el.tagName.toLowerCase(), cls: String(x.el.className || '').slice(0, 60),
                   right: Math.round(x.r.right), width: Math.round(x.r.width),
                   text: (x.el.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 50) }));
    const wide = [...document.querySelectorAll('*')].map(el => ({ el, sw: el.scrollWidth, cw: el.clientWidth }))
      .filter(x => x.cw > 0 && x.sw > x.cw + 1)
      .sort((a, b) => b.sw - a.sw).slice(0, 5)
      .map(x => ({ tag: x.el.tagName.toLowerCase(), cls: String(x.el.className || '').slice(0, 50),
                   scrollWidth: x.sw, clientWidth: x.cw, overflowX: getComputedStyle(x.el).overflowX,
                   text: (x.el.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 40) }));
    return { innerWidth: vw, scrollWidth: html.scrollWidth, overflow: html.scrollWidth - vw, offenders, wide };
  });
  entry.reflowOpen = await measure();
  await page.$$eval('details', ds => ds.forEach(d => { d.open = false; }));
  await page.waitForTimeout(100);
  entry.reflow = await measure();

  await page.setViewportSize({ width: 1280, height: 900 });
  await page.goto(url, { waitUntil: 'load' });
  await page.keyboard.press('Tab');
  const skip = await focusCheck(page);
  const skipTarget = skip.name === 'Skip to main content';
  let skipWorked = false;
  if (skipTarget) {
    await page.keyboard.press('Enter');
    await page.waitForTimeout(100);
    skipWorked = await page.evaluate(() => location.hash === '#main-content' && document.activeElement?.id === 'main-content');
  }
  // The wrapper that keeps the external-link icon with its last word must stay part of the text line.
  const brokenTails = await page.$$eval('.ext-tail', els => els.filter(el => getComputedStyle(el).display !== 'inline').length);
  if (brokenTails) entry.errors.push(`external links: ${brokenTails} split across lines`);
  const focusIssues = [];
  for (let i = 0; i < 12; i += 1) {
    await page.keyboard.press('Tab');
    const f = await focusCheck(page);
    if (!f.visible) focusIssues.push(f);
  }
  let disclosure = null;
  if (name === 'architecture') {
    const summary = page.locator('details.alt-view summary').first();
    await summary.focus();
    await page.keyboard.press('Enter');
    const opened = await page.locator('details.alt-view').first().evaluate(d => d.open);
    await page.keyboard.press('Enter');
    const closed = await page.locator('details.alt-view').first().evaluate(d => !d.open);
    const f = await focusCheck(page);
    disclosure = { opened, closed, focus: f };
  }
  let catalogue = null;
  if (name === 'software') {
    const cards = await page.locator('.software-card').count();
    const health = await page.locator('.software-card .community-health').count();
    const caps = await page.locator('#apache-fineract .capability-list').count();
    const oldBadges = await page.locator('.nutrition-badge').count();
    const heading = await page.getByRole('heading', { name: 'Community Health', exact: true }).first().isVisible();
    await page.locator('#health-table th[data-sort-key="name"] button').click();
    const nameSort = await page.locator('#health-table th[data-sort-key="name"]').getAttribute('aria-sort');
    const firstProject = await page.locator('#health-table tbody tr').first().getAttribute('data-name');
    const sortStatus = await page.locator('#health-sort-status').textContent();
    const sorting = { nameSort, firstProject, sortStatus, ok: nameSort === 'ascending' && firstProject === 'apache fineract' && sortStatus.includes('A to Z') };
    catalogue = { cards, health, caps, oldBadges, heading, sorting, ok: cards === health && cards > 0 && caps === 1 && oldBadges === 0 && heading && sorting.ok };
  }
  entry.keyboard = { skipTarget, skipWorked, focusIssues, disclosure, catalogue };

  const vClosed = entry.closed.violations.length;
  const vExpanded = entry.expanded.violations.length;
  const vDark = entry.dark.violations.length;
  const reflowBad = entry.reflow.overflow > 1;
  const keyboardBad = !skipTarget || !skipWorked || focusIssues.length > 0 || (disclosure && (!disclosure.opened || !disclosure.closed || !disclosure.focus.visible)) || (catalogue && !catalogue.ok);
  if (vClosed || vExpanded || vDark || reflowBad || keyboardBad || entry.errors.length) failures += 1;

  report.pages[name] = entry;
  console.log(
    `${name.padEnd(16)} axe ${vClosed}/${vExpanded}/dark ${vDark} violations · reflow ${reflowBad ? 'FAIL' : 'ok'} · ` +
    `skip ${skipTarget && skipWorked ? 'ok' : 'FAIL'} · focus ${focusIssues.length ? `${focusIssues.length} FAIL` : 'ok'}` +
    (disclosure ? ` · disclosure ${disclosure.opened && disclosure.closed ? 'ok' : 'FAIL'}` : '') +
    (catalogue ? ` · catalogue ${catalogue.ok ? `${catalogue.health}/${catalogue.cards} health panels` : 'FAIL'}` : '') +
    (entry.errors.length ? ` · ${entry.errors.length} resource error(s)` : '')
  );
  for (const v of [...entry.closed.violations, ...entry.expanded.violations, ...entry.dark.violations]) {
    console.log(`   [${v.impact}] ${v.id}: ${v.help} (${v.nodes.length} node${v.nodes.length === 1 ? '' : 's'})`);
    for (const n of v.nodes.slice(0, 3)) console.log(`      ${JSON.stringify(n.target)} ${n.html}`);
  }
  if (reflowBad) {
    console.log(`   reflow (closed): page is ${entry.reflow.overflow}px wider than a 320px viewport`);
    for (const o of entry.reflow.offenders) console.log(`      <${o.tag} class="${o.cls}"> right=${o.right} width=${o.width} "${o.text}"`);
    for (const o of entry.reflow.wide) console.log(`      wide <${o.tag} class="${o.cls}"> scroll=${o.scrollWidth} client=${o.clientWidth} overflow-x=${o.overflowX} "${o.text}"`);
  }
  if (entry.reflowOpen.overflow > 1) {
    console.log(`   reflow (disclosures open): ${entry.reflowOpen.overflow}px overflow`);
    for (const o of entry.reflowOpen.offenders) console.log(`      <${o.tag} class="${o.cls}"> right=${o.right} width=${o.width} "${o.text}"`);
  }
  if (!skipTarget) console.log(`   skip link: first Tab stops at ${skip.tag} "${skip.name}"`);
  if (!skipWorked) console.log('   skip link: Enter did not move focus to #main-content');
  for (const f of focusIssues) console.log(`   focus not visible on <${f.tag}> "${f.name}" (${f.outline})`);
  if (entry.errors.length) for (const e of entry.errors) console.log(`   ${e}`);
  await page.close();
}

// Software discovery interactions: combined facets, grouping, compact view, aliases,
// shareable URL state, browser Back/Forward, empty state and comparison.
const discovery = { ok: false, errors: [] };
{
  const page = await context.newPage();
  page.on('pageerror', e => discovery.errors.push(`pageerror: ${e.message}`));
  await page.goto(`${BASE}/software.html`, { waitUntil: 'load' });
  await page.waitForTimeout(200);
  const visible = () => page.locator('.software-card:visible').count();
  const param = name => page.evaluate(n => new URL(location.href).searchParams.get(n), name);
  discovery.initial = await visible();
  discovery.compareLabelsVisible = await page.locator('.compare-check').first().isVisible();
  await page.selectOption('#maturity-filter', 'Organizational experimentation');
  await page.waitForTimeout(120);
  discovery.maturityCount = await visible();
  discovery.maturityUrl = await param('maturity');
  await page.selectOption('#organization-filter', 'crs4');
  await page.waitForTimeout(120);
  discovery.combinedCount = await visible();
  discovery.combinedIds = await page.locator('.software-card:visible').evaluateAll(els => els.map(e => e.id).sort());
  await page.selectOption('#software-view', 'compact');
  await page.waitForTimeout(120);
  discovery.view = await page.locator('.software-catalogue-grid').first().getAttribute('data-view');
  discovery.compactSummaryHidden = !(await page.locator('.software-card:visible .software-summary').first().isVisible().catch(() => false));
  await page.goBack();
  await page.waitForTimeout(200);
  discovery.backOrg = await page.inputValue('#organization-filter');
  discovery.backCount = await visible();
  await page.goForward();
  await page.waitForTimeout(200);
  discovery.forwardCount = await visible();
  await page.click('#clear-software-filters');
  await page.waitForTimeout(120);
  discovery.clearedCount = await visible();
  discovery.clearedUrl = page.url();
  await page.selectOption('#group-software', 'maturity');
  await page.waitForTimeout(120);
  discovery.groupHeadings = await page.locator('.software-group-heading').allTextContents();
  await page.fill('#search-software', 'ITS-SQL');
  await page.waitForTimeout(150);
  discovery.aliasIds = await page.locator('.software-card:visible').evaluateAll(els => els.map(e => e.id));
  await page.fill('#search-software', '');
  await page.selectOption('#group-software', '');
  await page.waitForTimeout(120);
  await page.check('[data-compare-id="ferroehr"]');
  await page.check('[data-compare-id="openehr-on-sql"]');
  await page.waitForTimeout(200);
  discovery.compareRegionVisible = await page.locator('#software-compare').isVisible();
  discovery.compareRows = await page.locator('#software-compare-table tbody tr').count();
  discovery.compareUrl = await param('compare');
  discovery.compareAxe = (await axeScan(page)).violations.map(v => v.id);
  await page.click('#clear-software-compare');
  await page.waitForTimeout(150);
  discovery.compareCleared = !(await page.locator('#software-compare').isVisible()) && !(await param('compare'));
  await page.selectOption('#maturity-filter', 'Individual experimentation');
  await page.waitForTimeout(150);
  discovery.emptyShown = await visible();
  discovery.emptyText = (await page.locator('#software-count').textContent()) || '';
  const headings = discovery.groupHeadings || [];
  discovery.ok = discovery.initial === SOFTWARE_COUNT && discovery.compareLabelsVisible &&
    discovery.maturityCount === 6 && discovery.maturityUrl === 'Organizational experimentation' &&
    discovery.combinedCount === 2 && JSON.stringify(discovery.combinedIds) === JSON.stringify(['flatehr', 'openehrtool-v2']) &&
    discovery.view === 'compact' && discovery.compactSummaryHidden &&
    discovery.backOrg === 'crs4' && discovery.backCount === 2 && discovery.forwardCount === 2 &&
    discovery.clearedCount === SOFTWARE_COUNT && !discovery.clearedUrl.includes('maturity=') && !discovery.clearedUrl.includes('organization=') &&
    headings.includes('Organizational experimentation') && headings.includes('Not assessed') &&
    discovery.aliasIds.includes('openehr-on-sql') &&
    discovery.compareRegionVisible && discovery.compareRows > 5 && (discovery.compareUrl || '').includes('openehr-on-sql') &&
    discovery.compareCleared && discovery.compareAxe.length === 0 &&
    discovery.emptyShown === 0 && discovery.emptyText.includes('No record matches') &&
    discovery.errors.length === 0;
  report.discovery = discovery;
  if (!discovery.ok || discovery.errors.length) failures += 1;
  console.log(`software discovery ${discovery.ok ? 'ok' : 'FAIL'} · facets ${discovery.maturityCount}/${discovery.combinedCount} · compact ${discovery.view} · back/forward ${discovery.backCount}/${discovery.forwardCount} · clear ${discovery.clearedCount} · compare rows ${discovery.compareRows} · empty ${discovery.emptyShown} · axe ${discovery.compareAxe.length}`);
  for (const e of discovery.errors) console.log(`   ${e}`);
  await page.close();
}

// Whole-site search: Pagefind page/section results are grouped with the existing
// structured knowledge search. Check the populated state, not only the empty page.
const siteSearch = { ok: false, errors: [] };
{
  const page = await context.newPage();
  page.on('pageerror', e => siteSearch.errors.push(`pageerror: ${e.message}`));
  await page.emulateMedia({ colorScheme: 'light' });
  await page.goto(`${BASE}/search.html`, { waitUntil: 'load' });
  const headerSearch = page.getByRole('navigation', { name: 'Main navigation' })
    .getByRole('link', { name: 'Search', exact: true });
  siteSearch.headerSearchVisible = await headerSearch.isVisible();
  siteSearch.headerSearchHref = await headerSearch.getAttribute('href');
  siteSearch.headerSearchCurrent = await headerSearch.getAttribute('aria-current');
  await page.fill('#site-query', 'four freedoms');
  await page.click('.search-form button[type=submit]');
  await page.waitForSelector('#page-results:not([hidden])', { timeout: 15000 });

  siteSearch.url = page.url();
  siteSearch.status = (await page.locator('#search-status').textContent()) || '';
  siteSearch.pageCount = await page.locator('#page-results-list > li').count();
  siteSearch.knowledgeCount = await page.locator('#knowledge-results-list > li').count();
  siteSearch.firstTitle = (await page.locator('#page-results-list h3 a').first().textContent()) || '';
  siteSearch.firstPath = await page.locator('#page-results-list h3 a').first()
    .evaluate(a => new URL(a.href).pathname);
  siteSearch.sectionHrefs = await page.locator('#page-results-list .search-subresults a')
    .evaluateAll(as => as.map(a => a.getAttribute('href')));
  siteSearch.groupHeadings = await page.locator('#search-results h2').allTextContents();

  await page.locator('#page-results-list details summary').first().click();
  siteSearch.sectionVisible = await page.locator('#page-results-list details a').first().isVisible();
  await page.$$eval('details', ds => ds.forEach(d => { d.open = true; }));
  siteSearch.axeLight = (await axeScan(page)).violations.map(v => v.id);
  await page.emulateMedia({ colorScheme: 'dark' });
  siteSearch.axeDark = (await axeScan(page)).violations.map(v => v.id);
  await page.emulateMedia({ colorScheme: 'light' });

  await page.setViewportSize({ width: 320, height: 800 });
  await page.waitForTimeout(100);
  siteSearch.overflow320 = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  await page.setViewportSize({ width: 1280, height: 900 });

  await page.fill('#site-query', 'zzzzunlikely');
  await page.click('.search-form button[type=submit]');
  await page.waitForFunction(() => document.querySelector('#search-status')?.textContent?.startsWith('No matches'), null, { timeout: 15000 });
  siteSearch.emptyStatus = (await page.locator('#search-status').textContent()) || '';
  siteSearch.emptyHidden = await page.locator('#page-results').isHidden() && await page.locator('#knowledge-results').isHidden();
  await page.fill('#site-query', '');
  await page.waitForFunction(() => document.querySelector('#search-status')?.textContent === 'Enter a query to search.');
  siteSearch.cleared = !new URL(page.url()).searchParams.has('q');

  siteSearch.ok = siteSearch.url.includes('q=four+freedoms') &&
    siteSearch.status.includes('page results') && siteSearch.status.includes('knowledge records') &&
    siteSearch.pageCount >= 1 && siteSearch.knowledgeCount >= 1 &&
    siteSearch.firstTitle.includes('Better connected care. More choice for everyone.') && siteSearch.firstPath === '/' &&
    siteSearch.sectionHrefs.some(href => href?.endsWith('#freedom-for-the-person')) &&
    siteSearch.groupHeadings.join('|') === 'Pages|Knowledge records' &&
    siteSearch.sectionVisible && siteSearch.axeLight.length === 0 && siteSearch.axeDark.length === 0 &&
    siteSearch.overflow320 <= 1 && siteSearch.emptyStatus.includes('No matches') &&
    siteSearch.emptyHidden && siteSearch.cleared && siteSearch.headerSearchVisible &&
    siteSearch.headerSearchHref === 'search.html' && siteSearch.headerSearchCurrent === 'page' &&
    siteSearch.errors.length === 0;
  report.siteSearch = siteSearch;
  if (!siteSearch.ok) failures += 1;
  console.log(`site search ${siteSearch.ok ? 'ok' : 'FAIL'} · pages ${siteSearch.pageCount} · records ${siteSearch.knowledgeCount} · axe ${siteSearch.axeLight.length}/${siteSearch.axeDark.length} · reflow ${siteSearch.overflow320}px · empty ${siteSearch.emptyHidden} · clear ${siteSearch.cleared}`);
  for (const e of siteSearch.errors) console.log(`   ${e}`);
  await page.close();
}

await browser.close();
fs.writeFileSync(path.join(OUT, 'a11y.json'), JSON.stringify(report, null, 2));
console.log(`\n${PAGES.length} pages · ${failures} with failures · axe-core ${report.axe} · details written to tests/results/a11y.json`);
process.exitCode = failures ? 1 : 0;
