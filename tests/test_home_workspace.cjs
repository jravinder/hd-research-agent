// node tests/test_home_workspace.cjs [URL]
// Without URL, serve HOME_STATIC_ROOT (default: repo root) on an ephemeral port.
// PLAYWRIGHT_MODULE selects an installed Playwright; EVIDENCE_DIR saves screenshots.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const http = require('node:http');
const path = require('node:path');
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');

const views = ['papers', 'trials', 'news', 'experiments', 'concepts'];
const coverageOptions = ['indexed', 'all', 'full_text', 'abstract', 'unknown', 'discovered'];
let server;

async function siteURL() {
  if (process.argv[2]) return process.argv[2];
  const root = fs.realpathSync(process.env.HOME_STATIC_ROOT || path.resolve(__dirname, '..'));
  server = http.createServer((req, res) => {
    try {
      const pathname = decodeURIComponent(new URL(req.url, 'http://localhost').pathname);
      const file = path.resolve(root, '.' + (pathname === '/' ? '/index.html' : pathname));
      if (!file.startsWith(root + path.sep) || !fs.statSync(file).isFile()
          || !fs.realpathSync(file).startsWith(root + path.sep)) {
        res.writeHead(404).end(); return;
      }
      const mime = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css',
        '.json': 'application/json', '.svg': 'image/svg+xml', '.png': 'image/png',
        '.jpg': 'image/jpeg', '.webp': 'image/webp', '.woff2': 'font/woff2' };
      res.setHeader('Content-Type', mime[path.extname(file)] || 'application/octet-stream');
      fs.createReadStream(file).pipe(res);
    } catch {
      res.writeHead(404).end();
    }
  });
  await new Promise((resolve, reject) => {
    server.once('error', reject);
    server.listen(0, '127.0.0.1', resolve);
  });
  return `http://127.0.0.1:${server.address().port}/`;
}

async function isolate(context, origin) {
  await context.route('**/*', route => {
    const url = new URL(route.request().url());
    // The shared header uses Tailwind utilities and Material Symbols ligatures.
    // Blocking these changes layout, rather than isolating application data.
    if (url.protocol === 'https:' &&
        ['cdn.tailwindcss.com', 'fonts.googleapis.com', 'fonts.gstatic.com'].includes(url.hostname) &&
        ['script', 'stylesheet', 'font'].includes(route.request().resourceType())) {
      return route.continue();
    }
    if (url.origin !== origin || /^\/api(?:\/|$)/.test(url.pathname)) return route.abort();
    return route.continue();
  });
}

async function activeView(page, view) {
  await page.waitForFunction(expected => {
    const visible = [...document.querySelectorAll('section[data-home-view]')]
      .filter(el => el.getClientRects().length && getComputedStyle(el).visibility !== 'hidden');
    return visible.length === 1 && visible[0].id === expected;
  }, view);
  assert.equal(await page.locator('section[data-home-view]:visible').count(), 1);
  assert.equal(await page.locator('#home-coverage').isVisible(), view === 'papers',
    'Coverage controls belong only to papers');
}

async function selectView(page, view) {
  await (await viewLink(page, view)).click();
  await page.waitForURL(url => url.hash === `#${view}`);
  await activeView(page, view);
}

async function viewLink(page, view) {
  const links = page.locator('.home-views a[data-view-link]');
  const matches = await links.evaluateAll((anchors, expected) => anchors
    .map((anchor, index) => ({ index, hash: new URL(anchor.href).hash }))
    .filter(link => link.hash === `#${expected}`).map(link => link.index), view);
  assert.equal(matches.length, 1, `One navigation link targets #${view}`);
  return links.nth(matches[0]);
}

function visibleRecords(page) {
  return page.locator('section[data-home-view]:visible article[data-home-record]:visible');
}

async function settle(page) {
  // Allow debounce-driven filtering to settle without relying on network activity.
  await page.waitForTimeout(400);
}

async function allFilteredRecords(page) {
  const records = [];
  const seenPages = new Set();
  for (let step = 0; step < 1000; step++) {
    await settle(page);
    const texts = await visibleRecords(page).allTextContents();
    const fingerprint = JSON.stringify(texts);
    assert.ok(!seenPages.has(fingerprint), 'Pagination must advance to different records');
    seenPages.add(fingerprint);
    records.push(...texts.map(text => text.replace(/\s+/g, ' ').trim()));
    const next = page.locator('#home-next');
    if (await next.isDisabled()) return records;
    assert.ok(await next.isVisible(), 'Pagination Next must be visible when more records exist');
    assert.ok((await page.locator('#home-page').innerText()).trim(), 'Page indicator is populated');
    await next.click();
  }
  assert.fail('Pagination did not terminate');
}

