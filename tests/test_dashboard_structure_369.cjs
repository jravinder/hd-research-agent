// node tests/test_dashboard_structure_369.cjs [--browser]
// PLAYWRIGHT_MODULE=/path/to/playwright; EVIDENCE_DIR optionally saves screenshots.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const root = path.resolve(__dirname, '..');
const html = fs.readFileSync(path.join(root, 'dashboard.html'), 'utf8');
const headingText = 'Start simple. Go deep only when needed.';
assert.match(html, /<title>Dashboard \| HD Research Hub<\/title>/);
assert.equal((html.match(/<h1\b/g) || []).length, 1);
assert.match(html, /<main\b[^>]*>[\s\S]*<h1\b[^>]*>Start simple\. Go deep only when needed\.<\/h1>/);
assert.equal(html.split(headingText).length - 1, 1, 'reuse the heading, do not duplicate it');
console.log('PASS dashboard source title and heading');

async function render() {
  const {chromium} = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
  const browser = await chromium.launch({headless: true});
  try {
    for (const width of [1440, 390]) {
      for (const entry of ['dashboard.html', 'workspace.html']) {
        const page = await browser.newPage({viewport: {width, height: 900}});
        try {
          await page.route('**/*', async route => {
            const url = new URL(route.request().url());
            if (url.origin !== 'https://dashboard.test') {
              if (['cdn.tailwindcss.com', 'fonts.googleapis.com', 'fonts.gstatic.com'].includes(url.hostname)) return route.continue();
              return route.abort();
            }
            const local = path.resolve(root, '.' + decodeURIComponent(url.pathname));
            if (!local.startsWith(root + path.sep) || !fs.existsSync(local) || !fs.statSync(local).isFile()) {
              return route.fulfill({status: 404, body: ''});
            }
            const types = {'.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json'};
            return route.fulfill({contentType: types[path.extname(local)] || 'application/octet-stream', body: fs.readFileSync(local)});
          });
          await page.goto('https://dashboard.test/' + entry);
          await page.waitForURL('**/dashboard.html');
          assert.equal(await page.title(), 'Dashboard | HD Research Hub');
          const heading = page.getByRole('heading', {level: 1});
          assert.equal(await heading.count(), 1);
          assert.equal(await heading.textContent(), headingText);
          assert.equal(await heading.isVisible(), true);
          assert.equal(await page.locator('main h1').count(), 1);
          await page.waitForFunction(() => getComputedStyle(document.querySelector('main h1')).fontSize === '30px');
          const box = await heading.boundingBox();
          assert.ok(box.width > 0 && box.height > 0 && box.x >= 0 && box.x + box.width <= width, 'heading fits viewport');
          if (process.env.EVIDENCE_DIR) {
            fs.mkdirSync(process.env.EVIDENCE_DIR, {recursive: true});
            await page.screenshot({path: path.join(process.env.EVIDENCE_DIR, `${entry}-${width}.png`)});
          }
          await page.locator('main input[name="q"]').fill('HTT research');
          const [navigation] = await Promise.all([
            page.waitForRequest(request => request.isNavigationRequest() && new URL(request.url()).pathname === '/chat.html'),
            page.getByRole('button', {name: 'Search', exact: true}).click(),
          ]);
          assert.equal(new URL(navigation.url()).searchParams.get('q'), 'HTT research');
          console.log(`PASS ${entry} ${width}px: rendered title, visible H1, search navigation`);
        } finally { await page.close(); }
      }
    }
  } finally { await browser.close(); }
}
if (process.argv.includes('--browser')) render().catch(error => { console.error(error); process.exitCode = 1; });
