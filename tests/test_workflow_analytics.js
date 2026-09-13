// Offline regression suite: node --test tests/test_workflow_analytics.js
const assert = require('node:assert/strict');
const {test} = require('node:test');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const root = path.resolve(__dirname, '..');
const read = name => fs.readFileSync(path.join(root, name), 'utf8');
const secret = 'PRIVATE_QUESTION_ANSWER_SEARCH_EXP-999';

function harness(pathname = '/chat.html', referrer = 'https://hdresearch.xyz/research.html?experiment=' + secret, origin = 'https://hdresearch.xyz', options = {enabled: true}) {
  const scripts = [], listeners = {};
  const context = vm.createContext({
    URL, Date,
    location: {origin, pathname, href: origin + pathname + '?q=' + secret + '#private'},
    document: {
      title: secret, referrer,
      createElement: () => ({}), head: {appendChild: script => scripts.push(script)},
      addEventListener: (name, handler) => { listeners[name] = handler; },
    },
  });
  if (options.enabled !== undefined) context.HD_ANALYTICS_ENABLED = options.enabled;
  context.window = context;
  assert.ok(fs.existsSync(path.join(root, 'analytics.js')), 'privacy-safe analytics module must exist');
  const code = read('analytics.js');
  vm.runInContext(code, context);
  return {context, scripts, listeners, reload: () => vm.runInContext(code, context),
    calls: () => JSON.parse(JSON.stringify(Array.from(context.dataLayer, args => Array.from(args))))};
}

test('repeated script loads configure GA once with safe page metadata and advertising disabled', () => {
  const h = harness(); h.reload();
  const configs = h.calls().filter(c => c[0] === 'config');
  assert.equal(configs.length, 1);
  assert.equal(h.scripts.length, 1);
  assert.equal(configs[0][1], 'G-N8BMJ7ZG5V');
  const config = configs[0][2];
  assert.equal(config.send_page_view, false);
  assert.equal(config.allow_google_signals, false);
  assert.equal(config.allow_ad_personalization_signals, false);
  assert.equal(config.page_location, 'https://hdresearch.xyz/chat.html');
  assert.equal(config.page_referrer, 'https://hdresearch.xyz/research.html');
  assert.equal(config.page_title, 'HD Research Hub');
  assert.equal(h.calls().filter(c => c[1] === 'page_view').length, 1);
  assert.ok(!JSON.stringify(h.calls()).includes(secret));
});

test('unknown paths and external referrers cannot leak arbitrary data or experiment IDs', () => {
  for (const pathname of ['/experiment-999.html', '/' + secret]) {
    const h = harness(pathname, 'https://external.test/' + secret + '?q=secret');
    const config = h.calls().find(c => c[0] === 'config')[2];
    assert.equal(config.page_referrer, '');
    assert.ok(!JSON.stringify(h.calls()).includes(secret));
    assert.ok(!JSON.stringify(h.calls()).includes('999'));
  }
});

test('only predefined workflow events and outcome enums are forwarded; extra data is discarded', () => {
  const h = harness();
  const track = h.context.HDAnalytics.track;
  const extras = {question: secret, answer: secret, search: secret, persona: secret, url: secret, title: secret, experiment_id: secret};
  for (const name of ['research_item_select', 'contextual_chat', 'chat_request', 'source_click']) track(name, extras);
  for (const outcome of ['complete', 'source_fallback', 'unknown', 'http_error', 'error', 'empty_response']) track('chat_complete', {...extras, outcome});
  const before = h.calls().length;
  for (const name of [secret, 'constructor', '__proto__', 'page_view']) track(name, extras);
  track('chat_complete', {...extras, outcome: secret});
  assert.equal(h.calls().length, before);
  const events = h.calls().filter(c => c[0] === 'event' && c[1] !== 'page_view');
  assert.equal(events.length, 10);
  for (const [, name, params] of events) {
    assert.deepEqual(Object.keys(params).sort(), ['page_location', 'page_referrer', 'page_title', ...(name === 'chat_complete' ? ['outcome'] : [])].sort());
  }
  assert.ok(!JSON.stringify(h.calls()).includes(secret));
  assert.doesNotMatch(read('analytics.js'), /localStorage|sessionStorage|document\.cookie|user_id|client_id/);
  h.context.gtag = () => { throw new Error('blocked'); };
  assert.doesNotThrow(() => track('chat_request'));
});

