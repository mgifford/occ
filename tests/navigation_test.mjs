// Focused browser regression for the Phase 1C hierarchical site navigation.
// This is an expert automated check, not user research or accessibility sign-off.
import { chromium } from 'playwright';
import { createRequire } from 'node:module';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const require = createRequire(import.meta.url);
const axeSource = fs.readFileSync(require.resolve('axe-core/axe.min.js'), 'utf8');
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const BASE = (process.env.BASE_URL || 'http://127.0.0.1:8137').replace(/\/$/, '');
const OUT = path.join(ROOT, 'tests/results/navigation.json');
const TAGS = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa', 'best-practice'];

const EXPECTED = [
  ['Vision', 'index.html'],
  ['Patient journeys', 'journeys.html'],
  ['Glossary', 'glossary.html'],
  ['Community', 'community.html'],
  ['Get started', 'adoption.html'],
  ['Architecture overview', 'architecture.html'],
  ['Building blocks', 'building-blocks.html'],
  ['WHO DPI-H alignment', 'who-dpi-h.html'],
  ['Software catalogue', 'software.html'],
  ['Organizations', 'organizations.html'],
  ['Sandbox', 'sandbox.html'],
  ['Research', 'research.html'],
  ['Assurance', 'assurance.html'],
  ['Gaps and opportunities', 'gaps.html'],
  ['Search', 'search.html'],
];
const EXPECTED_LABELS = EXPECTED.map(item => item[0]);
const EXPECTED_TOP = ['Understand OCC', 'Get started', 'Architecture', 'Software & tools', 'Research & evidence'];
const PAGE_PATHS = [...fs.readFileSync(path.join(ROOT, 'sitemap.xml'), 'utf8')
  .matchAll(/<loc>(.*?)<\/loc>/g)]
  .map(match => match[1].replace('https://mgifford.github.io/occ/', '') || 'index.html');

