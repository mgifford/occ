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
const PAGES = ['index', 'adoption', 'architecture', 'assurance', 'building-blocks', 'community', 'compare', 'gaps', 'journeys', 'requirements', 'search', 'software', 'sandbox', 'glossary', 'journeys/community-clinic', 'journeys/personal-record-access', 'journeys/referral-transfer', 'journeys/laboratory-result', 'journeys/public-health-reporting', 'journeys/access-history-correction', 'journeys/clinic-connectivity', 'journeys/existing-system-exchange', 'journeys/history-at-checkin', 'journeys/multiple-conditions', 'journeys/waiting-for-referral', 'journeys/receiving-test-result', 'journeys/connection-drops', 'journeys/clinical-meaning'];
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
  if (vClosed || vExpanded || vDark || reflowBad || keyboardBad) failures += 1;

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

await browser.close();
fs.writeFileSync(path.join(OUT, 'a11y.json'), JSON.stringify(report, null, 2));
console.log(`\n${PAGES.length} pages · ${failures} with failures · axe-core ${report.axe} · details written to tests/results/a11y.json`);
process.exitCode = failures ? 1 : 0;
