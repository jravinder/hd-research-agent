// Real-registry acceptance; optionally pass a local packaged preview URL.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const http = require('node:http');
let base = process.argv[2];
const staticRoot = path.resolve(__dirname, '..', process.env.CATEGORY_STATIC_ROOT || 'public');
const records = JSON.parse(fs.readFileSync(path.join(__dirname, '../data/experiments.json')));
const byId = new Map(records.map(row => [row.id, row]));
const evidence = process.env.EVIDENCE_DIR;

(async () => {
  let browser, server;
  try {
    if (!base) {
      server = http.createServer((req, res) => {
        const file = path.resolve(staticRoot, '.' + new URL(req.url, 'http://localhost').pathname);
        if (!file.startsWith(staticRoot + path.sep) || !fs.existsSync(file) || !fs.statSync(file).isFile()) {
          res.writeHead(404); res.end(); return;
        }
        const types = {'.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.png': 'image/png'};
        res.setHeader('Content-Type', types[path.extname(file)] || 'application/octet-stream');
        res.end(fs.readFileSync(file));
      });
      await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
      base = `http://127.0.0.1:${server.address().port}`;
    }
    browser = await chromium.launch({headless: true});
    const page = await browser.newPage();
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    for (const width of [390, 1440]) {
      await page.setViewportSize({width, height: 1000});
      for (const [category, query] of [
        ['analysis', ''],
        ['concept', '?experiment=EXP-011'],
        ['project_note', '?experiment=EXP-026'],
      ]) {
        await page.goto(base + '/research.html' + query);
        await page.locator('#study-title').waitFor();
        assert.equal(await page.locator('#research-category').inputValue(), category);
        const selected = new URL(page.url()).searchParams.get('experiment');
        assert.equal(byId.get(selected).category, category);
        const visible = await page.locator('#experiment-list a').evaluateAll(nodes => nodes.map(node => node.dataset.id));
        assert.ok(visible.length > 0);
        assert.ok(visible.every(id => byId.get(id).category === category));
        assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
        if (category === 'project_note') {
          assert.ok(!(await page.locator('#study-detail').innerText()).includes('Completed analysis'));
        }
        if (evidence) {
          fs.mkdirSync(evidence, {recursive: true});
          await page.screenshot({path: path.join(evidence, `${category}-${width}.png`), fullPage: true});
        }
      }
      await page.goto(base + '/index.html#experiments');
      await page.locator('#experiments').waitFor();
      for (const [panel, category] of [['experiments', 'analysis'], ['concepts', 'concept']]) {
        const hrefs = await page.locator(`#${panel} a[href*="research.html?experiment="]`).evaluateAll(nodes => nodes.map(node => node.href));
        assert.ok(hrefs.length > 0, panel);
        assert.ok(hrefs.every(href => byId.get(new URL(href).searchParams.get('experiment')).category === category));
      }
      await page.getByRole('link', {name: 'Project notes', exact: true}).click();
      await page.locator('#study-title').waitFor();
      assert.equal(await page.locator('#research-category').inputValue(), 'project_note');
      assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
    }
    assert.deepEqual(errors, []);
    console.log('PASS real registry: analyses default, concept/note deep links, category lists, homepage boundaries and note navigation at 390/1440px');
  } finally {
    if (browser) await browser.close();
    if (server) await new Promise(resolve => server.close(resolve));
  }
})().catch(error => {console.error(error); process.exitCode = 1;});
