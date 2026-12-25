// Focused browser regression for the Phase 1D.1 Adoption page-navigation pilot.
// This is automated expert evidence, not user research or an accessibility sign-off.
import { chromium } from 'playwright';
import { createRequire } from 'node:module';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const require = createRequire(import.meta.url);
const axeSource = fs.readFileSync(require.resolve('axe-core/axe.min.js'), 'utf8');
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const BASE = (process.env.BASE_URL || 'http://127.0.0.1:8137').replace(/\/$/, '');
const OUT = process.env.PAGE_NAVIGATION_JSON
  ? path.resolve(process.env.PAGE_NAVIGATION_JSON)
  : path.join(ROOT, 'tests/results/page-navigation.json');
const TAGS = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa', 'best-practice'];

const PRIMARY_LINKS = [
  ['Find a starting point', 'starting-points'],
  ['Follow the four-step pathway', 'first-step-pathway'],
];
const TOPIC_LINKS = [
  ['See an incremental transition', 'transition'],
  ['Explore the Strangler Fig approach', 'strangler-fig-overview'],
  ['Explore data-first modernization', 'data-first'],
  ['Assess institutional readiness', 'migration-readiness'],
  ['Plan procurement', 'modular-acquisition-packages'],
  ['Prepare for implementation', 'an-incremental-implementation-playbook'],
];
const SECTIONS = [
  ['adoption-entry', 'Find a useful place to begin'],
  ['starting-points', 'Three ways to begin'],
  ['first-step-pathway', 'A practical first-step pathway'],
  ['strangler-fig-overview', 'Keep what works, and replace only what needs to change'],
  ['data-first', 'Data-first modernization: another entry point'],
  ['illustrative-starting-point', 'What a first increment could look like'],
  ['what-to-investigate-first', 'What should our organization investigate first?'],
  ['transition', 'A practical transition alongside existing systems'],
  ['transition-principles', 'Transition principles'],
  ['terminology-adoption-pathways', 'Terminology adoption pathways'],
  ['five-programme-pathways', 'Five programme pathways'],
  ['pattern-library', 'Transition pattern library'],
  ['migration-readiness', 'Migration readiness is an institutional capability'],
  ['authorization-readiness', 'Institutional readiness for patient-centred authorization'],
  ['migration-assets', 'Reusable migration assets as shared infrastructure'],
  ['dhcf', 'Institutional stewardship and the Digital Health Commons Forum'],
  ['organize-before-selecting-software', 'Organize before selecting software'],
  ['modular-acquisition-packages', 'Modular acquisition packages'],
  ['migration-procurement', 'Migration procurement packages'],
  ['authorization-procurement', 'Procurement requirements for patient-centred authorization'],
  ['govstack-procurement-evidence', 'GovStack procurement evidence: Wallet and Document Management'],
  ['an-incremental-implementation-playbook', 'An incremental implementation playbook'],
  ['clinical-leadership-and-the-national-strategy', 'Clinical leadership and the national strategy'],
  ['require-patient-experience-evidence', 'Require patient experience evidence'],
  ['supplier-stewardship-require-continuing-evidence', 'Supplier stewardship: require continuing evidence'],
  ['further-procurement-resources', 'Further procurement resources'],
];
const VIEWPORTS = [
  { id: 'desktop-1366x768', width: 1366, height: 768 },
  { id: 'laptop-1363x936', width: 1363, height: 936 },
  { id: 'tablet-768x1024', width: 768, height: 1024 },
  { id: 'mobile-390x844', width: 390, height: 844 },
  { id: 'reflow-320x800', width: 320, height: 800 },
];
const PAGE = `${BASE}/adoption.html`;
const report = {
  schema_version: '1.0',
  generated: new Date().toISOString(),
  purpose: 'Automated Phase 1D.1 page-navigation contract, keyboard, state, responsive and axe-core checks. Not user research or a WCAG conformance claim.',
  base: BASE,
  checks: [],
  axe: {},
  errors: [],
  measurements: {},
};
let failures = 0;

function check(name, condition, detail = '') {
  report.checks.push({ name, ok: Boolean(condition), detail: condition ? '' : String(detail) });
  if (!condition) {
    failures += 1;
    console.log(`FAIL: ${name}${detail ? ` — ${detail}` : ''}`);
  }
}

function sameList(left, right) {
  return JSON.stringify(left) === JSON.stringify(right);
}

