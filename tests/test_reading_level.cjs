const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const root = path.resolve(process.env.NAV_STATIC_ROOT || path.join(__dirname, '..'));
(async () => {
  const browser = await chromium.launch({headless:true});
  try {
    for (const file of ['index.html', 'research.html']) for (const width of [390, 1440]) {
      const page = await browser.newPage({viewport:{width, height:900}});
      await page.route('https://hd.test/**', route => {
        const pathname = new URL(route.request().url()).pathname;
        const local = path.resolve(root, '.' + pathname);
        if (!local.startsWith(root + path.sep) || !fs.existsSync(local) || !fs.statSync(local).isFile()) return route.fulfill({status:404, body:''});
        const types = {'.html':'text/html', '.js':'text/javascript', '.css':'text/css', '.json':'application/json'};
        return route.fulfill({contentType:types[path.extname(local)] || 'application/octet-stream', body:fs.readFileSync(local)});
      });
      await page.goto('https://hd.test/' + file);
      await page.waitForFunction(() => typeof window.HDPersona?.get === 'function');
      await page.evaluate(() => { window.personaEvents = 0; document.addEventListener('hd:persona-changed', () => personaEvents++); });
      if (width < 1280) await page.locator('[aria-controls="mobile-nav"]').click();
      const trigger = page.locator('.hd-persona-trigger');
      assert.equal(await trigger.getAttribute('aria-label'), 'Reading level');
      const menu = page.getByRole('listbox', {name:'Reading level', exact:true});
      await trigger.focus();
      await page.keyboard.press('Enter');
      assert.equal(await trigger.getAttribute('aria-expanded'), 'true');
      assert.equal(await page.locator('.hd-persona-option[aria-selected="true"]').evaluate(el => el === document.activeElement), true,
        'opening focuses selected option');
      assert.equal(await menu.getAttribute('id'), await trigger.getAttribute('aria-controls'));
      await page.keyboard.press('End');
      await page.keyboard.press('ArrowDown');
      assert.equal(await page.evaluate(() => document.activeElement.dataset.persona), 'researcher');
      assert.equal(await page.evaluate(() => HDPersona.get()), 'learner', 'navigation does not commit');
      await page.keyboard.press('ArrowUp');
      assert.equal(await page.evaluate(() => document.activeElement.dataset.persona), 'patient');
      await page.keyboard.press('Enter');
      assert.equal(await page.evaluate(() => HDPersona.get()), 'patient');
      assert.equal(await page.evaluate(() => personaEvents), 1, 'Enter commits once');
      assert.equal(await trigger.evaluate(el => el === document.activeElement), true);
      assert.equal(await trigger.getAttribute('aria-expanded'), 'false');
      await page.keyboard.press('ArrowDown');
      assert.equal(await page.evaluate(() => document.activeElement.dataset.persona), 'patient');
      await page.keyboard.press('Home');
      await page.keyboard.press('ArrowUp');
      await page.keyboard.press('Space');
      assert.equal(await page.evaluate(() => HDPersona.get()), 'learner');
      assert.equal(await page.evaluate(() => personaEvents), 2, 'Space commits once');
      await trigger.click();
      await page.keyboard.press('ArrowDown');
      await page.keyboard.press('Escape');
      assert.equal(await trigger.evaluate(el => el === document.activeElement), true);
      assert.equal(await trigger.getAttribute('aria-expanded'), 'false');
      if (width < 1280) assert.equal(await page.locator('#mobile-nav').evaluate(el => el.classList.contains('active')), true,
        'Escape closes only the nested reading menu');
      await trigger.click();
      await page.keyboard.press('Tab');
      assert.equal(await trigger.getAttribute('aria-expanded'), 'false');
      assert.equal(await page.evaluate(() => !!document.activeElement.closest('.hd-persona-dd')), false);
      await trigger.click();
      await page.keyboard.press('Shift+Tab');
      assert.equal(await trigger.getAttribute('aria-expanded'), 'false');
      assert.equal(await page.evaluate(() => !!document.activeElement.closest('.hd-persona-dd')), false);
      await page.evaluate(() => HDPersona.set('patient'));
      await trigger.click();
      assert.equal(await page.evaluate(() => document.activeElement.dataset.persona), 'patient');
      assert.equal(await menu.locator('[aria-selected="true"]').count(), 1);
      await page.keyboard.press('Escape');
      await trigger.click();
      await menu.getByRole('option').last().click();
      assert.equal(await page.evaluate(() => HDPersona.get()), 'researcher');
      await trigger.click();
      await page.mouse.click(width - 8, 880);
      assert.equal(await trigger.getAttribute('aria-expanded'), 'false');
      await trigger.click();
      await page.setViewportSize({width:width < 1280 ? 1440 : 390, height:900});
      await page.waitForTimeout(100);
      assert.equal(await trigger.getAttribute('aria-expanded'), 'false', 'resize closes child popup');
      assert.equal(await page.evaluate(() => document.activeElement === document.body), false, 'resize retains usable focus');
      assert.equal(await page.evaluate(() => document.activeElement.getClientRects().length > 0), true);
      if (width >= 1280) {
        assert.equal(await page.locator('[aria-controls="mobile-nav"]').evaluate(el => el === document.activeElement), true);
      } else assert.equal(await trigger.evaluate(el => el === document.activeElement), true);
      await page.setViewportSize({width, height:900});
      if (width < 1280) {
        await page.locator('[aria-controls="mobile-nav"]').click();
        await trigger.click();
        await page.locator('[aria-controls="mobile-nav"]').click();
        await page.locator('[aria-controls="mobile-nav"]').click();
        assert.equal(await trigger.getAttribute('aria-expanded'), 'false', 'parent closure clears child state');
        await trigger.click();
        await page.keyboard.press('Escape');
        await page.keyboard.press('Escape');
        assert.equal(await page.locator('[aria-controls="mobile-nav"]').evaluate(el => el === document.activeElement), true);
        await page.locator('[aria-controls="mobile-nav"]').click();
      }
      assert.equal(await page.evaluate(() => document.documentElement.scrollWidth > innerWidth), false);
      if (process.env.EVIDENCE_DIR) {
        fs.mkdirSync(process.env.EVIDENCE_DIR, {recursive:true});
        await trigger.click();
        await page.locator('.hd-persona-dd').screenshot({path:path.join(process.env.EVIDENCE_DIR, `${file}-${width}.png`)});
      }
      await page.close();
      console.log('PASS reading-level keyboard and pointer: ' + file + ' at ' + width);
    }
  } finally { await browser.close(); }
})().catch(error => {console.error(error); process.exitCode = 1;});
