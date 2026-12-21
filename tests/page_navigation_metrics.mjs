// Repeatable local measurements for the Phase 1D.1 Adoption page-navigation pilot.
// This is a layout and discoverability diagnostic, not user research or a WCAG test.
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const BASE = (process.env.BASE_URL || 'http://127.0.0.1:8137').replace(/\/$/, '');
const OUT = process.env.PAGE_NAVIGATION_METRICS_JSON
  ? path.resolve(process.env.PAGE_NAVIGATION_METRICS_JSON)
  : path.join(ROOT, 'tests/results/page-navigation-metrics.json');
const CAPTURE_DATE = process.env.BASELINE_DATE || new Date().toISOString().slice(0, 10);
const SOURCE_COMMIT = process.env.SOURCE_COMMIT || null;

const VIEWPORTS = [
  { id: 'desktop-1366x768', label: 'Desktop 1366 × 768', width: 1366, height: 768 },
  { id: 'laptop-1363x936', label: 'Laptop 1363 × 936', width: 1363, height: 936 },
  { id: 'tablet-768x1024', label: 'Tablet 768 × 1024', width: 768, height: 1024 },
  { id: 'mobile-390x844', label: 'Mobile 390 × 844', width: 390, height: 844 },
  { id: 'reflow-320x800', label: 'Reflow 320 × 800', width: 320, height: 800 },
];

const browser = await chromium.launch();
const report = {
  schema_version: '1.0',
  generated_by: 'tests/page_navigation_metrics.mjs',
  captured: CAPTURE_DATE,
  source_commit: SOURCE_COMMIT,
  base_url: BASE,
  browser: { engine: 'Chromium', version: browser.version() },
  assumptions: {
    device_scale_factor: 1,
    browser_zoom_percent: 100,
    color_scheme: 'light',
    javascript_enabled: true,
    touch: false,
    mobile_user_agent: false,
    viewport_heights_are_initial_window_innerHeight_not_page_height: true,
  },
  definitions: {
    header_height_px: 'Bounding-box height of the site masthead.',
    main_start_px: 'Absolute document top edge of <main>, including the draft notice and masthead.',
    page_heading: 'The Adoption h1 bounding box.',
    page_contents_top_px: 'Absolute document top edge of the local On this page navigation; null before the pilot.',
    first_primary_shortcut: 'First visible task shortcut in the page navigation, or first legacy shortcut action before the pilot.',
    immediately_visible_navigation_choices: 'Visible task-shortcut links before opening any disclosure: legacy actions before, primary page-contents links after. Closed details links are not counted.',
    page_contents_expanded: 'After activating the native details summary: navigation height and the number of visible link choices.',
    direct_arrival: 'After navigating to adoption.html#adoption-entry; viewport-relative positions show what the existing home-page link reaches.',
  },
  viewports: VIEWPORTS,
  page_weight: null,
  results: {},
};

async function servedBytes(relativePath) {
  const response = await fetch(`${BASE}/${relativePath}`);
  if (!response.ok) throw new Error(`Could not measure ${relativePath}: HTTP ${response.status}`);
  return (await response.arrayBuffer()).byteLength;
}

report.page_weight = {
  adoption_html_bytes: await servedBytes('adoption.html'),
  site_css_bytes: await servedBytes('assets/site.css'),
  navigation_js_bytes: await servedBytes('assets/navigation.js'),
};

function rounded(value) {
  return Math.round(value * 10) / 10;
}

async function waitForScrollSettled(page) {
  await page.evaluate(() => new Promise(resolve => {
    let last = -1;
    let stable = 0;
    const started = performance.now();
    function tick() {
      const current = window.scrollY;
      stable = current === last ? stable + 1 : 0;
      last = current;
      if (stable >= 8 || performance.now() - started > 5000) resolve();
      else requestAnimationFrame(tick);
    }
    requestAnimationFrame(tick);
  }));
}