function watch(page) {
  const errors = [];
  page.on('pageerror', error => errors.push(`pageerror: ${error.message}`));
  page.on('requestfailed', request => {
    if (request.failure()?.errorText !== 'net::ERR_ABORTED') {
      errors.push(`requestfailed: ${request.url()} ${request.failure()?.errorText}`);
    }
  });
  report.errors.push(errors);
  return errors;
}

async function open(page, url, options = {}) {
  await page.goto(url, { waitUntil: 'load', ...options });
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(80);
}

async function activeInfo(page) {
  return page.evaluate(() => {
    const el = document.activeElement;
    if (!el || el === document.body) return { tag: 'body', text: '', inContents: false, inDetails: false, isSummary: false };
    const rect = el.getBoundingClientRect();
    return {
      tag: el.tagName.toLowerCase(),
      text: (el.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 140),
      href: el.getAttribute('href'),
      sectionId: el.closest('section')?.id || null,
      inContents: !!el.closest('nav.page-contents'),
      inDetails: !!el.closest('.page-contents-details'),
      isSummary: !!el.matches('.page-contents-details > summary'),
      visible: rect.width > 0 && rect.height > 0 && getComputedStyle(el).visibility !== 'hidden',
    };
  });
}

async function tabUntil(page, predicate, label, limit = 180) {
  for (let index = 0; index < limit; index += 1) {
    await page.keyboard.press('Tab');
    const info = await activeInfo(page);
    if (predicate(info)) return info;
  }
  check(`keyboard can reach ${label} by real Tab presses`, false, `not reached in ${limit} presses`);
  return null;
}

async function snapshot(page) {
  return page.evaluate(() => {
    const visible = element => {
      if (!element) return false;
      if (!element.closest('summary') && element.closest('details:not([open])')) return false;
      const style = getComputedStyle(element);
      const rect = element.getBoundingClientRect();
      return style.display !== 'none' && style.visibility !== 'hidden' && rect.width > 0 && rect.height > 0;
    };
    const nav = document.querySelector('nav.page-contents');
    const details = nav?.querySelector('.page-contents-details');
    return {
      navCount: document.querySelectorAll('nav.page-contents').length,
      navNames: [...document.querySelectorAll('nav')].map(n => n.getAttribute('aria-label')),
      globalLinks: [...document.querySelectorAll('nav[aria-label="Main navigation"] a')].map(a => a.textContent.trim().replace(/\s+/g, ' ')),
      primary: nav ? [...nav.querySelectorAll('.page-contents-primary a')].map(a => ({ text: a.textContent.trim(), hash: new URL(a.href).hash.slice(1), visible: visible(a) })) : [],
      topics: nav ? [...nav.querySelectorAll('.page-contents-topics a')].map(a => ({ text: a.textContent.trim(), hash: new URL(a.href).hash.slice(1), visible: visible(a) })) : [],
      all: nav ? [...nav.querySelectorAll('.page-contents-all a')].map(a => ({ text: a.textContent.trim(), hash: new URL(a.href).hash.slice(1) })) : [],
      sections: [...document.querySelectorAll('main > section')].map(section => ({
        id: section.id,
        heading: section.querySelector(':scope > .wrap > .heading-row > h2')?.textContent.trim() || '',
      })),
      details: details ? {
        open: details.open,
        summary: details.querySelector('summary').textContent.trim(),
        summaryAriaExpanded: details.querySelector('summary').getAttribute('aria-expanded'),
      } : null,
      visibleLinksInContents: nav ? [...nav.querySelectorAll('a')].filter(visible).length : 0,
      overflow: document.documentElement.scrollWidth - window.innerWidth,
      h1: document.querySelector('h1')?.textContent.trim() || '',
      crumb: document.querySelector('.crumb')?.textContent.trim().replace(/\s+/g, ' ') || '',
      bodyFontSize: getComputedStyle(document.documentElement).fontSize,
    };
  });
}

async function waitInView(page, id) {
  try {
    await page.waitForFunction(sectionId => {
      const section = document.getElementById(sectionId);
      if (!section) return false;
      const rect = section.getBoundingClientRect();
      return rect.top < window.innerHeight && rect.bottom > 0;
    }, id, { timeout: 5000 });
    return true;
  } catch {
    return false;
  }
}

