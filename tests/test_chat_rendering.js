// Offline: node tests/test_chat_rendering.js
// Chromium: PLAYWRIGHT_MODULE=/path/to/playwright node tests/test_chat_rendering.js --browser
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const html = fs.readFileSync(path.join(__dirname, '../chat.html'), 'utf8');
const formatter = html.slice(html.indexOf('function formatResponse('), html.indexOf('// Image upload wiring'));
const sources = html.slice(html.indexOf('function renderSources('), html.indexOf('function renderTools('));
const labels = html.slice(html.indexOf('function responseLabel('), html.indexOf('// Progressive status messages'));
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
vm.runInContext(formatter + sources + labels, context);

const tests = [
  ['assistant label distinguishes research, fallback, and safety responses', () => {
    assert.equal(context.responseLabel({answerStatus: 'complete', sources: [{pmid: '12345678'}]}), 'Research response');
    assert.equal(context.responseLabel({answerStatus: 'complete', sources: []}), 'Research response');
    assert.equal(context.responseLabel({answerStatus: 'source_fallback', sources: []}), 'Answer unavailable');
    assert.equal(context.responseLabel({answerStatus: 'source_fallback', sources: [{pmid: '12345678'}]}), 'Source summary');
    assert.equal(context.responseLabel({guardrail: 'medical_advice_redirect'}), 'Safety redirect');
    assert.equal(context.responseLabel({answerStatus: 'unavailable'}), 'Service unavailable');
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
    let guardrail = false;
    const sendContext = vm.createContext({
      history: [], pendingImageB64: null, pendingImageName: '',
      chatInput: {value: '', focus() {}}, sendBtn: {}, statusEl: {}, corpusCountEl: {},
      document: {getElementById() { return {style: {}}; }},
      addMessage() {}, addTyping() {}, removeTyping() {}, getPersona() { return 'learner'; },
      clearPendingImage() { sendContext.pendingImageB64 = null; },
      async fetch(url, options) {
        requests.push(JSON.parse(options.body));
        return {ok, async json() {
          if (!ok) return {error: 'Unavailable'};
          return guardrail ? {response: 'Please talk to your care team.', guardrail: 'medical_advice_redirect'}
                           : {response: 'x'.repeat(16000)};
        }};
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
    // agy r3 #1: a guardrail exchange is not kept, so later questions are screened alone.
    guardrail = true;
    await sendContext.sendMessage('Should I stop taking my medication?');
    assert.equal(JSON.stringify(sendContext.history), beforeFailure);
    guardrail = false;
    sendContext.pendingImageB64 = 'CURRENT_IMAGE_BYTES';
    sendContext.pendingImageName = 'Jane_Doe_genetic_test.png';
    await sendContext.sendMessage('');
    assert.equal(requests.at(-1).image_b64, 'CURRENT_IMAGE_BYTES');
    await sendContext.sendMessage('What about that figure?');
    assert.ok(!('image_b64' in requests.at(-1)));
    assert.ok(!JSON.stringify(requests.at(-1).history).includes('CURRENT_IMAGE_BYTES'));
    assert.ok(!JSON.stringify(requests.at(-1).history).includes('Jane_Doe_genetic_test.png'));
    assert.ok(requests.at(-1).history.some(t => t.content.includes('not retained')));
    const unicode = sendContext.boundedHistory([
      {role: 'user', content: '\u{1f600}'.repeat(8001)},
      {role: 'assistant', content: 'a'.repeat(4000)},
    ]);
    assert.equal(Array.from(unicode[0].content).length, 8000);
    assert.equal(unicode.length, 2);
  }],
  ['experiment query handoff submits the exact EXP identifier from this site only', () => {
    const question = 'What evidence supports EXP-2026-017?';
    const start = html.indexOf('// Home-page persona cards');
    const run = (referrer) => {
      const submitted = [];
      let cleared;
      const chatInput = {};
      const handoff = vm.createContext({
        URLSearchParams, URL, chatInput, document: {referrer},
        window: {location: {search: '?q=' + encodeURIComponent(question), pathname: '/chat.html',
          origin: 'https://hdresearch.xyz'},
          history: {replaceState(a, b, url) { cleared = url; }}},
        setTimeout(fn) { fn(); }, sendMessage(q) { submitted.push(q); },
      });
      vm.runInContext(html.slice(start, html.indexOf('</script>', start)), handoff);
      return {submitted, cleared, value: chatInput.value};
    };
    const own = run('https://hdresearch.xyz/index.html');
    assert.deepEqual(own.submitted, [question]);
    assert.equal(own.cleared, '/chat.html');
    // A link or hidden frame on another site, or no referrer, only prefills.
    for (const referrer of ['https://evil.example/', '']) {
      const other = run(referrer);
      assert.deepEqual(other.submitted, []);
      assert.equal(other.value, question);
      assert.equal(other.cleared, '/chat.html');
    }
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
    const output = context.formatResponse('**Evidence** and *limits* [12345678]\n\nNext line\nMore');
    assert.ok(output.includes('<strong>Evidence</strong>'));
    assert.ok(output.includes('<em>limits</em>'));
    assert.ok(output.includes('href="https://pubmed.ncbi.nlm.nih.gov/12345678/"'));
    assert.ok(output.includes('</p><p class="mt-3">Next line<br>More'));
  }],
  ['bullets become lists, mixed citations and trial numbers are linked', () => {
    const output = context.formatResponse('**Trials**\n- One [h033, PMID: 12345678]\n- *Two* NCT01234567\n\nAfter');
    assert.equal((output.match(/<li>/g) || []).length, 2);
    assert.ok(output.includes('<li><em>Two</em>'), output);
    assert.ok(output.includes('href="https://pubmed.ncbi.nlm.nih.gov/12345678/"'), output);
    assert.ok(output.includes('href="https://clinicaltrials.gov/study/NCT01234567"'), output);
    assert.ok(output.includes('</ul><p class="mt-3">After'), output);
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

      // The newest question and answer sit first, on screen, with no scrolling.
      const chat = await browser.newPage({viewport: {width: 390, height: 800}});
      await chat.route('**/*', route => {
        const url = new URL(route.request().url());
        if (url.pathname === '/chat.html') return route.fulfill({contentType: 'text/html', body: html});
        if (url.pathname === '/shared.css') {
          return route.fulfill({contentType: 'text/css', body: fs.readFileSync(path.join(__dirname, '../shared.css'), 'utf8')});
        }
        if (url.pathname === '/api/chat') {
          const {message} = route.request().postDataJSON();
          return route.fulfill({json: {response: `Answer to ${message}. ` + 'Detail. '.repeat(600), answer_status: 'complete'}});
        }
        return route.abort();
      });
      await chat.goto('https://hd.test/chat.html');
      for (const question of ['first question', 'second question']) {
        await chat.fill('#chat-input', question);
        await chat.press('#chat-input', 'Enter');
        await chat.waitForFunction(q => document.querySelector('.exchange .answer')?.innerText.includes(q), question);
      }
      const order = await chat.locator('.exchange-question').allInnerTexts();
      assert.deepEqual(order, ['second question', 'first question']);
      const top = await chat.locator('.exchange').first().evaluate(el => el.getBoundingClientRect().top);
      assert.ok(top >= 0 && top < 800, `newest exchange must be on screen, top was ${top}`);
      assert.equal(await chat.evaluate(() => document.getElementById('typing')), null);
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
