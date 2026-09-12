// Offline: node tests/test_chat_rendering.js
// Chromium: PLAYWRIGHT_MODULE=/path/to/playwright node tests/test_chat_rendering.js --browser
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const html = fs.readFileSync(path.join(__dirname, '../chat.html'), 'utf8');
const formatter = html.slice(html.indexOf('function formatResponse('), html.indexOf('// Image upload wiring'));
const sources = html.slice(html.indexOf('function renderSources('), html.indexOf('function renderTools('));
const payload = '<img src="data:image/png;base64,broken" onerror="window.__chatSecurityFlag=true">';
const context = vm.createContext({
  // Only the original escapeHtml helper needs a DOM for text serialization.
  document: { createElement: () => ({
    textContent: '',
    get innerHTML() {
      return this.textContent.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
    },
  }) },
});
vm.runInContext(formatter + sources, context);

const tests = [
  ['raw model HTML is text', () => {
    const output = context.formatResponse(payload);
    assert.ok(!output.includes('<img'), output);
    assert.ok(output.includes('&lt;img'), output);
  }],
  ['formatting cannot activate nested HTML', () => {
    const output = context.formatResponse(`**${payload}** *<svg onload="window.__chatSecurityFlag=true">*`);
    assert.ok(!/<(?:img|svg)\b/.test(output), output);
    assert.ok(output.includes('<strong>&lt;img'), output);
  }],
  ['encoded HTML stays encoded', () => {
    assert.ok(context.formatResponse('&lt;img src=x onerror=flag()&gt;').includes('&amp;lt;img'));
  }],
  ['markdown and numeric citations survive', () => {
    const output = context.formatResponse('**Evidence** and *limits* [12345678]\n\nNext line\nMore');
    assert.ok(output.includes('<strong>Evidence</strong>'));
    assert.ok(output.includes('<em>limits</em>'));
    assert.ok(output.includes('href="https://pubmed.ncbi.nlm.nih.gov/12345678/"'));
    assert.ok(output.includes('</p><p class="mt-3">Next line<br>More'));
  }],
  ['PMID-prefixed citations are linked', () => {
    const output = context.formatResponse('[PMID 12345678]');
    assert.ok(output.includes('href="https://pubmed.ncbi.nlm.nih.gov/12345678/"'), output);
    assert.ok(output.includes('>[PMID 12345678]</a>'), output);
  }],
  ['source titles cannot break out of attributes', () => {
    const output = context.renderSources([{pmid: '12345678', title: 'Figure" onmouseover="window.__chatSecurityFlag=true'}]);
    assert.ok(!output.includes(' onmouseover="'), output);
    assert.ok(output.includes('&quot;'), output);
  }],
];

async function main() {
  if (process.argv.includes('--browser')) {
    const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
    const browser = await chromium.launch({headless: true});
    try {
      const page = await browser.newPage();
      await page.route('**/*', route => route.abort());
      await page.setContent('<main id="response"></main>');
      await page.addScriptTag({content: formatter + sources});
      await page.evaluate(input => {
        window.__chatSecurityFlag = false;
        document.getElementById('response').innerHTML = formatResponse(input);
      }, `${payload}\n\n**Evidence** [12345678] [PMID 87654321]`);
      // Allow an actual image error event to fire; no production network is used.
      await page.waitForTimeout(100);
      const result = await page.evaluate(() => ({
        onerrorExecuted: window.__chatSecurityFlag,
        imageElements: document.querySelectorAll('#response img').length,
        citations: [...document.querySelectorAll('#response a')].map(a => a.href),
        bold: document.querySelector('#response strong')?.textContent,
      }));
      console.log(JSON.stringify(result));
      assert.equal(result.onerrorExecuted, false, 'model HTML executed onerror');
      assert.equal(result.imageElements, 0);
      assert.deepEqual(result.citations, [
        'https://pubmed.ncbi.nlm.nih.gov/12345678/',
        'https://pubmed.ncbi.nlm.nih.gov/87654321/',
      ]);
      assert.equal(result.bold, 'Evidence');
      console.log('PASS Chromium: no model HTML execution; citations and formatting preserved');
    } finally {
      await browser.close();
    }
    return;
  }
  let failures = 0;
  for (const [name, run] of tests) {
    try { run(); console.log(`PASS ${name}`); }
    catch (error) { failures++; console.error(`FAIL ${name}: ${error.message}`); }
  }
  console.log(`${tests.length} rendering tests, ${failures} failures`);
  process.exitCode = failures ? 1 : 0;
}

main().catch(error => { console.error(error); process.exitCode = 1; });