async function axeScan(page) {
  await page.addScriptTag({ content: axeSource });
  const result = await page.evaluate(async tags => window.axe.run(window.document, {
    runOnly: { type: 'tag', values: tags },
    resultTypes: ['violations', 'incomplete'],
  }), TAGS);
  return {
    violations: result.violations.map(violation => ({
      id: violation.id,
      impact: violation.impact,
      nodes: violation.nodes.map(node => node.target),
    })),
    incomplete: result.incomplete.map(item => ({ id: item.id, nodes: item.nodes.length })),
  };
}

const browser = await chromium.launch();
report.browser = { engine: 'Chromium', version: browser.version() };

// The first-load contract and links.
{
  const context = await browser.newContext({ viewport: { width: 1366, height: 768 }, colorScheme: 'light' });
  const page = await context.newPage();
  const errors = watch(page);
  await open(page, PAGE);
  const state = await snapshot(page);
  check('Adoption has exactly one local On this page navigation landmark',
    state.navCount === 1 && (await page.getByRole('navigation', { name: 'On this page', exact: true }).count()) === 1,
    JSON.stringify({ navCount: state.navCount, names: state.navNames }));
  check('local navigation landmark is distinctly named alongside the unchanged global navigation',
    sameList(state.navNames, ['Main navigation', 'On this page']),
    JSON.stringify(state.navNames));
  check('global navigation still has all 15 destination links',
    state.globalLinks.length === 15 && state.globalLinks.includes('Search') && state.globalLinks.includes('Get started'),
    JSON.stringify(state.globalLinks));
  check('Adoption h1 and breadcrumb remain intact',
    state.h1 === 'Modernize one useful service at a time.' && state.crumb === 'Home / Adoption',
    JSON.stringify({ h1: state.h1, crumb: state.crumb }));
  check('details starts closed and has no redundant aria-expanded on its native summary',
    state.details && !state.details.open && state.details.summary === 'More topics and all sections' &&
      state.details.summaryAriaExpanded === null,
    JSON.stringify(state.details));
  check('the two primary shortcuts are the first visible task links',
    sameList(state.primary.map(item => item.text), PRIMARY_LINKS.map(item => item[0])) &&
      state.primary.every(item => item.visible) &&
      !state.topics.some(item => item.visible) && state.visibleLinksInContents === 2,
    JSON.stringify({ primary: state.primary, topics: state.topics, visible: state.visibleLinksInContents }));
  check('two primary shortcut hrefs match their expected section IDs',
    sameList(state.primary.map(item => item.hash), PRIMARY_LINKS.map(item => item[1])),
    JSON.stringify(state.primary.map(item => item.hash)));
  check('six secondary task shortcuts retain the expected labels and destinations',
    sameList(state.topics.map(item => item.text), TOPIC_LINKS.map(item => item[0])) &&
      sameList(state.topics.map(item => item.hash), TOPIC_LINKS.map(item => item[1])),
    JSON.stringify(state.topics));

  check('Adoption has exactly its 26 reviewed major sections in document order',
    sameList(state.sections, SECTIONS.map(([id, heading]) => ({ id, heading }))),
    JSON.stringify(state.sections));
  check('complete contents list has every major section exactly once in document order',
    sameList(state.all, SECTIONS.map(([id, heading]) => ({ text: heading, hash: id }))) &&
      state.all.length === 26,
    JSON.stringify(state.all.map(item => item.hash)));
  check('every page-contents target resolves to exactly one page element',
    await page.evaluate(items => items.every(item => document.querySelectorAll(`[id="${item}"]`).length === 1), state.all.map(item => item.hash)));
  check('new navigation chrome and repeated contents are Pagefind-ignored while the five pre-existing shortcut labels remain indexable',
    (await page.locator('nav.page-contents .page-contents-all[data-pagefind-ignore]').count()) === 1 &&
      (await page.locator('nav.page-contents .page-contents-primary[data-pagefind-ignore], nav.page-contents .page-contents-topics[data-pagefind-ignore]').count()) === 0 &&
      JSON.stringify(await page.locator('nav.page-contents').evaluate(nav =>
        [...nav.querySelectorAll('a')].filter(a => !a.closest('[data-pagefind-ignore]')).map(a => a.textContent.trim())
      )) === JSON.stringify([
        'Find a starting point',
        'Follow the four-step pathway',
        'See an incremental transition',
        'Explore the Strangler Fig approach',
        'Explore data-first modernization',
      ]));
  check('no load errors on the adoption page', errors.length === 0, errors.join('; '));
  await context.close();
}

