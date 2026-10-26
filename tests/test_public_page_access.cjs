// PUBLIC_STATIC_ROOT=public PLAYWRIGHT_MODULE=/path/to/playwright node tests/test_public_page_access.cjs
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const http = require('node:http');
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const root = path.resolve(__dirname, '..', process.env.PUBLIC_STATIC_ROOT || 'public');
const pages = fs.readdirSync(root).filter(name => name.endsWith('.html')).sort();
const evidence = process.env.EVIDENCE_DIR;
const types = {'.html':'text/html', '.js':'text/javascript', '.mjs':'text/javascript',
  '.css':'text/css', '.json':'application/json', '.svg':'image/svg+xml', '.png':'image/png', '.jpg':'image/jpeg'};

async function assertUtilityStyles(page, timeout = 8000) {
  if (!await page.locator('script[src*="cdn.tailwindcss.com"]').count()) return;
  await page.evaluate(() => {
    const probe = document.createElement('div');
    probe.id = 'utility-style-probe';
    probe.className = 'grid grid-cols-7 gap-7';
    probe.style.cssText = 'position:fixed;left:-9999px;visibility:hidden;width:700px';
    document.body.append(probe);
  });
  try {
    await page.waitForFunction(() => {
      const style = getComputedStyle(document.getElementById('utility-style-probe'));
      return style.display === 'grid' && style.gridTemplateColumns.split(' ').length === 7 &&
        style.columnGap === '28px';
    }, null, {timeout});
  } finally { await page.locator('#utility-style-probe').evaluate(el => el.remove()); }
}

(async () => {
  assert.ok(pages.length, 'public HTML inventory must not be empty');
  const server = http.createServer((req, res) => {
    const file = path.resolve(root, '.' + decodeURIComponent(new URL(req.url, 'http://localhost').pathname));
    if (!file.startsWith(root + path.sep) || !fs.existsSync(file) || !fs.statSync(file).isFile()) {
      res.writeHead(404); res.end(); return;
    }
    res.setHeader('Content-Type', types[path.extname(file)] || 'application/octet-stream');
    res.end(fs.readFileSync(file));
  });
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
  let browser;
  const results = [];
  try {
    browser = await chromium.launch();
    const unstyled = await browser.newPage();
    try {
      await unstyled.route(url => url.hostname === 'cdn.tailwindcss.com', route => route.abort());
      await unstyled.goto(`http://127.0.0.1:${server.address().port}/guide.html`);
      assert.ok(await unstyled.locator('script[src*="cdn.tailwindcss.com"]').count());
      await assert.rejects(() => assertUtilityStyles(unstyled, 1000), /Timeout/);
      console.log('PASS blocked stylesheet negative control');
    } finally { await unstyled.close(); }
    for (const width of [390, 1440]) {
      for (const file of pages) {
        const page = await browser.newPage({viewport:{width, height:900}});
        page.setDefaultTimeout(8000);
        const errors = [];
        page.on('pageerror', error => errors.push(error.message));
        try {
          const response = await page.goto(`http://127.0.0.1:${server.address().port}/${file}`);
          assert.equal(response.status(), 200);
          // Wait for real shared navigation, including redirect destinations.
          await page.locator('#hd-skip-link').waitFor({state:'attached'});
          await page.evaluate(() => document.fonts.ready);
          await assertUtilityStyles(page);
          assert.ok((await page.title()).trim(), 'document title');
          await page.locator('h1').first().waitFor({state:'visible'});
          assert.ok((await page.locator('h1').first().innerText()).trim(), 'visible heading text');
          const skip = page.locator('#hd-skip-link');
          await skip.focus();
          await page.keyboard.press('Enter');
          assert.equal(await page.evaluate(() => document.activeElement === document.querySelector('main')), true,
            'skip link must transfer keyboard focus to main');
          assert.equal(await page.evaluate(() => document.documentElement.scrollWidth > innerWidth), false,
            'document horizontal overflow');
          const brokenImages = await page.locator('img[src]').evaluateAll(images => images.filter(img => {
            const rect = img.getBoundingClientRect();
            return rect.width && rect.height && getComputedStyle(img).visibility !== 'hidden' &&
              img.complete && !img.naturalWidth;
          }).map(img => img.getAttribute('src')));
          assert.deepEqual(brokenImages, [], 'visible broken images');
          assert.deepEqual(errors, [], 'page JavaScript errors');
          results.push({file, width, status:'pass'});
          if (evidence && ['guide.html','studio.html','dashboard.html','chat.html'].includes(file)) {
            fs.mkdirSync(evidence, {recursive:true});
            await page.screenshot({path:path.join(evidence, `${file.replace('.html','')}-${width}.png`), fullPage:true});
          }
        } catch (error) {
          results.push({file, width, status:'fail', error:error.message});
          console.error(`FAIL ${file} at ${width}: ${error.message}`);
        } finally { await page.close(); }
      }
    }
    if (evidence) {
      fs.mkdirSync(evidence, {recursive:true});
      fs.writeFileSync(path.join(evidence, 'public-page-access.json'), JSON.stringify(results, null, 2) + '\n');
    }
    assert.equal(results.filter(row => row.status === 'fail').length, 0, 'public page failures');
    console.log(`PASS ${pages.length} public pages at 390/1440: titles, headings, skip focus, overflow, visible images`);
  } finally {
    if (browser) await browser.close();
    await new Promise(resolve => server.close(resolve));
  }
})().catch(error => {console.error(error); process.exitCode = 1;});