async function main() {
  const base = await siteURL();
  const origin = new URL(base).origin;
  const home = new URL(base);
  home.hash = '';
  const browser = await chromium.launch({ headless: true });
  try {
    const context = await browser.newContext({ viewport: { width: 1440, height: 900 } });
    await isolate(context, origin);
    const page = await context.newPage();
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    await page.goto(home.href);
    await page.waitForFunction(() => {
      const header = document.querySelector('[data-universal-nav]');
      return header && getComputedStyle(header).position === 'sticky'
        && getComputedStyle(header.firstElementChild).display === 'flex';
    }, null, { timeout: 15000 });
    await page.evaluate(() => document.fonts.ready);
    assert.equal(await page.locator('section[data-home-view]').count(), views.length,
      'Project notes belong in the catalog, not a new homepage view');
    const notesLink = page.locator('.home-footer a[href="research.html?category=project_note"]');
    assert.equal(await notesLink.count(), 1, 'Expose project notes through a plain catalog link');
    assert.equal(await notesLink.getAttribute('data-view-link'), null);
    assert.equal((await page.locator('h1').innerText()).trim(), 'HD Research Hub');
    const form = page.locator('form.home-question');
    const action = new URL(await form.getAttribute('action'), page.url());
    assert.equal(action.origin, origin);
    assert.equal(action.pathname, '/chat.html');
    assert.equal((await form.getAttribute('method') || 'get').toLowerCase(), 'get');
    assert.equal(await form.locator('[name="q"]').count(), 1);
    for (const id of ['home-controls', 'home-search', 'home-coverage', 'home-result-count',
      'home-reset', 'home-prev', 'home-next', 'home-page', 'home-empty']) {
      assert.equal(await page.locator(`#${id}`).count(), 1, `Required control #${id}`);
    }
    for (const view of views) {
      assert.equal(await page.locator(`section[data-home-view]#${view}`).count(), 1);
      await viewLink(page, view);
    }
    await activeView(page, 'papers');
    assert.equal(await page.locator('#home-coverage').inputValue(), 'indexed');
    assert.deepEqual((await page.locator('#home-coverage option').evaluateAll(
      options => options.map(option => option.value))).sort(), [...coverageOptions].sort());

    const coverage = {};
    for (const value of coverageOptions) {
      await page.locator('#home-coverage').selectOption(value);
      coverage[value] = new Set(await allFilteredRecords(page));
    }
    assert.ok(coverage.all.size > 0, 'Current paper dataset must have records');
    for (const value of coverageOptions) {
      for (const record of coverage[value]) assert.ok(coverage.all.has(record), `${value} is a subset of all`);
    }
    assert.deepEqual(coverage.indexed,
      new Set([...coverage.full_text, ...coverage.abstract, ...coverage.unknown]),
      'Indexed coverage includes full text, abstracts and unknown sections');
    for (const record of coverage.discovered) assert.ok(!coverage.indexed.has(record));

    await page.locator('#home-reset').click();
    await settle(page);
    assert.equal(await page.locator('#home-coverage').inputValue(), 'indexed');
    const firstPage = await visibleRecords(page).allTextContents();
    assert.ok(firstPage.length > 0, 'Current indexed corpus must have records');
    assert.ok((await page.locator('#home-result-count').innerText()).trim());
    if (await page.locator('#home-next').isEnabled()) {
      await page.locator('#home-next').click();
      await settle(page);
      assert.notDeepEqual(await visibleRecords(page).allTextContents(), firstPage);
      await page.locator('#home-prev').click();
      await settle(page);
      assert.deepEqual(await visibleRecords(page).allTextContents(), firstPage);
    }
    const heading = visibleRecords(page).first().locator('h2, h3, h4').first();
    const query = (await heading.innerText()).trim().split(/\s+/).slice(0, 3).join(' ');
    await page.locator('#home-search').fill(query);
    const filtered = await allFilteredRecords(page);
    assert.ok(filtered.length > 0, 'A record title can find that record');
    assert.ok(filtered.every(text => text.toLowerCase().includes(query.toLowerCase())));
    await page.locator('#home-search').fill('zzzz-no-home-record-352-zzzz');
    await page.locator('#home-empty').waitFor({ state: 'visible' });
    assert.equal(await visibleRecords(page).count(), 0);
    await page.locator('#home-reset').click();
    await page.locator('#home-empty').waitFor({ state: 'hidden' });
    assert.equal(await page.locator('#home-search').inputValue(), '');
    assert.deepEqual(await visibleRecords(page).allTextContents(), firstPage);

    for (const view of views) await selectView(page, view);
    await page.goBack();
    await activeView(page, 'experiments');
    assert.equal(new URL(page.url()).hash, '#experiments');
    await page.goForward();
    await activeView(page, 'concepts');
    await page.reload();
    await activeView(page, 'concepts');
    for (const view of views) {
      await page.goto(`${home.href}#${view}`);
      await activeView(page, view);
      const link = await viewLink(page, view);
      await link.focus();
      assert.ok(await link.evaluate(el => document.activeElement === el && el.tabIndex >= 0));
      await page.keyboard.press('Enter');
      await activeView(page, view);
    }

    if (process.env.EVIDENCE_DIR) fs.mkdirSync(process.env.EVIDENCE_DIR, { recursive: true });
    const geometry = [];
    for (const width of [320, 390, 768, 1440]) {
      await page.setViewportSize({ width, height: 900 });
      for (const view of views) {
        await selectView(page, view);
        await page.evaluate(() => window.scrollTo(0, 0));
        await page.evaluate(() => document.fonts.ready);
        assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1),
          `${view} overflows at ${width}px`);
        const metrics = await page.evaluate(() => {
          const box = el => {
            if (!el) return null;
            const r = el.getBoundingClientRect();
            return { top: r.top, bottom: r.bottom, left: r.left, right: r.right, height: r.height };
          };
          const panel = [...document.querySelectorAll('section[data-home-view]')]
            .find(el => el.getClientRects().length);
          const record = [...panel.querySelectorAll('article[data-home-record]')]
            .find(el => el.getClientRects().length);
          return {
            heading: box(document.querySelector('h1')),
            viewHeading: box(panel.querySelector('h2')),
            firstRecord: box(record),
            firstRecordHeading: box(record && record.querySelector('h3')),
            flow: ['.home-heading', 'form.home-question', '.home-disclaimer',
              '.home-views', '#home-controls', '#home-result-count']
              .map(selector => ({ selector, box: box(document.querySelector(selector)) })),
            panelHeading: box(panel.querySelector('.home-view-heading')),
          };
        });
        geometry.push({ width, view, ...metrics });
        assert.ok(metrics.heading.height > 0 && metrics.heading.top >= 0
          && metrics.heading.bottom < 900, `${width}px ${view}: main heading in first viewport`);
        assert.ok(metrics.viewHeading.height > 0, `${width}px ${view}: visible panel heading`);
        if (metrics.firstRecord) {
          assert.ok(metrics.firstRecord.top < 852,
            `${width}px ${view}: first record starts at ${metrics.firstRecord.top}px, expected <852`);
          const gap = metrics.firstRecord.top - metrics.panelHeading.bottom;
          assert.ok(gap >= -1 && gap <= 64, `${width}px ${view}: heading-to-record gap ${gap}px`);
        }
        for (let i = 1; i < metrics.flow.length; i++) {
          const previous = metrics.flow[i - 1];
          const current = metrics.flow[i];
          const gap = current.box.top - previous.box.bottom;
          assert.ok(gap >= -1 && gap <= 64,
            `${width}px ${view}: ${previous.selector} to ${current.selector} gap ${gap}px`);
        }
        if (process.env.EVIDENCE_DIR) await page.screenshot({
          path: path.join(process.env.EVIDENCE_DIR, `home-${view}-${width}.png`), fullPage: true,
        });
      }
    }
    if (process.env.EVIDENCE_DIR) fs.writeFileSync(
      path.join(process.env.EVIDENCE_DIR, 'home-geometry.json'), JSON.stringify(geometry, null, 2));
    assert.deepEqual(errors, [], 'No browser runtime errors');

    const noJS = await browser.newContext({ javaScriptEnabled: false });
    await isolate(noJS, origin);
    const plain = await noJS.newPage();
    await plain.goto(home.href);
    for (const view of views) await viewLink(plain, view);
    for (const view of views) assert.ok(await plain.locator(`section[data-home-view]#${view}`).isVisible(),
      `${view} remains visible without JavaScript`);
    // Serve a local inert destination so native submission cannot invoke chat services.
    await plain.route('**/chat.html?**', route => route.fulfill({
      contentType: 'text/html', body: '<!doctype html><title>Native form destination</title>',
    }));
    const question = 'What does the research say about HTT?';
    await plain.locator('form.home-question [name="q"]').fill(question);
    await plain.locator('form.home-question [name="q"]').press('Enter');
    await plain.waitForURL(url => url.pathname === '/chat.html' && url.searchParams.get('q') === question);
    assert.equal(new URL(plain.url()).origin, origin);
    console.log('PASS home structure, coverage, filtering, pagination, history, deep links, keyboard, no-JS and responsive checks');
  } finally {
    await browser.close();
  }
}

main().catch(error => { console.error(error); process.exitCode = 1; }).finally(async () => {
  if (server) await new Promise(resolve => server.close(resolve));
});
