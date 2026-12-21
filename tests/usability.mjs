// Lightweight, repeatable layout measurements for the Phase 0 content-design baseline.
// This is a usability diagnostic, not a WCAG conformance test or user research.
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const BASE = (process.env.BASE_URL || 'http://127.0.0.1:8137').replace(/\/$/, '');
const OUTPUT = process.env.USABILITY_JSON
  ? path.resolve(process.env.USABILITY_JSON)
  : path.join(ROOT, 'docs/content-design/usability-baseline.json');
const SCREENSHOT_DIR = process.env.USABILITY_SCREENSHOT_DIR
  ? path.resolve(process.env.USABILITY_SCREENSHOT_DIR)
  : path.join(ROOT, 'tests/results/usability');
const CAPTURE_DATE = process.env.BASELINE_DATE || new Date().toISOString().slice(0, 10);

const VIEWPORTS = [
  { id: 'desktop-1366x768', label: 'Desktop 1366 × 768', width: 1366, height: 768 },
  { id: 'laptop-1363x936', label: 'Laptop 1363 × 936', width: 1363, height: 936 },
  { id: 'tablet-768x1024', label: 'Tablet 768 × 1024', width: 768, height: 1024 },
  { id: 'mobile-390x844', label: 'Mobile 390 × 844', width: 390, height: 844 },
  { id: 'reflow-320x800', label: 'Reflow 320 × 800', width: 320, height: 800 },
];

const PAGES = ['index.html', 'journeys.html', 'adoption.html', 'architecture.html', 'software.html', 'search.html'];

async function measureTarget(page, target, viewportHeight) {
  if (!target || await target.count() === 0) return null;
  const locator = target.first();
  const box = await locator.boundingBox();
  if (!box) return null;
  const details = await locator.evaluate(el => ({
    text: (el.getAttribute('aria-label') || el.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 140),
    tag: el.tagName.toLowerCase(),
    id: el.id || null,
    href: el.getAttribute('href'),
  }));
  const top = Math.round(box.y + (await page.evaluate(() => window.scrollY)));
  const height = Math.round(box.height);
  return {
    ...details,
    top_px: top,
    top_viewport_heights: Number((top / viewportHeight).toFixed(2)),
    within_initial_viewport: top < viewportHeight,
    bottom_px: top + height,
    bottom_viewport_heights: Number(((top + height) / viewportHeight).toFixed(2)),
    fully_within_initial_viewport: top >= 0 && top + height <= viewportHeight,
    height_px: height,
  };
}

