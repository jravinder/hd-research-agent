const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || 'playwright');

const revision = '1b6a35cbdcc2f1c4c787c6e498414d9240c650db';
const base = 'https://hdresearch.xyz';
const output = path.join(__dirname, 'production');

(async () => {
  fs.mkdirSync(output, {recursive: true});
  const browser = await chromium.launch({headless: true});
  const results = [];
  try {
    for (const width of [390, 1440]) {
      const page = await browser.newPage({viewport: {width, height: 1000}, reducedMotion: 'reduce'});
      const errors = [];
      page.on('pageerror', error => errors.push(error.message));
      const version = await page.request.get(`${base}/version.json`);
      assert.equal((await version.json()).revision, revision);
      const response = await page.goto(`${base}/experiment-11.html`, {waitUntil: 'networkidle'});
      assert.equal(response.status(), 200);
      await page.waitForFunction(() => document.querySelector('#shoe-viewer').dataset.viewerState === 'ready');
      assert.equal(await page.locator('h1').innerText(), 'Chorea footwear');
      assert.equal(await page.locator('#research-details').evaluate(el => el.open), false);
      assert.equal(await page.locator('[data-base-flare="39.5"]').count(), 0);
      assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1));
      const canvas = page.locator('#shoe-viewer canvas').first();
      const before = await canvas.screenshot();
      await page.screenshot({path: path.join(output, `concept-${width}.png`), fullPage: true});
      await page.locator('[data-view="exploded"]').click();
      const after = await canvas.screenshot();
      assert.ok(!before.equals(after), 'exploded view must change rendered pixels');
      await page.screenshot({path: path.join(output, `exploded-${width}.png`), fullPage: true});
      await page.locator('#research-details > summary').click();
      assert.equal(await page.locator('#research-details').evaluate(el => el.open), true);
      assert.equal(await page.locator('#concept-width').innerText(), '115');
      assert.deepEqual(errors, []);
      results.push({width, revision, status: 200, scene: 'ready', exploded: 'changed', errors});
      await page.close();
    }
    fs.writeFileSync(path.join(output, 'verification.json'), JSON.stringify({checkedAt: new Date().toISOString(), results}, null, 2) + '\n');
    console.log(JSON.stringify(results));
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
