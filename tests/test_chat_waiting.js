// node tests/test_chat_waiting.js [--browser]
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const html = fs.readFileSync(path.join(__dirname, '../chat.html'), 'utf8');
const indicator = html.slice(html.indexOf('// Progressive status messages'), html.indexOf('function formatResponse('));
const forbidden = /searching|composing|picking|reading|wrapping|thinking|Gemma|AI Studio|citations/i;

async function testSubmissionLock() {
  const code = html.slice(html.indexOf('function boundedHistory('), html.indexOf("chatForm.addEventListener('submit'"));
  const chips = [{disabled: false}, {disabled: false}];
  const requests = [], messages = [];
  let typing = 0;
  const context = vm.createContext({
    document: {getElementById() { return null; }},
    chipRailEl: {querySelectorAll() { return chips; }},
    chatInput: {value: '', focus() {}}, sendBtn: {disabled: false},
    statusEl: {}, corpusCountEl: {}, history: [],
    pendingImageB64: null, pendingImageName: '',
    getPersona: () => 'learner', clearPendingImage() {},
    addMessage(role, content) { messages.push({role, content}); },
    addTyping() { typing++; }, removeTyping() { typing = 0; },
    fetch(url, options) { return new Promise((resolve, reject) => requests.push({resolve, reject, payload: JSON.parse(options.body)})); },
  });
  vm.runInContext((html.match(/let requestPending = false;/)?.[0] || '') + '\n' + code, context);
  const suggestion = {querySelector() { return {textContent: 'Suggestion'}; }};
  const first = context.sendMessage('First');
  context.askSuggestion(suggestion);
  context.sendMessage('Duplicate submit');
  assert.equal(requests.length, 1, 'all submission paths must share a pending guard');
  assert.equal(messages.length, 1, 'blocked submissions must not append messages');
  assert.equal(typing, 1);
  assert.equal(context.sendBtn.disabled, true);
  assert.ok(chips.every(chip => chip.disabled), 'suggestions disabled while pending');
  let finishJson;
  requests[0].resolve({ok: true, json: () => new Promise(resolve => { finishJson = resolve; })});
  await new Promise(resolve => setImmediate(resolve));
  context.askSuggestion(suggestion);
  assert.equal(requests.length, 1, 'pending includes response parsing');
  finishJson({response: 'Answer', answer_status: 'complete'});
  await first;
  assert.equal(context.history.length, 2);
  assert.equal(context.statusEl.textContent, 'Response ready');
  for (const failure of ['http', 'network', 'json']) {
    const attempt = context.sendMessage('Retry ' + failure);
    const request = requests.at(-1);
    if (failure === 'network') request.reject(new Error('offline'));
    else request.resolve({ok: failure !== 'http', json: async () => {
      if (failure === 'json') throw new Error('invalid JSON');
      return {error: 'unavailable'};
    }});
    await attempt;
    assert.equal(context.sendBtn.disabled, false);
    assert.ok(chips.every(chip => !chip.disabled), failure + ' releases suggestions');
    assert.equal(typing, 0);
    assert.equal(context.statusEl.textContent, 'Request failed. Please try again.');
    assert.equal(context.history.length, 2, 'failed turns do not enter history');
  }
  assert.equal(requests.length, 4, 'retry works after success and each failure');
  console.log('PASS submission lock: suggestions, duplicate submit, parsing, success/error cleanup and retry');
}