async function taskTargets(page, pagePath, viewportHeight) {
  if (pagePath === 'index.html') {
    const actions = await page.locator('.hero .actions a').all();
    const measured = [];
    for (const action of actions) {
      const result = await measureTarget(page, action, viewportHeight);
      if (result) measured.push(result);
    }
    return {
      primary_calls_to_action: measured,
      home_headline: await measureTarget(page, page.locator('.hero h1'), viewportHeight),
      home_lifelong_information: await measureTarget(page, page.locator('#lifelong-information'), viewportHeight),
      home_institutional_starting_points: await measureTarget(
        page, page.locator('#institutional-starting-points'), viewportHeight
      ),
      home_objectives: await measureTarget(page, page.locator('#what-institutions-can-work-towards'), viewportHeight),
      home_responsible_ai: await measureTarget(page, page.locator('#responsible-ai'), viewportHeight),
      home_architecture_link: await measureTarget(page, page.locator('.hero-secondary-link a'), viewportHeight),
      knowledge_search: await measureTarget(
        page,
        page.locator('main').getByRole('link', { name: 'Search OCC', exact: true }),
        viewportHeight,
      ),
      header_search: await measureTarget(
        page,
        page.locator('nav[aria-label="Main navigation"] a[href="search.html"]'),
        viewportHeight,
      ),
    };
  }
  if (pagePath === 'adoption.html') {
    const actions = await page.locator(
      '#adoption-entry .actions a, #adoption-entry .page-contents-primary a'
    ).all();
    const actionTargets = [];
    for (const action of actions) {
      const result = await measureTarget(page, action, viewportHeight);
      if (result) actionTargets.push(result);
    }
    const actionByHref = Object.fromEntries(
      actionTargets.map(action => [action.href, action]),
    );
    return {
      adoption_entry: await measureTarget(page, page.locator('#adoption-entry'), viewportHeight),
      adoption_page_contents: await measureTarget(page, page.locator('nav.page-contents'), viewportHeight),
      adoption_page_contents_link_count: await page.locator('nav.page-contents a').count(),
      adoption_entry_actions: actionTargets,
      adoption_entry_starting_point: actionByHref['#starting-points'] || null,
      adoption_entry_first_step: actionByHref['#first-step-pathway'] || null,
      adoption_entry_transition: actionByHref['#transition'] || null,
      adoption_entry_strangler: actionByHref['#strangler-fig-overview'] || null,
      adoption_entry_data_first: actionByHref['#data-first'] || null,
      adoption_first_steps: await measureTarget(page, page.locator('#first-step-pathway'), viewportHeight),
      adoption_starting_points: await measureTarget(page, page.locator('#starting-points'), viewportHeight),
      adoption_transition_guidance: await measureTarget(page, page.locator('#transition'), viewportHeight),
      strangler_fig_guidance: await measureTarget(page, page.locator('#strangler-fig-overview'), viewportHeight),
      data_first_guidance: await measureTarget(page, page.locator('#data-first'), viewportHeight),
    };
  }
  if (pagePath === 'software.html') {
    return {
      software_search: await measureTarget(
        page,
        page.getByRole('searchbox', { name: /Search software/ }),
        viewportHeight,
      ),
      software_filters: await measureTarget(page, page.locator('#software-filters'), viewportHeight),
    };
  }
  if (pagePath === 'search.html') {
    return {
      knowledge_query: await measureTarget(
        page,
        page.getByRole('searchbox', { name: 'Words or a phrase' }),
        viewportHeight,
      ),
    };
  }
  return {};
}

async function navigationSnapshot(page) {
  return page.evaluate(() => {
    const nav = document.querySelector('nav[aria-label="Main navigation"]');
    if (!nav) return null;
    const visible = element => {
      const style = getComputedStyle(element);
      const rect = element.getBoundingClientRect();
      return style.display !== 'none' && style.visibility !== 'hidden' && rect.width > 0 && rect.height > 0;
    };
    const links = Array.from(nav.querySelectorAll('a'));
    const structuredTop = Array.from(nav.querySelectorAll(
      '.nav-list > li > .nav-toggle, .nav-list > li > .nav-top-link'
    ));
    const topLevel = structuredTop.length ? structuredTop : links;
    const visibleTop = topLevel.filter(visible);
    const visibleLinks = links.filter(visible);
    const menu = nav.querySelector('.nav-menu-toggle');
    const search = nav.querySelector('.nav-search') ||
      links.find(link => /(^|\/)search\.html$/.test(link.getAttribute('href') || ''));
    const list = document.getElementById('primary-navigation');
    const listVisible = !!list && visible(list);
    const searchBox = search ? search.getBoundingClientRect() : null;
    const menuBox = menu ? menu.getBoundingClientRect() : null;
    const listBox = list ? list.getBoundingClientRect() : null;
    const expanded = Array.from(nav.querySelectorAll('.nav-toggle[aria-expanded="true"]'));
    const expandedSubmenus = Array.from(nav.querySelectorAll('.nav-submenu')).filter(visible);
    const viewportWidth = window.innerWidth;
    const submenuOffsets = expandedSubmenus.map(menuNode => {
      const rect = menuNode.getBoundingClientRect();
      return Math.max(0, Math.ceil(rect.left * -1), Math.ceil(rect.right - viewportWidth));
    });
    return {
      enhanced: nav.classList.contains('nav--enhanced'),
      menu_button_visible: !!menu && visible(menu),
      menu_button_expanded: !!menu && menu.getAttribute('aria-expanded') === 'true',
      menu_button_label: menu ? menu.textContent.trim() : null,
      primary_choices_total: topLevel.length,
      primary_choices_visible: visibleTop.length,
      primary_choices_visible_labels: visibleTop.map(node => node.textContent.trim().replace(/\s+/g, ' ')),
      destination_links_total: links.length,
      destination_links_visible: visibleLinks.length,
      visible_destination_labels: visibleLinks.map(link => link.textContent.trim().replace(/\s+/g, ' ')),
      search_visible: !!search && visible(search),
      search_top_px: searchBox ? Math.round(searchBox.top * 10) / 10 : null,
      search_above_navigation_list: listVisible && searchBox
        ? searchBox.bottom <= listBox.top + 1
        : null,
      search_menu_same_row: menuBox && searchBox && visible(menu) && visible(search)
        ? Math.abs(((menuBox.top + menuBox.bottom) / 2) - ((searchBox.top + searchBox.bottom) / 2)) <= 3
        : null,
      theme_controls_visible: !!document.querySelector('#theme-selector') && visible(document.querySelector('#theme-selector')),
      expanded_groups: expanded.length,
      expanded_group_labels: expanded.map(button => button.textContent.trim().replace(/\s+/g, ' ')),
      current_page_links: nav.querySelectorAll('a[aria-current="page"]').length,
      current_section_links: nav.querySelectorAll('a[aria-current="true"]').length,
      navigation_horizontal_overflow_px: document.documentElement.scrollWidth - window.innerWidth,
      expanded_submenu_overflow_px: submenuOffsets.length ? Math.max(...submenuOffsets) : 0,
    };
  });
}