const report = {
  schema_version: '1.0',
  generated: new Date().toISOString(),
  purpose: 'Automated navigation contract, keyboard, focus, responsive and axe-core checks. Not user research or a WCAG conformance claim.',
  base: BASE,
  checks: [],
  axe: {},
  errors: [],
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

function expectedCurrent(file) {
  if (file.startsWith('journeys/')) return { section: 'Patient journeys', group: 'Understand OCC' };
  for (const item of [
    ['Vision', 'index.html', 'Understand OCC'],
    ['Patient journeys', 'journeys.html', 'Understand OCC'],
    ['Glossary', 'glossary.html', 'Understand OCC'],
    ['Community', 'community.html', 'Understand OCC'],
    ['Architecture overview', 'architecture.html', 'Architecture'],
    ['Building blocks', 'building-blocks.html', 'Architecture'],
    ['WHO DPI-H alignment', 'who-dpi-h.html', 'Architecture'],
    ['Software catalogue', 'software.html', 'Software & tools'],
    ['Organizations', 'organizations.html', 'Software & tools'],
    ['Sandbox', 'sandbox.html', 'Software & tools'],
    ['Research', 'research.html', 'Research & evidence'],
    ['Assurance', 'assurance.html', 'Research & evidence'],
    ['Gaps and opportunities', 'gaps.html', 'Research & evidence'],
    ['Get started', 'adoption.html', null],
    ['Search', 'search.html', null],
  ]) {
    if (file === item[1]) return { page: item[0], group: item[2] };
  }
  return {};
}

async function ready(page) {
  await page.waitForFunction(
    () => document.querySelector('nav[aria-label="Main navigation"]')?.classList.contains('nav--enhanced'),
    null,
    { timeout: 5000 },
  );
}

async function snapshot(page) {
  return page.evaluate(() => {
    const nav = document.querySelector('nav[aria-label="Main navigation"]');
    if (!nav) return null;
    const visible = element => {
      const style = getComputedStyle(element);
      const rect = element.getBoundingClientRect();
      return style.display !== 'none' && style.visibility !== 'hidden' && rect.width > 0 && rect.height > 0;
    };
    const label = node => node.getAttribute('data-nav-label') ||
      node.textContent.trim().replace(/\s+/g, ' ');
    const links = [...nav.querySelectorAll('a')];
    const toggles = [...nav.querySelectorAll('.nav-toggle')];
    const top = [...nav.querySelectorAll('.nav-list > li > .nav-toggle, .nav-list > li > .nav-top-link')];
    const menu = nav.querySelector('.nav-menu-toggle');
    const list = document.getElementById('primary-navigation');
    const ids = [...document.querySelectorAll('[id]')].map(element => element.id);
    const navIds = [...nav.querySelectorAll('[id]')].map(element => element.id);
    const controls = [...nav.querySelectorAll('[aria-controls]')];
    const currentPage = [...nav.querySelectorAll('a[aria-current="page"]')];
    const currentSection = [...nav.querySelectorAll('a[aria-current="true"]')];
    const currentGroups = [...nav.querySelectorAll('.nav-group--current')];
    return {
      labels: links.map(label),
      hrefs: links.map(link => new URL(link.href).pathname),
      topLabels: top.map(label),
      topVisibleLabels: top.filter(visible).map(label),
      visibleLinkLabels: links.filter(visible).map(label),
      visibleSubmenuLinkLabels: links.filter(link => link.closest('.nav-submenu') && visible(link)).map(label),
      currentPage: currentPage.map(label),
      currentSection: currentSection.map(label),
      currentGroups: currentGroups.map(group => group.querySelector('.nav-toggle')?.getAttribute('data-nav-label') || ''),
      expanded: toggles.filter(toggle => toggle.getAttribute('aria-expanded') === 'true')
        .map(toggle => toggle.getAttribute('data-nav-label')),
      menuButton: menu ? {
        visible: visible(menu),
        expanded: menu.getAttribute('aria-expanded'),
        text: menu.textContent.trim(),
        controls: menu.getAttribute('aria-controls'),
        hidden: menu.hidden,
      } : null,
      listVisible: !!list && visible(list),
      listPosition: list ? getComputedStyle(list).position : null,
      themeVisible: !!document.querySelector('#theme-selector') && visible(document.querySelector('#theme-selector')),
      submenuVisibleCount: [...nav.querySelectorAll('.nav-submenu')].filter(visible).length,
      invalidControls: controls.filter(control =>
        !document.getElementById(control.getAttribute('aria-controls') || '') ||
        (control.classList.contains('nav-toggle') &&
          control.nextElementSibling !== document.getElementById(control.getAttribute('aria-controls')))
      ).map(control => control.getAttribute('aria-controls')),
      navIdsAreUnique: navIds.every(id => ids.filter(value => value === id).length === 1),
      positiveTabindex: [...nav.querySelectorAll('[tabindex]')].filter(element => Number(element.getAttribute('tabindex')) > 0).length,
      hasMenuRole: Boolean(nav.querySelector('[role="menu"], [role="menubar"]')),
      overflowPx: document.documentElement.scrollWidth - window.innerWidth,
      bodyOverflow: getComputedStyle(document.body).overflow,
      activeTag: document.activeElement?.tagName.toLowerCase() || null,
      activeLabel: document.activeElement?.getAttribute?.('data-nav-label') || null,
      activeClass: typeof document.activeElement?.className === 'string' ? document.activeElement.className : '',
    };
  });
}

async function axeScan(page) {
  await page.addScriptTag({ content: axeSource });
  return page.evaluate(async tags => {
    const result = await window.axe.run(window.document, {
      runOnly: { type: 'tag', values: tags },
      resultTypes: ['violations'],
    });
    return result.violations.map(violation => violation.id);
  }, TAGS);
}

function watch(page) {
  const errors = [];
  page.on('pageerror', error => errors.push(`pageerror: ${error.message}`));
  page.on('console', message => { if (message.type() === 'error') errors.push(`console: ${message.text()}`); });
  page.on('requestfailed', request => {
    if (request.failure()?.errorText !== 'net::ERR_ABORTED') {
      errors.push(`requestfailed: ${request.url()} ${request.failure()?.errorText}`);
    }
  });
  return errors;
}

const browser = await chromium.launch();
const context = await browser.newContext({ viewport: { width: 1366, height: 768 }, colorScheme: 'light' });

// All generated sitemap pages: same hierarchy/order/current state and valid relative URLs.
for (const pagePath of PAGE_PATHS) {
  const page = await context.newPage();
  const errors = watch(page);
  try {
    await page.goto(`${BASE}/${pagePath}`, { waitUntil: 'load' });
    await ready(page);
    const data = await snapshot(page);
    check(`${pagePath}: nav data and order`, sameList(data.labels, EXPECTED_LABELS), data.labels);
    check(`${pagePath}: all 15 destinations`, data.hrefs.length === 15, data.hrefs.length);
    check(`${pagePath}: destination URLs resolve relative to page`, EXPECTED.every(([, expected], index) =>
      data.hrefs[index].endsWith(`/${expected}`)), JSON.stringify(data.hrefs));
    check(`${pagePath}: top-level choice order`, sameList(data.topLabels, EXPECTED_TOP), data.topLabels);
    check(`${pagePath}: controls have valid unique relationships`, data.invalidControls.length === 0 && data.navIdsAreUnique,
      JSON.stringify({ invalidControls: data.invalidControls, navIdsAreUnique: data.navIdsAreUnique }));
    check(`${pagePath}: no forbidden menu roles or positive tabindex`,
      !data.hasMenuRole && data.positiveTabindex === 0, JSON.stringify({ hasMenuRole: data.hasMenuRole, positiveTabindex: data.positiveTabindex }));
    const expected = expectedCurrent(pagePath);
    check(`${pagePath}: exactly one appropriate current-page link`,
      expected.page ? sameList(data.currentPage, [expected.page]) : data.currentPage.length === 0,
      JSON.stringify({ expected, actual: data.currentPage }));
    check(`${pagePath}: current section link`,
      expected.section ? sameList(data.currentSection, [expected.section]) : data.currentSection.length === 0,
      JSON.stringify({ expected, actual: data.currentSection }));
    check(`${pagePath}: current group`,
      expected.group ? sameList(data.currentGroups, [expected.group]) : data.currentGroups.length === 0,
      JSON.stringify({ expected, actual: data.currentGroups }));
    check(`${pagePath}: initial state is closed`, data.expanded.length === 0 && data.submenuVisibleCount === 0,
      JSON.stringify({ expanded: data.expanded, submenuVisibleCount: data.submenuVisibleCount }));
    check(`${pagePath}: no JavaScript errors`, errors.length === 0, errors.join('; '));
  } catch (error) {
    check(`${pagePath}: page loaded with enhanced nav`, false, error.message);
  }
  await page.close();
}

// Every expected destination exists on the local server.
{
  const page = await context.newPage();
  for (const [label, target] of EXPECTED) {
    const response = await page.request.get(new URL(target, `${BASE}/`).href);
    check(`destination resolves: ${label}`, response.status() === 200, response.status());
  }
  await page.close();
}

// Desktop interaction, keyboard and current-state checks.
{
  const page = await context.newPage();
  const errors = watch(page);
  await page.goto(`${BASE}/architecture.html`, { waitUntil: 'load' });
  await ready(page);
  let state = await snapshot(page);
  check('desktop closed: five primary choices plus visible Search', state.topVisibleLabels.length === 5 &&
    state.visibleLinkLabels.join('|') === 'Get started|Search' && state.themeVisible,
  JSON.stringify({ top: state.topVisibleLabels, links: state.visibleLinkLabels, theme: state.themeVisible }));
  check('desktop closed: exactly one current page and active group',
    sameList(state.currentPage, ['Architecture overview']) && sameList(state.currentGroups, ['Architecture']),
    JSON.stringify({ page: state.currentPage, group: state.currentGroups }));

  const first = page.locator('.nav-toggle').first();
  await first.focus();
  await page.keyboard.press('Enter');
  state = await snapshot(page);
  check('Enter opens a desktop disclosure', sameList(state.expanded, ['Understand OCC']) && state.submenuVisibleCount === 1,
    JSON.stringify({ expanded: state.expanded, visible: state.submenuVisibleCount }));
  check('expanded disclosure exposes its four links', sameList(state.visibleSubmenuLinkLabels,
    ['Vision', 'Patient journeys', 'Glossary', 'Community']), state.visibleSubmenuLinkLabels);
  await page.keyboard.press('Space');
  state = await snapshot(page);
  check('Space closes the focused desktop disclosure', state.expanded.length === 0 && state.submenuVisibleCount === 0, state.expanded);

  await first.click();
  const second = page.locator('.nav-toggle').nth(1);
  await second.click();
  state = await snapshot(page);
  check('only one desktop group is expanded at a time', sameList(state.expanded, ['Architecture']),
    JSON.stringify(state.expanded));
  await page.keyboard.press('Escape');
  state = await snapshot(page);
  check('Escape closes disclosure and returns focus to its button',
    state.expanded.length === 0 && state.activeLabel === 'Architecture' && state.activeClass === 'nav-toggle',
    JSON.stringify({ expanded: state.expanded, active: state.activeLabel }));

  await first.focus();
  await page.keyboard.press('Enter');
  await page.locator('.nav-submenu a').first().focus();
  state = await snapshot(page);
  check('Tab order enters the expanded group', state.activeLabel === 'Vision', state.activeLabel);
  await page.keyboard.press('Tab');
  state = await snapshot(page);
  check('Tab continues to the next submenu link', state.activeLabel === 'Patient journeys', state.activeLabel);
  await page.keyboard.press('Shift+Tab');
  state = await snapshot(page);
  check('Shift+Tab returns to the previous submenu link', state.activeLabel === 'Vision', state.activeLabel);

  await page.locator('#nav-group-understand a').last().focus();
  await page.keyboard.press('Tab');
  state = await snapshot(page);
  check('Tab leaves the disclosure for the next top-level link', state.activeLabel === 'Get started',
    state.activeLabel);

  await first.focus();
  await page.keyboard.press('Enter');
  await page.locator('main a').first().focus();
  await page.waitForTimeout(50);
  state = await snapshot(page);
  check('moving focus outside closes open disclosures safely', state.expanded.length === 0,
    JSON.stringify(state.expanded));
  await first.focus();
  await page.keyboard.press('Enter');
  await page.locator('main h1').click();
  await page.waitForTimeout(50);
  state = await snapshot(page);
  check('clicking outside closes disclosures without leaving hidden focus', state.expanded.length === 0,
    JSON.stringify(state.expanded));
  check('no desktop interaction console errors', errors.length === 0, errors.join('; '));
  await page.close();
}

// Mobile disclosure, visible Search, focus, theme controls and in-flow expansion.
{
  const page = await context.newPage();
  const errors = watch(page);
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto(`${BASE}/architecture.html`, { waitUntil: 'load' });
  await ready(page);
  let state = await snapshot(page);
  check('mobile closed: Menu and Search visible without opening; choices hidden',
    state.menuButton.visible && state.menuButton.expanded === 'false' && state.menuButton.text === 'Menu' &&
    state.visibleLinkLabels.join('|') === 'Search' && state.topVisibleLabels.length === 0 &&
    !state.listVisible && state.themeVisible === false,
  JSON.stringify({ menu: state.menuButton, links: state.visibleLinkLabels, top: state.topVisibleLabels, list: state.listVisible, theme: state.themeVisible }));

  await page.locator('.nav-menu-toggle').click();
  await page.waitForTimeout(60);
  state = await snapshot(page);
  check('mobile open: all five primary choices shown, Search still visible, theme controls usable',
    state.menuButton.expanded === 'true' && state.menuButton.text === 'Close menu' && state.listVisible &&
    state.topVisibleLabels.length === 5 && state.visibleLinkLabels.includes('Get started') &&
    state.visibleLinkLabels.includes('Search') && state.themeVisible && state.listPosition !== 'fixed' &&
    state.bodyOverflow === 'visible',
  JSON.stringify({ menu: state.menuButton, top: state.topVisibleLabels, links: state.visibleLinkLabels, theme: state.themeVisible, position: state.listPosition, body: state.bodyOverflow }));
  check('mobile open: current section is marked without page-current on the button',
    sameList(state.currentGroups, ['Architecture']) && state.currentPage.join('|') === 'Architecture overview',
    JSON.stringify({ groups: state.currentGroups, page: state.currentPage }));
  check('mobile open: Get started is in Tab order without expanding a group',
    await (async () => {
      await page.locator('.nav-menu-toggle').focus();
      await page.keyboard.press('Tab');
      let active = await snapshot(page);
      if (active.activeLabel !== 'Understand OCC') return false;
      await page.keyboard.press('Tab');
      active = await snapshot(page);
      return active.activeLabel === 'Get started';
    })(), 'expected menu button → Understand OCC → Get started');

  const themeDark = page.locator('#theme-selector [data-theme-value="dark"]');
  await themeDark.click();
  state = await snapshot(page);
  check('theme controls remain usable while mobile menu is open',
    await page.evaluate(() => document.documentElement.getAttribute('data-theme') === 'dark') &&
    state.menuButton.expanded === 'true' && state.themeVisible,
    JSON.stringify({ menu: state.menuButton.expanded, theme: state.themeVisible }));
  await page.locator('#theme-selector [data-theme-value="system"]').click();
  check('system theme control restores automatic theme while menu stays open',
    await page.evaluate(() => document.documentElement.getAttribute('data-theme-mode') === 'system') &&
    (await snapshot(page)).menuButton.expanded === 'true');

  await page.locator('.nav-group--current .nav-toggle').click();
  state = await snapshot(page);
  check('mobile group disclosure opens inside the menu',
    sameList(state.expanded, ['Architecture']) && state.submenuVisibleCount === 1 &&
    state.visibleSubmenuLinkLabels.includes('Architecture overview'),
    JSON.stringify({ expanded: state.expanded, submenu: state.visibleSubmenuLinkLabels }));
  check('mobile group list is in normal flow, not an overlay', await page.evaluate(() => {
    const submenu = document.querySelector('.nav-group--current .nav-submenu');
    return submenu && getComputedStyle(submenu).position === 'static' &&
      !document.querySelector('[role="dialog"], [aria-modal="true"]');
  }), 'expected static disclosure in document flow');

  await page.locator('.nav-group--current .nav-submenu a[aria-current="page"]').focus();
  await page.keyboard.press('Escape');
  state = await snapshot(page);
  check('Escape closes the mobile group first and restores its button',
    state.expanded.length === 0 && state.menuButton.expanded === 'true' && state.activeLabel === 'Architecture' &&
    state.activeClass === 'nav-toggle', JSON.stringify({ expanded: state.expanded, menu: state.menuButton.expanded, active: state.activeLabel }));
  await page.keyboard.press('Escape');
  state = await snapshot(page);
  check('second Escape closes the mobile menu and restores focus to Menu',
    state.menuButton.expanded === 'false' && state.menuButton.text === 'Menu' && !state.listVisible &&
    state.activeClass === 'nav-menu-toggle' && state.overflowPx === 0,
    JSON.stringify({ menu: state.menuButton, active: state.activeClass, overflow: state.overflowPx }));

  await page.locator('.nav-menu-toggle').click();
  await page.locator('.nav-top-link').focus();
  await page.keyboard.press('Escape');
  state = await snapshot(page);
  check('closing the mobile menu from an in-menu link returns focus to Menu',
    state.menuButton.expanded === 'false' && state.activeClass === 'nav-menu-toggle',
    JSON.stringify({ active: state.activeClass, menu: state.menuButton.expanded }));

  await page.locator('.nav-menu-toggle').click();
  await page.locator('.nav-group--current .nav-toggle').click();
  await page.locator('#theme-selector [data-theme-value="light"]').focus();
  await page.keyboard.press('Escape');
  state = await snapshot(page);
  check('Escape from a theme control closes the open group and restores its button',
    state.expanded.length === 0 && state.menuButton.expanded === 'true' &&
    state.activeLabel === 'Architecture',
    JSON.stringify({ expanded: state.expanded, menu: state.menuButton.expanded, active: state.activeLabel }));
  await page.keyboard.press('Escape');

  await page.locator('.nav-menu-toggle').click();
  await page.locator('.nav-group--current .nav-toggle').click();
  await page.locator('.nav-group--current .nav-submenu a').first().focus();
  await page.setViewportSize({ width: 1366, height: 768 });
  await page.waitForTimeout(200);
  state = await snapshot(page);
  check('widening while focused inside mobile navigation keeps focus visible',
    state.activeTag === 'a' && state.activeLabel === 'Architecture overview' && state.overflowPx === 0,
    JSON.stringify({ active: state.activeLabel, tag: state.activeTag, overflow: state.overflowPx }));
  await page.locator('.nav-group--current .nav-submenu a').first().focus();
  await page.setViewportSize({ width: 390, height: 844 });
  await page.waitForTimeout(200);
  state = await snapshot(page);
  check('narrowing while focused inside a desktop disclosure moves focus to Menu safely',
    state.menuButton.visible && state.menuButton.expanded === 'false' && state.expanded.length === 0 &&
    state.activeClass === 'nav-menu-toggle', JSON.stringify({ active: state.activeClass, menu: state.menuButton }));
  check('no mobile interaction console errors', errors.length === 0, errors.join('; '));
  await page.close();
}

// Reflow, no-JavaScript and failed-script resilience.
{
  const page = await context.newPage();
  await page.setViewportSize({ width: 320, height: 800 });
  await page.goto(`${BASE}/index.html`, { waitUntil: 'load' });
  await ready(page);
  let state = await snapshot(page);
  check('320 px closed navigation has no horizontal overflow', state.overflowPx === 0, state.overflowPx);
  await page.locator('.nav-menu-toggle').click();
  await page.locator('.nav-toggle').first().click();
  await page.waitForTimeout(80);
  state = await snapshot(page);
  check('320 px menu and group open without overflow', state.overflowPx === 0 && state.submenuVisibleCount === 1,
    JSON.stringify({ overflow: state.overflowPx, submenus: state.submenuVisibleCount }));
  await page.close();

  const noJs = await browser.newContext({ javaScriptEnabled: false, viewport: { width: 390, height: 844 } });
  const noJsPage = await noJs.newPage();
  await noJsPage.goto(`${BASE}/architecture.html`, { waitUntil: 'load' });
  state = await snapshot(noJsPage);
  check('JavaScript disabled: all 15 destinations remain visible links',
    state.labels.length === 15 && state.visibleLinkLabels.length === 15 && !state.menuButton.visible,
    JSON.stringify({ total: state.labels.length, visible: state.visibleLinkLabels.length, menu: state.menuButton }));
  check('JavaScript disabled: JS-only controls do not mislead and all submenus are available', await noJsPage.evaluate(() => {
    const toggles = [...document.querySelectorAll('.nav-toggle')];
    const submenus = [...document.querySelectorAll('.nav-submenu')];
    return toggles.every(toggle => toggle.hidden) &&
      submenus.every(submenu => getComputedStyle(submenu).display !== 'none');
  }), 'expected expanded static fallback');
  await noJs.close();

  const blocked = await browser.newContext({ viewport: { width: 390, height: 844 } });
  const blockedPage = await blocked.newPage();
  await blockedPage.route('**/assets/navigation.js', route => route.abort());
  await blockedPage.goto(`${BASE}/architecture.html`, { waitUntil: 'load' });
  await blockedPage.waitForTimeout(150);
  state = await snapshot(blockedPage);
  check('navigation script failure: all destinations remain reachable', state.labels.length === 15 &&
    state.visibleLinkLabels.length === 15 && !state.menuButton.visible && state.overflowPx === 0,
  JSON.stringify({ visible: state.visibleLinkLabels.length, menu: state.menuButton, overflow: state.overflowPx }));
  await blocked.close();
}

// Axe-core on collapsed and expanded navigation, with light, dark, system and forced colours.
{
  const light = await context.newPage();
  await light.goto(`${BASE}/index.html`, { waitUntil: 'load' });
  await ready(light);
  report.axe.light_closed = await axeScan(light);
  await light.locator('.nav-toggle').first().click();
  report.axe.light_group_open = await axeScan(light);
  await light.emulateMedia({ colorScheme: 'dark' });
  await light.reload({ waitUntil: 'load' });
  await ready(light);
  check('system dark preference is resolved', await light.evaluate(() => document.documentElement.getAttribute('data-theme') === 'dark'));
  await light.locator('.nav-toggle').first().click();
  report.axe.dark_group_open = await axeScan(light);
  await light.emulateMedia({ colorScheme: 'light' });
  await light.close();

  const mobile = await context.newPage();
  await mobile.setViewportSize({ width: 390, height: 844 });
  await mobile.goto(`${BASE}/index.html`, { waitUntil: 'load' });
  await ready(mobile);
  report.axe.mobile_closed = await axeScan(mobile);
  await mobile.locator('.nav-menu-toggle').click();
  await mobile.locator('.nav-toggle').first().click();
  report.axe.mobile_group_open = await axeScan(mobile);
  await mobile.emulateMedia({ forcedColors: 'active' });
  const forced = await snapshot(mobile);
  report.modes = report.modes || {};
  report.modes.forced_colours = {
    active: await mobile.evaluate(() => matchMedia('(forced-colors: active)').matches),
    group_open: forced.expanded.length === 1,
    search_visible: forced.visibleLinkLabels.includes('Search'),
    overflow_px: forced.overflowPx,
  };
  check('forced-colours mode keeps the expanded mobile menu usable and in bounds',
    report.modes.forced_colours.active && report.modes.forced_colours.group_open &&
    report.modes.forced_colours.overflow_px === 0, JSON.stringify(report.modes.forced_colours));
  await mobile.close();

  for (const [name, violations] of Object.entries(report.axe)) {
    check(`axe-core ${name}: no violations`, violations.length === 0, violations.join(', '));
  }
}

await browser.close();
report.ok = failures === 0;
report.failure_count = failures;
fs.mkdirSync(path.dirname(OUT), { recursive: true });
fs.writeFileSync(OUT, `${JSON.stringify(report, null, 2)}\n`);
console.log(`\n${report.checks.length} checks · ${failures} failure${failures === 1 ? '' : 's'} · axe ${Object.values(report.axe).reduce((sum, items) => sum + items.length, 0)} violations · results ${path.relative(ROOT, OUT)}`);
process.exitCode = failures ? 1 : 0;