async function main() {
  await testSubmissionLock();
  assert.ok(!forbidden.test(indicator), 'waiting indicator must not infer backend stages or model identity');
  if (process.argv.includes('--browser')) {
    const {chromium} = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
    const browser = await chromium.launch({headless: true});
    try {
      await testFullPageStatus(browser);
      const page = await browser.newPage();
      await page.setContent('<main id="messages"></main>');
      await page.clock.install();
      await page.addScriptTag({content: 'const messagesEl = document.getElementById("messages");\n' + indicator});
      await page.evaluate(() => addTyping());
      for (const seconds of [4, 9, 16, 22, 32, 120]) {
        await page.clock.runFor((seconds - (await page.evaluate(() => Number(document.getElementById('typing-elapsed').textContent.slice(0, -1))))) * 1000);
        assert.equal(await page.locator('#typing-phase').innerText(), 'Waiting for a response.');
        assert.equal(await page.locator('#typing-elapsed').innerText(), seconds.toFixed(1) + 's');
        assert.ok(!forbidden.test(await page.locator('#typing').innerText()));
      }
      await page.evaluate(() => removeTyping());
      assert.equal(await page.locator('#typing').count(), 0);
      assert.equal(await page.evaluate(() => _typingTimer), null);
      await page.clock.runFor(1000);
      console.log('PASS Chromium: neutral waiting through 120 seconds; timer removed');
      // Run the production submission and chip renderers against real DOM controls.
      await page.goto('about:blank');
      const statusMarkup = html.match(/<span[^>]*id="status"[^>]*>[^<]*<\/span>/)[0];
      await page.setContent(statusMarkup + '<input id="input"><button id="send">Send</button><div id="chips"></div><button id="reading">Reading position</button>');
      const submission = html.slice(html.indexOf('function boundedHistory('), html.indexOf("chatForm.addEventListener('submit'"));
      const chipRenderer = html.slice(html.indexOf('function renderChips('), html.indexOf('function renderGreeting('));
      await page.addScriptTag({content: `
        let requestPending = false, history = [], pendingImageB64 = null, pendingImageName = '';
        const chatInput = document.getElementById('input'), sendBtn = document.getElementById('send');
        const statusEl = document.getElementById('status'), chipRailEl = document.getElementById('chips');
        const corpusCountEl = {}, CHIPS = {learner: ['First', 'Second']};
        const getPersona = () => 'learner';
        const addMessage = () => {}, addTyping = () => {}, removeTyping = () => {}, clearPendingImage = () => {};
        window.requests = [];
        window.fetch = () => new Promise((resolve, reject) => window.requests.push({resolve, reject}));
        ${submission}
        ${chipRenderer}
        renderChips('learner');
      `});
      const status = page.locator('#status');
      assert.equal(await status.getAttribute('role'), 'status');
      assert.equal(await status.getAttribute('aria-live'), 'polite');
      assert.equal(await status.getAttribute('aria-atomic'), 'true');
      await page.locator('#chips button').first().click();
      await page.evaluate(() => { renderChips('learner'); askSuggestion(document.querySelector('#chips button')); sendMessage('Duplicate'); });
      assert.equal(await page.evaluate(() => requests.length), 1);
      assert.equal(await page.locator('#chips button:disabled').count(), 2);
      assert.equal(await status.innerText(), 'Waiting for response');
      await page.locator('#reading').focus();
      await page.evaluate(() => requests[0].resolve({ok: true, json: async () => ({response: 'Full answer must not be announced here', answer_status: 'complete'})}));
      await page.waitForFunction(() => document.getElementById('status').textContent === 'Response ready');
      assert.equal(await page.locator('#chips button:disabled').count(), 0);
      assert.equal(await page.evaluate(() => document.activeElement.id), 'reading');
      await page.locator('#chips button').first().click();
      await page.locator('#reading').focus();
      await page.evaluate(() => requests[1].reject(new Error('offline')));
      await page.waitForFunction(() => document.getElementById('status').textContent === 'Request failed. Please try again.');
      assert.equal(await page.locator('#send').isDisabled(), false);
      assert.equal(await page.locator('#chips button:disabled').count(), 0);
      assert.equal(await page.evaluate(() => document.activeElement.id), 'reading');
      assert.equal(await page.locator('#status').count(), 1);
      console.log('PASS Chromium: submission lock, regenerated chips, persistent polite completion/error status, no focus movement');
    } finally { await browser.close(); }
    return;
  }
  let now = 0;
  let tick;
  let cleared = 0;
  const nodes = {};
  const context = vm.createContext({
    performance: {now: () => now},
    setInterval(fn) { tick = fn; return 1; },
    clearInterval() { cleared++; },
    document: {
      createElement() { return {remove() { delete nodes.typing; }}; },
      getElementById(id) { return nodes[id]; },
    },
    messagesEl: {appendChild(node) {
      nodes.typing = node;
      nodes['typing-elapsed'] = {textContent: '0.0s'};
      nodes['typing-phase'] = {textContent: 'Waiting for a response.'};
    }},
  });
  vm.runInContext(indicator, context);
  context.addTyping();
  assert.ok(nodes.typing.innerHTML.includes('Request pending'));
  for (const seconds of [4, 9, 16, 22, 32, 120]) {
    now = seconds * 1000;
    tick();
    assert.equal(nodes['typing-elapsed'].textContent, seconds.toFixed(1) + 's');
    assert.equal(nodes['typing-phase'].textContent, 'Waiting for a response.');
  }
  context.removeTyping();
  assert.equal(nodes.typing, undefined);
  assert.equal(cleared, 1);
  assert.equal(vm.runInContext('_typingTimer', context), null);
  console.log('PASS waiting timer: neutral text and cleanup');
}

