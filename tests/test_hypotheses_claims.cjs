// PLAYWRIGHT_MODULE=/path/to/playwright node tests/test_hypotheses_claims.cjs
// EVIDENCE_DIR=/tmp/hypotheses-evidence also captures styled desktop/mobile images.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const root = path.resolve(__dirname, '..');
const evidence = process.env.EVIDENCE_DIR;
const legacy = JSON.parse(fs.readFileSync(path.join(root, 'data/clinical_validation.json')));
const tracker = JSON.parse(fs.readFileSync(path.join(root, 'data/hypotheses_tracker.json')));
const before = fs.readFileSync(path.join(root, 'data/clinical_validation.json'));
const trial = {nct_id: 'NCT12345678', phase: 'PHASE2', status: 'COMPLETED'};
const row = overrides => ({drug: 'Synthetic hypothesis', status: 'ok', evidence_status: 'current',
  checked_at: '2026-10-24T12:00:00Z', last_successful_at: '2026-10-24T12:00:00Z',
  verdict: 'no_trials_found', trials: [], other_trials: [], query_results: [{status: 'ok'}], ...overrides});
const snapshot = results => ({status: 'partial', checked_at: '2026-10-24T12:00:00Z',
  validated_at: '2026-06-30T12:00:00Z', results});

(async () => {
  const browser = await chromium.launch({headless: true});
  try {
    const page = await browser.newPage();
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    let payload = legacy, unavailable = false;
    await page.route('**/*', async route => {
      const url = new URL(route.request().url());
      if (url.hostname !== 'hypotheses.test') {
        if (evidence && ['cdn.tailwindcss.com', 'fonts.googleapis.com', 'fonts.gstatic.com'].includes(url.hostname)) return route.continue();
        return route.abort();
      }
      if (url.pathname === '/data/clinical_validation.json') return route.fulfill({status: unavailable ? 503 : 200,
        contentType: 'application/json', body: JSON.stringify(payload)});
      if (url.pathname === '/data/hypotheses_tracker.json') return route.fulfill({contentType: 'application/json', body: JSON.stringify(tracker)});
      const local = path.resolve(root, '.' + url.pathname);
      if (!local.startsWith(root + path.sep) || !fs.existsSync(local) || !fs.statSync(local).isFile()) return route.fulfill({status: 404, body: ''});
      const types = {'.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript', '.svg': 'image/svg+xml'};
      return route.fulfill({contentType: types[path.extname(local)] || 'application/octet-stream', body: fs.readFileSync(local)});
    });
    async function load(data) {
      payload = data;
      await page.goto('https://hypotheses.test/hypotheses.html');
      await page.waitForFunction(() => !document.querySelector('#crc-status').textContent.includes('Loading'));
    }
    const content = id => page.locator('#' + id).textContent();
    await load(legacy);
    assert.match(await content('crc-status'), /Legacy snapshot; query success unknown/);
    assert.match(await content('crc-source'), /Legacy snapshot date/);
    assert.doesNotMatch(await content('crc-source'), /Last complete search/);
    assert.equal(await content('crc-none'), '0');
    assert.equal(await content('crc-unknown'), String(Object.keys(legacy.results).length));
    assert.match(await content('crc-coverage'), new RegExp('of ' + tracker.hypotheses.length + ' tracked'));
    assert.doesNotMatch(await content('crc-hd-list'), /Last successful search/);
    const html = fs.readFileSync(path.join(root, 'hypotheses.html'), 'utf8');
    assert.doesNotMatch(html, /repurposing-ready|85% confidence|clinically validated|no trials yet|Strong signal|>✓ /i);
    assert.match(html, /uncalibrated model judgments/);
    assert.equal(await page.locator('.hyp-card').count(), await page.locator('.hyp-card p span').filter({hasText: 'Recorded model rationale:'}).count());

    await load(snapshot({
      h1: row({}),
      h2: row({status: 'error', evidence_status: 'unavailable', verdict: 'unknown', last_successful_at: null, query_results: [{status: 'error'}]}),
      h3: row({status: 'error', evidence_status: 'retained', verdict: 'in_hd_trials', trials: [trial], last_successful_at: '2026-05-01T00:00:00Z'}),
      h4: row({status: 'partial', evidence_status: 'mixed', verdict: 'drug_in_other_trials', other_trials: [trial], other_trial_count_is_lower_bound: true}),
    }));
    assert.equal(await content('crc-none'), '1');
    assert.equal(await content('crc-unknown'), '3');
    assert.equal(await content('crc-hd'), '1');
    assert.equal(await content('crc-other'), '1');
    assert.match(await content('crc-status'), /Search attempt incomplete/);
    assert.doesNotMatch(await content('crc-status'), /queries failed/);
    assert.match(await content('crc-coverage'), /0 of .*4 additional saved records/);
    const nullRow = await page.locator('[data-hypothesis="h2"]').textContent();
    assert.match(nullRow, /Last successful search: unknown/);
    assert.doesNotMatch(nullRow, /2026-06-30/);
    assert.match(await page.locator('[data-hypothesis="h3"]').textContent(), /Cached matches retained/);
    assert.match(await page.locator('[data-hypothesis="h3"]').textContent(), /2026-05-01/);
    const mixed = await page.locator('[data-hypothesis="h4"]').textContent();
    assert.match(mixed, /Current and cached matches may be mixed/);
    assert.match(mixed, /lower bounds/);
    assert.doesNotMatch(mixed, /Results truncated/);
    assert.equal(await page.locator('a[href="https://clinicaltrials.gov/study/NCT12345678"]').count(), 2);

    await load(snapshot({h1: row({trials_truncated: true}), h2: row({trials: {}}),
      h3: row({drug: '<img src=x onerror=alert(1)>', trials: [{nct_id: 'javascript:alert(1)'}]}), h4: null}));
    assert.equal(await content('crc-none'), '0');
    assert.equal(await content('crc-unknown'), '4');
    assert.match(await content('crc-hd-list'), /Results truncated/);
    assert.equal(await page.locator('#crc-hd-list img, #crc-hd-list a[href^="javascript:"]').count(), 0);
    unavailable = true;
    await load(null);
    assert.match(await content('crc-status'), /unavailable.*unknown/);
    assert.equal(await content('crc-none'), '–');
    unavailable = false;

    for (const width of [390, 1440]) {
      await page.setViewportSize({width, height: 1000});
      await load(legacy);
      await page.locator('[data-stage="genetic"].stage-btn').click();
      assert.equal(await page.locator('.hyp-card:visible').count(), 2);
      await page.locator('[data-stage="all"].stage-btn').click();
      if (evidence) {
        await page.waitForFunction(() => window.tailwind && getComputedStyle(document.querySelector('.hyp-card')).backgroundColor === 'rgb(255, 255, 255)');
        await page.evaluate(() => document.fonts.ready);
        fs.mkdirSync(evidence, {recursive: true});
        await page.screenshot({path: path.join(evidence, `hypotheses-${width}.png`)});
        await page.locator('.hyp-card').first().scrollIntoViewIfNeeded();
        await page.screenshot({path: path.join(evidence, `hypotheses-cards-${width}.png`)});
      }
      assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `overflow at ${width}px`);
    }
    assert.deepEqual(errors, []);
    assert.deepEqual(fs.readFileSync(path.join(root, 'data/clinical_validation.json')), before);
    console.log('PASS hypotheses: legacy/null dates, coverage, partial/error/cached states, bounded absence, malformed rows, escaping, filters and desktop/mobile');
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
