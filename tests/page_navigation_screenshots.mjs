// Capture matched before/after screenshots for the Phase 1D.1 Adoption pilot.
// Set PAGE_NAVIGATION_CAPTURE_STATE=before|after and
// PAGE_NAVIGATION_SCREENSHOT_DIR to an output directory.
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';

const BASE = (process.env.BASE_URL || 'http://127.0.0.1:8137').replace(/\/$/, '');
const STATE = process.env.PAGE_NAVIGATION_CAPTURE_STATE || 'after';
const OUT = process.env.PAGE_NAVIGATION_SCREENSHOT_DIR;
if (!OUT) throw new Error('PAGE_NAVIGATION_SCREENSHOT_DIR is required');
fs.mkdirSync(OUT, { recursive: true });

const VIEWPORTS = [
  { id: 'desktop-1366x768', width: 1366, height: 768 },
  { id: 'laptop-1363x936', width: 1363, height: 936 },
  { id: 'tablet-768x1024', width: 768, height: 1024 },
  { id: 'mobile-390x844', width: 390, height: 844 },
  { id: 'reflow-320x800', width: 320, height: 800 },
];

const browser = await chromium.launch();
const records = [];
const after = STATE === 'after';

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

async function capture(name, viewport, { url = 'adoption.html', state = 'default', setup } = {}) {
  const context = await browser.newContext({ viewport, colorScheme: 'light' });
  const page = await context.newPage();
  await page.goto(`${BASE}/${url}`, { waitUntil: 'load' });
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(100);
  if (setup) await setup(page);
  await page.waitForTimeout(100);
  await waitForScrollSettled(page);
  const file = `${name}.png`;
  await page.screenshot({ path: path.join(OUT, file), fullPage: false });
  records.push({
    file,
    url,
    viewport: `${viewport.width}x${viewport.height}`,
    viewport_width: viewport.width,
    viewport_height: viewport.height,
    state,
  });
  await context.close();
}

for (const viewport of VIEWPORTS) {
  await capture(`${viewport.id}-entry`, viewport, { state: 'entry-collapsed' });
}
for (const viewport of [
  { id: 'desktop-1366x768', width: 1366, height: 768 },
  { id: 'mobile-390x844', width: 390, height: 844 },
]) {
  await capture(`${viewport.id}-collapsed`, viewport, {
    state: 'shortcut-navigation-collapsed',
    async setup(page) {
      await page.locator(after ? 'nav.page-contents' : '#adoption-entry .actions').first().scrollIntoViewIfNeeded();
    },
  });
}
await capture('desktop-1366x768-deep-link', { width: 1366, height: 768 }, {
  url: 'adoption.html#require-patient-experience-evidence',
  state: 'deep-link-direct-arrival',
});
await capture('mobile-390x844-deep-link', { width: 390, height: 844 }, {
  url: 'adoption.html#require-patient-experience-evidence',
  state: 'deep-link-direct-arrival',
});
await capture('desktop-1366x768-dark', { width: 1366, height: 768 }, {
  state: 'dark-entry-collapsed',
  async setup(page) {
    await page.emulateMedia({ colorScheme: 'dark' });
    await page.reload({ waitUntil: 'load' });
  },
});
await capture('mobile-390x844-forced-colours', { width: 390, height: 844 }, {
  state: 'forced-colours-entry-collapsed',
  async setup(page) {
    await page.emulateMedia({ forcedColors: 'active' });
    await page.reload({ waitUntil: 'load' });
  },
});

if (after) {
  for (const viewport of [
    { id: 'desktop-1366x768', width: 1366, height: 768 },
    { id: 'mobile-390x844', width: 390, height: 844 },
    { id: 'reflow-320x800', width: 320, height: 800 },
  ]) {
    await capture(`${viewport.id}-expanded`, viewport, {
      state: 'page-contents-expanded',
      async setup(page) {
        await page.locator('.page-contents-details > summary').click();
      },
    });
  }
  await capture('desktop-1366x768-dark-expanded', { width: 1366, height: 768 }, {
    state: 'dark-page-contents-expanded',
    async setup(page) {
      await page.emulateMedia({ colorScheme: 'dark' });
      await page.reload({ waitUntil: 'load' });
      await page.locator('.page-contents-details > summary').click();
    },
  });
  await capture('mobile-390x844-forced-colours-expanded', { width: 390, height: 844 }, {
    state: 'forced-colours-page-contents-expanded',
    async setup(page) {
      await page.emulateMedia({ forcedColors: 'active' });
      await page.reload({ waitUntil: 'load' });
      await page.locator('.page-contents-details > summary').click();
    },
  });
}

const manifest = {
  schema_version: '1.0',
  state: STATE,
  captured: process.env.BASELINE_DATE || new Date().toISOString().slice(0, 10),
  source_commit: process.env.SOURCE_COMMIT || null,
  browser: { engine: 'Chromium', version: browser.version() },
  viewports: VIEWPORTS,
  records,
};
await browser.close();
fs.writeFileSync(path.join(OUT, 'manifest.json'), `${JSON.stringify(manifest, null, 2)}\n`);
console.log(`Captured ${records.length} ${STATE} page-navigation screenshots in ${path.relative(process.cwd(), OUT)}`);
