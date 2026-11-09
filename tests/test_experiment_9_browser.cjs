// Run against a packaged local preview; optionally save screenshots with EVIDENCE_DIR.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const base = process.argv[2] || 'http://127.0.0.1:8813';

(async () => {
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage();
    for (const width of [390, 1440]) {
      await page.setViewportSize({ width, height: 1000 });
      const response = await page.goto(base + '/experiment-9.html');
      assert.equal(response.status(), 200);
      await page.evaluate(() => document.fonts.ready);
      assert.equal(await page.evaluate(() => document.documentElement.scrollWidth > innerWidth), false);
      const outcome = page.locator('#recorded-outcome');
      await outcome.waitFor({ state: 'visible' });
      const text = await outcome.innerText();
      assert.match(text, /uncalibrated/);
      assert.match(text, /overlapping/);
      assert.match(text, /not independent replication/);
      if (process.env.EVIDENCE_DIR) {
        fs.mkdirSync(process.env.EVIDENCE_DIR, { recursive: true });
        await outcome.screenshot({ path: path.join(process.env.EVIDENCE_DIR, `outcome-${width}.png`) });
        await page.screenshot({ path: path.join(process.env.EVIDENCE_DIR, `report-${width}.png`), fullPage: true });
      }
    }
    for (const artifact of ['docs/METHODOLOGY_LIMITATIONS.md', 'data/experiment_009_gut_brain_axis_report.md', 'data/experiment_009_gut_brain_axis_results.json']) {
      assert.equal((await page.request.get(base + '/' + artifact)).status(), 200, artifact);
    }
    console.log('PASS desktop/mobile report, local outcome caveats, no overflow, 3 packaged evidence links');
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
