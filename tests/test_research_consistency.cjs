const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const root = path.resolve(process.env.HOME_STATIC_ROOT || path.join(__dirname, '..'));
(async () => {
  const browser = await chromium.launch({headless:true});
  try {
    for (const width of [320, 390, 1440]) {
      const snapshots = [];
      for (const file of ['index.html', 'research.html']) {
        const page = await browser.newPage({viewport:{width, height:1000}});
        await page.route('**/*', route => {
          const url = new URL(route.request().url());
          if (url.origin !== 'https://hd.test') {
            if (['cdn.tailwindcss.com', 'fonts.googleapis.com', 'fonts.gstatic.com'].includes(url.hostname)) return route.continue();
            return route.abort();
          }
          const local = path.resolve(root, '.' + url.pathname);
          if (!local.startsWith(root + path.sep) || !fs.existsSync(local) || !fs.statSync(local).isFile()) return route.fulfill({status:404, body:''});
          return route.fulfill({contentType:({'.html':'text/html','.js':'text/javascript','.css':'text/css','.json':'application/json'})[path.extname(local)] || 'application/octet-stream',body:fs.readFileSync(local)});
        });
        await page.goto('https://hd.test/' + file);
        await page.waitForFunction(() => typeof HDPersona?.get === 'function' && getComputedStyle(document.querySelector('[data-universal-nav] > div')).display === 'flex');
        if (file === 'research.html') {
          await page.locator('#study-title').waitFor();
          if (width <= 680) {
            assert.equal(await page.locator('#experiment-browser').evaluate(el => el.open), false, 'mobile picker starts collapsed');
            assert.ok((await page.locator('#study-title').boundingBox()).y < 600, 'mobile study starts before 600px');
          }
        }
        await page.evaluate(() => document.fonts.ready);
        const snap = await page.evaluate(() => {
          const main = document.querySelector('.home-main, .workspace-main');
          const style = getComputedStyle(main), box = main.getBoundingClientRect();
          const heading = main.querySelector('h1');
          const link = main.querySelector('.record-actions a, .workspace-link');
          return {links:[...document.querySelectorAll('#mobile-nav > a')].map(a => [a.textContent.trim(), a.href]),
            x:box.x,width:box.width,paddingLeft:style.paddingLeft,paddingTop:style.paddingTop,
            titleSize:getComputedStyle(heading).fontSize,titleWeight:getComputedStyle(heading).fontWeight,
            linkColor:getComputedStyle(link).color,header:document.querySelector('[data-universal-nav]').getBoundingClientRect().height};
        });
        assert.equal(snap.links[0][0], 'Papers');
        assert.ok(snap.links[0][1].endsWith('/index.html#papers'));
        assert.equal(await page.locator('[data-universal-nav]').count(), 1);
        assert.equal(await page.locator('#hd-persona-slot').count(), 1);
        assert.equal(await page.locator('[data-universal-nav]').evaluate(el => getComputedStyle(el).backgroundColor), 'rgb(255, 255, 255)');
        assert.equal(await page.locator('body').evaluate(el => getComputedStyle(el).backgroundColor), 'rgb(255, 255, 255)');
        if (file === 'research.html') assert.equal(await page.locator('.corpus-links a[href="index.html#papers"]').count(), 1);
        assert.equal(await page.evaluate(() => document.documentElement.scrollWidth > innerWidth), false);
        snapshots.push(snap);
        if (process.env.EVIDENCE_DIR) {
          fs.mkdirSync(process.env.EVIDENCE_DIR, {recursive:true});
          await page.screenshot({path:path.join(process.env.EVIDENCE_DIR, `${file}-${width}.png`)});
        }
        if (file === 'index.html') {
          await page.goto('https://hd.test/chat.html');
          await page.waitForFunction(() => typeof renderSources === 'function' && typeof HDPersona?.get === 'function');
          await page.evaluate(() => addMessage('assistant', 'Fixture response for navigation verification.', {sources:[
            {pmid:'41770933',title:'Saved paper navigation fixture',section:'Results',source_kind:'full_text'}
          ]}));
          await page.locator('#messages details summary').click();
          await page.getByRole('link', {name:'View in Papers', exact:true}).click();
          await page.waitForFunction(() => document.querySelector('.home-main')?.dataset.homeReady);
          assert.equal(await page.locator('#home-search').inputValue(), '41770933');
          assert.equal(await page.locator('#home-coverage').inputValue(), 'all');
          const reader = page.locator('.passage-preview[data-pmid="41770933"]');
          assert.equal(await reader.isVisible(), true);
          await reader.locator('summary').click();
          await reader.locator('[data-read-passages]').click();
          await reader.locator('select').waitFor({state:'visible'});
          assert.ok(await reader.locator('option').count() > 1);
        }
        await page.close();
      }
      assert.deepEqual(snapshots[0], snapshots[1], 'homepage and catalog share navigation and reading frame');
      console.log('PASS shared research frame at ' + width + ': ' + JSON.stringify(snapshots[0]));
    }
  } finally { await browser.close(); }
})().catch(error => {console.error(error);process.exitCode=1;});
