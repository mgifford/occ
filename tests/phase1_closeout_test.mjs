// Regression check for the Phase 1A/1B first-step pathway numbering.
// The shared .steps component must number only direct <li> children; the
// candidate questions inside each step must remain ordinary nested bullets.
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';

const BASE = (process.env.BASE_URL || 'http://127.0.0.1:8137').replace(/\/$/, '');
const CAPTURE_DIR = process.env.NUMBERING_SCREENSHOT_DIR || '';
const JSON_OUT = process.env.NUMBERING_JSON || '';

const cases = [
  { id: 'desktop-light', viewport: { width: 1366, height: 768 }, colorScheme: 'light', forcedColors: 'none' },
  { id: 'mobile-light', viewport: { width: 390, height: 844 }, colorScheme: 'light', forcedColors: 'none' },
  { id: 'desktop-dark', viewport: { width: 1366, height: 768 }, colorScheme: 'dark', forcedColors: 'none' },
  { id: 'mobile-forced-colors', viewport: { width: 390, height: 844 }, colorScheme: 'light', forcedColors: 'active' },
];

if (CAPTURE_DIR) fs.mkdirSync(CAPTURE_DIR, { recursive: true });

const browser = await chromium.launch();
const browserVersion = browser.version();
const results = [];
let failures = 0;

for (const entry of cases) {
  const context = await browser.newContext({
    viewport: entry.viewport,
    colorScheme: entry.colorScheme,
    forcedColors: entry.forcedColors,
  });
  const page = await context.newPage();
  const errors = [];
  page.on('pageerror', error => errors.push(`pageerror: ${error.message}`));
  await page.goto(`${BASE}/adoption.html#first-step-pathway`, { waitUntil: 'load' });
  await page.waitForTimeout(100);

  const data = await page.evaluate(() => {
    const root = document.querySelector('#first-step-pathway ol.steps');
    if (!root) return { rootFound: false };
    const top = [...root.children].filter(node => node.tagName === 'LI');
    const nested = [...root.querySelectorAll('li')].filter(node => node.parentElement !== root);
    const details = node => {
      const before = getComputedStyle(node, '::before');
      return {
        text: (node.querySelector('strong')?.textContent || node.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 100),
        counterIncrement: getComputedStyle(node).counterIncrement,
        beforeContent: before.content,
        paddingLeft: getComputedStyle(node).paddingLeft,
        background: getComputedStyle(node).backgroundColor,
      };
    };
    return {
      rootFound: true,
      media: {
        colorSchemeDark: matchMedia('(prefers-color-scheme: dark)').matches,
        forcedColors: matchMedia('(forced-colors: active)').matches,
      },
      rootListStyle: getComputedStyle(root).listStyleType,
      topCount: top.length,
      nestedCount: nested.length,
      top: top.map(details),
      nested: nested.map(details),
      nestedLists: [...root.querySelectorAll('ul')].map(node => getComputedStyle(node).listStyleType),
    };
  });

  const problems = [];
  if (!data.rootFound) {
    problems.push('first-step-pathway ordered list was not found');
  } else {
    if (data.topCount !== 4) problems.push(`expected 4 top-level steps, got ${data.topCount}`);
    if (data.nestedCount === 0) problems.push('expected nested candidate questions');
    for (const [index, step] of data.top.entries()) {
      if (step.counterIncrement !== 'step 1') {
        problems.push(`top-level step ${index + 1} does not increment the step counter: ${step.counterIncrement}`);
      }
      if (step.beforeContent === 'none') {
        problems.push(`top-level step ${index + 1} has no rendered number`);
      }
      if (/\bstep\s*\d+/i.test(step.text)) {
        problems.push(`top-level step ${index + 1} duplicates its number in text: ${step.text}`);
      }
    }
    for (const [index, item] of data.nested.entries()) {
      if (item.counterIncrement !== 'none') {
        problems.push(`nested question ${index + 1} still increments the step counter: ${item.counterIncrement}`);
      }
      if (item.beforeContent !== 'none') {
        problems.push(`nested question ${index + 1} still has a ::before marker: ${item.beforeContent}`);
      }
      if (item.paddingLeft !== '0px') {
        problems.push(`nested question ${index + 1} still has step-card padding: ${item.paddingLeft}`);
      }
    }
    if (data.nestedLists.some(value => value === 'none')) {
      problems.push('a nested candidate list lost its ordinary list marker');
    }
  }
  if (errors.length) problems.push(...errors);

  if (CAPTURE_DIR) {
    const shot = path.join(CAPTURE_DIR, `first-step-pathway-${entry.id}.png`);
    await page.locator('#first-step-pathway').screenshot({ path: shot });
  }
  results.push({ ...entry, problems, data });
  failures += problems.length;
  await context.close();
}

await browser.close();
const report = {
  schema_version: '1.0',
  purpose: 'Detect descendant .steps li counters and duplicated authored labels on the four-step pathway.',
  browser: `Chromium ${browserVersion}`,
  base: BASE,
  cases: results,
  failures,
};
if (JSON_OUT) fs.writeFileSync(JSON_OUT, `${JSON.stringify(report, null, 2)}\n`);
for (const result of results) {
  console.log(`${result.problems.length ? 'FAIL' : 'ok'} ${result.id}${result.problems.length ? `: ${result.problems[0]}` : ''}`);
}
if (failures) {
  for (const result of results) for (const problem of result.problems) console.error(`${result.id}: ${problem}`);
  process.exitCode = 1;
} else {
  console.log(`Numbering regression passed in ${results.length} presentation contexts.`);
}