// Each visible shortcut reaches its intended section.
{
  const context = await browser.newContext({ viewport: { width: 1366, height: 768 }, colorScheme: 'light' });
  const page = await context.newPage();
  const errors = watch(page);
  for (const [label, target, needsDetails] of [
    ...PRIMARY_LINKS.map(([label, target]) => [label, target, false]),
    ...TOPIC_LINKS.map(([label, target]) => [label, target, true]),
  ]) {
    await open(page, PAGE);
    if (needsDetails) await page.locator('.page-contents-details > summary').click();
    const link = page.getByRole('link', { name: label, exact: true });
    const linkCount = await link.count();
    check(`shortcut is a single visible link: ${label}`, linkCount === 1 && await link.isVisible(), String(linkCount));
    if (linkCount !== 1) continue;
    await link.click();
    await page.waitForFunction(id => location.hash === `#${id}`, target);
    await waitInView(page, target);
    const result = await page.evaluate(id => {
      const section = document.getElementById(id);
      if (!section) return { found: false };
      const rect = section.getBoundingClientRect();
      return { found: true, inViewport: rect.top < window.innerHeight && rect.bottom > 0, top: rect.top, hash: location.hash };
    }, target);
    check(`shortcut reaches and reveals its section: ${label}`, result.found && result.inViewport && result.hash === `#${target}`, JSON.stringify(result));
  }
  check('all eight shortcut clicks have no page errors', errors.length === 0, errors.join('; '));
  await context.close();
}

// Actual keyboard ordering and native details operation.
{
  const context = await browser.newContext({ viewport: { width: 1366, height: 768 }, colorScheme: 'light' });
  const page = await context.newPage();
  const errors = watch(page);
  await open(page, PAGE);
  const first = await tabUntil(page, item => item.inContents && item.text === PRIMARY_LINKS[0][0], 'first primary shortcut');
  if (first) {
    check('Tab reaches the first primary shortcut in the contents navigation', first.visible, JSON.stringify(first));
    await page.keyboard.press('Tab');
    const second = await activeInfo(page);
    check('the next Tab reaches the second primary shortcut in source order',
      second.inContents && second.text === PRIMARY_LINKS[1][0], JSON.stringify(second));
    await page.keyboard.press('Tab');
    const summary = await activeInfo(page);
    check('the next Tab reaches the native details summary (closed descendants skipped)',
      summary.isSummary && summary.text === 'More topics and all sections', JSON.stringify(summary));
    await page.keyboard.press('Enter');
    check('Enter opens the native details', await page.locator('.page-contents-details').evaluate(details => details.open));
    await page.keyboard.press('Enter');
    check('Enter closes the native details again', !(await page.locator('.page-contents-details').evaluate(details => details.open)));
    let leaked = false;
    for (let index = 0; index < 10; index += 1) {
      await page.keyboard.press('Tab');
      if ((await activeInfo(page)).inDetails) leaked = true;
    }
    check('closed details descendants do not enter sequential keyboard focus order', !leaked);
  }

  await open(page, PAGE);
  const summaryAgain = await tabUntil(page, item => item.isSummary, 'details summary for Space test');
  if (summaryAgain) {
    await page.keyboard.press('Space');
    check('Space opens the native details', await page.locator('.page-contents-details').evaluate(details => details.open));
    await page.keyboard.press('Tab');
    const firstDetail = await activeInfo(page);
    const detailLabels = await page.locator('.page-contents-details a').evaluateAll(
      links => links.map(link => link.textContent.trim()),
    );
    check('Tab after the summary reaches the first secondary shortcut',
      firstDetail.inDetails && firstDetail.text === detailLabels[0], JSON.stringify(firstDetail));
    await page.keyboard.press('Shift+Tab');
    check('Shift+Tab from the first detail returns to the summary',
      (await activeInfo(page)).isSummary);
    const seen = [];
    for (let index = 0; index < detailLabels.length; index += 1) {
      await page.keyboard.press('Tab');
      seen.push((await activeInfo(page)).text);
    }
    check('expanded details descendants are traversed in logical source order',
      sameList(seen, detailLabels), JSON.stringify({ seen: seen.slice(0, 3), expected: detailLabels.slice(0, 3) }));
    check('Tab leaves the expanded details at the end and remains usable',
      !(await (async () => { await page.keyboard.press('Tab'); return activeInfo(page); })()).inDetails);
  }

  await open(page, PAGE);
  const firstAgain = await tabUntil(page, item => item.inContents && item.text === PRIMARY_LINKS[0][0], 'first primary shortcut for activation');
  if (firstAgain) {
    await page.keyboard.press('Enter');
    await page.waitForFunction(id => location.hash === `#${id}`, PRIMARY_LINKS[0][1]);
    await waitInView(page, PRIMARY_LINKS[0][1]);
    const afterEnter = await page.evaluate(id => {
      const rect = document.getElementById(id).getBoundingClientRect();
      return rect.top < window.innerHeight && rect.bottom > 0;
    }, PRIMARY_LINKS[0][1]);
    check('Enter follows the first contents link to its section', afterEnter);
    await page.keyboard.press('Tab');
    const next = await activeInfo(page);
    check('after Enter on a contents link, Tab continues with focus in the destination section without a trap',
      next.sectionId === PRIMARY_LINKS[0][1] && next.visible, JSON.stringify(next));
    await page.goBack();
    await page.waitForFunction(() => location.hash === '');
    check('browser Back returns to the unfragmented Adoption URL', new URL(page.url()).hash === '');
    await page.goForward();
    await page.waitForFunction(id => location.hash === `#${id}`, PRIMARY_LINKS[0][1]);
    await waitInView(page, PRIMARY_LINKS[0][1]);
    check('browser Forward restores the content fragment', new URL(page.url()).hash === `#${PRIMARY_LINKS[0][1]}`);
  }
  check('keyboard and history checks have no page errors', errors.length === 0, errors.join('; '));
  await context.close();
}