test('delegated source/context clicks send only the marker and never read link data or prevent navigation', () => {
  const h = harness();
  for (const name of ['source_click', 'contextual_chat', secret, 'chat_request']) {
    h.listeners.click({target: {closest: () => ({getAttribute: () => name,
      get href() { throw new Error('must not read URL'); },
      get textContent() { throw new Error('must not read text'); },
    })}});
  }
  assert.deepEqual(h.calls().filter(c => c[0] === 'event').map(c => c[1]), ['page_view', 'source_click', 'contextual_chat']);
});

test('owned pages load the module instead of initializing GA and mark source/context actions', () => {
  for (const page of ['chat.html', 'research.html']) {
    assert.doesNotMatch(read(page), /googletagmanager\.com|gtag\(['"]config/);
    assert.equal((read(page).match(/src="analytics.js"/g) || []).length, 1);
  }
  assert.match(read('chat.html'), /data-hd-event="source_click"/);
  assert.match(read('research-workspace.js'), /research_item_select/);
  assert.match(read('research-workspace.js'), /contextual_chat/);
  assert.match(read('research-workspace.js'), /source_click/);
});

test('real chat submission keeps API data intact and emits one request/completion for each outcome', async () => {
  const html = read('chat.html');
  for (const outcome of ['complete', 'source_fallback', 'unknown', 'http_error', 'error', 'empty_response']) {
    const h = harness(); const ctx = h.context;
    const requests = [];
    Object.assign(ctx, {
      history: [], pendingImageB64: null, pendingImageName: '',
      chatInput: {value: '', focus() {}}, sendBtn: {}, statusEl: {}, corpusCountEl: {},
      addMessage() {}, addTyping() {}, removeTyping() {}, getPersona: () => 'learner', clearPendingImage() {},
      async fetch(url, options) {
        requests.push(JSON.parse(options.body));
        if (outcome === 'error') throw new Error(secret);
        return {ok: outcome !== 'http_error', json: async () => ({response: outcome === 'empty_response' ? '' : secret, error: secret,
          answer_status: ['complete', 'source_fallback'].includes(outcome) ? outcome : secret})};
      },
    });
    ctx.document.getElementById = () => ({style: {}});
    vm.runInContext(html.slice(html.indexOf('function boundedHistory('), html.indexOf('function askSuggestion(')), ctx);
    await ctx.sendMessage('');
    assert.equal(requests.length, 0);
    await ctx.sendMessage(secret);
    assert.equal(requests[0].message, secret);
    assert.equal(requests[0].persona, 'learner');
    const events = h.calls().filter(c => c[0] === 'event' && c[1] !== 'page_view');
    assert.deepEqual(events.map(c => c[1]), ['chat_request', 'chat_complete']);
    assert.equal(events[1][2].outcome, outcome);
    assert.ok(!JSON.stringify(h.calls()).includes(secret));
    assert.equal(ctx.sendBtn.disabled, false);
  }
});

test('production defaults off and requires the literal true flag before initial loading', () => {
  for (const origin of ['https://hdresearch.xyz', 'https://hd-research-agent.vercel.app']) {
    for (const enabled of [undefined, false, null, 1, 'true']) {
      const h = harness('/chat.html', '', origin, {enabled});
      assert.equal(h.scripts.length, 0);
      assert.equal(h.context.dataLayer, undefined);
      assert.equal(h.context.gtag, undefined);
      assert.deepEqual(Object.keys(h.listeners), []);
      let sent = false;
      h.context.gtag = () => { sent = true; };
      h.context.HDAnalytics.track('chat_request');
      h.context.HDAnalytics.track('chat_complete', {outcome: 'complete'});
      h.context.HD_ANALYTICS_ENABLED = true;
      h.reload();
      h.context.HDAnalytics.track('source_click');
      assert.equal(sent, false);
      assert.equal(h.scripts.length, 0);
      assert.equal(h.context.dataLayer, undefined);
    }
  }
});

test('localhost and preview origins never load GA, queue data or deliver events even with enablement', () => {
  for (const origin of ['http://localhost:8000', 'http://127.0.0.1:8000', 'https://preview.vercel.app', 'https://unknown.test']) {
    const h = harness('/chat.html', '', origin);
    h.reload();
    assert.equal(h.scripts.length, 0);
    assert.equal(h.context.dataLayer, undefined);
    let sent = false;
    h.context.gtag = () => { sent = true; };
    h.context.HDAnalytics.track('chat_request');
    h.context.HDAnalytics.track('chat_complete', {outcome: 'complete'});
    assert.equal(sent, false);
  }
});

test('workspace selection and source/context links preserve data while emitting aggregate events', async () => {
  const h = harness('/research.html');
  class Node {
    constructor() { this.children = []; this.dataset = {}; this.handlers = {}; this.attributes = {}; }
    append(...nodes) { this.children.push(...nodes); }
    replaceChildren() { this.children = []; }
    setAttribute(key, value) { this.attributes[key] = value; }
    getAttribute(key) { return key === 'data-hd-event' ? this.dataset.hdEvent : this.attributes[key]; }
    addEventListener(name, handler) { this.handlers[name] = handler; }
  }
  const nodes = new Map();
  const get = id => { if (!nodes.has(id)) nodes.set(id, new Node()); return nodes.get(id); };
  get('research-search').value = ''; get('research-state').value = 'all'; get('research-sort').value = 'newest';
  Object.assign(h.context.document, {getElementById: get, createElement: () => new Node()});
  let selectedURL;
  Object.assign(h.context, {
    URLSearchParams, matchMedia: () => ({matches: false}), addEventListener() {},
    history: {replaceState() {}, pushState(a, b, url) { selectedURL = String(url); }},
    fetch: async () => ({ok: true, json: async () => ({schema_version: 1,
      stats: {experiments: 1, publications: 1, passages: 1}, publications: [{
        id: 'EXP-999', title: secret, question: secret, summary: secret, method: secret,
        published_date: '2026-01-01', run_state: 'completed', model: secret,
        page: 'experiment-999.html', report: 'data/experiment_999_report.md',
      }],
    })}),
  });
  vm.runInContext(read('research-workspace.js'), h.context);
  await new Promise(resolve => setImmediate(resolve));
  const row = get('experiment-list').children[0];
  assert.ok(row, 'workspace should render the record');
  row.handlers.click({preventDefault() {}});
  assert.ok(selectedURL.includes('experiment=EXP-999'));
  const all = node => [node, ...node.children.flatMap(all)];
  const links = all(get('study-detail')).filter(n => n.dataset.hdEvent);
  assert.equal(links.length, 3);
  const chat = links.find(n => n.dataset.hdEvent === 'contextual_chat');
  assert.ok(decodeURIComponent(chat.href).includes(secret));
  for (const link of links) h.listeners.click({target: {closest: () => link}});
  assert.deepEqual(h.calls().filter(c => c[0] === 'event').map(c => c[1]),
    ['page_view', 'research_item_select', 'source_click', 'contextual_chat', 'source_click']);
  assert.ok(!JSON.stringify(h.calls()).includes(secret));
  assert.ok(!JSON.stringify(h.calls()).includes('EXP-999'));
});