async function expandNavigation(page) {
  if (!(await page.locator('.nav--enhanced').count())) {
    return { available: false, reason: 'starting state had no JavaScript disclosure controls' };
  }
  const menuButton = page.locator('.nav-menu-toggle:visible');
  if (await menuButton.count()) {
    await menuButton.first().click();
    await page.waitForTimeout(60);
  }
  const firstToggle = page.locator('.nav-toggle:visible').first();
  if (await firstToggle.count()) {
    await firstToggle.click();
    await page.waitForTimeout(60);
  }
  return { available: true, ...(await navigationSnapshot(page)) };
}

const browser = await chromium.launch();
const report = {
  schema_version: '1.0',
  generated_by: 'tests/usability.mjs',
  captured: CAPTURE_DATE,
  base_url: BASE,
  browser: {
    engine: 'Chromium',
    version: browser.version(),
  },
  assumptions: {
    device_scale_factor: 1,
    browser_zoom_percent: 100,
    color_scheme: 'light',
    javascript_enabled: true,
    touch: false,
    mobile_user_agent: false,
    viewport_heights_are_initial_window_innerHeight_not_page_height: true,
    server: 'local static file server; no network requests needed for these pages',
  },
  metric_definitions: {
    header_height_px: 'Bounding-box height of the first <header> (the masthead).',
    primary_navigation_items: 'All destination links inside nav[aria-label="Main navigation"].',
    navigation_wrapping: 'True when visible navigation links or controls occupy more than one visual row.',
    page_scroll_height_px: 'document.documentElement.scrollHeight after load.',
    preceding_main_height_px: 'Absolute top edge of main, including the draft notice and masthead before it.',
    primary_choices_visible: 'Visible top-level navigation choices excluding Search and the mobile Menu button; falls back to the old flat links for before measurements.',
    destination_links_visible: 'Destination links currently visible without opening a further disclosure.',
    destination_links_total: 'All destination links in the navigation, including descendants of closed groups.',
    search_above_navigation_list: 'True when the visible Search link ends above the visible navigation list; null when the list is closed.',
    search_menu_same_row: 'True when the Menu button and Search link share a vertical centre within 3 px; null when either is hidden.',
    major_sections: 'Number of h2 headings inside main; h1 is the page heading, not a section.',
    horizontal_overflow_px: 'document.documentElement.scrollWidth - window.innerWidth.',
    position_ratio: 'Top edge measured from the document top, divided by window.innerHeight.',
    within_initial_viewport: 'Top edge of the measured element is above the bottom of the initial viewport.',
    targets: 'Semantic roles and links were used for actions; stable section IDs were used for existing structural landmarks.',
  },
  viewports: VIEWPORTS,
  pages: {},
};

fs.mkdirSync(SCREENSHOT_DIR, { recursive: true });

