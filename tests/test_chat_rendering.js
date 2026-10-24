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
  ['source cards distinguish category from completion state', () => {
    for (const [category, run_state, label] of [
      ['analysis', 'completed', 'Completed analysis'],
      ['analysis', 'partial', 'Partial analysis'],
      ['concept', 'design', 'Design concept'],
      ['concept', 'completed', 'Completed concept'],
      ['project_note', 'completed', 'Completed project note'],
      ['project_note', 'partial', 'Partial project note'],
    ]) {
      const output = context.renderSources([{source_kind: 'experiment', experiment_id: 'EXP-026', category, run_state}]);
      assert.ok(output.includes(label), output);
      if (category !== 'analysis') assert.ok(!output.includes('analysis'), output);
    }
  }],
  ['missing and malicious categories render as saved records', () => {
    for (const category of [undefined, null, '', 'unknown', payload, '__proto__', 'constructor', [], {}]) {
      const output = context.renderSources([{source_kind: 'experiment', experiment_id: 'EXP-026',
        category, run_state: 'completed', title: payload}]);
      assert.ok(output.includes('Saved record'), output);
      assert.ok(!output.includes('Completed analysis'), output);
      assert.ok(!output.includes('<img'), output);
    }
  }],
  ['source footer carries safe experiment artifacts and paper details', () => {
    const output = context.renderSources([
      {source_kind: 'experiment', experiment_id: 'EXP-011', title: payload, run_state: 'design',
        source_url: 'javascript:alert(1)', report: 'data/experiment_011_chorea_footwear_report.md',
        results: '//evil.example/results.json', page: 'experiment-11.html'},
      {pmid: '123', title: payload, section: 'Methods', source_kind: 'full_text', excerpt: payload,
        source_url: 'https://pmc.ncbi.nlm.nih.gov/articles/PMC456/'},
      {pmid: '//evil.example', source_url: 'javascript:alert(1)'},
    ]);
    assert.ok(output.includes('href="research.html?experiment=EXP-011"'));
    assert.ok(output.includes('href="data/experiment_011_chorea_footwear_report.md"'));
    assert.ok(output.includes('href="experiment-11.html"'));
    assert.ok(output.includes('href="https://pmc.ncbi.nlm.nih.gov/articles/PMC456/"'));
    assert.ok(output.includes('href="index.html?search=123&amp;coverage=all#papers"'));
    assert.ok(output.includes('View in Papers'));
    assert.ok(output.includes('<details'));
    assert.ok(output.includes('Methods'));
    assert.ok(!output.includes('<img'));
    assert.ok(!output.includes('href="javascript:'));
    assert.ok(!output.includes('evil.example'));
    assert.equal((context.renderSources(Array.from({length: 12}, (_, i) => ({pmid: String(i + 1)}))).match(/<details/g) || []).length, 8);
  }],
  ['conversation requests retain bounded successful text turns', async () => {
    const requests = [];
    let ok = true;
    const sendContext = vm.createContext({
      history: [], pendingImageB64: null, pendingImageName: '',
      requestPending: false, chipRailEl: {querySelectorAll() { return []; }},
      chatInput: {value: '', focus() {}}, sendBtn: {}, statusEl: {}, corpusCountEl: {},
      document: {getElementById() { return {style: {}}; }},
      addMessage() {}, addTyping() {}, removeTyping() {}, getPersona() { return 'learner'; },
      clearPendingImage() { sendContext.pendingImageB64 = null; },
      async fetch(url, options) {
        requests.push(JSON.parse(options.body));
        return {ok, async json() { return ok ? {response: 'x'.repeat(16000)} : {error: 'Unavailable'}; }};
      },
    });
    const start = html.indexOf("imageClear.addEventListener('click', clearPendingImage);")
      + "imageClear.addEventListener('click', clearPendingImage);".length;
    vm.runInContext(html.slice(start, html.indexOf('function askSuggestion(')), sendContext);
    await sendContext.sendMessage('Explain EXP-001');
    assert.deepEqual(requests[0].history, []);
    for (let i = 0; i < 5; i++) await sendContext.sendMessage('What supports that?');
    assert.ok(sendContext.history.length <= 6, 'in-memory history must be bounded');
    for (const request of requests) {
      assert.ok(request.history.length <= 6);
      assert.ok(request.history.reduce((n, t) => n + Array.from(t.content).length, 0) <= 12000);
      assert.ok(request.history.every(t => Array.from(t.content).length <= 8000));
      assert.ok(request.history.every(t => Object.keys(t).sort().join(',') === 'content,role'));
    }
    assert.equal(requests[1].history[0].content, 'Explain EXP-001');
    const beforeFailure = JSON.stringify(sendContext.history);
    ok = false;
    await sendContext.sendMessage('Failed request');
    assert.equal(JSON.stringify(sendContext.history), beforeFailure);
    ok = true;
    sendContext.pendingImageB64 = 'CURRENT_IMAGE_BYTES';
    sendContext.pendingImageName = 'figure.png';
    await sendContext.sendMessage('');
    assert.equal(requests.at(-1).image_b64, 'CURRENT_IMAGE_BYTES');
    await sendContext.sendMessage('What about that figure?');
    assert.ok(!('image_b64' in requests.at(-1)));
    assert.ok(!JSON.stringify(requests.at(-1).history).includes('CURRENT_IMAGE_BYTES'));
    assert.ok(requests.at(-1).history.some(t => t.content.includes('not retained')));
    const unicode = sendContext.boundedHistory([
      {role: 'user', content: '\u{1f600}'.repeat(8001)},
      {role: 'assistant', content: 'a'.repeat(4000)},
    ]);
    assert.equal(Array.from(unicode[0].content).length, 8000);
    assert.equal(unicode.length, 2);
  }],
  ['experiment query handoff submits the exact EXP identifier', () => {
    const submitted = [];
    const question = 'What evidence supports EXP-2026-017?';
    let cleared;
    const handoff = vm.createContext({
      URLSearchParams, chatInput: {},
      window: {location: {search: '?q=' + encodeURIComponent(question), pathname: '/chat.html'},
        history: {replaceState(a, b, url) { cleared = url; }}},
      setTimeout(fn) { fn(); }, sendMessage(q) { submitted.push(q); },
    });
    const start = html.indexOf('// Home-page persona cards');
    vm.runInContext(html.slice(start, html.indexOf('</script>', start)), handoff);
    assert.deepEqual(submitted, [question]);
    assert.equal(cleared, '/chat.html');
  }],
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
    const output = context.formatResponse('**Evidence** and *limits* [12345678]\n\nNext line\nMore', [{pmid: '12345678'}]);
    assert.ok(output.includes('<strong>Evidence</strong>'));
    assert.ok(output.includes('<em>limits</em>'));
    assert.ok(output.includes('href="https://pubmed.ncbi.nlm.nih.gov/12345678/"'));
    assert.ok(output.includes('</p><p class="mt-3">Next line<br>More'));
  }],
  ['PMID-prefixed citations are linked', () => {
    for (const token of ['[PMID 12345678]', '[pmid:12345678]', '[PmId : 12345678]', '[PMID12345678]']) {
      const output = context.formatResponse(token, [{pmid: 12345678}]);
      assert.ok(output.includes('href="https://pubmed.ncbi.nlm.nih.gov/12345678/"'), output);
      assert.ok(output.includes('>' + token + '</a>'), output);
    }
  }],
  ['citations without paper sources remain plain text', () => {
    for (const supplied of [undefined, [], null, {}, [null, {}, {pmid: '123', source_kind: 'experiment_finding'}]]) {
      const output = context.formatResponse('[123] [PMID 123] ' + payload, supplied);
      assert.ok(!output.includes('<a '), output);
      assert.ok(output.includes('[123] [PMID 123] &lt;img'), output);
    }
  }],
  ['only supported canonical positive PMIDs become links', () => {
    const output = context.formatResponse('[000123] [PMID 456] [789] [0] [000] [1234567890] [999]', [
      {pmid: ' 00123 '}, {pmid: 456}, {pmid: '789', source_kind: 'experiment_finding'},
      {pmid: 0}, {pmid: '1234567890'}, {pmid: '999" onclick="alert(1)'},
    ]);
    assert.equal((output.match(/<a /g) || []).length, 2);
    assert.ok(output.includes('href="https://pubmed.ncbi.nlm.nih.gov/123/"'));
    assert.ok(output.includes('>[000123]</a>'));
    assert.ok(output.includes('href="https://pubmed.ncbi.nlm.nih.gov/456/"'));
    assert.ok(output.includes('[789] [0] [000] [1234567890] [999]'));
    assert.ok(context.formatResponse('[123]', [{pmid: '000123'}]).includes('/123/'));
    assert.ok(!context.formatResponse('[456]', [{pmid: '123'}]).includes('<a '));
  }],
  ['raw PMID length is bounded before normalization and grouped citations stay plain', () => {
    assert.ok(!context.formatResponse('[123]', [{pmid: '0000000123'}]).includes('<a '));
    for (const token of ['[0000000123]', '[pmid:0000000123]', '[123, 456]', '[PMID 123; PMID 456]']) {
      assert.equal(context.formatResponse(token, [{pmid: '123'}, {pmid: '456'}]), '<p>' + token + '</p>');
    }
    assert.ok(context.formatResponse('[000000123]', [{pmid: '000000123'}]).includes('/123/'));
  }],
  ['assistant messages pass their retrieved sources to the formatter', () => {
    const received = [];
    const messages = [];
    const messageContext = vm.createContext({
      document: {createElement: () => ({})}, messagesEl: {appendChild(node) { messages.push(node.innerHTML); }},
      formatResponse(text, supplied) { received.push({text, supplied}); return ''; },
      renderSources() { return ''; }, renderTools() { return ''; }, renderCitationWarning() { return ''; },
    });
    vm.runInContext(html.slice(html.indexOf('function addMessage('), html.indexOf('// Progressive status messages')), messageContext);
    const supplied = [{pmid: '123'}];
    messageContext.addMessage('assistant', '[123]', {sources: supplied});
    assert.equal(received[0].text, '[123]');
    assert.equal(received[0].supplied, supplied);
    messageContext.addMessage('assistant', 'Fallback response');
    for (const message of messages) {
      assert.ok(message.includes('Research response'));
      assert.ok(!message.includes('Grounded response'));
    }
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
        document.getElementById('response').innerHTML = formatResponse(input, [
          {pmid: '012345678'}, {pmid: 87654321}, {pmid: '0000000456'},
          {pmid: '789', source_kind: 'experiment_finding'},
        ]);
      }, `${payload}\n\n**Evidence** [012345678] [pmid: 87654321] [456] [789] [00012345678]`);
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
      assert.ok((await page.locator('#response').innerText()).includes('[456] [789] [00012345678]'));
      await page.evaluate(() => {
        document.getElementById('response').innerHTML = formatResponse('[123] [PMID 456]');
      });
      assert.equal(await page.locator('#response a').count(), 0);
      assert.equal(await page.locator('#response').innerText(), '[123] [PMID 456]');
      console.log('PASS Chromium: no model HTML execution; citations and formatting preserved');
      for (const width of [375, 1280]) {
        await page.setViewportSize({width, height: 800});
        await page.evaluate(input => {
          document.getElementById('response').innerHTML = renderSources([
            {source_kind: 'experiment', experiment_id: 'EXP-011', title: input, run_state: 'design',
              source_url: 'javascript:alert(1)', report: 'data/experiment_011_chorea_footwear_report.md',
              page: 'experiment-11.html', results: 'data/../../evil.json'},
            {pmid: '12345678', title: input, section: 'Methods', excerpt: input,
              source_kind: 'full_text', source_url: 'https://pmc.ncbi.nlm.nih.gov/articles/PMC456/'},
          ]);
        }, payload);
        await page.locator('summary').first().click();
        assert.equal(await page.locator('details').first().evaluate(node => node.open), true);
        await page.locator('summary').nth(1).click();
        const sourceResult = await page.evaluate(() => ({
          links: [...document.querySelectorAll('#response a')].map(a => a.getAttribute('href')),
          unsafe: [...document.querySelectorAll('#response *')].some(n => n.hasAttribute('onerror')),
          images: document.querySelectorAll('#response img').length,
          overflow: document.documentElement.scrollWidth > innerWidth,
          executed: window.__chatSecurityFlag,
          safeExternal: [...document.querySelectorAll('#response a[target="_blank"]')].every(a => a.rel.includes('noopener') && a.rel.includes('noreferrer')),
        }));
        assert.deepEqual(sourceResult.links, [
          'research.html?experiment=EXP-011', 'data/experiment_011_chorea_footwear_report.md',
          'experiment-11.html', 'https://pubmed.ncbi.nlm.nih.gov/12345678/',
          'https://pmc.ncbi.nlm.nih.gov/articles/PMC456/',
        ]);
        assert.equal(sourceResult.unsafe, false);
        assert.equal(sourceResult.images, 0);
        assert.equal(sourceResult.executed, false);
        assert.equal(sourceResult.overflow, false);
        assert.equal(sourceResult.safeExternal, true);
      }
      console.log('PASS Chromium: source links, disclosures and attack escaping at mobile/desktop widths');
      for (const [category, expected] of [
        ['analysis', 'Completed analysis'], ['concept', 'Completed concept'],
        ['project_note', 'Completed project note'], [null, 'Saved record'],
        [payload, 'Saved record'], ['__proto__', 'Saved record'],
      ]) {
        await page.evaluate(({category, payload}) => {
          document.getElementById('response').innerHTML = renderSources([
            {source_kind: 'experiment', experiment_id: 'EXP-026', run_state: 'completed', category, title: payload},
          ]);
        }, {category, payload});
        await page.locator('summary').click();
        assert.ok((await page.locator('#response').innerText()).includes(expected));
        assert.equal(await page.locator('#response img, #response [onerror]').count(), 0);
        assert.equal(await page.evaluate(() => window.__chatSecurityFlag), false);
      }
      console.log('PASS Chromium: category-aware labels and safe unknown-category fallback');
    } finally {
      await browser.close();
    }
    return;
  }
  let failures = 0;
  for (const [name, run] of tests) {
    try { await run(); console.log(`PASS ${name}`); }
    catch (error) { failures++; console.error(`FAIL ${name}: ${error.message}`); }
  }
  console.log(`${tests.length} rendering tests, ${failures} failures`);
  process.exitCode = failures ? 1 : 0;
}

main().catch(error => { console.error(error); process.exitCode = 1; });
