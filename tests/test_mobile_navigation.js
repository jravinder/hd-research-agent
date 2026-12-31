// PLAYWRIGHT_MODULE=/path/to/playwright node tests/test_mobile_navigation.js
// Optional: NAV_STATIC_ROOT=public (packaged assets), BASE_URL=https://host/ (live smoke).
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const root = path.resolve(__dirname, '..', process.env.NAV_STATIC_ROOT || '.');
const baseURL = process.env.BASE_URL;
const contentTypes = {'.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css',
  '.json': 'application/json', '.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg'};

async function assertSharedScript(page, loaded) {
  const scripts = await page.locator('script[src]').evaluateAll(nodes => nodes
    .filter(node => new URL(node.src).pathname.endsWith('/shared.js')).length);
  assert.equal(scripts, 1, 'actual page must declare exactly one shared.js script');
  assert.equal(loaded, true, 'actual page must successfully load shared.js');
  assert.equal(await page.evaluate(() => typeof window.HDPersona?.get), 'function',
    'shared.js must execute, not merely appear in markup');
}

async function main() {
  const browser = await chromium.launch({headless: true});
  let failures = 0;
  try {
    if (!baseURL) {
      const page = await browser.newPage();
      try {
        const html = fs.readFileSync(path.join(root, 'index.html'), 'utf8');
        await page.route('**/*', request => request.request().resourceType() === 'document'
          ? request.fulfill({contentType: 'text/html', body: html}) : request.abort());
        await page.goto('https://hd.test/index.html');
        // Negative control: remove only the script declaration from a real page.
        // This must fail even if its markup or other scripts happen to provide a menu.
        await page.locator('script[src]').evaluateAll(nodes => nodes.forEach(node => {
          if (new URL(node.src).pathname.endsWith('/shared.js')) node.remove();
        }));
        await assert.rejects(() => assertSharedScript(page, false), /actual page must declare exactly one shared.js script/);
        console.log('PASS missing shared.js negative control: loading guard rejects page');
      } finally { await page.close(); }
    }
    for (const route of ['index.html', 'research.html']) {
      for (const check of ['state', 'selection', 'escape', 'controls', 'anchor']) {
        const page = await browser.newPage({viewport: {width: 375, height: 800}});
        page.setDefaultTimeout(5000);
        try {
          let sharedLoaded = false;
          page.on('response', response => {
            if (new URL(response.url()).pathname.endsWith('/shared.js') && response.ok()) sharedLoaded = true;
          });
          if (!baseURL) await page.route('**/*', async request => {
            const url = new URL(request.request().url());
            if (url.origin !== 'https://hd.test') {
              // Keep real Tailwind/fonts for full-page layout; block analytics and APIs.
              if (['cdn.tailwindcss.com', 'fonts.googleapis.com', 'fonts.gstatic.com'].includes(url.hostname)) {
                return request.continue();
              }
              return request.abort();
            }
            const file = path.resolve(root, '.' + decodeURIComponent(url.pathname));
            if (!file.startsWith(root + path.sep)) return request.fulfill({status: 403, body: ''});
            try {
              return await request.fulfill({contentType: contentTypes[path.extname(file)] || 'application/octet-stream',
                body: await fs.promises.readFile(file)});
            } catch (_) { return request.fulfill({status: 404, body: 'Not found'}); }
          });
          await page.goto(new URL(route, baseURL || 'https://hd.test/').href);
          await assertSharedScript(page, sharedLoaded);
          const menu = page.locator('#mobile-nav');
          const toggle = page.locator('nav button').first();
          if (check === 'state') {
            assert.equal(await toggle.getAttribute('aria-expanded'), 'false');
            assert.equal(await toggle.getAttribute('aria-controls'), 'mobile-nav');
            await toggle.click();
            assert.equal(await toggle.getAttribute('aria-expanded'), 'true');
            assert.equal(await toggle.getAttribute('aria-label'), 'Close menu');
            assert.equal(await menu.isVisible(), true);
            await toggle.click();
            assert.equal(await toggle.getAttribute('aria-label'), 'Open menu');
            assert.equal(await menu.isVisible(), false);
          } else if (check === 'selection') {
            await toggle.click();
            // Keep cross-page selections in this document to inspect the closing state.
            await menu.evaluate(el => el.addEventListener('click', e => e.preventDefault()));
            await menu.locator('a').first().click();
            assert.equal(await menu.evaluate(el => el.classList.contains('active')), false);
            assert.equal(await toggle.getAttribute('aria-expanded'), 'false');
          } else if (check === 'escape') {
            await toggle.click();
            await menu.locator('a').first().focus();
            await page.keyboard.press('Escape');
            assert.equal(await menu.isVisible(), false);
            assert.equal(await toggle.evaluate(el => el === document.activeElement), true);
          } else if (check === 'controls') {
            await toggle.click();
            const reading = page.getByRole('button', {name: 'Reading level'});
            assert.equal(await reading.isVisible(), true, 'mobile reading level must be visible');
            const translate = page.locator('#google_translate_element');
            assert.equal(await translate.evaluate(el => getComputedStyle(el).display !== 'none' && el.closest('#mobile-nav') !== null), true);
            await reading.click();
            await page.getByRole('option', {name: /Researcher/}).click();
            assert.equal(await page.evaluate(() => HDPersona.get()), 'researcher');
            assert.equal(await menu.isVisible(), false, 'choosing a level closes the menu so the page is visible');
            assert.match(await page.locator('#hd-persona-notice').innerText(), /Researcher/);
            await toggle.click();
            await reading.click();
            await page.keyboard.press('Escape');
            assert.equal(await reading.getAttribute('aria-expanded'), 'false');
            assert.equal(await menu.isVisible(), true, 'first Escape closes nested dropdown only');
            await page.keyboard.press('Escape');
            assert.equal(await menu.isVisible(), false);
            await page.setViewportSize({width: 1024, height: 800});
            assert.equal(await toggle.isVisible(), true, 'tablet navigation must leave room for the brand and controls');
            await page.setViewportSize({width: 1280, height: 800});
            await page.waitForFunction(() => !document.querySelector('#mobile-nav').contains(document.querySelector('#google_translate_element')));
            assert.equal(await reading.isVisible(), true);
            // 'Researcher' is the longest label, chosen above.
            const gap = await page.evaluate(() => document.querySelector('.hd-persona-trigger').getBoundingClientRect().left
              - document.querySelector('#mobile-nav a:last-of-type').getBoundingClientRect().right);
            assert.ok(gap >= 12, `desktop links must stop before the dropdown, gap was ${gap}px`);
            assert.equal(await translate.evaluate(el => getComputedStyle(el).display !== 'none'), true);
            await page.setViewportSize({width: 375, height: 800});
            await page.waitForFunction(() => document.querySelector('#mobile-nav').contains(document.querySelector('#google_translate_element')));
            assert.equal(await menu.isVisible(), false);
            assert.equal(await page.locator('#google_translate_element').count(), 1);
            assert.equal(await page.locator('#hd-persona-slot').count(), 1);
          } else {
            assert.equal(await menu.getByText('Start Here', {exact: true}).getAttribute('href'), route === 'index.html' ? '#pillars' : 'index.html#pillars');
          }
          console.log(`PASS ${route}: ${check}`);
        } catch (error) {
          failures++;
          console.error(`FAIL ${route}: ${check}: ${error.message}`);
        } finally { await page.close(); }
      }
    }
  } finally { await browser.close(); }
  console.log(`10 full-page navigation regressions, ${failures} failures`);
  process.exitCode = failures ? 1 : 0;
}
main().catch(error => { console.error(error); process.exitCode = 1; });
