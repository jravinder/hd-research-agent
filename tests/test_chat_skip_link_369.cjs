// PLAYWRIGHT_MODULE=/path/to/playwright node tests/test_chat_skip_link_369.cjs
const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const path = require('node:path');
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const root = path.resolve(__dirname, '..');

(async () => {
  const browser = await chromium.launch({headless: true});
  try {
    for (const width of [390, 1440]) {
      const page = await browser.newPage({viewport: {width, height: 900}});
      await page.route('**/*', async route => {
        const url = new URL(route.request().url());
        if (url.origin !== 'https://hd.test') return route.abort();
        const types = {'/chat.html': 'text/html', '/shared.js': 'text/javascript', '/shared.css': 'text/css'};
        if (!types[url.pathname]) return route.abort();
        await route.fulfill({contentType: types[url.pathname], body: await fs.readFile(path.join(root, url.pathname.slice(1)))});
      });
      await page.goto('https://hd.test/chat.html');
      await page.locator('#hd-skip-link').waitFor({state: 'attached'});
      assert.equal(await page.evaluate(() => typeof window.HDPersona?.get), 'function');
      // The existing composer autofocus remains intact; navigate back using only keys.
      assert.equal(await page.evaluate(() => document.activeElement.id), 'chat-input');
      for (let count = 0; count < 80 && await page.evaluate(() => document.activeElement.id !== 'hd-skip-link'); count++) {
        await page.keyboard.press('Shift+Tab');
      }
      assert.equal(await page.evaluate(() => document.activeElement.id), 'hd-skip-link');
      assert.equal(await page.locator('#hd-skip-link').evaluate(el => el.getBoundingClientRect().left >= 0), true);
      await page.keyboard.press('Enter');
      const main = page.getByRole('main');
      assert.equal(await main.count(), 1);
      assert.equal(await main.getAttribute('id'), 'main-content');
      assert.equal(await main.evaluate(el => el === document.activeElement), true);
      assert.equal(await page.getByRole('textbox', {name: "Ask about Huntington's disease", exact: true}).getAttribute('id'), 'chat-input');
      assert.equal(await main.locator('#chat-form, #messages, #image-preview, #chip-rail').count(), 4);
      await page.close();
    }
    console.log('PASS chat skip-link keyboard focus and named composer at 390px and 1440px');
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
