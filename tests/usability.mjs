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
    const actions = await page.locator('#adoption-entry .actions a').all();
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
    primary_navigation_items: 'Links inside nav[aria-label="Main navigation"].',
    navigation_wrapping: 'True when primary-nav links occupy more than one visual row.',
    page_scroll_height_px: 'document.documentElement.scrollHeight after load.',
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
      const navRowTops = [...new Set(navLinks.map(link => Math.round(link.getBoundingClientRect().top)))];
      const headings2 = main ? Array.from(main.querySelectorAll('h2')) : [];
      return {
        header_height_px: header ? Math.round(header.getBoundingClientRect().height * 10) / 10 : null,
        primary_navigation_items: navLinks.length,
        primary_navigation_rows: navRowTops.length,
        navigation_wrapping: navRowTops.length > 1,
        page_scroll_height_px: document.documentElement.scrollHeight,
        viewport_page_heights: Number((document.documentElement.scrollHeight / window.innerHeight).toFixed(2)),
        major_sections: headings2.length,
        major_section_headings: headings2.map(heading => heading.textContent.trim().replace(/\s+/g, ' ')),
        horizontal_overflow_px: document.documentElement.scrollWidth - window.innerWidth,
        has_horizontal_overflow: document.documentElement.scrollWidth > window.innerWidth + 1,
      };
    });

    const targets = await taskTargets(page, pagePath, viewport.height);
    const entry = report.pages[pagePath] || { path: pagePath };
    entry[viewport.id] = {
      ...general,
      targets,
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
