// node tests/test_chat_waiting.js [--browser]
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const html = fs.readFileSync(path.join(__dirname, '../chat.html'), 'utf8');
const indicator = html.slice(html.indexOf('// Progressive status messages'), html.indexOf('function formatResponse('));
const forbidden = /searching|composing|picking|reading|wrapping|thinking|Gemma|AI Studio|citations/i;

async function main() {
  assert.ok(!forbidden.test(indicator), 'waiting indicator must not infer backend stages or model identity');
  if (process.argv.includes('--browser')) {
    const {chromium} = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
    const browser = await chromium.launch({headless: true});
    try {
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

main().catch(error => { console.error(error); process.exitCode = 1; });
