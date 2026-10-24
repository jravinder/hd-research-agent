import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';

const html = readFileSync(new URL('../experiment-11.html', import.meta.url), 'utf8');
test('shoe page presents the concept without design history', () => {
  assert.doesNotMatch(html, /Archived width|The original record|archive-gallery|archived 83%/);
  assert.match(html, /Unbuilt\. Not validated\. Not for wear\./);
  assert.match(html, /15519333/);
  assert.match(html, /id="model-caveat"/);
});
