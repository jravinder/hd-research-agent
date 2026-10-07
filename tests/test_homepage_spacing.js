// PLAYWRIGHT_MODULE=/path/to/playwright node tests/test_homepage_spacing.js
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const root = path.resolve(__dirname, '..', process.env.NAV_STATIC_ROOT || '.');

(async () => {
  const browser = await chromium.launch({headless: true});
  const failures = [];
  try {
    const page = await browser.newPage();
    if (!process.env.BASE_URL) await page.route('https://hd.test/**', async route => {
      const name = new URL(route.request().url()).pathname;
      const file = path.resolve(root, '.' + (name === '/' ? '/index.html' : name));
      if (!file.startsWith(root + path.sep) || !fs.existsSync(file)) return route.fulfill({status: 404, body: ''});
      const type = {'.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript', '.json': 'application/json'}[path.extname(file)];
      await route.fulfill({body: fs.readFileSync(file), contentType: type || 'application/octet-stream'});
    });
    for (const width of [320, 390, 768, 1024, 1440]) {
      await page.setViewportSize({width, height: 900});
      await page.goto(process.env.BASE_URL || 'https://hd.test/');
      await page.waitForFunction(() => getComputedStyle(document.querySelector('nav')).position === 'sticky');
      await page.evaluate(() => document.fonts.ready);
      const metrics = await page.evaluate(() => {
        const hero = document.querySelector('main > section');
        const quick = hero.nextElementSibling;
        const box = el => { const r = el.getBoundingClientRect(); return {x:r.x, y:r.y, bottom:r.bottom, width:r.width}; };
        return {
          gutter: box(hero).x,
          gap: box(quick).y - box(hero).bottom,
          cards: [...quick.querySelectorAll('a')].map(a => ({box:box(a), children:[...a.children].map(box)})),
          proseDisplay: getComputedStyle(hero.querySelector('p a')).display,
          touchHeight: hero.querySelector('a[href="#pillars"]').getBoundingClientRect().height,
          trialTouchHeight: document.querySelector('#trials table a').getBoundingClientRect().height,
          overflow: document.documentElement.scrollWidth > innerWidth,
        };
      });
      if (process.env.SCREENSHOT_DIR) {
        fs.mkdirSync(process.env.SCREENSHOT_DIR, {recursive:true});
        await page.screenshot({path:path.join(process.env.SCREENSHOT_DIR, `homepage-${width}.png`)});
        await page.locator('main > section').nth(1).screenshot({path:path.join(process.env.SCREENSHOT_DIR, `quick-start-${width}.png`)});
      }
      const check = (name, fn) => { try { fn(); } catch (e) { failures.push(`${width}px ${name}: ${e.message}`); } };
      check('hero separation', () => assert.ok(metrics.gap >= 24, `gap ${metrics.gap}px, expected >=24`));
      check('single gutter', () => assert.equal(metrics.gutter, width < 768 ? 12 : 24));
      check('three entry points', () => assert.equal(metrics.cards.length, 3));
      metrics.cards.forEach((card, i) => check(`card ${i + 1} vertical flow`, () => {
        for (let n = 1; n < card.children.length; n++) {
          assert.ok(card.children[n].y >= card.children[n-1].bottom + 3, 'card text must stack with a gap');
          assert.ok(Math.abs(card.children[n].x - card.children[0].x) < 1, 'card text must align left');
        }
        assert.ok(card.children.every(c => c.x + c.width <= card.box.x + card.box.width), 'text must fit card');
      }));
      check('inline disclaimer links', () => assert.equal(metrics.proseDisplay, 'inline'));
      check('touch target', () => assert.ok(metrics.touchHeight >= 44));
      if (width <= 768) check('trial link touch target', () => assert.ok(metrics.trialTouchHeight >= 44));
      check('page overflow', () => assert.equal(metrics.overflow, false));
      console.log(`${width}px: hero gap=${metrics.gap}, gutter=${metrics.gutter}`);
    }
  } finally { await browser.close(); }
  failures.forEach(f => console.error('FAIL ' + f));
  console.log(`Homepage spacing: ${failures.length} failures`);
  process.exitCode = failures.length ? 1 : 0;
})().catch(error => { console.error(error); process.exitCode = 1; });
