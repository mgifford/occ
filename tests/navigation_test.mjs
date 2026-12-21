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
  ['What is OCC?', 'index.html'],
  ['Patient journeys', 'journeys.html'],
  ['Glossary', 'glossary.html'],
  ['Community', 'community.html'],
  ['Get started', 'adoption.html'],
  ['Architecture overview', 'architecture.html'],
  ['Building blocks', 'building-blocks.html'],
  ['WHO health infrastructure alignment', 'who-dpi-h.html'],
  ['Software catalogue', 'software.html'],
  ['Software organizations', 'organizations.html'],
  ['Explore scenarios', 'sandbox.html'],
  ['Research questions and evidence', 'research.html'],
  ['Assurance and evidence', 'assurance.html'],
  ['Gaps and opportunities', 'gaps.html'],
  ['Search', 'search.html'],
];
const EXPECTED_LABELS = EXPECTED.map(item => item[0]);
const EXPECTED_LINK_LABELS = ['Search', ...EXPECTED_LABELS.filter(label => label !== 'Search')];
const EXPECTED_TOP = ['Understand OCC', 'Get started', 'Architecture', 'Software & tools', 'Research & evidence'];
const GROUPS = {
  'Understand OCC': ['What is OCC?', 'Patient journeys', 'Glossary', 'Community'],
  Architecture: ['Architecture overview', 'Building blocks', 'WHO health infrastructure alignment'],
  'Software & tools': ['Software catalogue', 'Software organizations', 'Explore scenarios'],
  'Research & evidence': ['Research questions and evidence', 'Assurance and evidence', 'Gaps and opportunities'],
};
const GROUP_OF = Object.fromEntries(Object.entries(GROUPS).flatMap(([group, labels]) =>
  labels.map(label => [label, group])));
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
  if (file.startsWith('journeys/')) return {
    section: 'Patient journeys', group: 'Understand OCC', context: 'section', parent: 'journeys.html',
  };
  if (file === 'requirements.html') return {
    related: 'Building blocks', group: 'Architecture', context: 'related', parent: 'building-blocks.html',
  };
  if (file === 'compare.html') return {
    related: 'Architecture overview', group: 'Architecture', context: 'related', parent: 'architecture.html',
  };
  for (const item of [
    ['What is OCC?', 'index.html', 'Understand OCC'],
    ['Patient journeys', 'journeys.html', 'Understand OCC'],
    ['Glossary', 'glossary.html', 'Understand OCC'],
    ['Community', 'community.html', 'Understand OCC'],
    ['Architecture overview', 'architecture.html', 'Architecture'],
    ['Building blocks', 'building-blocks.html', 'Architecture'],
    ['WHO health infrastructure alignment', 'who-dpi-h.html', 'Architecture'],
    ['Software catalogue', 'software.html', 'Software & tools'],
    ['Software organizations', 'organizations.html', 'Software & tools'],
    ['Explore scenarios', 'sandbox.html', 'Software & tools'],
    ['Research questions and evidence', 'research.html', 'Research & evidence'],
    ['Assurance and evidence', 'assurance.html', 'Research & evidence'],
    ['Gaps and opportunities', 'gaps.html', 'Research & evidence'],
    ['Get started', 'adoption.html', null],
    ['Search', 'search.html', null],
  ]) {
    if (file === item[1]) return { page: item[0], group: item[2], context: 'page' };
  }
  return { context: 'none' };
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
    const related = [...nav.querySelectorAll('a[data-nav-relation="related"]')];
    const search = nav.querySelector('.nav-search');
    const searchBox = search ? search.getBoundingClientRect() : null;
    const menuBox = menu ? menu.getBoundingClientRect() : null;
    const listBox = list ? list.getBoundingClientRect() : null;
    const active = document.activeElement;
    return {
      labels: links.map(label),
      hrefs: links.map(link => new URL(link.href).pathname),
      topLabels: top.map(label),
      topVisibleLabels: top.filter(visible).map(label),
      visibleLinkLabels: links.filter(visible).map(label),
      visibleSubmenuLinkLabels: links.filter(link => link.closest('.nav-submenu') && visible(link)).map(label),
      currentPage: currentPage.map(label),
      currentPageHrefs: currentPage.map(link => link.href),
      currentSection: currentSection.map(label),
      currentGroups: currentGroups.map(group => group.querySelector('.nav-toggle')?.getAttribute('data-nav-label') || ''),
      relatedLinks: related.map(label),
      relatedCurrent: related.map(link => link.getAttribute('aria-current') || ''),
      relatedDescriptions: related.map(link => {
        const id = link.getAttribute('aria-describedby');
        return id ? (document.getElementById(id)?.textContent.trim().replace(/\s+/g, ' ') || '') : '';
      }),
      navContext: nav.getAttribute('data-nav-context'),
      navParent: nav.getAttribute('data-nav-parent'),
      navGroup: nav.getAttribute('data-nav-group'),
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
      searchVisible: !!search && visible(search),
      searchTop: searchBox ? searchBox.top : null,
      searchDocumentTop: searchBox ? searchBox.top + window.scrollY : null,
      searchBottom: searchBox ? searchBox.bottom : null,
      menuTop: menuBox ? menuBox.top : null,
      menuBottom: menuBox ? menuBox.bottom : null,
      listTopIfVisible: listBox && visible(list) ? listBox.top : null,
      searchAboveList: listBox && visible(list) && searchBox ? searchBox.bottom <= listBox.top + 1 : null,
      searchSharesControlRow: menuBox && searchBox && visible(menu) && visible(search)
        ? Math.abs(((menuBox.top + menuBox.bottom) / 2) - ((searchBox.top + searchBox.bottom) / 2)) <= 3
        : null,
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
      activeName: active ? (active.getAttribute?.('data-nav-label') || active.textContent.trim().replace(/\s+/g, ' ')) : null,
      activeVisible: visible(active),
      activeInHeader: !!active && !!active.closest('header'),
      activeExpanded: active?.getAttribute?.('aria-expanded') || null,
    };
  });
}

