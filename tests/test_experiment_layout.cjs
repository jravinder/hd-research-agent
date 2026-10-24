// Run against a packaged preview: node tests/test_experiment_layout.cjs http://127.0.0.1:8812
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const http = require('node:http');
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const root = path.resolve(__dirname, '..');
let base = process.argv[2];
const staticRoot = path.resolve(process.env.EXPERIMENT_STATIC_ROOT || root);
const pages = ['research.html', ...fs.readdirSync(root).filter(name => /^experiment-\d+\.html$/.test(name))];
const evidence = process.env.EVIDENCE_DIR;

(async () => {
  let server;
  if (!base) {
    server = http.createServer((req, res) => {
      const file = path.resolve(staticRoot, '.' + new URL(req.url, 'http://localhost').pathname);
      if (!file.startsWith(staticRoot + path.sep) || !fs.existsSync(file) || !fs.statSync(file).isFile()) {
        res.writeHead(404); res.end(); return;
      }
      const types = {'.html':'text/html', '.css':'text/css', '.js':'text/javascript', '.mjs':'text/javascript', '.json':'application/json', '.png':'image/png', '.svg':'image/svg+xml'};
      res.setHeader('Content-Type', types[path.extname(file)] || 'application/octet-stream');
      res.end(fs.readFileSync(file));
    });
    await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
    base = `http://127.0.0.1:${server.address().port}`;
  }
  let browser;
  try {
    browser = await chromium.launch({headless: true});
    const page = await browser.newPage();
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    for (const width of [390, 1440]) {
      await page.setViewportSize({width, height: 1000});
      for (const file of pages) {
        const response = await page.goto(base + '/' + file);
        assert.equal(response.status(), 200, file);
        await page.locator('.experiment-navigation, #study-title').first().waitFor();
        await page.evaluate(() => document.fonts.ready);
        const state = await page.evaluate(() => {
          const h1 = document.querySelector('h1');
          const report = document.querySelector('.experiment-report');
          return {
            background: getComputedStyle(document.body).backgroundColor,
            headingSize: getComputedStyle(h1).fontSize,
            overflow: document.documentElement.scrollWidth > innerWidth,
            reportOverflow: report ? report.scrollWidth > report.clientWidth : false,
            navs: document.querySelectorAll('[aria-label="Experiment navigation"]').length,
          };
        });
        assert.equal(state.background, 'rgb(255, 255, 255)', file + ' surface');
        assert.equal(state.headingSize, width < 680 ? '26px' : '30px', file + ' title');
        assert.equal(state.overflow, false, file + ' document overflow');
        assert.equal(state.reportOverflow, false, file + ' report overflow');
        if (file !== 'research.html') {
          assert.equal(state.navs, 1, file + ' navigation');
          const navigation = page.getByRole('navigation', {name:'Experiment navigation', exact:true});
          const href = await navigation.getByRole('link', {name:'Publication record', exact:true}).getAttribute('href');
          assert.match(href, /^research\.html\?experiment=EXP-/);
          await navigation.getByRole('link', {name:'All experiments', exact:true}).click();
          await page.locator('#study-title').waitFor();
          assert.ok(new URL(page.url()).pathname.endsWith('/research.html'));
          await page.goto(base + '/' + file);
        }
        if (evidence && ['research.html', 'experiment-1.html', 'experiment-11.html', 'experiment-12.html'].includes(file)) {
          fs.mkdirSync(evidence, {recursive:true});
          await page.screenshot({path:path.join(evidence, file.replace('.html', '') + '-' + width + '.png'),fullPage:file !== 'experiment-1.html'});
        }
      }
    }
    assert.deepEqual(errors, [], 'browser JavaScript errors');
    console.log(`PASS ${pages.length} pages at 390px and 1440px: surfaces, headings, overflow and return navigation`);
  } finally {
    if (browser) await browser.close();
    if (server) await new Promise(resolve => server.close(resolve));
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
