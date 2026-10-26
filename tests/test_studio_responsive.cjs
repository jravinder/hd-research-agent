const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const path = require('node:path');
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');

const root = path.resolve(__dirname, '..');
const evidence = process.env.STUDIO_EVIDENCE_DIR;

(async () => {
  if (evidence) await fs.mkdir(evidence, { recursive: true });
  const browser = await chromium.launch({ headless: true });
  try {
    const page = await browser.newPage();
    await page.route('http://studio.test/**', async route => {
      const pathname = new URL(route.request().url()).pathname;
      const file = path.resolve(root, '.' + pathname);
      if (!file.startsWith(root + path.sep)) return route.abort();
      try {
        await route.fulfill({ path: file });
      } catch {
        await route.fulfill({ status: 404, body: 'Not found' });
      }
    });
    for (const width of [320, 390, 1440]) {
      await page.setViewportSize({ width, height: 900 });
      await page.goto('http://studio.test/studio.html', { waitUntil: 'networkidle' });
      // Fail rather than silently auditing a page without its utility stylesheet.
      await page.waitForFunction(() => getComputedStyle(document.querySelector('aside')).display === 'flex');
      const measure = () => page.evaluate(() => ({
        viewport: innerWidth, scroll: document.documentElement.scrollWidth,
        heading: document.querySelector('h1')?.textContent.trim(),
        frameHeight: document.querySelector('#content-frame').getBoundingClientRect().height,
        overflow: [...document.querySelectorAll('.studio-shell, .studio-shell *')].filter(el => {
          if (el.id !== 'tab-bar' && el.closest('#tab-bar')) return false;
          const rect = el.getBoundingClientRect();
          return rect.width && (rect.right > innerWidth + 1 || rect.left < -1);
        }).map(el => ({ tag: el.id || el.tagName, html: el.outerHTML.slice(0, 200),
          left: el.getBoundingClientRect().left, right: el.getBoundingClientRect().right })),
      }));
      const initial = await measure();
      console.log(JSON.stringify({ width, initial }));
      if (evidence) await page.screenshot({ path: path.join(evidence, `studio-${width}.png`), fullPage: true });
      assert.equal(initial.scroll, width);
      assert.equal(initial.heading, 'HD Research Studio');
      assert.equal(await page.getByText('Auto-refresh active', { exact: true }).count(), 0);
      assert.equal(await page.getByText('65 papers', { exact: true }).count(), 0);
      assert.ok(initial.frameHeight > 500, 'iframe must fill the workspace');
      assert.deepEqual(initial.overflow, []);
      for (const id of ['research', 'chat', 'targets', 'exp4', 'learn']) {
        await page.locator('#nav-' + id).focus();
        await page.keyboard.press('Enter');
        await page.waitForFunction(id => document.querySelector('.tab.active')?.dataset.tab === id, id);
        if (id === 'targets') {
          await page.waitForFunction(() => {
            const frame = document.getElementById('content-frame');
            return frame.contentDocument?.readyState === 'complete' &&
              frame.contentWindow.location.pathname.endsWith('/targets.html') &&
              typeof frame.contentWindow.HDPersona?.get === 'function';
          });
          const embedded = page.frameLocator('#content-frame');
          await embedded.locator('h1').waitFor({state: 'visible'});
          for (const target of ['msh3', 'fan1', 'pms1', 'mlh1', 'lig1']) {
            assert.equal(await embedded.locator('#' + target + '-heading').isVisible(), true,
              'embedded gene heading: ' + target);
          }
          assert.equal(await embedded.getByRole('navigation', {name: 'Research targets'}).isVisible(), true);
        }
      }
      assert.equal(await page.locator('#content-frame').getAttribute('src'), 'learn.html');
      const expanded = await measure();
      assert.equal(expanded.scroll, width);
      assert.deepEqual(expanded.overflow, []);
      await page.locator('.tab.active > button').last().focus();
      await page.keyboard.press('Enter');
      assert.equal(await page.locator('#content-frame').getAttribute('src'), 'experiment-4.html');
      await page.locator('[data-tab="dashboard"] > button').focus();
      await page.keyboard.press('Space');
      assert.equal(await page.locator('#content-frame').getAttribute('src'), 'index.html');
      assert.equal(await page.locator('[data-tab="dashboard"] > button').getAttribute('aria-pressed'), 'true');
      await page.locator('[data-tab="research"] > button').last().focus();
      await page.keyboard.press('Enter');
      assert.equal(await page.locator('[data-tab="research"]').count(), 0);
      assert.equal(await page.locator('#content-frame').getAttribute('src'), 'index.html');
      assert.ok(await page.locator('[data-tab="dashboard"] > button').evaluate(el => el === document.activeElement));
      console.log(JSON.stringify({ width, expanded, navigation: 'passed' }));
    }
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