for (const viewport of VIEWPORTS) {
  for (const pagePath of PAGES) {
    const context = await browser.newContext({
      viewport: { width: viewport.width, height: viewport.height },
      deviceScaleFactor: 1,
      colorScheme: 'light',
      isMobile: false,
      hasTouch: false,
    });
    const page = await context.newPage();
    const errors = [];
    page.on('pageerror', error => errors.push(`pageerror: ${error.message}`));
    page.on('requestfailed', request => errors.push(`requestfailed: ${request.url()} ${request.failure()?.errorText}`));
    await page.goto(`${BASE}/${pagePath}`, { waitUntil: 'load' });
    if (pagePath === 'software.html') {
      await page.waitForSelector('#software-filters:not([hidden])', { timeout: 5000 });
    }
    await page.evaluate(() => document.fonts.ready);
    await page.waitForTimeout(100);

    const general = await page.evaluate(() => {
      const main = document.querySelector('main');
      const header = document.querySelector('header');
      const nav = document.querySelector('nav[aria-label="Main navigation"]');
      const navLinks = nav ? Array.from(nav.querySelectorAll('a')) : [];
      const visible = element => {
        const style = getComputedStyle(element);
        const rect = element.getBoundingClientRect();
        return style.display !== 'none' && style.visibility !== 'hidden' && rect.width > 0 && rect.height > 0;
      };
      const visibleControls = nav ? Array.from(nav.querySelectorAll('a, button')).filter(visible) : [];
      const visibleTops = visibleControls
        .map(control => Math.round(control.getBoundingClientRect().top))
        .sort((a, b) => a - b);
      const navRowTops = [];
      for (const top of visibleTops) {
        if (!navRowTops.length || top - navRowTops[navRowTops.length - 1] > 12) navRowTops.push(top);
      }
      const headings2 = main ? Array.from(main.querySelectorAll('h2')) : [];
      return {
        header_height_px: header ? Math.round(header.getBoundingClientRect().height * 10) / 10 : null,
        primary_navigation_items: navLinks.length,
        primary_navigation_rows: navRowTops.length,
        navigation_wrapping: navRowTops.length > 1,
        preceding_main_height_px: main ? Math.round(main.getBoundingClientRect().top + window.scrollY) : null,
        page_scroll_height_px: document.documentElement.scrollHeight,
        viewport_page_heights: Number((document.documentElement.scrollHeight / window.innerHeight).toFixed(2)),
        major_sections: headings2.length,
        major_section_headings: headings2.map(heading => heading.textContent.trim().replace(/\s+/g, ' ')),
        horizontal_overflow_px: document.documentElement.scrollWidth - window.innerWidth,
        has_horizontal_overflow: document.documentElement.scrollWidth > window.innerWidth + 1,
      };
    });

    const targets = await taskTargets(page, pagePath, viewport.height);
    const navigationClosed = await navigationSnapshot(page);
    const entry = report.pages[pagePath] || { path: pagePath };
    entry[viewport.id] = {
      ...general,
      targets,
      navigation_closed: navigationClosed,
      errors,
    };
    report.pages[pagePath] = entry;

    if (
      ['index.html', 'adoption.html'].includes(pagePath) ||
      (pagePath === 'software.html' && viewport.id === 'mobile-390x844')
    ) {
      const screenshot = path.join(SCREENSHOT_DIR, `${pagePath.replace('.html', '')}-${viewport.id}.png`);
      await page.screenshot({ path: screenshot, fullPage: false });
    }
    entry[viewport.id].navigation_expanded = await expandNavigation(page);
    await context.close();
  }
}

await browser.close();
fs.mkdirSync(path.dirname(OUTPUT), { recursive: true });
fs.writeFileSync(OUTPUT, `${JSON.stringify(report, null, 2)}\n`);

console.log(`Wrote ${path.relative(ROOT, OUTPUT)}`);
for (const pagePath of PAGES) {
  const desktop = report.pages[pagePath]['desktop-1366x768'];
  const mobile = report.pages[pagePath]['mobile-390x844'];
  console.log(`${pagePath}: desktop header ${desktop.header_height_px}px, mobile header ${mobile.header_height_px}px, overflow ${desktop.horizontal_overflow_px}/${mobile.horizontal_overflow_px}px`);
}