async function snapshot(page) {
  return page.evaluate(() => {
    const round = value => Math.round(value * 10) / 10;
    const visible = element => {
      if (!element) return false;
      const style = getComputedStyle(element);
      const rect = element.getBoundingClientRect();
      return style.display !== 'none' && style.visibility !== 'hidden' && rect.width > 0 && rect.height > 0;
    };
    const measure = element => {
      if (!element) return null;
      const rect = element.getBoundingClientRect();
      const top = rect.top + window.scrollY;
      return {
        top_px: round(top),
        bottom_px: round(rect.bottom + window.scrollY),
        height_px: round(rect.height),
        top_viewport_px: round(rect.top),
        top_viewport_heights: Number((top / window.innerHeight).toFixed(2)),
      };
    };
    const contentNav = document.querySelector('nav.page-contents');
    const primary = contentNav
      ? [...contentNav.querySelectorAll('.page-contents-primary a')]
      : [...document.querySelectorAll('#adoption-entry .actions a')];
    const visiblePrimary = primary.filter(visible);
    const details = contentNav?.querySelector('.page-contents-details') || null;
    const header = document.querySelector('header');
    const main = document.querySelector('main');
    const h1 = document.querySelector('h1');
    const entry = document.getElementById('adoption-entry');
    return {
      header_height_px: header ? round(header.getBoundingClientRect().height) : null,
      main_start_px: main ? round(main.getBoundingClientRect().top + window.scrollY) : null,
      page_heading: measure(h1),
      adoption_entry: measure(entry),
      page_contents: measure(contentNav),
      page_contents_details: details ? {
        open: details.open,
        summary: details.querySelector('summary')?.textContent.trim() || null,
      } : null,
      complete_contents_links: contentNav?.querySelectorAll('.page-contents-all a').length || 0,
      topic_links: contentNav?.querySelectorAll('.page-contents-topics a').length || 0,
      visible_task_choices: visiblePrimary.map(link => link.textContent.trim()),
      immediately_visible_navigation_choices: visiblePrimary.length,
      first_primary_shortcut: measure(visiblePrimary[0]),
      first_primary_shortcut_fully_within_initial_viewport: !!visiblePrimary[0] && (() => {
        const rect = visiblePrimary[0].getBoundingClientRect();
        return rect.top >= 0 && rect.bottom <= window.innerHeight;
      })(),
      horizontal_overflow_px: document.documentElement.scrollWidth - window.innerWidth,
      document_scroll_height_px: document.documentElement.scrollHeight,
      viewport_page_heights: Number((document.documentElement.scrollHeight / window.innerHeight).toFixed(2)),
      script_sources: [...document.scripts].map(script => script.getAttribute('src')).filter(Boolean),
      stylesheet_count: document.querySelectorAll('link[rel="stylesheet"]').length,
    };
  });
}

for (const viewport of VIEWPORTS) {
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
  await page.goto(`${BASE}/adoption.html`, { waitUntil: 'load' });
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(100);
  const closed = await snapshot(page);

  let expanded = null;
  if (closed.page_contents_details) {
    await page.locator('.page-contents-details > summary').click();
    await page.waitForTimeout(80);
    const nav = await snapshot(page);
    expanded = {
      details_open: nav.page_contents_details?.open,
      page_contents: nav.page_contents,
      visible_link_choices: await page.locator('nav.page-contents a:visible').count(),
      horizontal_overflow_px: nav.horizontal_overflow_px,
    };
  }

  const directPage = await context.newPage();
  await directPage.goto(`${BASE}/adoption.html#adoption-entry`, { waitUntil: 'load' });
  await directPage.evaluate(() => document.fonts.ready);
  await directPage.waitForTimeout(80);
  await waitForScrollSettled(directPage);
  const direct = await directPage.evaluate(() => {
    const round = value => Math.round(value * 10) / 10;
    const nav = document.querySelector('nav.page-contents');
    const primary = nav
      ? [...nav.querySelectorAll('.page-contents-primary a')]
      : [...document.querySelectorAll('#adoption-entry .actions a')];
    const first = primary[0] || null;
    const navRect = nav?.getBoundingClientRect() || null;
    const firstRect = first?.getBoundingClientRect() || null;
    return {
      scroll_y: Math.round(window.scrollY),
      target_top_viewport_px: round(document.getElementById('adoption-entry').getBoundingClientRect().top),
      page_contents_top_viewport_px: navRect ? round(navRect.top) : null,
      first_shortcut_viewport_px: firstRect ? {
        top: round(firstRect.top),
        bottom: round(firstRect.bottom),
        fully_within_viewport: firstRect.top >= 0 && firstRect.bottom <= window.innerHeight,
      } : null,
    };
  });
  await directPage.close();

  report.results[viewport.id] = { ...closed, page_contents_expanded: expanded, direct_arrival: direct, errors };
  await context.close();
}

await browser.close();
fs.mkdirSync(path.dirname(OUT), { recursive: true });
fs.writeFileSync(OUT, `${JSON.stringify(report, null, 2)}\n`);
console.log(`Wrote ${path.relative(ROOT, OUT)}`);
for (const viewport of VIEWPORTS) {
  const result = report.results[viewport.id];
  const first = result.first_primary_shortcut;
  console.log(
    `${viewport.id}: page contents top ${result.page_contents?.top_px ?? 'n/a'}px; ` +
    `visible task choices ${result.immediately_visible_navigation_choices}; ` +
    `first shortcut ${first?.top_px ?? 'n/a'}px, fully within ${result.first_primary_shortcut_fully_within_initial_viewport}; ` +
    `expanded height ${result.page_contents_expanded?.page_contents?.height_px ?? 'n/a'}px`,
  );
}
