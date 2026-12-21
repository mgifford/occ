// Repeatable expert walkthroughs for the Phase 1D.1 Adoption page-navigation pilot.
// These are desk checks with a browser, not representative-user research.
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const BASE = (process.env.BASE_URL || 'http://127.0.0.1:8137').replace(/\/$/, '');
const OUT = process.env.PAGE_NAVIGATION_WALKTHROUGH_JSON
  ? path.resolve(process.env.PAGE_NAVIGATION_WALKTHROUGH_JSON)
  : path.join(ROOT, 'tests/results/page-navigation-walkthrough.json');

const TASKS = [
  { id: 'T01', question: 'Hospital retaining its existing EHR wants a starting point', target: 'starting-points', link: 'Find a starting point', via: 'primary', query: 'hospital retain existing EHR' },
  { id: 'T02', question: 'Institution wants a practical four-step pathway', target: 'first-step-pathway', link: 'Follow the four-step pathway', via: 'primary', query: 'four step pathway' },
  { id: 'T03', question: 'Technical leader wants to replace a legacy component incrementally', target: 'strangler-fig-overview', link: 'Explore the Strangler Fig approach', via: 'details', query: 'Strangler Fig' },
  { id: 'T04', question: 'Data team wants to improve infrastructure before replacing applications', target: 'data-first', link: 'Explore data-first modernization', via: 'details', query: 'data-first modernization' },
  { id: 'T05', question: 'Regional health authority wants to evaluate readiness', target: 'migration-readiness', link: 'Assess institutional readiness', via: 'details', query: 'migration readiness' },
  { id: 'T06', question: 'Indigenous health organization wants authorization and governance guidance', target: 'authorization-readiness', link: 'Institutional readiness for patient-centred authorization', via: 'all', query: 'patient-centred authorization' },
  { id: 'T07', question: 'Procurement officer wants acquisition packages', target: 'modular-acquisition-packages', link: 'Plan procurement', via: 'details', query: 'modular acquisition packages' },
  { id: 'T08', question: 'Implementation team wants to understand migration patterns', target: 'pattern-library', link: 'Transition pattern library', via: 'all', query: 'transition pattern library' },
  { id: 'T09', question: 'Clinical leader wants to understand patient experience evidence', target: 'require-patient-experience-evidence', link: 'Require patient experience evidence', via: 'all', query: 'patient experience evidence' },
  { id: 'T10', question: 'Supplier manager wants stewardship evidence', target: 'supplier-stewardship-require-continuing-evidence', link: 'Supplier stewardship: require continuing evidence', via: 'all', query: 'supplier stewardship continuing evidence' },
];

const QA = {
  T01: { label_accurate: true, wrong_turns: 'none; the primary shortcut is visible without opening details' },
  T02: { label_accurate: true, wrong_turns: 'none; the primary shortcut is visible without opening details' },
  T03: { label_accurate: true, wrong_turns: 'none; the secondary shortcut is inside the native details' },
  T04: { label_accurate: true, wrong_turns: 'none; the secondary shortcut is inside the native details' },
  T05: { label_accurate: true, wrong_turns: 'none; “Assess institutional readiness” leads to migration readiness, not authorization readiness' },
  T06: { label_accurate: true, wrong_turns: 'possible: the visible “Assess institutional readiness” shortcut leads to migration-readiness; the accurate authorization link is in All sections' },
  T07: { label_accurate: true, wrong_turns: 'possible: procurement has three headings; the visible Plan procurement link leads to modular acquisition packages' },
  T08: { label_accurate: true, wrong_turns: 'none; the complete-list label matches the destination heading' },
  T09: { label_accurate: true, wrong_turns: 'none; the complete-list label matches the destination heading' },
  T10: { label_accurate: true, wrong_turns: 'none; the complete-list label matches the destination heading' },
};

