// node tests/test_research_workspace.js [--browser]
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const staticRoot = path.resolve(__dirname, '..', process.env.RESEARCH_STATIC_ROOT || '.');
const workspace = require(path.join(staticRoot, 'research-workspace.js'));

const records = [
  {id: 'EXP-001', number: 1, title: 'Abstract triage', question: 'What does IL-6 do?', method: 'Abstract review', summary: 'Unvalidated', limitations: ['No clinical validation'], run_state: 'completed', published_date: '2026-03-27', model: 'llama', report: 'data/experiment_001_report.md', results: 'data/experiment_001_results.json', page: 'experiment-1.html'},
  {id: 'EXP-003', number: 3, title: 'Model comparison', question: 'What changes?', method: 'Full text', summary: 'Synthesis timed out', limitations: ['Incomplete synthesis'], run_state: 'partial', published_date: '2026-04-02', model: 'qwen', report: 'data/experiment_003_report.md', results: null, page: null},
  {id: 'EXP-011', number: 11, title: 'Footwear concept', question: 'Can an outsole change stability?', method: 'Simulation', summary: 'A design study', limitations: ['Unbuilt'], run_state: 'design', published_date: '2026-07-15', model: 'design study', report: 'data/experiment_011_report.md', results: null, page: 'experiment-11.html'},
];

assert.deepEqual(workspace.filterPublications(records, 'IL-6', 'all', 'newest').map(p => p.id), ['EXP-001']);
assert.deepEqual(workspace.filterPublications(records, 'synthesis', 'partial', 'newest').map(p => p.id), ['EXP-003']);
assert.deepEqual(workspace.filterPublications(records, '', 'all', 'oldest').map(p => p.id), ['EXP-001', 'EXP-003', 'EXP-011']);
assert.equal(workspace.filterPublications(records, 'not present', 'all', 'newest').length, 0);
assert.equal(workspace.safeArtifact('javascript:alert(1)'), null);
assert.equal(workspace.safeArtifact('//evil.test/data/results.json'), null);
assert.equal(workspace.safeArtifact('data/../secret.json'), null);
assert.equal(workspace.safeArtifact('data/results.json'), 'data/results.json');
assert.equal(workspace.safeArtifact('experiment-11.html'), 'experiment-11.html');
console.log('PASS workspace search, filters, ordering and artifact safety');

