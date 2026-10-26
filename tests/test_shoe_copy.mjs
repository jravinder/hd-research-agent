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

test('shoe explains its purpose before the design and keeps feature rationale visible', () => {
  const intro = html.match(/<div class="lab-intro lab-width">([\s\S]*?)<div class="concept-workspace">/)?.[1];
  assert.ok(intro?.includes('Huntington'), 'The introduction identifies who the concept is for');
  assert.match(intro, /walking|gait/i);
  assert.match(intro, /wider base/i);
  assert.match(intro, /28851209/, 'The research observation links to its source');
  const rationale = html.match(/<section class="concept-brief lab-width"[\s\S]*?<\/section>/)?.[0];
  assert.ok(rationale, 'Feature rationale is a visible section');
  assert.doesNotMatch(rationale, /<details|\bhidden\b/);
  assert.match(rationale, /Why these features/);
  assert.match(rationale, /Wider, low base/);
  assert.match(rationale, /Straps and pull loops/);
  assert.match(rationale, /What comes next/);
});
