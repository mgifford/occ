// Capture representative navigation screenshots from a served copy of the site.
// Set NAV_CAPTURE_STATE=before for the old flat header and =after for Phase 1C.
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';

const BASE = (process.env.BASE_URL || 'http://127.0.0.1:8137').replace(/\/$/, '');
const STATE = process.env.NAV_CAPTURE_STATE || 'after';
const OUT = process.env.NAVIGATION_SCREENSHOT_DIR;
if (!OUT) throw new Error('NAVIGATION_SCREENSHOT_DIR is required');
fs.mkdirSync(OUT, { recursive: true });

const browser = await chromium.launch();
const records = [];

async function capture(name, url, viewport, setup) {
  const context = await browser.newContext({ viewport, colorScheme: 'light' });
  const page = await context.newPage();
  await page.goto(`${BASE}/${url}`, { waitUntil: 'load' });
  await page.waitForTimeout(120);
  if (setup) await setup(page);
  await page.waitForTimeout(100);
  const file = path.join(OUT, `${name}.png`);
  await page.screenshot({ path: file, fullPage: false });
  records.push({
    file: `${name}.png`,
    url,
    viewport: `${viewport.width}x${viewport.height}`,
    state: STATE,
  });
  await context.close();
}

const after = STATE === 'after';
const desktop = { width: 1366, height: 768 };
const tablet = { width: 768, height: 1024 };
const mobile = { width: 390, height: 844 };

await capture('desktop-closed', 'index.html', desktop);
await capture('tablet-closed', 'index.html', tablet);
await capture('mobile-closed', 'index.html', mobile);
await capture('journey-current-section', 'journeys/community-clinic.html', mobile,
  async page => {
    if (!after) return;
    await page.locator('.nav-menu-toggle').click();
    await page.locator('.nav-group--current .nav-toggle').click();
  });

if (after) {
  await capture('desktop-group-open', 'index.html', desktop, async page => {
    await page.locator('.nav-toggle').first().click();
  });
  await capture('tablet-group-open', 'index.html', tablet, async page => {
    await page.locator('.nav-menu-toggle').click();
    await page.locator('.nav-toggle').first().click();
  });
  await capture('mobile-open', 'index.html', mobile, async page => {
    await page.locator('.nav-menu-toggle').click();
  });
  await capture('mobile-group-open', 'index.html', mobile, async page => {
    await page.locator('.nav-menu-toggle').click();
    await page.locator('.nav-toggle').first().click();
  });
  await capture('desktop-dark-group-open', 'index.html', desktop, async page => {
    await page.emulateMedia({ colorScheme: 'dark' });
    await page.reload({ waitUntil: 'load' });
    await page.locator('.nav-toggle').first().click();
  });
  await capture('mobile-forced-colours-group-open', 'index.html', mobile, async page => {
    await page.emulateMedia({ forcedColors: 'active' });
    await page.reload({ waitUntil: 'load' });
    await page.locator('.nav-menu-toggle').click();
    await page.locator('.nav-toggle').first().click();
  });
} else {
  await capture('desktop-dark', 'index.html', desktop, async page => {
    await page.emulateMedia({ colorScheme: 'dark' });
    await page.reload({ waitUntil: 'load' });
  });
  await capture('mobile-forced-colours', 'index.html', mobile, async page => {
    await page.emulateMedia({ forcedColors: 'active' });
    await page.reload({ waitUntil: 'load' });
  });
}

await browser.close();
fs.writeFileSync(path.join(OUT, 'manifest.json'), `${JSON.stringify({ state: STATE, records }, null, 2)}\n`);
console.log(`Captured ${records.length} ${STATE} navigation screenshots in ${path.relative(process.cwd(), OUT)}`);