async function browserTests() {
  const {chromium} = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
  const http = require('node:http');
  const root = staticRoot;
  const server = http.createServer((req, res) => {
    const name = new URL(req.url, 'http://localhost').pathname;
    const local = path.join(root, name === '/' ? 'research.html' : name);
    if (!local.startsWith(root + path.sep) || !fs.existsSync(local)) { res.writeHead(404); res.end(); return; }
    res.setHeader('Content-Type', local.endsWith('.js') ? 'text/javascript' : local.endsWith('.css') ? 'text/css' : local.endsWith('.json') ? 'application/json' : 'text/html');
    res.end(fs.readFileSync(local));
  });
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
  const origin = `http://127.0.0.1:${server.address().port}`;
  const browser = await chromium.launch({headless: true});
  try {
    const page = await browser.newPage();
    await page.route('https://**/*', route => route.abort());
    let fail = false;
    await page.route('**/data/research_workspace.json', route => route.fulfill({status: fail ? 503 : 200, contentType: 'application/json', body: JSON.stringify({schema_version: 1, stats: {experiments: 3, publications: 3, papers: 2, full_text_papers: 1, abstract_only_papers: 1, passages: 4, corpus_papers: 5}, publications: records})}));
    const browserList = page.locator('#experiment-browser');
    const summary = browserList.locator('summary');
    async function collapseList() {
      assert.equal(await browserList.evaluate(el => el.open), true);
      await summary.click();
      assert.equal(await browserList.evaluate(el => el.open), false);
    }
    await page.setViewportSize({width: 390, height: 900});
    await page.goto(origin + '/research.html');
    await page.locator('#study-title').waitFor();
    assert.equal(await browserList.evaluate(el => el.open), true, 'first mobile visit exposes experiments');
    assert.ok((await summary.boundingBox()).height >= 44, 'disclosure has a touch-sized target');
    await page.locator('#experiment-list a[data-id="EXP-001"]').click();
    assert.equal(await browserList.evaluate(el => el.open), true, 'selection preserves the visible list');
    assert.equal(await page.evaluate(() => document.activeElement.id), 'study-detail');
    await collapseList();
    await page.locator('#research-search').fill('synthesis');
    assert.equal(await browserList.evaluate(el => el.open), true, 'search reopens a manually collapsed list');
    assert.ok(await page.locator('#experiment-list a[data-id="EXP-003"]').isVisible());
    await page.locator('#research-search').fill('');
    await collapseList();
    await page.locator('#research-state').selectOption('design');
    assert.equal(await browserList.evaluate(el => el.open), true, 'run type reopens the list');
    assert.ok(await page.locator('#experiment-list a[data-id="EXP-011"]').isVisible());
    await page.locator('#research-state').selectOption('all');
    await collapseList();
    await page.locator('#research-sort').selectOption('oldest');
    assert.equal(await browserList.evaluate(el => el.open), true, 'sort reopens the list');
    assert.equal(await page.locator('#experiment-list a').first().getAttribute('data-id'), 'EXP-001');
    await page.locator('#research-search').fill('missing');
    await collapseList();
    await page.locator('#clear-filters').click();
    assert.equal(await browserList.evaluate(el => el.open), true, 'clear filters reopens the list');
    assert.equal(await page.locator('#experiment-list a').count(), 3);
    assert.equal(await page.evaluate(() => document.activeElement.id), 'research-search');
    await page.keyboard.press('Tab');
    assert.equal(await page.evaluate(() => document.activeElement.id), 'research-state');
    assert.equal(await page.locator('#research-state').evaluate(el => getComputedStyle(el).outlineStyle), 'solid');
    for (const width of [320, 390, 680, 681, 720, 760, 761, 1440]) {
      await page.setViewportSize({width, height: 900});
      await page.goto(origin + '/research.html?experiment=NOT-A-STUDY');
      await page.locator('#study-title').waitFor();
      assert.equal(await browserList.evaluate(el => el.open), true, `invalid deep link exposes list at ${width}px`);
      assert.equal(await page.locator('.workspace-layout').evaluate(el => getComputedStyle(el).display), width <= 680 ? 'block' : 'grid');
      await page.locator('#experiment-list a[data-id="EXP-001"]').click();
      assert.equal(await browserList.evaluate(el => el.open), true, `selection keeps list open at ${width}px`);
      if (width <= 680) assert.equal(await page.evaluate(() => document.activeElement.id), 'study-detail');
      assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `overflow at ${width}px`);
    }
    await page.setViewportSize({width: 390, height: 900});
    await page.goto(origin + '/research.html?experiment=EXP-003');
    await page.locator('#study-title').waitFor();
    assert.equal(await browserList.evaluate(el => el.open), true, 'valid mobile deep link preserves visible list');
    await page.setViewportSize({width: 1440, height: 900});
    assert.equal(await page.locator('#study-title').innerText(), 'Model comparison');
    assert.ok((await page.locator('#study-detail').innerText()).includes('Incomplete synthesis'));
    assert.equal(await page.locator('#study-detail a[data-source="results"]').count(), 0);
    assert.ok((await page.locator('#study-chat').getAttribute('href')).includes('EXP-003'));
    await page.locator('#research-search').fill('IL-6');
    await page.waitForURL(url => url.searchParams.get('experiment') === 'EXP-001');
    assert.ok(page.url().includes('experiment=EXP-001'), 'filtered selection must have a shareable URL');
    await page.locator('#research-search').fill('missing');
    assert.equal(await page.locator('#experiment-list a').count(), 0);
    assert.ok(await page.locator('#no-results').isVisible());
    assert.ok(!(await page.locator('#study-detail').isVisible()), 'hidden selection must not contradict empty results');
    await page.locator('#clear-filters').click();
    await page.locator('#research-state').selectOption('design');
    assert.equal(await page.locator('#experiment-list a').count(), 1);
    await page.locator('#experiment-list a').click();
    await page.waitForURL(url => url.searchParams.get('experiment') === 'EXP-011');
    assert.ok(page.url().includes('experiment=EXP-011'));
    await page.locator('#research-state').selectOption('all');
    await page.locator('#experiment-list a[data-id="EXP-001"]').click();
    await page.goBack();
    assert.equal(await page.locator('#study-title').innerText(), 'Footwear concept');
    records[2].title = '<img src=x onerror="window.xss=true">';
    records[2].page = 'javascript:alert(1)';
    await page.reload();
    await page.locator('#study-title').waitFor();
    assert.equal(await page.locator('#study-title img').count(), 0);
    assert.equal(await page.locator('#study-detail a[href^="javascript:"]').count(), 0);
    assert.equal(await page.evaluate(() => window.xss), undefined);
    for (const width of [320, 390, 1440]) {
      await page.setViewportSize({width, height: 900});
      assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `overflow at ${width}px`);
    }
    fail = true;
    await page.reload();
    await page.locator('#load-error').waitFor({state: 'visible'});
    fail = false;
    await page.locator('#retry-load').click();
    await page.locator('#study-title').waitFor();
    assert.ok(!(await page.locator('#load-error').isVisible()));
    console.log('PASS Chromium: visible mobile list, collapsed-list filters/reset, focus, 680px boundary, selection/history, empty/retry, escaped content, 320/390/680/681/720/760/761/1440px');
  } finally {
    await browser.close();
    await new Promise(resolve => server.close(resolve));
  }
}
if (process.argv.includes('--browser')) browserTests().catch(error => { console.error(error); process.exitCode = 1; });