// Direct deep-link arrival, reload, and the existing home-page call to action.
{
  const context = await browser.newContext({ viewport: { width: 1366, height: 768 }, colorScheme: 'light' });
  const page = await context.newPage();
  const errors = watch(page);
  const deepId = 'require-patient-experience-evidence';
  await open(page, `${PAGE}#${deepId}`);
  await waitInView(page, deepId);
  const direct = await page.evaluate(id => {
    const rect = document.getElementById(id).getBoundingClientRect();
    return { hash: location.hash, visible: rect.top < window.innerHeight && rect.bottom > 0 };
  }, deepId);
  check('a direct deep-link URL opens with the intended section in view',
    direct.hash === `#${deepId}` && direct.visible, JSON.stringify(direct));
  await page.reload({ waitUntil: 'load' });
  await page.evaluate(() => document.fonts.ready);
  await waitInView(page, deepId);
  const afterReload = await page.evaluate(id => {
    const rect = document.getElementById(id).getBoundingClientRect();
    return { hash: location.hash, visible: rect.top < window.innerHeight && rect.bottom > 0 };
  }, deepId);
  check('reload preserves the deep fragment target and in-view section',
    afterReload.hash === `#${deepId}` && afterReload.visible, JSON.stringify(afterReload));

  await open(page, `${BASE}/index.html`);
  const homeLink = page.locator('main a[href="adoption.html#adoption-entry"]');
  check('the existing home-page link to adoption-entry is still present', (await homeLink.count()) >= 1);
  await homeLink.first().click();
  await page.waitForURL(/adoption\.html#adoption-entry$/);
  await page.waitForFunction(() => {
    const nav = document.querySelector('nav.page-contents');
    const first = nav?.querySelector('.page-contents-primary a');
    const navRect = nav?.getBoundingClientRect();
    const firstRect = first?.getBoundingClientRect();
    return !!navRect && navRect.top < innerHeight && navRect.bottom > 0 &&
      !!firstRect && firstRect.top < innerHeight && firstRect.bottom > 0;
  }, null, { timeout: 5000 });
  const arrival = await page.evaluate(() => {
    const section = document.getElementById('adoption-entry');
    const nav = document.querySelector('nav.page-contents');
    const first = nav?.querySelector('.page-contents-primary a');
    const rect = section.getBoundingClientRect();
    const navRect = nav?.getBoundingClientRect();
    const firstRect = first?.getBoundingClientRect();
    return {
      hash: location.hash,
      sectionInView: rect.top < innerHeight && rect.bottom > 0,
      navInView: !!navRect && navRect.top < innerHeight && navRect.bottom > 0,
      firstShortcutInView: !!firstRect && firstRect.top < innerHeight && firstRect.bottom > 0,
    };
  });
  check('home-page adoption-entry link lands on the section with the local navigation and first shortcut in view',
    arrival.hash === '#adoption-entry' && arrival.sectionInView && arrival.navInView && arrival.firstShortcutInView,
    JSON.stringify(arrival));
  check('deep-link and home-entry checks have no page errors', errors.length === 0, errors.join('; '));
  await context.close();
}

// Responsive, text-stress and no-JavaScript states.
{
  const spacing = '*{line-height:1.5!important;letter-spacing:.12em!important;word-spacing:.16em!important} p{margin-bottom:2em!important}';
  const enlarged = 'html{font-size:200%!important}';
  const modes = { 'text-spacing': spacing, 'enlarged-text': enlarged, 'spacing-and-enlarged-text': `${spacing}\n${enlarged}` };
  for (const viewport of VIEWPORTS) {
    const context = await browser.newContext({ viewport, colorScheme: 'light' });
    const page = await context.newPage();
    const errors = watch(page);
    await open(page, PAGE);
    let state = await snapshot(page);
    check(`${viewport.id}: navigation and primary links present with no overflow`, state.navCount === 1 &&
      state.primary.length === 2 && state.primary.every(item => item.visible) && state.overflow === 0, JSON.stringify({ overflow: state.overflow }));
    await page.locator('.page-contents-details > summary').click();
    state = await snapshot(page);
    check(`${viewport.id}: all 34 contents choices become visible without overflow`,
      state.details.open && state.visibleLinksInContents === 34 && state.overflow === 0,
      JSON.stringify({ visible: state.visibleLinksInContents, overflow: state.overflow }));
    check(`${viewport.id}: no page errors`, errors.length === 0, errors.join('; '));
    await context.close();
  }

  for (const width of [320, 390, 768]) {
    for (const [mode, css] of Object.entries(modes)) {
      const context = await browser.newContext({ viewport: { width, height: 900 }, colorScheme: 'light' });
      const page = await context.newPage();
      await open(page, PAGE);
      await page.addStyleTag({ content: css });
      await page.evaluate(() => document.fonts.ready);
      await page.waitForTimeout(80);
      let state = await snapshot(page);
      check(`${width} ${mode}: page-contents primary shortcuts reflow without horizontal overflow`,
        state.navCount === 1 && state.primary.every(item => item.visible) && state.overflow === 0,
        JSON.stringify({ overflow: state.overflow }));
      await page.locator('.page-contents-details > summary').click();
      state = await snapshot(page);
      check(`${width} ${mode}: expanded contents reflow without horizontal overflow`,
        state.details.open && state.overflow === 0, JSON.stringify({ overflow: state.overflow }));
      await context.close();
    }
  }

  for (const width of [320, 390, 768]) {
    const context = await browser.newContext({ javaScriptEnabled: false, viewport: { width, height: 900 } });
    const page = await context.newPage();
    await page.goto(PAGE, { waitUntil: 'load' });
    const before = await snapshot(page);
    check(`${width} no JavaScript: details and both primary links are present and visible`,
      before.navCount === 1 && before.primary.filter(item => item.visible).length === 2 && before.details && !before.details.open,
      JSON.stringify(before.details));
    await page.locator('.page-contents-details > summary').click();
    const after = await snapshot(page);
    check(`${width} no JavaScript: native details opens all 26 complete contents links`,
      after.details.open && after.all.length === 26 && after.overflow === 0,
      JSON.stringify({ open: after.details.open, all: after.all.length, overflow: after.overflow }));
    await context.close();
  }

  for (const width of [390, 1366]) {
    const context = await browser.newContext({ viewport: { width, height: 900 } });
    const page = await context.newPage();
    await page.route('**/assets/navigation.js', route => route.abort());
    await page.goto(PAGE, { waitUntil: 'load' });
    const state = await snapshot(page);
    check(`${width} script-failure fallback: page contents still works and is not JS-dependent`,
      state.navCount === 1 && state.primary.filter(item => item.visible).length === 2 &&
        await page.locator('nav[aria-label="Main navigation"]').count() === 1);
    await context.close();
  }
}

// Theme, forced colours and focus visibility.
{
  for (const [name, media] of [
    ['light', { colorScheme: 'light' }],
    ['dark', { colorScheme: 'dark' }],
    ['forced-colours', { forcedColors: 'active' }],
  ]) {
    const context = await browser.newContext({ viewport: { width: 390, height: 844 }, ...media });
    const page = await context.newPage();
    await open(page, PAGE);
    await tabUntil(page, item => item.isSummary, `summary in ${name}`);
    await page.keyboard.press('Enter');
    const state = await snapshot(page);
    const focused = await page.evaluate(() => {
      const el = document.activeElement;
      if (!el || !el.matches('summary')) return null;
      const style = getComputedStyle(el);
      return { outlineStyle: style.outlineStyle, outlineWidth: parseFloat(style.outlineWidth), outlineColor: style.outlineColor };
    });
    check(`${name}: the expanded page contents remains visible and usable`,
      state.navCount === 1 && state.details.open && state.visibleLinksInContents === 34 && state.overflow === 0,
      JSON.stringify({ visible: state.visibleLinksInContents, overflow: state.overflow }));
    check(`${name}: summary has a visible focus indicator while focused by real Tab navigation`,
      focused && focused.outlineStyle !== 'none' && focused.outlineWidth >= 2, JSON.stringify(focused));
    if (name !== 'forced-colours') report.axe[name] = await axeScan(page);
    else report.forcedColours = { active: true, navVisible: state.navCount === 1 && state.visibleLinksInContents === 34 };
    await context.close();
  }
  for (const [name, violations] of Object.entries(report.axe)) {
    check(`axe-core ${name}: no violations`, violations.violations.length === 0, violations.violations.map(item => item.id).join(', '));
  }
}

// The published /occ/ prefix.
{
  const context = await browser.newContext({ viewport: { width: 390, height: 844 } });
  const page = await context.newPage();
  const errors = watch(page);
  await page.route('**/occ/**', async route => {
    const url = new URL(route.request().url());
    const relative = decodeURIComponent(url.pathname.replace(/^\/occ\//, ''));
    const file = path.resolve(ROOT, relative || 'index.html');
    if (!file.startsWith(`${ROOT}${path.sep}`) || !fs.existsSync(file) || !fs.statSync(file).isFile()) {
      await route.abort();
      return;
    }
    await route.fulfill({ path: file });
  });
  await open(page, `${BASE}/occ/adoption.html`);
  let state = await snapshot(page);
  check('/occ/ prefix: local page contents loads under the deployment path',
    state.navCount === 1 && state.primary.every(item => item.visible));
  await page.locator('.page-contents-primary a').first().click();
  await page.waitForFunction(() => location.hash === '#starting-points');
  check('/occ/ prefix: a page-contents link resolves to the expected fragment',
    new URL(page.url()).pathname === '/occ/adoption.html' &&
      await page.evaluate(() => document.getElementById('starting-points').getBoundingClientRect().top < innerHeight));
  check('/occ/ prefix: no navigation or asset request failures', errors.length === 0, errors.join('; '));
  await context.close();
}

// Only Adoption receives the pilot; all existing pages retain their content and global nav.
{
  const htmlFiles = [...fs.readFileSync(path.join(ROOT, 'sitemap.xml'), 'utf8')
    .matchAll(/<loc>https:\/\/mgifford\.github\.io\/occ\/([^<]*)<\/loc>/g)]
    .map(match => match[1] || 'index.html');
  const pilotPages = htmlFiles.filter(file => fs.readFileSync(path.join(ROOT, file), 'utf8').includes('<nav class="page-contents"'));
  check('only adoption.html contains the page-contents navigation', sameList(pilotPages, ['adoption.html']), JSON.stringify(pilotPages));
  const other = await browser.newContext({ viewport: { width: 1366, height: 768 } });
  const otherPage = await other.newPage();
  await open(otherPage, `${BASE}/architecture.html`);
  check('a non-pilot page keeps its unchanged global navigation and has no local page contents',
    (await otherPage.locator('nav[aria-label="Main navigation"] a').count()) === 15 &&
      (await otherPage.locator('.page-contents').count()) === 0);
  await other.close();
}

await browser.close();
report.ok = failures === 0;
report.failure_count = failures;
fs.mkdirSync(path.dirname(OUT), { recursive: true });
fs.writeFileSync(OUT, `${JSON.stringify(report, null, 2)}\n`);
console.log(`\n${report.checks.length} checks · ${failures} failure${failures === 1 ? '' : 's'} · axe ${Object.values(report.axe).reduce((sum, item) => sum + item.violations.length, 0)} violations · results ${path.relative(ROOT, OUT)}`);
process.exitCode = failures ? 1 : 0;