async function activeInfo(page) {
  return page.evaluate(() => {
    const element = document.activeElement;
    if (!element) return null;
    const rect = element.getBoundingClientRect();
    const style = getComputedStyle(element);
    return {
      tag: element.tagName.toLowerCase(),
      label: element.getAttribute('data-nav-label'),
      brand: element.classList.contains('brand'),
      name: element.classList.contains('brand')
        ? 'brand'
        : element.getAttribute('data-nav-label') || element.textContent.trim().replace(/\s+/g, ' '),
      inHeader: !!element.closest('header'),
      visible: style.display !== 'none' && style.visibility !== 'hidden' && rect.width > 0 && rect.height > 0,
      className: typeof element.className === 'string' ? element.className : '',
    };
  });
}

async function tabUntil(page, predicate, description, limit = 120) {
  let active = null;
  for (let index = 0; index < limit; index += 1) {
    await page.keyboard.press('Tab');
    active = await activeInfo(page);
    if (!active) break;
    if (!active.visible) throw new Error(`Tab reached hidden element while seeking ${description}`);
    if (predicate(active)) return active;
  }
  throw new Error(`Tab did not reach ${description}; stopped at ${JSON.stringify(active)}`);
}

async function tabIntoHeader(page, limit = 80) {
  const seen = [];
  let entered = false;
  for (let index = 0; index < limit; index += 1) {
    await page.keyboard.press('Tab');
    const active = await activeInfo(page);
    if (!active) break;
    if (active.inHeader) {
      entered = true;
      if (!active.visible) throw new Error(`Tab entered a hidden header control: ${active.name}`);
      seen.push(active.name);
    } else if (entered) {
      break;
    }
  }
  return seen;
}