async function settle(page) {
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

async function inView(page, id) {
  return page.evaluate(target => {
    const rect = document.getElementById(target).getBoundingClientRect();
    return rect.top < window.innerHeight && rect.bottom > 0;
  }, id);
}

async function waitForTarget(page, id) {
  try {
    await page.waitForFunction(target => {
      const rect = document.getElementById(target).getBoundingClientRect();
      return rect.top < window.innerHeight && rect.bottom > 0;
    }, id, { timeout: 5000 });
    await settle(page);
    return true;
  } catch {
    return false;
  }
}

const browser = await chromium.launch();
const report = {
  schema_version: '1.0',
  generated: new Date().toISOString(),
  purpose: 'Expert desktop browser walkthroughs for Phase 1D.1. Not representative-user research or a comprehension study.',
  browser: { engine: 'Chromium', version: browser.version() },
  base: BASE,
  viewport: '1366x768',
  tasks: [],
};

for (const task of TASKS) {
  const context = await browser.newContext({ viewport: { width: 1366, height: 768 }, colorScheme: 'light' });
  const page = await context.newPage();
  const record = { ...task };

  // Direct arrival at the homepage target.
  await page.goto(`${BASE}/adoption.html#adoption-entry`, { waitUntil: 'load' });
  await page.evaluate(() => document.fonts.ready);
  await settle(page);
  let directSteps = 0;
  if (task.via !== 'primary') {
    await page.locator('.page-contents-details > summary').click();
    directSteps += 1;
  }
  const link = page.getByRole('link', { name: task.link, exact: true });
  const count = await link.count();
  if (count !== 1) throw new Error(`${task.id}: expected one link labelled ${task.link}, found ${count}`);
  await link.click();
  directSteps += 1;
  await page.waitForFunction(target => location.hash === `#${target}`, task.target);
  const directReached = await waitForTarget(page, task.target);
  record.from_direct = {
    route: ['adoption.html#adoption-entry', ...(task.via === 'primary' ? [] : ['open More topics and all sections']), task.link],
    activations: directSteps,
    reached_expected_section: directReached,
    fragment: new URL(page.url()).hash,
  };

  // Starting from the home-page primary call to action.
  await page.goto(`${BASE}/index.html`, { waitUntil: 'load' });
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(80);
  await page.locator('main a[href="adoption.html#adoption-entry"]').first().click();
  await page.waitForURL(/adoption\.html#adoption-entry$/);
  await settle(page);
  let homeSteps = 1;
  if (task.via !== 'primary') {
    await page.locator('.page-contents-details > summary').click();
    homeSteps += 1;
  }
  await page.getByRole('link', { name: task.link, exact: true }).click();
  homeSteps += 1;
  await page.waitForFunction(target => location.hash === `#${target}`, task.target);
  const homeReached = await waitForTarget(page, task.target);
  record.from_home = {
    route: ['Home → Find your institution\'s starting point', ...(task.via === 'primary' ? [] : ['open More topics and all sections']), task.link],
    activations: homeSteps,
    reached_expected_section: homeReached,
    fragment: new URL(page.url()).hash,
  };
  record.without_search = directReached && homeReached;
  record.search_route = { query: task.query };

  // Search is not required for the task; check it can still surface the page.
  await page.goto(`${BASE}/search.html`, { waitUntil: 'load' });
  await page.fill('#site-query', task.query);
  await page.click('.search-form button[type=submit]');
  await page.waitForFunction(() => {
    const text = document.querySelector('#search-status')?.textContent || '';
    return text && !text.startsWith('Enter a query') && !text.startsWith('Searching');
  }, null, { timeout: 15000 });
  const searchResults = await page.locator('#page-results-list > li h3 a').evaluateAll(
    anchors => anchors.map(anchor => new URL(anchor.href).pathname.replace(/^\/occ/, '').replace(/^\//, '') || 'index.html'),
  );
  record.search_route.adoption_in_results = searchResults.includes('adoption.html');
  record.search_route.page_results = searchResults;
  record.search_route.expected_content_available = record.search_route.adoption_in_results;
  record.label_accurate = QA[task.id].label_accurate;
  record.wrong_turns = QA[task.id].wrong_turns;
  report.tasks.push(record);
  await context.close();
}

await browser.close();
report.score = {
  tasks_reached_from_home: report.tasks.filter(task => task.from_home.reached_expected_section).length,
  tasks_reached_from_direct_arrival: report.tasks.filter(task => task.from_direct.reached_expected_section).length,
  tasks_completable_without_search: report.tasks.filter(task => task.without_search).length,
  tasks_with_adoption_in_search_results: report.tasks.filter(task => task.search_route.adoption_in_results).length,
  total: report.tasks.length,
};
fs.mkdirSync(path.dirname(OUT), { recursive: true });
fs.writeFileSync(OUT, `${JSON.stringify(report, null, 2)}\n`);
console.log(`Wrote ${path.relative(ROOT, OUT)}; ${JSON.stringify(report.score)}`);