async function testFullPageStatus(browser) {
  const page = await browser.newPage();
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  let receiveRequest;
  let requestCount = 0;
  await page.route('**/*', async route => {
    const url = new URL(route.request().url());
    if (url.origin === 'https://hd.test' && url.pathname === '/api/chat') {
      requestCount++;
      receiveRequest(route);
      return;
    }
    const types = {'/chat.html': 'text/html', '/shared.js': 'text/javascript', '/analytics.js': 'text/javascript', '/shared.css': 'text/css'};
    if (url.origin === 'https://hd.test' && types[url.pathname]) {
      return route.fulfill({contentType: types[url.pathname], body: fs.readFileSync(path.join(__dirname, '..', url.pathname.slice(1)))});
    }
    // Full local scripts, but no third-party scripts or production API requests.
    return route.fulfill({contentType: 'text/javascript', body: url.hostname === 'cdn.tailwindcss.com' ? 'window.tailwind = {};' : ''});
  });
  await page.goto('https://hd.test/chat.html');
  await page.waitForFunction(() => typeof window.HDPersona?.get === 'function');
  assert.equal(await page.locator('header[data-universal-nav]').count(), 0, 'shared navigation replaced the legacy header');
  assert.equal(await page.evaluate(() => statusEl.isConnected), true, 'cached status must survive shared.js header replacement');
  assert.equal(await page.locator('main #status').count(), 1);
  assert.equal(await page.locator('#status').getAttribute('aria-live'), 'polite');
  for (const ok of [true, false, true]) {
    const request = new Promise(resolve => { receiveRequest = resolve; });
    await page.locator('#chat-input').fill('Test question');
    await page.locator('#send-btn').click();
    const route = await request;
    const count = requestCount;
    await page.evaluate(() => { askSuggestion(document.querySelector('#chip-rail button')); sendMessage('Duplicate'); });
    assert.equal(requestCount, count);
    assert.equal(await page.locator('#chip-rail button:not(:disabled)').count(), 0);
    assert.equal(await page.locator('#status').innerText(), 'Waiting for response');
    await page.locator('#image-btn').focus();
    await route.fulfill({status: ok ? 200 : 503, json: ok
      ? {response: 'A concise test answer', answer_status: 'complete', sources: []}
      : {error: 'Unavailable'}});
    await page.waitForFunction(expected => document.getElementById('status')?.textContent === expected,
      ok ? 'Response ready' : 'Request failed. Please try again.', {timeout: 5000});
    assert.equal(await page.evaluate(() => statusEl.isConnected && statusEl === document.getElementById('status')), true);
    assert.equal(await page.evaluate(() => document.activeElement.id), 'image-btn');
    assert.equal(await page.locator('#send-btn').isDisabled(), false);
    assert.equal(await page.locator('#chip-rail button:disabled').count(), 0);
    assert.equal(await page.locator('#typing').count(), 0);
  }
  assert.equal(requestCount, 3);
  assert.deepEqual(errors, []);
  await page.close();
  console.log('PASS full chat + shared.js: connected polite status, success/error/retry, pending guard and stable focus');
}

main().catch(error => { console.error(error); process.exitCode = 1; });