async function headerOrder(page) {
  return page.evaluate(() => {
    const visible = element => {
      const style = getComputedStyle(element);
      const rect = element.getBoundingClientRect();
      return style.display !== 'none' && style.visibility !== 'hidden' && rect.width > 0 && rect.height > 0;
    };
    const controls = [...document.querySelectorAll('header a, header button')].filter(visible);
    const name = element => element.classList.contains('brand')
      ? 'brand'
      : element.getAttribute('data-nav-label') || element.textContent.trim().replace(/\s+/g, ' ');
    const dom = controls.map(name);
    const visual = controls.slice().sort((left, right) => {
      const a = left.getBoundingClientRect();
      const b = right.getBoundingClientRect();
      if (Math.abs(a.top - b.top) > 8) return a.top - b.top;
      return a.left - b.left;
    }).map(name);
    return { dom, visual };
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
    check(`${pagePath}: navigation link DOM order`, sameList(data.labels, EXPECTED_LINK_LABELS), data.labels);
    check(`${pagePath}: all 15 destinations`, data.hrefs.length === 15, data.hrefs.length);
    const hrefByLabel = Object.fromEntries(data.labels.map((label, index) => [label, data.hrefs[index]]));
    check(`${pagePath}: destination URLs resolve relative to page`, EXPECTED.every(([label, expected]) =>
      hrefByLabel[label]?.endsWith(`/${expected}`)), JSON.stringify(data.hrefs));
    check(`${pagePath}: top-level choice order`, sameList(data.topLabels, EXPECTED_TOP), data.topLabels);
    check(`${pagePath}: controls have valid unique relationships`, data.invalidControls.length === 0 && data.navIdsAreUnique,
      JSON.stringify({ invalidControls: data.invalidControls, navIdsAreUnique: data.navIdsAreUnique }));
    check(`${pagePath}: no forbidden menu roles or positive tabindex`,
      !data.hasMenuRole && data.positiveTabindex === 0, JSON.stringify({ hasMenuRole: data.hasMenuRole, positiveTabindex: data.positiveTabindex }));
    const expected = expectedCurrent(pagePath);
    check(`${pagePath}: navigation context kind`, data.navContext === expected.context,
      JSON.stringify({ expected: expected.context, actual: data.navContext }));
    check(`${pagePath}: exactly one appropriate current-page link`,
      expected.page ? sameList(data.currentPage, [expected.page]) : data.currentPage.length === 0,
      JSON.stringify({ expected, actual: data.currentPage }));
    check(`${pagePath}: current-page links point at this exact page`,
      data.currentPageHrefs.every(href => new URL(href).pathname.endsWith(`/${pagePath}`)),
      JSON.stringify(data.currentPageHrefs));
    check(`${pagePath}: current section link`,
      expected.section ? sameList(data.currentSection, [expected.section]) : data.currentSection.length === 0,
      JSON.stringify({ expected, actual: data.currentSection }));
    check(`${pagePath}: related-page relationship`,
      expected.related
        ? sameList(data.relatedLinks, [expected.related]) && data.relatedCurrent.every(value => !value) &&
          data.relatedDescriptions.every(value => value.includes('not itself a main navigation destination')) &&
          data.navParent === expected.parent
        : data.relatedLinks.length === 0,
      JSON.stringify({ expected, related: data.relatedLinks, current: data.relatedCurrent, parent: data.navParent }));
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

// Follow every destination with a real link activation, not only an href check.
{
  for (const [label, target] of EXPECTED) {
    const page = await context.newPage();
    const errors = watch(page);
    try {
      await page.goto(`${BASE}/index.html`, { waitUntil: 'load' });
      await ready(page);
      const group = GROUP_OF[label];
      if (group) await page.locator(`.nav-toggle[data-nav-label="${group}"]`).click();
      await page.locator(`nav a[data-nav-label="${label}"]`).click();
      await page.waitForLoadState('load');
      await ready(page);
      const destination = await snapshot(page);
      check(`actual destination: ${label}`,
        new URL(page.url()).pathname.endsWith(`/${target}`) &&
        destination.labels.length === 15 && (await page.locator('h1').count()) === 1,
        JSON.stringify({ url: page.url(), target, headings: await page.locator('h1').count() }));
      check(`actual destination: ${label} has its exact current-page link`,
        sameList(destination.currentPage, [label]), destination.currentPage);
      check(`actual destination: ${label} has no console or request errors`, errors.length === 0, errors.join('; '));
    } catch (error) {
      check(`actual destination: ${label}`, false, error.message);
    }
    await page.close();
  }
}

// Desktop keyboard order, every disclosure, Escape and focus outside navigation.
{
  const page = await context.newPage();
  const errors = watch(page);
  await page.goto(`${BASE}/architecture.html`, { waitUntil: 'load' });
  await ready(page);
  let state = await snapshot(page);
  check('desktop closed: five primary choices plus visible Search',
    state.topVisibleLabels.length === 5 && state.searchVisible && state.themeVisible &&
    sameList(state.visibleLinkLabels, ['Search', 'Get started']),
    JSON.stringify({ top: state.topVisibleLabels, links: state.visibleLinkLabels, search: state.searchVisible, theme: state.themeVisible }));
  check('desktop closed: exactly one current page and active group',
    sameList(state.currentPage, ['Architecture overview']) && sameList(state.currentGroups, ['Architecture']),
    JSON.stringify({ page: state.currentPage, group: state.currentGroups }));

  const order = await headerOrder(page);
  const forward = await tabIntoHeader(page);
  check('desktop actual Tab order matches DOM and visual reading order',
    sameList(forward, order.dom) && sameList(order.dom, order.visual),
    JSON.stringify({ forward, dom: order.dom, visual: order.visual }));
  const reverse = [];
  for (let index = 0; index < 40; index += 1) {
    await page.keyboard.press('Shift+Tab');
    const active = await activeInfo(page);
    if (active.inHeader) reverse.push(active.name);
    else if (reverse.length) break;
  }
  check('desktop Shift+Tab follows the same visible order in reverse',
    sameList(reverse, [...forward].reverse()), JSON.stringify({ reverse, forward }));

  await page.goto(`${BASE}/architecture.html`, { waitUntil: 'load' });
  await ready(page);
  const groupNames = Object.keys(GROUPS);
  let toggle = await tabUntil(page,
    active => active.className.includes('nav-toggle') && active.label === groupNames[0],
    'the first desktop disclosure');
  for (const [index, group] of groupNames.entries()) {
    if (index > 0) {
      toggle = await tabUntil(page,
        active => active.className.includes('nav-toggle') && active.label === group,
        `desktop disclosure ${group}`);
    }
    state = await snapshot(page);
    check(`${group}: reached by actual Tab as a visible closed native button`,
      state.activeTag === 'button' && state.activeLabel === group && state.activeExpanded === 'false' && state.activeVisible,
      JSON.stringify({ active: state.activeLabel, tag: state.activeTag, expanded: state.activeExpanded, visible: state.activeVisible }));
    check(`${group}: Tab did not open the disclosure`, state.expanded.length === 0, state.expanded);

    await page.keyboard.press('Enter');
    state = await snapshot(page);
    check(`${group}: Enter opens its disclosure and exposes every child`,
      sameList(state.expanded, [group]) && sameList(state.visibleSubmenuLinkLabels, GROUPS[group]),
      JSON.stringify({ expanded: state.expanded, visible: state.visibleSubmenuLinkLabels }));
    check(`${group}: Enter leaves focus visible on the controller`, state.activeVisible && state.activeLabel === group,
      JSON.stringify({ active: state.activeLabel, visible: state.activeVisible }));

    await page.keyboard.press('Space');
    state = await snapshot(page);
    check(`${group}: Space closes the focus-visible disclosure`,
      state.expanded.length === 0 && state.submenuVisibleCount === 0 && state.activeVisible && state.activeLabel === group,
      JSON.stringify({ expanded: state.expanded, active: state.activeLabel, visible: state.activeVisible }));

    await page.keyboard.press('Enter');
    await page.keyboard.press('Tab');
    state = await snapshot(page);
    check(`${group}: Tab enters the first child of the open disclosure`,
      state.activeLabel === GROUPS[group][0] && state.activeVisible && state.activeTag === 'a',
      JSON.stringify({ active: state.activeLabel, tag: state.activeTag, visible: state.activeVisible }));
    await page.keyboard.press('Shift+Tab');
    state = await snapshot(page);
    check(`${group}: Shift+Tab returns to its controller without leaving focus hidden`,
      state.activeLabel === group && state.activeClass === 'nav-toggle' && state.activeVisible,
      JSON.stringify({ active: state.activeLabel, visible: state.activeVisible }));
    await page.keyboard.press('Escape');
    state = await snapshot(page);
    check(`${group}: Escape closes the nested list and keeps focus on its visible button`,
      state.expanded.length === 0 && state.submenuVisibleCount === 0 && state.activeLabel === group && state.activeVisible,
      JSON.stringify({ expanded: state.expanded, active: state.activeLabel, visible: state.activeVisible }));
  }

  await page.goto(`${BASE}/index.html`, { waitUntil: 'load' });
  await ready(page);
  await tabUntil(page,
    active => active.className.includes('nav-toggle') && active.label === groupNames[0],
    'the first desktop disclosure for the single-open check');
  await page.keyboard.press('Enter');
  await tabUntil(page,
    active => active.className.includes('nav-toggle') && active.label === groupNames[1],
    'the second desktop disclosure while the first is open');
  await page.keyboard.press('Enter');
  state = await snapshot(page);
  check('opening another desktop disclosure closes the first',
    sameList(state.expanded, [groupNames[1]]) && state.activeLabel === groupNames[1] && state.activeVisible,
    JSON.stringify({ expanded: state.expanded, active: state.activeLabel }));

  await tabUntil(page, active => active.name === 'System', 'the theme controls after the open desktop disclosure');
  state = await snapshot(page);
  check('moving keyboard focus beyond the nav closes the desktop disclosure',
    state.expanded.length === 0 && state.activeName === 'System' && state.activeVisible,
    JSON.stringify({ expanded: state.expanded, active: state.activeName, visible: state.activeVisible }));

  await page.goto(`${BASE}/index.html`, { waitUntil: 'load' });
  await ready(page);
  await tabUntil(page,
    active => active.className.includes('nav-toggle') && active.label === groupNames[0],
    'the first desktop disclosure for Escape from Search');
  await page.keyboard.press('Enter');
  await page.keyboard.press('Shift+Tab');
  state = await snapshot(page);
  check('Search is the previous logical Tab stop before the first desktop disclosure',
    state.activeName === 'Search' && state.activeVisible && sameList(state.expanded, [groupNames[0]]),
    JSON.stringify({ active: state.activeName, expanded: state.expanded }));
  await page.keyboard.press('Escape');
  state = await snapshot(page);
  check('Escape with focus on Search closes the group without moving focus from Search',
    state.expanded.length === 0 && state.activeName === 'Search' && state.activeVisible,
    JSON.stringify({ expanded: state.expanded, active: state.activeName, visible: state.activeVisible }));

  await page.goto(`${BASE}/architecture.html`, { waitUntil: 'load' });
  await ready(page);
  await tabUntil(page,
    active => active.className.includes('nav-toggle') && active.label === 'Architecture',
    'the current desktop disclosure before an outside click');
  await page.keyboard.press('Enter');
  await page.locator('main summary').first().click();
  await page.waitForTimeout(80);
  state = await snapshot(page);
  check('clicking a focusable control outside closes the group and keeps focus at the destination',
    state.expanded.length === 0 && state.activeTag === 'summary' && state.activeVisible,
    JSON.stringify({ expanded: state.expanded, active: state.activeTag, visible: state.activeVisible }));

  await page.goto(`${BASE}/architecture.html`, { waitUntil: 'load' });
  await ready(page);
  await tabUntil(page,
    active => active.className.includes('nav-toggle') && active.label === 'Architecture',
    'the current desktop disclosure before a non-focusable outside click');
  await page.keyboard.press('Enter');
  await page.locator('main h1').click();
  await page.waitForTimeout(80);
  state = await snapshot(page);
  check('clicking a non-focusable area closes the group without leaving focus hidden',
    state.expanded.length === 0 && state.activeVisible,
    JSON.stringify({ expanded: state.expanded, active: state.activeTag, visible: state.activeVisible }));

  check('no desktop interaction console errors', errors.length === 0, errors.join('; '));
  await page.close();
}

// Mobile order, every disclosure, Search position, Escape and focus transitions.
{
  const page = await context.newPage();
  const errors = watch(page);
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto(`${BASE}/architecture.html`, { waitUntil: 'load' });
  await ready(page);
  let state = await snapshot(page);
  const closedSearchDocumentTop = state.searchDocumentTop;
  check('mobile closed: Menu and Search share the control row without opening',
    state.menuButton.visible && state.menuButton.expanded === 'false' && state.menuButton.text === 'Menu' &&
    state.searchVisible && state.searchSharesControlRow === true &&
    state.visibleLinkLabels.join('|') === 'Search' && state.topVisibleLabels.length === 0 &&
    !state.listVisible && state.themeVisible === false && state.overflowPx === 0,
    JSON.stringify({ menu: state.menuButton, search: state.searchVisible, row: state.searchSharesControlRow, links: state.visibleLinkLabels, list: state.listVisible, theme: state.themeVisible }));
  check('mobile closed: Search precedes the hidden list in the DOM',
    await page.evaluate(() => {
      const search = document.querySelector('.nav-search');
      const list = document.getElementById('primary-navigation');
      return !!(search.compareDocumentPosition(list) & Node.DOCUMENT_POSITION_FOLLOWING);
    }));

  const closedOrder = await headerOrder(page);
  const closedForward = await tabIntoHeader(page);
  check('mobile closed: actual Tab order matches DOM and visual reading order',
    sameList(closedForward, closedOrder.dom) && sameList(closedOrder.dom, closedOrder.visual) &&
    sameList(closedForward, ['brand', 'Menu', 'Search']),
    JSON.stringify({ forward: closedForward, dom: closedOrder.dom, visual: closedOrder.visual }));

  await page.goto(`${BASE}/architecture.html`, { waitUntil: 'load' });
  await ready(page);
  await tabUntil(page, active => active.name === 'Menu', 'the mobile Menu button');
  await page.keyboard.press('Enter');
  await page.waitForTimeout(60);
  state = await snapshot(page);
  check('mobile Menu: Enter opens and labels the state correctly',
    state.menuButton.expanded === 'true' && state.menuButton.text === 'Close menu' && state.listVisible &&
    state.topVisibleLabels.length === 5 && state.activeName === 'Close menu' && state.activeVisible,
    JSON.stringify({ menu: state.menuButton, top: state.topVisibleLabels, active: state.activeName, visible: state.activeVisible }));
  check('mobile Menu open: Search stays in the same control row above the list',
    state.searchVisible && state.searchAboveList === true && state.searchSharesControlRow === true &&
    state.searchDocumentTop === closedSearchDocumentTop && state.overflowPx === 0,
    JSON.stringify({ top: state.searchDocumentTop, closedTop: closedSearchDocumentTop, above: state.searchAboveList, row: state.searchSharesControlRow, overflow: state.overflowPx }));

  const openOrder = await headerOrder(page);
  check('mobile Menu open: DOM and visual reading order agree',
    sameList(openOrder.dom, openOrder.visual), JSON.stringify(openOrder));
  const openForward = await tabIntoHeader(page);
  check('mobile Menu open: actual Tab order from Menu matches the visible DOM order',
    openOrder.dom[0] === 'brand' && openOrder.dom[1] === 'Close menu' &&
    sameList(openForward, openOrder.dom.slice(2)),
    JSON.stringify({ forward: openForward, dom: openOrder.dom, visual: openOrder.visual }));
  state = await snapshot(page);
  check('leaving the header by Tab closes the open mobile menu and leaves focus visible',
    state.menuButton.expanded === 'false' && state.activeVisible,
    JSON.stringify({ menu: state.menuButton.expanded, active: state.activeTag, visible: state.activeVisible }));

  await page.goto(`${BASE}/architecture.html`, { waitUntil: 'load' });
  await ready(page);
  await tabUntil(page, active => active.name === 'Menu', 'the mobile Menu button for Space');
  await page.keyboard.press('Space');
  state = await snapshot(page);
  check('mobile Menu: Space opens the disclosure', state.menuButton.expanded === 'true' && state.listVisible,
    JSON.stringify({ menu: state.menuButton, list: state.listVisible }));
  await page.keyboard.press('Space');
  state = await snapshot(page);
  check('mobile Menu: Space closes it and focus remains visible on Menu',
    state.menuButton.expanded === 'false' && state.menuButton.text === 'Menu' && state.activeName === 'Menu' && state.activeVisible,
    JSON.stringify({ menu: state.menuButton, active: state.activeName, visible: state.activeVisible }));
  await page.keyboard.press('Enter');
  await page.keyboard.press('Tab');
  let active = await activeInfo(page);
  check('mobile Menu: actual Tab next moves to Search, not into the hidden list',
    active.name === 'Search' && active.visible, JSON.stringify(active));
  await page.keyboard.press('Tab');
  active = await activeInfo(page);
  check('mobile Menu: Tab continues from Search to the first disclosure button',
    active.name === 'Understand OCC' && active.className.includes('nav-toggle') && active.visible,
    JSON.stringify(active));
  await page.keyboard.press('Tab');
  active = await activeInfo(page);
  check('mobile Menu: Get started is reachable by Tab without expanding a group',
    active.name === 'Get started' && active.visible, JSON.stringify(active));
  await page.keyboard.press('Shift+Tab');
  active = await activeInfo(page);
  check('mobile Menu: Shift+Tab returns from Get started to the first disclosure button',
    active.name === 'Understand OCC' && active.className.includes('nav-toggle') && active.visible,
    JSON.stringify(active));

  const groupNames = Object.keys(GROUPS);
  for (const [index, group] of groupNames.entries()) {
    if (index > 0) {
      await tabUntil(page,
        candidate => candidate.className.includes('nav-toggle') && candidate.label === group,
        `mobile disclosure ${group}`);
    }
    state = await snapshot(page);
    check(`${group}: mobile Tab reaches a visible closed button`, state.activeLabel === group &&
      state.activeVisible && state.activeExpanded === 'false' && state.expanded.length === 0,
    JSON.stringify({ active: state.activeLabel, expanded: state.activeExpanded, visible: state.activeVisible }));
    await page.keyboard.press('Enter');
    state = await snapshot(page);
    check(`${group}: mobile Enter opens the disclosure in flow with every child visible`,
      sameList(state.expanded, [group]) && state.listPosition === 'static' &&
      sameList(state.visibleSubmenuLinkLabels, GROUPS[group]) && state.overflowPx === 0,
      JSON.stringify({ expanded: state.expanded, submenu: state.visibleSubmenuLinkLabels, overflow: state.overflowPx }));
    check(`${group}: mobile Search stays in the same control row above the open group`,
      state.searchVisible && state.searchAboveList === true && state.searchSharesControlRow === true &&
      state.searchDocumentTop === closedSearchDocumentTop,
      JSON.stringify({ top: state.searchDocumentTop, closedTop: closedSearchDocumentTop, above: state.searchAboveList, row: state.searchSharesControlRow }));
    await page.keyboard.press('Tab');
    state = await snapshot(page);
    check(`${group}: mobile Tab enters the first visible child in flow`,
      state.activeLabel === GROUPS[group][0] && state.activeVisible,
      JSON.stringify({ active: state.activeLabel, visible: state.activeVisible }));
    await page.keyboard.press('Shift+Tab');
    await page.keyboard.press('Escape');
    state = await snapshot(page);
    check(`${group}: mobile Escape closes the group but keeps the menu and its button focus visible`,
      state.expanded.length === 0 && state.menuButton.expanded === 'true' &&
      state.activeLabel === group && state.activeVisible,
      JSON.stringify({ expanded: state.expanded, active: state.activeLabel, visible: state.activeVisible, menu: state.menuButton.expanded }));
  }

  await page.keyboard.press('Enter');
  await tabUntil(page, candidate => candidate.name === 'System', 'the theme controls inside the open mobile menu');
  await page.keyboard.press('Escape');
  state = await snapshot(page);
  check('Escape from a theme control closes its open group without moving focus from the theme control',
    state.expanded.length === 0 && state.menuButton.expanded === 'true' &&
    state.activeName === 'System' && state.activeVisible,
    JSON.stringify({ expanded: state.expanded, active: state.activeName, visible: state.activeVisible, menu: state.menuButton.expanded }));
  await page.keyboard.press('Escape');
  state = await snapshot(page);
  check('Escape from the theme control when no group is open closes the menu and moves to the visible Menu button',
    state.menuButton.expanded === 'false' && state.activeName === 'Menu' && state.activeVisible && !state.themeVisible,
    JSON.stringify({ menu: state.menuButton.expanded, active: state.activeName, visible: state.activeVisible }));

  await page.keyboard.press('Enter');
  await tabUntil(page,
    candidate => candidate.className.includes('nav-toggle') && candidate.label === groupNames[0],
    'the first mobile disclosure for the Search-focus check');
  await page.keyboard.press('Enter');
  await page.keyboard.press('Shift+Tab');
  state = await snapshot(page);
  check('Search can focus while a mobile group remains open', state.activeName === 'Search' &&
    state.expanded.length === 1 && state.activeVisible,
  JSON.stringify({ active: state.activeName, expanded: state.expanded, visible: state.activeVisible }));
  await page.keyboard.press('Escape');
  state = await snapshot(page);
  check('Escape with focus on Search closes the open group without moving focus from Search',
    state.expanded.length === 0 && state.menuButton.expanded === 'true' &&
    state.activeName === 'Search' && state.activeVisible,
    JSON.stringify({ active: state.activeName, expanded: state.expanded, visible: state.activeVisible }));
  await page.keyboard.press('Escape');
  state = await snapshot(page);
  check('Escape closes an open menu without moving focus from the still-visible Search',
    state.menuButton.expanded === 'false' && state.activeName === 'Search' && state.activeVisible && state.searchVisible,
    JSON.stringify({ menu: state.menuButton.expanded, active: state.activeName, visible: state.activeVisible }));

  await page.goto(`${BASE}/architecture.html`, { waitUntil: 'load' });
  await ready(page);
  await tabUntil(page, candidate => candidate.name === 'Menu', 'the mobile Menu button for an outside click');
  await page.keyboard.press('Enter');
  await tabUntil(page,
    candidate => candidate.className.includes('nav-toggle') && candidate.label === 'Architecture',
    'the current mobile disclosure before an outside click');
  await page.keyboard.press('Enter');
  await page.locator('main summary').first().click();
  await page.waitForTimeout(100);
  state = await snapshot(page);
  check('clicking a focusable control outside closes the mobile menu and keeps focus at the destination',
    state.activeTag === 'summary' && state.activeVisible && state.menuButton.expanded === 'false' && state.expanded.length === 0,
    JSON.stringify({ active: state.activeTag, visible: state.activeVisible, menu: state.menuButton.expanded }));

  await page.goto(`${BASE}/architecture.html`, { waitUntil: 'load' });
  await ready(page);
  await tabUntil(page, candidate => candidate.name === 'Menu', 'the mobile Menu button for a body click');
  await page.keyboard.press('Enter');
  await page.keyboard.press('Tab');
  await page.locator('main h1').click();
  await page.waitForTimeout(100);
  state = await snapshot(page);
  check('clicking a non-focusable area closes mobile navigation without leaving focus hidden',
    state.activeVisible && state.menuButton.expanded === 'false' && state.expanded.length === 0,
    JSON.stringify({ active: state.activeTag, visible: state.activeVisible, menu: state.menuButton.expanded }));

  check('no mobile interaction console errors', errors.length === 0, errors.join('; '));
  await page.close();
}

// The 1199/1200 breakpoint and its immediate neighbours.
{
  const page = await context.newPage();
  const errors = watch(page);
  for (const width of [1198, 1199, 1200, 1201]) {
    await page.setViewportSize({ width, height: 800 });
    await page.goto(`${BASE}/index.html`, { waitUntil: 'load' });
    await ready(page);
    let state = await snapshot(page);
    const narrow = width <= 1199;
    check(`breakpoint ${width}: ${narrow ? 'mobile' : 'desktop'} closed state`,
      state.menuButton.visible === narrow && state.listVisible === !narrow &&
      state.topVisibleLabels.length === (narrow ? 0 : 5) && state.themeVisible === !narrow &&
      state.searchVisible && state.overflowPx === 0,
      JSON.stringify({ menu: state.menuButton.visible, list: state.listVisible, top: state.topVisibleLabels.length, theme: state.themeVisible, search: state.searchVisible, overflow: state.overflowPx }));
    const order = await headerOrder(page);
    check(`breakpoint ${width}: visual and DOM order agree`,
      sameList(order.dom, order.visual), JSON.stringify(order));
    if (narrow) {
      await page.locator('.nav-menu-toggle').click();
      await page.waitForTimeout(60);
      state = await snapshot(page);
      check(`breakpoint ${width}: open mobile Menu remains in bounds with Search above the list`,
        state.menuButton.expanded === 'true' && state.listVisible && state.searchVisible &&
        state.searchAboveList === true && state.searchSharesControlRow === true && state.overflowPx === 0,
        JSON.stringify({ menu: state.menuButton.expanded, above: state.searchAboveList, row: state.searchSharesControlRow, overflow: state.overflowPx }));
      await page.locator('.nav-toggle').first().click();
      state = await snapshot(page);
      check(`breakpoint ${width}: expanded mobile group remains in bounds`,
        state.expanded.length === 1 && state.overflowPx === 0 && state.searchAboveList === true,
        JSON.stringify({ expanded: state.expanded, overflow: state.overflowPx, above: state.searchAboveList }));
    } else {
      await page.locator('.nav-toggle').first().click();
      state = await snapshot(page);
      check(`breakpoint ${width}: desktop group opens without horizontal overflow`,
        state.expanded.length === 1 && state.overflowPx === 0,
        JSON.stringify({ expanded: state.expanded, overflow: state.overflowPx }));
    }
  }
  check('breakpoint interactions have no console errors', errors.length === 0, errors.join('; '));
  await page.close();
}

// Focus survives a breakpoint only when it is needed, and never stays hidden.
{
  const page = await context.newPage();
  const errors = watch(page);
  await page.setViewportSize({ width: 1199, height: 800 });
  await page.goto(`${BASE}/index.html`, { waitUntil: 'load' });
  await ready(page);
  await tabUntil(page, candidate => candidate.name === 'Menu', 'Menu at 1199 px');
  await page.keyboard.press('Enter');
  await page.setViewportSize({ width: 1200, height: 800 });
  await page.waitForTimeout(200);
  let state = await snapshot(page);
  check('widening from 1199 to 1200 moves focus off the hidden Menu button to the first visible disclosure',
    state.activeLabel === 'Understand OCC' && state.activeVisible && !state.menuButton.visible && state.listVisible && state.overflowPx === 0,
    JSON.stringify({ active: state.activeLabel, visible: state.activeVisible, menu: state.menuButton.visible, list: state.listVisible }));

  await page.setViewportSize({ width: 1200, height: 800 });
  await page.goto(`${BASE}/index.html`, { waitUntil: 'load' });
  await ready(page);
  await tabUntil(page,
    candidate => candidate.className.includes('nav-toggle') && candidate.label === 'Architecture',
    'Architecture toggle at 1200 px');
  await page.setViewportSize({ width: 1199, height: 800 });
  await page.waitForTimeout(200);
  state = await snapshot(page);
  check('narrowing with focus on a top-level disclosure opens the menu and keeps that focus visible',
    state.activeLabel === 'Architecture' && state.activeVisible && state.menuButton.expanded === 'true' &&
    state.listVisible && state.expanded.length === 0 && state.overflowPx === 0,
    JSON.stringify({ active: state.activeLabel, visible: state.activeVisible, menu: state.menuButton.expanded, expanded: state.expanded }));

  await page.setViewportSize({ width: 1200, height: 800 });
  await page.goto(`${BASE}/architecture.html`, { waitUntil: 'load' });
  await ready(page);
  await tabUntil(page,
    candidate => candidate.className.includes('nav-toggle') && candidate.label === 'Architecture',
    'Architecture toggle at 1200 px for the submenu-link case');
  await page.keyboard.press('Enter');
  await page.keyboard.press('Tab');
  state = await snapshot(page);
  check('actual Tab enters the first Architecture child at 1200 px',
    state.activeLabel === 'Architecture overview' && state.activeVisible, state.activeLabel);
  await page.setViewportSize({ width: 1199, height: 800 });
  await page.waitForTimeout(200);
  state = await snapshot(page);
  check('narrowing with focus in a submenu keeps the link visible in the opened menu',
    state.activeLabel === 'Architecture overview' && state.activeVisible && state.menuButton.expanded === 'true' &&
    state.expanded.includes('Architecture') && state.searchAboveList === true && state.overflowPx === 0,
    JSON.stringify({ active: state.activeLabel, visible: state.activeVisible, menu: state.menuButton.expanded, expanded: state.expanded }));

  await page.setViewportSize({ width: 1200, height: 800 });
  await page.goto(`${BASE}/architecture.html`, { waitUntil: 'load' });
  await ready(page);
  await tabUntil(page, candidate => candidate.name === 'System', 'System theme control at 1200 px');
  await page.setViewportSize({ width: 1199, height: 800 });
  await page.waitForTimeout(200);
  state = await snapshot(page);
  check('narrowing with focus on a theme control opens the menu and keeps the theme control visible',
    state.activeName === 'System' && state.activeVisible && state.themeVisible && state.menuButton.expanded === 'true' && state.overflowPx === 0,
    JSON.stringify({ active: state.activeName, visible: state.activeVisible, theme: state.themeVisible, menu: state.menuButton.expanded }));

  await page.setViewportSize({ width: 1200, height: 800 });
  await page.goto(`${BASE}/architecture.html`, { waitUntil: 'load' });
  await ready(page);
  await tabUntil(page, candidate => candidate.name === 'Search', 'Search at 1200 px');
  await page.setViewportSize({ width: 1199, height: 800 });
  await page.waitForTimeout(200);
  state = await snapshot(page);
  check('narrowing with focus on still-visible Search leaves focus on Search and keeps the menu closed',
    state.activeName === 'Search' && state.activeVisible && state.searchVisible &&
    state.menuButton.expanded === 'false' && state.overflowPx === 0,
    JSON.stringify({ active: state.activeName, visible: state.activeVisible, menu: state.menuButton.expanded }));
  await page.setViewportSize({ width: 1200, height: 800 });
  await page.waitForTimeout(200);
  state = await snapshot(page);
  check('widening with focus on still-visible Search leaves focus on Search',
    state.activeName === 'Search' && state.activeVisible && state.searchVisible && !state.menuButton.visible && state.listVisible,
    JSON.stringify({ active: state.activeName, visible: state.activeVisible, menu: state.menuButton.visible }));

  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto(`${BASE}/index.html`, { waitUntil: 'load' });
  await ready(page);
  await tabUntil(page, candidate => candidate.name === 'Menu', 'Menu at 390 px');
  await page.setViewportSize({ width: 1366, height: 768 });
  await page.waitForTimeout(200);
  state = await snapshot(page);
  check('widening with focus on the hidden Menu button focuses the first visible disclosure',
    state.activeLabel === 'Understand OCC' && state.activeVisible && !state.menuButton.visible && state.listVisible && state.overflowPx === 0,
    JSON.stringify({ active: state.activeLabel, visible: state.activeVisible, menu: state.menuButton.visible }));

  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto(`${BASE}/architecture.html`, { waitUntil: 'load' });
  await ready(page);
  await tabUntil(page, candidate => candidate.name === 'Menu', 'Menu at 390 px for the submenu-link case');
  await page.keyboard.press('Enter');
  await tabUntil(page,
    candidate => candidate.className.includes('nav-toggle') && candidate.label === 'Architecture',
    'Architecture toggle at 390 px');
  await page.keyboard.press('Enter');
  await page.keyboard.press('Tab');
  await page.setViewportSize({ width: 1366, height: 768 });
  await page.waitForTimeout(200);
  state = await snapshot(page);
  check('widening with focus on a submenu link keeps focus on that now-visible link',
    state.activeLabel === 'Architecture overview' && state.activeVisible && state.listVisible && state.overflowPx === 0,
    JSON.stringify({ active: state.activeLabel, visible: state.activeVisible, list: state.listVisible }));

  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto(`${BASE}/architecture.html`, { waitUntil: 'load' });
  await ready(page);
  await tabUntil(page, candidate => candidate.name === 'Menu', 'Menu at 390 px for the theme case');
  await page.keyboard.press('Enter');
  await tabUntil(page, candidate => candidate.name === 'System', 'theme control in the open mobile menu');
  await page.setViewportSize({ width: 1366, height: 768 });
  await page.waitForTimeout(200);
  state = await snapshot(page);
  check('widening with focus on a theme control keeps that visible control and its focus',
    state.activeName === 'System' && state.activeVisible && state.themeVisible && state.overflowPx === 0,
    JSON.stringify({ active: state.activeName, visible: state.activeVisible, theme: state.themeVisible }));

  check('breakpoint focus transitions have no console errors', errors.length === 0, errors.join('; '));
  await page.close();
}

// Text spacing and 200% text-size stress at the three narrow widths.
{
  const spacing = '*{line-height:1.5!important;letter-spacing:.12em!important;word-spacing:.16em!important} p{margin-bottom:2em!important}';
  const enlarged = 'html{font-size:200%!important}';
  const modes = {
    'text-spacing': spacing,
    'enlarged-text': enlarged,
    'spacing-and-enlarged-text': `${spacing}\n${enlarged}`,
  };
  for (const width of [320, 390, 768]) {
    for (const [mode, css] of Object.entries(modes)) {
      const page = await context.newPage();
      const errors = watch(page);
      await page.setViewportSize({ width, height: 900 });
      await page.goto(`${BASE}/index.html`, { waitUntil: 'load' });
      await ready(page);
      await page.addStyleTag({ content: css });
      await page.evaluate(() => document.fonts.ready);
      await page.waitForTimeout(80);
      let state = await snapshot(page);
      check(`${width} ${mode}: closed controls stay in one row without overflow`,
        state.menuButton.visible && state.searchVisible && state.searchSharesControlRow === true && state.overflowPx === 0,
        JSON.stringify({ menu: state.menuButton, search: state.searchVisible, row: state.searchSharesControlRow, overflow: state.overflowPx }));
      await page.locator('.nav-menu-toggle').click();
      await page.waitForTimeout(60);
      state = await snapshot(page);
      check(`${width} ${mode}: Menu open keeps Search above the list without overflow`,
        state.menuButton.expanded === 'true' && state.searchAboveList === true && state.searchSharesControlRow === true && state.overflowPx === 0,
        JSON.stringify({ above: state.searchAboveList, row: state.searchSharesControlRow, overflow: state.overflowPx }));
      for (const group of Object.keys(GROUPS)) {
        await page.locator(`.nav-toggle[data-nav-label="${group}"]`).click();
        await page.waitForTimeout(50);
        state = await snapshot(page);
        check(`${width} ${mode}: ${group} stays in flow with Search above and no overflow`,
          sameList(state.expanded, [group]) && state.listPosition === 'static' && state.searchAboveList === true &&
          state.searchSharesControlRow === true && state.overflowPx === 0,
          JSON.stringify({ expanded: state.expanded, above: state.searchAboveList, row: state.searchSharesControlRow, overflow: state.overflowPx }));
        await page.locator(`.nav-toggle[data-nav-label="${group}"]`).click();
        await page.waitForTimeout(30);
      }
      await page.locator('.nav-menu-toggle').click();
      state = await snapshot(page);
      check(`${width} ${mode}: closing Menu returns to the compact closed state`,
        state.menuButton.expanded === 'false' && state.searchVisible && state.searchSharesControlRow === true && state.overflowPx === 0,
        JSON.stringify({ menu: state.menuButton.expanded, search: state.searchVisible, row: state.searchSharesControlRow, overflow: state.overflowPx }));
      check(`${width} ${mode}: no page errors under text stress`, errors.length === 0, errors.join('; '));
      await page.close();
    }
  }
}

// The fallback and script-failure paths are repeated at each narrow width and at the breakpoint.
{
  for (const width of [320, 390, 768, 1199, 1200]) {
    const noJs = await browser.newContext({ javaScriptEnabled: false, viewport: { width, height: 900 } });
    const noJsPage = await noJs.newPage();
    await noJsPage.goto(`${BASE}/architecture.html`, { waitUntil: 'load' });
    let state = await snapshot(noJsPage);
    check(`${width} no JavaScript: all 15 destinations remain visible links`,
      state.labels.length === 15 && state.visibleLinkLabels.length === 15 &&
      sameList(state.topVisibleLabels, ['Get started']) && !state.menuButton.visible && state.overflowPx === 0,
      JSON.stringify({ total: state.labels.length, visible: state.visibleLinkLabels.length, menu: state.menuButton, overflow: state.overflowPx }));
    check(`${width} no JavaScript: JS-only controls do not mislead and all submenus are available`,
      await noJsPage.evaluate(() => {
        const toggles = [...document.querySelectorAll('.nav-toggle')];
        const submenus = [...document.querySelectorAll('.nav-submenu')];
        return toggles.every(toggle => toggle.hidden) &&
          submenus.every(submenu => getComputedStyle(submenu).display !== 'none');
      }));
    await noJs.close();

    const blocked = await browser.newContext({ viewport: { width, height: 900 } });
    const blockedPage = await blocked.newPage();
    await blockedPage.route('**/assets/navigation.js', route => route.abort());
    await blockedPage.goto(`${BASE}/architecture.html`, { waitUntil: 'load' });
    await blockedPage.waitForTimeout(150);
    state = await snapshot(blockedPage);
    check(`${width} script failure: all destinations remain reachable`,
      state.labels.length === 15 && state.visibleLinkLabels.length === 15 &&
      sameList(state.topVisibleLabels, ['Get started']) && !state.menuButton.visible && state.overflowPx === 0,
      JSON.stringify({ visible: state.visibleLinkLabels.length, menu: state.menuButton, overflow: state.overflowPx }));
    await blocked.close();
  }
}

// The published /occ/ deployment base path resolves assets and real navigation links.
{
  const prefixed = await browser.newContext({ viewport: { width: 390, height: 844 } });
  const page = await prefixed.newPage();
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
  await page.goto(`${BASE}/occ/index.html`, { waitUntil: 'load' });
  await ready(page);
  let state = await snapshot(page);
  check('/occ/ base path: the enhanced navigation loads its script and styles',
    state.labels.length === 15 && state.searchVisible && state.menuButton.visible &&
    await page.evaluate(() => document.querySelector('nav').classList.contains('nav--enhanced')));
  check('/occ/ base path: all 15 links resolve beneath /occ/',
    state.hrefs.length === 15 && state.hrefs.every(href => href.startsWith('/occ/')),
    JSON.stringify(state.hrefs));
  await page.locator('.nav-menu-toggle').click();
  await page.locator('.nav-toggle[data-nav-label="Software & tools"]').click();
  await page.locator('nav a[data-nav-label="Software organizations"]').click();
  await page.waitForLoadState('load');
  await ready(page);
  check('/occ/ base path: actual navigation reaches the selected destination',
    new URL(page.url()).pathname === '/occ/organizations.html' &&
    (await page.locator('h1').count()) === 1 && (await snapshot(page)).labels.length === 15,
    new URL(page.url()).pathname);
  await page.goto(`${BASE}/occ/journeys/community-clinic.html`, { waitUntil: 'load' });
  await ready(page);
  state = await snapshot(page);
  check('/occ/ base path: a nested page resolves its ../ destinations inside /occ/',
    state.hrefs.every(href => href.startsWith('/occ/')) && state.labels.length === 15 &&
    state.currentSection.join('|') === 'Patient journeys',
    JSON.stringify(state.hrefs));
  check('/occ/ base path: no asset, script or navigation request failures',
    errors.length === 0, errors.join('; '));
  await prefixed.close();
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
