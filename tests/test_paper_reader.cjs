const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const http = require('node:http');
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const root = path.resolve(process.env.HOME_STATIC_ROOT || path.join(__dirname, '..'));
const server = http.createServer((req, res) => {
  const file = path.resolve(root, '.' + new URL(req.url, 'http://localhost').pathname);
  if (!file.startsWith(root + path.sep) || !fs.existsSync(file) || !fs.statSync(file).isFile()) {
    res.writeHead(404).end(); return;
  }
  res.setHeader('Content-Type', ({'.html':'text/html', '.js':'text/javascript', '.css':'text/css', '.json':'application/json'})[path.extname(file)] || 'application/octet-stream');
  res.end(fs.readFileSync(file));
});
(async () => {
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
  const browser = await chromium.launch({headless:true});
  try {
    for (const width of [320, 390, 1440]) {
      const page = await browser.newPage({viewport:{width, height:900}});
      let calls = 0, mode = 'error', pmid;
      const full = 'Saved Methods text. '.repeat(100) + 'END OF SAVED PASSAGE';
      await page.route('**/data/knowledge_base.json', route => {
        calls++;
        if (mode === 'error') return route.fulfill({status:503, body:'Unavailable'});
        return route.fulfill({contentType:'application/json', body:JSON.stringify({chunks: mode === 'empty' ? [] : [
          {pmid, section:'Methods', text:full},
          {pmid:'000' + pmid, section:'Results', text:'<img src=x onerror=alert(1)> saved result'},
          {pmid, section:'Results', text:'   '},
          {pmid:'999999999', section:'Results', text:'Unrelated paper'},
        ]})});
      });
      await page.goto(`http://127.0.0.1:${server.address().port}/index.html`);
      await page.waitForFunction(() => document.querySelector('.home-main')?.dataset.homeReady);
      const reader = page.locator('.passage-preview:visible').first();
      assert.equal(await reader.locator('[data-read-passages]').count(), 1);
      pmid = await reader.getAttribute('data-pmid');
      assert.equal(calls, 0, 'no corpus fetch before requested');
      await reader.locator('summary').focus();
      await page.keyboard.press('Enter');
      await reader.locator('[data-read-passages]').click();
      await reader.locator('[role=status]').filter({hasText:'Could not load'}).waitFor();
      assert.equal(await reader.locator('[data-read-passages]').isEnabled(), true);
      mode = 'ok';
      await reader.locator('[data-read-passages]').click();
      const select = reader.locator('select');
      await select.waitFor({state:'visible'});
      assert.equal(await select.locator('option').count(), 2);
      assert.equal(await reader.locator('blockquote').innerText(), full);
      assert.equal(await select.evaluate(el => el === document.activeElement), true);
      await select.selectOption('1');
      assert.equal(await reader.locator('summary').innerText(), 'Saved passages');
      assert.equal(await reader.locator('blockquote').innerText(), '<img src=x onerror=alert(1)> saved result');
      assert.equal(await reader.locator('blockquote img').count(), 0);
      assert.equal(await page.evaluate(() => document.documentElement.scrollWidth > innerWidth), false);
      await reader.locator('summary').click();
      await reader.locator('summary').click();
      assert.equal(calls, 2, 'opening a loaded reader does not refetch');
      if (process.env.EVIDENCE_DIR) {
        fs.mkdirSync(process.env.EVIDENCE_DIR, {recursive:true});
        await select.selectOption('0');
        await reader.screenshot({path:path.join(process.env.EVIDENCE_DIR, `fixture-reader-${width}.png`)});
      }
      mode = 'empty';
      await page.reload();
      await page.waitForFunction(() => document.querySelector('.home-main')?.dataset.homeReady);
      await reader.locator('summary').click();
      await reader.locator('[data-read-passages]').click();
      await reader.locator('[role=status]').filter({hasText:'No saved passages'}).waitFor();
      assert.equal(await reader.locator('select').isVisible(), false);
      await page.unroute('**/data/knowledge_base.json');
      await page.reload();
      await page.waitForFunction(() => document.querySelector('.home-main')?.dataset.homeReady);
      await page.locator('#home-search').fill('41770933');
      const realReader = page.locator('.passage-preview[data-pmid="41770933"]');
      await realReader.locator('summary').click();
      await realReader.locator('[data-read-passages]').click();
      await realReader.locator('select').waitFor({state:'visible'});
      const corpus = JSON.parse(fs.readFileSync(path.join(root, 'data/knowledge_base.json')));
      const expected = corpus.chunks.filter(chunk => String(chunk.pmid).replace(/^0+(?=\d)/, '') === '41770933' && typeof chunk.text === 'string' && chunk.text.trim());
      assert.ok(expected.length > 1, 'actual paper contains multiple saved passages');
      assert.equal(await realReader.locator('option').count(), expected.length);
      for (let index = 0; index < expected.length; index++) {
        await realReader.locator('select').selectOption(String(index));
        assert.equal(await realReader.locator('blockquote').textContent(), expected[index].text);
      }
      await realReader.locator('select').selectOption('0');
      assert.equal(await page.evaluate(() => document.documentElement.scrollWidth > innerWidth), false);
      if (process.env.EVIDENCE_DIR) await realReader.screenshot({path:path.join(process.env.EVIDENCE_DIR, `reader-${width}.png`)});
      await page.close();
      console.log('PASS saved passage reader at ' + width + ': fixtures and ' + expected.length + ' actual passages');
    }
  } finally { await browser.close(); await new Promise(resolve => server.close(resolve)); }
})().catch(error => { console.error(error); process.exitCode = 1; server.close(); });
