// Offline lifecycle checks by default; --live adds network release acceptance.
// PLAYWRIGHT_MODULE=/path/to/playwright node tests/test_target_structures.cjs [--live] [URL]
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const http = require('node:http');
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const root = path.resolve(process.env.TARGET_STATIC_ROOT || path.join(__dirname, '..'));
const evidence = process.env.EVIDENCE_DIR;
const ids = ['msh3', 'fan1', 'pms1', 'mlh1', 'lig1'];
const live = process.argv.includes('--live');

async function coloredPixels(page, png) {
  return page.evaluate(async data => {
    const img = new Image();
    img.src = 'data:image/png;base64,' + data;
    await img.decode();
    const canvas = document.createElement('canvas');
    canvas.width = img.width; canvas.height = img.height;
    const ctx = canvas.getContext('2d');
    ctx.drawImage(img, 0, 0);
    const pixels = ctx.getImageData(0, 0, img.width, img.height).data;
    let colored = 0;
    for (let i = 0; i < pixels.length; i += 4) {
      if (Math.max(pixels[i], pixels[i+1], pixels[i+2]) - Math.min(pixels[i], pixels[i+1], pixels[i+2]) > 60) colored++;
    }
    return colored;
  }, png.toString('base64'));
}

(async () => {
  let server, browser;
  let base = process.argv.slice(2).find(arg => !arg.startsWith('--'));
  try {
    if (!base) {
      server = http.createServer((req, res) => {
        const file = path.resolve(root, '.' + new URL(req.url, 'http://localhost').pathname);
        if (!file.startsWith(root + path.sep) || !fs.existsSync(file) || !fs.statSync(file).isFile()) {
          res.writeHead(404); res.end(); return;
        }
        res.setHeader('Content-Type', {'.html':'text/html', '.css':'text/css', '.js':'text/javascript'}[path.extname(file)] || 'application/octet-stream');
        res.end(fs.readFileSync(file));
      });
      await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
      base = `http://127.0.0.1:${server.address().port}`;
    }
    browser = await chromium.launch({headless: true});
    if (evidence) fs.mkdirSync(evidence, {recursive: true});
    const results = [];
    for (const width of live && !process.argv.includes('--failures-only') ? [320, 390, 1440] : []) {
      const page = await browser.newPage({viewport: {width, height: 1000}});
      const errors = [];
      page.on('pageerror', error => errors.push(error.message));
      await page.goto(base + '/targets.html');
      await page.waitForFunction(() => document.querySelectorAll('.structure-viewer[data-state="ready"]').length === 5, null, {timeout: 90000});
      assert.equal(await page.evaluate(() => document.documentElement.scrollWidth > innerWidth), false, 'page overflow ' + width);
      for (const id of ids) {
        const viewer = page.locator('#' + id + '-viewer');
        await viewer.scrollIntoViewIfNeeded();
        const canvas = viewer.locator('canvas').first();
        await canvas.waitFor();
        const png = await canvas.screenshot();
        const colored = await coloredPixels(page, png);
        assert.ok(colored > 500, `${id} ${width}: blank/unrendered protein (${colored} colored pixels)`);
        const url = await viewer.getAttribute('data-model-url');
        assert.match(url, /alphafold\.ebi\.ac\.uk\/files\/AF-.+-model_v\d+\.cif$/);
        results.push({id, width, colored, url});
        if (evidence) await viewer.screenshot({path: path.join(evidence, `${id}-${width}.png`), style: '[data-universal-nav] { visibility: hidden !important; }'});
      }
      const canvas = page.locator('#lig1-viewer canvas').first();
      const before = await canvas.screenshot();
      const box = await canvas.boundingBox();
      await page.mouse.move(box.x + box.width * .4, box.y + box.height * .5);
      await page.mouse.down();
      await page.mouse.move(box.x + box.width * .65, box.y + box.height * .65, {steps: 12});
      await page.mouse.up();
      await page.waitForTimeout(400);
      assert.notDeepEqual(await canvas.screenshot(), before, 'drag must change structure pixels');
      const archive = page.locator('#target-archive details');
      await archive.locator('summary').focus();
      await page.keyboard.press('Enter');
      assert.equal(await archive.evaluate(el => el.open), true, 'archive opens by keyboard');
      assert.equal(await archive.locator('tbody tr').count(), 5);
      assert.equal(await page.evaluate(() => document.documentElement.scrollWidth > innerWidth), false,
        'expanded archive must not overflow the page');
      if (evidence) await archive.screenshot({path: path.join(evidence, `archive-${width}.png`)});
      await page.keyboard.press('Enter');
      assert.equal(await archive.evaluate(el => el.open), false, 'archive closes by keyboard');
      if (evidence) {
        await page.locator('#msh3').screenshot({path: path.join(evidence, `profile-${width}.png`),
          style: '[data-universal-nav] { visibility: hidden !important; }'});
        await page.screenshot({path: path.join(evidence, `page-${width}.png`), fullPage:true});
      }
      assert.deepEqual(errors, [], 'unhandled browser errors');
      console.log('PASS live structures and drag at ' + width);
      await page.close();
    }
    for (const failure of live ? ['api', 'html', 'parse', 'library'] : []) {
      console.log('CHECK live failure ' + failure);
      const page = await browser.newPage({viewport: {width: 390, height: 1000}});
      const errors = [];
      page.on('pageerror', e => errors.push(e.message));
      let failing = true;
      if (failure === 'library') {
        await page.route('**/pdbe-molstar-component-3.1.0.js', route => failing ? route.abort() : route.continue());
      } else if (failure === 'api') {
        await page.route('**/api/prediction/P20585', route => failing ? route.fulfill({status: 503, body: 'Unavailable'}) : route.continue());
      } else {
        await page.route('**/files/AF-P20585-F1-model_*.cif', route => failing ? route.fulfill({status: 200, contentType: 'text/plain', body: failure === 'html' ? '<html>Unavailable</html>' : 'data_invalid\n_atom_site.invalid nope\n'}) : route.continue());
      }
      await page.goto(base + '/targets.html');
      const viewer = page.locator('#msh3-viewer');
      await page.waitForFunction(() => document.querySelector('#msh3-viewer').dataset.state === 'error', null, {timeout: 90000}).catch(async error => {
        error.message += ' [' + failure + '] ' + await viewer.getAttribute('data-state') + ': ' + await viewer.innerText();
        throw error;
      });
      assert.match(await viewer.innerText(), /Structure unavailable/);
      assert.equal(await viewer.getByRole('button', {name: 'Retry structure'}).isVisible(), true);
      assert.equal(await page.locator('a[href="https://alphafold.ebi.ac.uk/entry/P20585"]').isVisible(), true);
      assert.deepEqual(errors, [], `${failure}: no unhandled rejection`);
      if (evidence) await viewer.screenshot({path: path.join(evidence, `failure-${failure}.png`)});
      {
        failing = false;
        await viewer.getByRole('button', {name: 'Retry structure'}).click();
        await page.waitForFunction(() => document.querySelector('#msh3-viewer')?.dataset.state === 'ready', null, {timeout: 90000});
        assert.ok(await coloredPixels(page, await viewer.locator('canvas').first().screenshot()) > 500);
        assert.deepEqual(errors, [], `${failure}: retry errors`);
      }
      await page.close();
      console.log('PASS live failure ' + failure);
    }
    // Controlled library fixture tests lifecycle only, not rendering evidence.
    for (const mode of ['timeout-race', 'missing-load', 'empty-structure', 'missing-coordinates']) {
      const page = await browser.newPage();
      page.setDefaultTimeout(10000);
      const errors = [];
      page.on('pageerror', e => errors.push(e.message));
      // No third-party network dependencies in CI, including fonts/analytics.
      await page.route('**/*', route => new URL(route.request().url()).origin === new URL(base).origin
        ? route.continue() : route.fulfill({body: '', contentType: 'text/plain'}));
      await page.addInitScript(() => {
        window.targetTimeouts = [];
        const original = window.setTimeout;
        window.setTimeout = function(fn, ms, ...args) {
          if (ms === 60000) window.targetTimeouts.push(fn);
          return original(fn, ms, ...args);
        };
      });
      await page.route('**/pdbe-molstar-component-3.1.0.js', route => route.fulfill({
        contentType: 'text/javascript', body: `window.targetLoads = [];
        window.PDBeMolstarPlugin = class {
          constructor() {
            this.disposals = 0;
            const column = {isDefined: ${mode !== 'missing-coordinates'}, rowCount: 1, valueKind() { return 0; }, value() { return 1; }};
            const model = {sourceData: {data: {db: {atom_site: {Cartn_x: column, Cartn_y: column, Cartn_z: column}}}}};
            this.plugin = { dispose: () => { this.disposals++; }, managers: {structure: {hierarchy: {current: {
              structures: [{cell: {obj: {data: {elementCount: ${mode === 'empty-structure' ? 0 : 1}, models: [model]}}}}]
            }}}} };
          }
          async load() {}
          async render(element) {
            ${mode === 'missing-load' ? 'return;' : mode !== 'timeout-race' ? 'await this.load();' : 'await new Promise(resolve => window.targetLoads.push({id: element.closest(".structure-viewer").id, resolve, element, instance: this})); await this.load();'}
          }
        };`
      }));
      await page.route('**/api/prediction/*', route => {
        const accession = route.request().url().split('/').pop();
        return route.fulfill({json: [{uniprotAccession: accession, modelEntityId: `AF-${accession}-F1`,
          latestVersion: 99, cifUrl: `https://alphafold.ebi.ac.uk/files/AF-${accession}-F1-model_v99.cif`}]});
      });
      await page.route('**/files/*', route => route.fulfill({body: 'data_fixture\n_atom_site.fixture yes\n'}));
      await page.goto(base + '/targets.html');
      const viewer = page.locator('#msh3-viewer');
      if (mode !== 'timeout-race') {
        await page.waitForFunction(() => document.querySelector('#msh3-viewer').dataset.state === 'error');
        const expected = {'missing-load': /did not start structure loading/, 'empty-structure': /contains no atoms/,
          'missing-coordinates': /missing or invalid atomic coordinates/};
        assert.match(await viewer.innerText(), expected[mode]);
      } else {
        await page.waitForFunction(() => window.targetLoads.length === 5);
        await page.evaluate(() => window.targetTimeouts[0]());
        assert.equal(await viewer.getAttribute('data-state'), 'error');
        await viewer.getByRole('button', {name: 'Retry structure'}).click();
        await page.waitForFunction(() => window.targetLoads.length === 6);
        await page.evaluate(() => window.targetLoads.filter(x => x.id === 'msh3-viewer')[0].resolve());
        await page.waitForTimeout(100);
        assert.equal(await viewer.getAttribute('data-state'), 'loading');
        assert.equal(await viewer.getAttribute('aria-busy'), 'true');
        assert.equal(await page.evaluate(() => window.targetLoads.filter(x => x.id === 'msh3-viewer')[0].element.isConnected), false);
        assert.deepEqual(await page.evaluate(() => window.targetLoads.filter(x => x.id === 'msh3-viewer').map(x => x.instance.disposals)), [1, 0]);
        await page.evaluate(() => window.targetLoads.filter(x => x.id === 'msh3-viewer')[1].resolve());
        await page.waitForFunction(() => document.querySelector('#msh3-viewer').dataset.state === 'ready');
        assert.equal(await viewer.getAttribute('aria-busy'), 'false');
        assert.deepEqual(await page.evaluate(() => window.targetLoads.filter(x => x.id === 'msh3-viewer').map(x => x.instance.disposals)), [1, 0]);
      }
      assert.deepEqual(errors, [], mode);
      console.log('PASS controlled lifecycle ' + mode);
      await page.close();
    }
    if (evidence && results.length) fs.writeFileSync(path.join(evidence, 'pixels.json'), JSON.stringify(results, null, 2));
    console.log(JSON.stringify(results, null, 2));
    console.log(live ? (results.length ? 'PASS live structures, pixels, drag, failures/retry and lifecycle' :
      'PASS live failures/retry and controlled lifecycle') : 'PASS offline lifecycle (use --live for AlphaFold release acceptance)');
  } finally {
    if (browser) await browser.close();
    if (server) await new Promise(resolve => server.close(resolve));
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
