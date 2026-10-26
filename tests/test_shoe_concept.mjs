// node tests/test_shoe_concept.mjs [--browser]
// Optional: PLAYWRIGHT_MODULE, SHOE_BASE_URL, SHOE_STATIC_ROOT, SHOE_SCREENSHOT_DIR.
// SHOE_POSTER_PATH exports a default 600px-wide canvas at 2x DPR once; existing files are not overwritten.
import assert from 'node:assert/strict';
import {createServer} from 'node:http';
import {createRequire} from 'node:module';
import {mkdir, readFile, readdir, realpath, stat} from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath, pathToFileURL} from 'node:url';
import test from 'node:test';

const root = path.resolve(process.env.SHOE_STATIC_ROOT || fileURLToPath(new URL('../', import.meta.url)));
const labPath = 'media/experiment-11/lab';
const modelURL = pathToFileURL(path.join(root, labPath, 'model.mjs')).href;
const loadModel = () => import(modelURL);
const near = (actual, expected, label, tolerance = 1e-9) => {
  assert.equal(typeof actual, 'number', `${label} must be numeric`);
  assert.ok(Number.isFinite(actual), `${label} must be finite`);
  assert.ok(Math.abs(actual - expected) <= tolerance,
    `${label}: expected ${expected}, received ${actual}`);
};

test('EXP-011 exposes the numeric model independently of the browser', async () => {
  const model = await loadModel();
  assert.equal(typeof model.marginModel, 'function');
  assert.equal(typeof model.tradeoffModel, 'function');
});

test('margin defaults preserve units, gravity, signed margins and both boundaries', async () => {
  const {marginModel} = await loadModel();
  const result = marginModel();
  const expected = {
    omega: 3.132091952673165,
    baseWidthMm: 174,
    standardMarginMm: -16.35508568141009,
    conceptMarginMm: 23.14491431858991,
    standardBoundaryCms: 14.877436775197536,
    conceptBoundaryCms: 27.249199988256535,
    extraOffsetMm: 39.5,
  };
  for (const [key, value] of Object.entries(expected)) near(result[key], value, key);
  assert.deepEqual(marginModel({}), result);
});

test('zero flare gives the standard base, while flare increases both lateral margins', async () => {
  const {marginModel} = await loadModel();
  for (const flareMm of [0, 1, 20, 39.5, 60]) {
    const result = marginModel({flareMm, velocityCms: 0});
    near(result.baseWidthMm, 95 + 2 * flareMm, 'concept width');
    near(result.standardMarginMm, 47.5, 'standard half width');
    near(result.conceptMarginMm, 47.5 + flareMm, 'concept half width');
    near(result.extraOffsetMm, flareMm, 'extra offset allowance');
  }
  const zero = marginModel({flareMm: 0});
  near(zero.conceptMarginMm, zero.standardMarginMm, 'zero-flare margin');
  near(zero.conceptBoundaryCms, zero.standardBoundaryCms, 'zero-flare boundary');
});

test('height changes omega and margins rather than merely changing a display label', async () => {
  const {marginModel} = await loadModel();
  const low = marginModel({heightM: 0.7});
  const high = marginModel({heightM: 1.3});
  near(low.omega, 3.743565908900993, 'low omega');
  near(low.standardMarginMm, -5.92499768054423, 'low standard margin');
  near(low.conceptMarginMm, 33.57500231945577, 'low concept margin');
  near(high.omega, 2.747026364299012, 'high omega');
  near(high.standardMarginMm, -25.30599946154362, 'high standard margin');
  near(high.conceptMarginMm, 14.194000538456379, 'high concept margin');
  assert.ok(low.conceptBoundaryCms > high.conceptBoundaryCms);
});

test('offset sign is retained and velocity boundaries actually cross zero margin', async () => {
  const {marginModel} = await loadModel();
  for (const offsetMm of [-30, 0, 30]) {
    const origin = marginModel({offsetMm, velocityCms: 0});
    near(origin.standardMarginMm, 47.5 - offsetMm, 'offset standard');
    near(origin.conceptMarginMm, 87 - offsetMm, 'offset concept');
    for (const kind of ['standard', 'concept']) {
      const boundary = origin[`${kind}BoundaryCms`];
      near(marginModel({offsetMm, velocityCms: boundary})[`${kind}MarginMm`], 0,
        `${kind} boundary`);
      assert.ok(marginModel({offsetMm, velocityCms: boundary - 0.01})[`${kind}MarginMm`] > 0);
      assert.ok(marginModel({offsetMm, velocityCms: boundary + 0.01})[`${kind}MarginMm`] < 0);
    }
  }
  near(marginModel({velocityCms: 40}).standardMarginMm, -80.21017136282018,
    'negative margins must not be clamped');
});

test('margin accepts every inclusive domain corner without mutating caller inputs', async () => {
  const {marginModel} = await loadModel();
  for (const flareMm of [0, 60]) for (const heightM of [0.7, 1.3]) {
    for (const velocityCms of [0, 40]) for (const offsetMm of [-30, 30]) {
      const input = Object.freeze({flareMm, heightM, velocityCms, offsetMm});
      const result = marginModel(input);
      for (const value of Object.values(result)) assert.ok(Number.isFinite(value));
      near(result.conceptMarginMm - result.standardMarginMm, flareMm, 'corner extra margin');
      assert.deepEqual(marginModel(input), result, 'model must be deterministic');
    }
  }
});

test('margin rejects out-of-range and non-finite inputs with RangeError', async () => {
  const {marginModel} = await loadModel();
  for (const [key, min, max] of [
    ['flareMm', 0, 60], ['heightM', 0.7, 1.3],
    ['velocityCms', 0, 40], ['offsetMm', -30, 30],
  ]) {
    for (const value of [min - 0.0001, max + 0.0001, NaN, Infinity, -Infinity, null, '1', true]) {
      assert.throws(() => marginModel({[key]: value}), RangeError, `${key}=${String(value)}`);
    }
    assert.deepEqual(marginModel({[key]: undefined}), marginModel(), `${key} undefined uses default`);
  }
});

test('tradeoff computes an assumed penalty, not an empirical patient optimum', async () => {
  const {tradeoffModel} = await loadModel();
  const cases = [
    [{}, {benefit: 3.95, cost: 2.4964, net: 1.4536, peakFlareMm: 31.25}],
    [{flareMm: 0}, {benefit: 0, cost: 0, net: 0, peakFlareMm: 31.25}],
    [{flareMm: 60}, {benefit: 6, cost: 5.76, net: 0.24, peakFlareMm: 31.25}],
    [{flareMm: 39.5, penaltyWeight: 3}, {benefit: 3.95, cost: 7.4892, net: -3.5392, peakFlareMm: 10.416666666666666}],
    [{flareMm: 60, penaltyWeight: 0.5}, {benefit: 6, cost: 2.88, net: 3.12, peakFlareMm: 62.5}],
  ];
  for (const [input, expected] of cases) {
    const result = tradeoffModel(Object.freeze(input));
    for (const [key, value] of Object.entries(expected)) near(result[key], value, key);
  }
  assert.deepEqual(tradeoffModel(), tradeoffModel({}));
});

test('tradeoff peak follows the penalty assumption and is not silently clipped to 60 mm', async () => {
  const {tradeoffModel} = await loadModel();
  for (const penaltyWeight of [1, 2, 3]) {
    const peak = tradeoffModel({penaltyWeight}).peakFlareMm;
    const center = tradeoffModel({flareMm: peak, penaltyWeight}).net;
    const left = tradeoffModel({flareMm: peak - 1, penaltyWeight}).net;
    const right = tradeoffModel({flareMm: peak + 1, penaltyWeight}).net;
    assert.ok(center > left && center > right, 'reported peak must maximize this assumed curve');
    near(left, right, 'quadratic symmetry');
  }
  near(tradeoffModel({penaltyWeight: 0.5}).peakFlareMm, 62.5, 'unconstrained mathematical peak');
});

test('tradeoff rejects invalid flare and penalty domains with RangeError', async () => {
  const {tradeoffModel} = await loadModel();
  for (const [key, min, max] of [['flareMm', 0, 60], ['penaltyWeight', 0.5, 3]]) {
    for (const value of [min - 0.0001, max + 0.0001, NaN, Infinity, -Infinity, null, '1', true]) {
      assert.throws(() => tradeoffModel({[key]: value}), RangeError, `${key}=${String(value)}`);
    }
    assert.deepEqual(tradeoffModel({[key]: undefined}), tradeoffModel());
  }
});

// The lab uses literal ES imports. Walk their targets to catch missing packaged
// dependencies and orphaned model/scene files, including dynamic scene imports.
function moduleReferences(source) {
  const staticImports = /(?:^|\n)\s*(?:import\s*(?:[^;'"()]*?\s+from\s*)?|export\s+[^;'"()]*?\s+from\s*)['"]([^'"\n]+)['"]/g;
  const dynamicImports = /\bimport\s*\(\s*['"]([^'"\n]+)['"]/g;
  return [...source.matchAll(staticImports), ...source.matchAll(dynamicImports)].map(match => match[1]);
}

async function labModuleGraph() {
  const pagePath = path.join(root, 'experiment-11.html');
  const html = await readFile(pagePath, 'utf8');
  const importMap = {};
  const entries = [];
  for (const match of html.matchAll(/<script\b([^>]*)>([\s\S]*?)<\/script>/gi)) {
    const attributes = Object.fromEntries([...match[1].matchAll(/([\w-]+)\s*=\s*['"]([^'"]*)['"]/g)]
      .map(attribute => [attribute[1], attribute[2]]));
    if (attributes.type === 'importmap') Object.assign(importMap, JSON.parse(match[2]).imports);
    if (attributes.type === 'module') {
      entries.push(...(attributes.src ? [attributes.src] : moduleReferences(match[2])));
    }
  }
  assert.ok(entries.length, 'experiment-11.html must load its interactive module');
  const seen = new Set();
  async function visit(specifier, importer) {
    let target = specifier;
    if (!target.startsWith('.') && !target.startsWith('/')) {
      target = importMap[target] || target;
      importer = pagePath;
    }
    assert.ok(!/^https?:/.test(target), `lab runtime dependency must work offline: ${target}`);
    const file = target.startsWith('/')
      ? path.join(root, target) : path.resolve(path.dirname(importer), target.split(/[?#]/)[0]);
    assert.ok(file.startsWith(root + path.sep), `dependency escapes static root: ${specifier}`);
    const info = await stat(file);
    assert.ok(info.isFile(), `module target must be a file: ${file}`);
    if (seen.has(file)) return;
    seen.add(file);
    if (/\.(?:mjs|js)$/.test(file)) {
      for (const reference of moduleReferences(await readFile(file, 'utf8'))) await visit(reference, file);
    }
  }
  for (const entry of entries) await visit(entry, pagePath);
  return seen;
}

test('page references the model and scene and all local module imports exist in the package', async () => {
  const seen = await labModuleGraph();
  for (const name of ['model.mjs', 'scene.mjs']) {
    assert.ok(seen.has(path.join(root, labPath, name)), `${name} must be reachable from the page`);
  }
  for (const entry of await readdir(path.join(root, labPath), {withFileTypes: true})) {
    if (entry.isFile() && entry.name.endsWith('.mjs')) {
      assert.ok(seen.has(path.join(root, labPath, entry.name)), `orphaned lab module: ${entry.name}`);
    }
  }
});

test('HTML modulepreload inventory exposes every transitive and dynamic import to site-link checks', async () => {
  const graph = await labModuleGraph();
  const html = await readFile(path.join(root, 'experiment-11.html'), 'utf8');
  const inventory = new Set();
  for (const match of html.matchAll(/<(link|script)\b([^>]*)>/gi)) {
    const attributes = Object.fromEntries([...match[2].matchAll(/([\w-]+)\s*=\s*['"]([^'"]*)['"]/g)]
      .map(attribute => [attribute[1].toLowerCase(), attribute[2]]));
    let reference;
    if (match[1].toLowerCase() === 'link' && attributes.rel?.split(/\s+/).includes('modulepreload')) {
      reference = attributes.href;
    } else if (match[1].toLowerCase() === 'script' && attributes.type === 'module') {
      reference = attributes.src;
    }
    if (!reference) continue;
    const url = new URL(reference, 'https://shoe.test/experiment-11.html');
    if (url.origin === 'https://shoe.test') inventory.add(path.join(root, decodeURIComponent(url.pathname)));
  }
  const missing = [...graph].filter(file => !inventory.has(file)).map(file => path.relative(root, file));
  assert.deepEqual(missing, [],
    'Every imported runtime module, including dynamic imports, needs a modulepreload link; the entry module is already exposed by script src');
});

const mimeTypes = {
  '.html': 'text/html; charset=utf-8', '.mjs': 'text/javascript; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8',
  '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg',
  '.webp': 'image/webp', '.svg': 'image/svg+xml', '.json': 'application/json',
  '.pdf': 'application/pdf', '.md': 'text/markdown; charset=utf-8', '.woff2': 'font/woff2',
};

async function staticServer() {
  const realRoot = await realpath(root);
  const server = createServer(async (request, response) => {
    try {
      const pathname = decodeURIComponent(new URL(request.url, 'http://localhost').pathname);
      const file = await realpath(path.resolve(realRoot, `.${pathname === '/' ? '/experiment-11.html' : pathname}`));
      if (!file.startsWith(realRoot + path.sep) || !(await stat(file)).isFile()) {
        response.writeHead(404).end();
        return;
      }
      const body = await readFile(file);
      response.writeHead(200, {
        'Content-Type': mimeTypes[path.extname(file)] || 'application/octet-stream',
        'Content-Length': body.length, 'Cache-Control': 'no-store',
      });
      response.end(request.method === 'HEAD' ? undefined : body);
    } catch {
      response.writeHead(404).end();
    }
  });
  await new Promise((resolve, reject) => {
    server.once('error', reject);
    server.listen(0, '127.0.0.1', resolve);
  });
  return {
    baseURL: `http://127.0.0.1:${server.address().port}/`,
    close: () => new Promise((resolve, reject) => {
      server.close(error => error ? reject(error) : resolve());
      server.closeAllConnections();
    }),
  };
}

function browserDependencies() {
  const require = createRequire(import.meta.url);
  const location = process.env.PLAYWRIGHT_MODULE || '/Users/red/.agents/skills/gstack/node_modules/playwright';
  const entry = require.resolve(location);
  const playwrightRequire = createRequire(entry);
  const {chromium} = require(entry);
  const {expect} = playwrightRequire('./test');
  let PNG;
  try {
    ({PNG} = playwrightRequire('pngjs'));
  } catch {
    ({PNG} = playwrightRequire('playwright-core/lib/utilsBundle'));
  }
  assert.ok(PNG?.sync?.read, 'PNG decoder must be available from the installed Playwright');
  return {chromium, expect, PNG};
}

function imageDifference(first, second) {
  let changed = 0;
  const samples = 120;
  for (let y = 0; y < samples; y++) for (let x = 0; x < samples; x++) {
    const a = (Math.floor(y * first.height / samples) * first.width + Math.floor(x * first.width / samples)) * 4;
    const b = (Math.floor(y * second.height / samples) * second.width + Math.floor(x * second.width / samples)) * 4;
    if ([0, 1, 2].some(channel => Math.abs(first.data[a + channel] - second.data[b + channel]) > 24)) changed++;
  }
  return changed / (samples * samples);
}

function assertNonblank(png, label) {
  assert.ok(png.width >= 100 && png.height >= 100, `${label}: canvas must have usable dimensions`);
  const colors = new Set();
  let count = 0, minX = png.width, maxX = 0, minY = png.height, maxY = 0;
  for (let y = 2; y < png.height - 2; y += 2) for (let x = 2; x < png.width - 2; x += 2) {
    const i = (y * png.width + x) * 4;
    const rgb = [...png.data.subarray(i, i + 3)];
    colors.add(rgb.map(value => value >> 4).join(','));
    const chroma = Math.max(...rgb) - Math.min(...rgb);
    if (png.data[i + 3] > 128 && (Math.max(...rgb) < 150 || chroma > 45)) {
      count++;
      minX = Math.min(minX, x); maxX = Math.max(maxX, x);
      minY = Math.min(minY, y); maxY = Math.max(maxY, y);
    }
  }
  assert.ok(colors.size >= 12, `${label}: blank/flat screenshot (${colors.size} colors)`);
  assert.ok(count * 4 / (png.width * png.height) > 0.01, `${label}: missing visible geometry`);
  assert.ok(maxX - minX > png.width * 0.15 && maxY - minY > png.height * 0.12,
    `${label}: geometry is tiny or out of frame`);
  return {minX, minY, maxX, maxY};
}

function assertFramed(png, label) {
  const {minX, minY, maxX, maxY} = assertNonblank(png, label);
  const inset = Math.max(3, Math.min(png.width, png.height) * 0.015);
  assert.ok(minX >= inset && minY >= inset && maxX < png.width - inset && maxY < png.height - inset,
    `${label}: geometry touches canvas edges; bounds [${minX}, ${minY}, ${maxX}, ${maxY}] in ${png.width}x${png.height}`);
  // Comparison shoes are arranged side by side. Both halves must contain
  // appreciable dark or colored geometry, not just a background or shadow tint.
  for (const half of [0, 1]) {
    let foreground = 0;
    const start = Math.floor(half * png.width / 2);
    const end = Math.floor((half + 1) * png.width / 2);
    for (let y = 2; y < png.height - 2; y += 2) for (let x = start; x < end; x += 2) {
      const i = (y * png.width + x) * 4;
      const rgb = [...png.data.subarray(i, i + 3)];
      if (Math.max(...rgb) < 150 || Math.max(...rgb) - Math.min(...rgb) > 45) foreground++;
    }
    assert.ok(foreground * 4 / ((end - start) * png.height) > 0.005,
      `${label}: ${half === 0 ? 'left' : 'right'} comparison shoe is missing or out of frame`);
  }
}

async function browserTests(t) {
  const {chromium, expect, PNG} = browserDependencies();
  const server = process.env.SHOE_BASE_URL ? null : await staticServer();
  const suppliedURL = process.env.SHOE_BASE_URL || server.baseURL;
  const pageURL = /\.html(?:[?#]|$)/.test(suppliedURL)
    ? new URL(suppliedURL).href : new URL('experiment-11.html', suppliedURL.replace(/\/?$/, '/')).href;
  const origin = new URL(pageURL).origin;
  let browser;
  try {
    browser = await chromium.launch({headless: true, args: ['--enable-unsafe-swiftshader']});
    async function openPage(options = {}, setup) {
      const context = await browser.newContext({viewport: {width: 1440, height: 1000}, reducedMotion: 'reduce', ...options});
      await context.addInitScript(() => {
        const getContext = HTMLCanvasElement.prototype.getContext;
        HTMLCanvasElement.prototype.getContext = function (type, attributes) {
          return getContext.call(this, type, /webgl/.test(type)
            ? {...attributes, preserveDrawingBuffer: true} : attributes);
        };
      });
      await context.route('**/*', route => {
        const url = new URL(route.request().url());
        return url.origin === origin || !['http:', 'https:'].includes(url.protocol)
          ? route.continue() : route.abort();
      });
      const page = await context.newPage();
      page.setDefaultTimeout(15000);
      const errors = [];
      const responses = new Map();
      const failures = [];
      page.on('pageerror', error => errors.push(error.message));
      page.on('response', response => {
        if (new URL(response.url()).origin === origin) responses.set(new URL(response.url()).pathname, {
          status: response.status(), type: response.headers()['content-type'] || '',
        });
      });
      page.on('requestfailed', request => {
        if (new URL(request.url()).origin === origin) failures.push(request.url());
      });
      try {
        if (setup) await setup(page);
        const response = await page.goto(pageURL, {waitUntil: 'domcontentloaded'});
        assert.equal(response.status(), 200, 'experiment page HTTP status');
        return {page, context, errors, responses, failures};
      } catch (error) {
        await context.close();
        throw error;
      }
    }
    const ready = async page => {
      await expect(page.locator('#shoe-viewer')).toHaveAttribute('data-viewer-state', 'ready');
      await expect(page.locator('#shoe-fallback img')).toBeHidden();
      await expect(page.locator('#shoe-viewer canvas').first()).toBeVisible();
      await expect(page.locator('#spin-shoe')).not.toBeChecked();
    };
    const pausedClocks = new WeakSet();
    const capture = async locator => {
      // Read rendered pixels without viewport screenshot rounding or scroll offsets.
      await locator.evaluate(element => element.scrollIntoView({block: 'center', inline: 'center', behavior: 'instant'}));
      if (!pausedClocks.has(locator.page())) {
        await locator.evaluate(() => new Promise(resolve =>
          requestAnimationFrame(() => requestAnimationFrame(resolve))));
      }
      const dataURL = await locator.evaluate(element => element.toDataURL('image/png'));
      return PNG.sync.read(Buffer.from(dataURL.split(',')[1], 'base64'));
    };
    const nonblank = async (locator, label) => {
      let result;
      await expect(async () => {
        result = await capture(locator);
        assertNonblank(result, label);
      }).toPass({timeout: 15000});
      return result;
    };
    const changed = async (locator, before, label) => {
      let result;
      await expect(async () => {
        result = await capture(locator);
        assertNonblank(result, label);
        assert.ok(imageDifference(before, result) > 0.005, `${label}: canvas did not visibly change`);
      }).toPass({timeout: 15000});
      return result;
    };
    const openResearch = async page => {
      const details = page.locator('#research-details');
      await expect(details).toHaveJSProperty('tagName', 'DETAILS');
      if (!await details.evaluate(element => element.open)) {
        await details.locator(':scope > summary').click();
      }
      await expect(details).toHaveJSProperty('open', true);
    };
    const revealResearchFor = async (page, locator) => {
      if (await locator.evaluate(element => Boolean(element.closest('#research-details')))) {
        await openResearch(page);
      }
    };
    const setRange = async (page, id, value) => {
      const input = page.locator(id);
      await revealResearchFor(page, input);
      await expect(input).toBeVisible();
      await expect(input).toHaveAttribute('type', 'range');
      await input.evaluate((element, next) => {
        element.value = String(next);
        element.dispatchEvent(new Event('input', {bubbles: true}));
        element.dispatchEvent(new Event('change', {bubbles: true}));
      }, value);
      await expect(input).toHaveValue(String(value));
    };
    const outputNear = async (page, selector, value, tolerance = 0.11) => {
      await revealResearchFor(page, page.locator(selector));
      await expect(page.locator(selector)).toBeVisible();
      await expect.poll(async () => {
        const text = (await page.locator(selector).innerText()).replace(/\u2212/g, '-');
        const match = text.match(/[-+]?\d+(?:\.\d+)?/);
        return match ? Math.abs(Number(match[0]) - value) : Infinity;
      }).toBeLessThanOrEqual(tolerance);
    };
    const noOverflow = async (page, width) => {
      await expect.poll(() => page.evaluate(() =>
        Math.max(document.documentElement.scrollWidth, document.body.scrollWidth))).toBeLessThanOrEqual(width);
      for (const button of await page.locator('[data-view]:visible, [data-base-flare]:visible').all()) {
        assert.equal(await button.evaluate(element => {
          const range = document.createRange();
          range.selectNodeContents(element);
          const text = range.getBoundingClientRect(), box = element.getBoundingClientRect();
          return text.left >= box.left && text.right <= box.right &&
            text.top >= box.top && text.bottom <= box.bottom;
        }), true, `Viewer/profile label must fit its button at ${width}px`);
      }
    };
    const screenshot = async (page, name) => {
      if (!process.env.SHOE_SCREENSHOT_DIR) return;
      const dir = path.resolve(process.env.SHOE_SCREENSHOT_DIR);
      await mkdir(dir, {recursive: true});
      await page.screenshot({path: path.join(dir, `${name}.png`), fullPage: true, animations: 'disabled'});
      await page.locator('.concept-stage').screenshot({path: path.join(dir, `${name}-stage.png`), animations: 'disabled'});
    };
    const poster = async page => {
      const fallback = page.locator('#shoe-fallback img');
      const expectedURL = new URL(`${labPath}/concept-poster-v3.png`, pageURL);
      await expect(fallback).toBeVisible();
      await expect.poll(() => fallback.evaluate(image => image.currentSrc || image.src)).toBe(expectedURL.href);
      await expect.poll(() => fallback.evaluate(image =>
        image.complete && image.naturalWidth > 100 && image.naturalHeight > 100)).toBe(true);
      const ogImage = await page.locator('meta[property="og:image"]').getAttribute('content');
      assert.equal(new URL(ogImage, pageURL).pathname, expectedURL.pathname,
        'social previews must use the claim-neutral concept poster, not the archived annotated drawing');
      await expect(page.locator('#viewer-status')).toBeVisible();
      await expect(page.locator('#viewer-status')).toHaveText(/^(?:Concept|3D view unavailable\. Concept image shown\.)$/);
      const notice = page.locator('.concept-footer');
      await expect(notice).toBeVisible();
      await expect(notice).toContainText(/\bunbuilt\b/i);
      await expect(notice).toContainText('Not validated. Not for wear.');
    };

    const openDesignPage = async width => {
      const consoleErrors = [];
      const session = await openPage({viewport: {width, height: 900}}, async page => {
        page.on('console', message => {
          if (message.type() !== 'error') return;
          const url = message.location().url;
          // External resources are deliberately blocked by this offline suite.
          if (url && new URL(url, pageURL).origin !== origin &&
              /Failed to load resource/.test(message.text())) return;
          consoleErrors.push(message.text());
        });
      });
      return {...session, consoleErrors};
    };
    const selectedView = async (page, view) => {
      for (const button of await page.locator('[data-view]').all()) {
        await expect(button).toHaveAttribute('aria-pressed',
          await button.getAttribute('data-view') === view ? 'true' : 'false');
      }
    };

    for (const width of [320, 390, 1440]) {
      await t.test(`${width}px studio closeups and visible width control update geometry`, async () => {
        const {page, context, errors} = await openDesignPage(width);
        try {
          await ready(page);
          const canvas = page.locator('#shoe-viewer canvas').first();
          await expect(page.locator('#studio-width')).toBeVisible();
          await expect(page.locator('#detail-actions')).toBeVisible();
          if (width === 1440) {
            const inspector = await page.locator('.component-section').boundingBox();
            const stage = await canvas.boundingBox();
            assert.ok(inspector.x >= stage.x + stage.width - 1, 'inspector sits beside the shoe');
          }
          for (const part of ['heel', 'strap', 'base']) {
            await page.locator(`[data-part="${part}"]`).click();
            await page.locator('#whole-shoe').click();
            const overview = await nonblank(canvas, `${width}px ${part} overview`);
            await page.locator('#focus-part').click();
            await changed(canvas, overview, `${width}px ${part} closeup`);
            await screenshot(page, `shoe-studio-${part}-${width}`);
            await page.locator('#whole-shoe').click();
          }
          await page.locator('#studio-flare').evaluate(input => {
            input.value = '25'; input.dispatchEvent(new Event('input', {bubbles: true}));
          });
          await outputNear(page, '#profile-width', 145);
          await expect(page.locator('#flare-mm')).toHaveValue('25');
          await page.locator('[data-base-flare="10"]').click();
          await expect(page.locator('#studio-flare')).toHaveValue('10');
          await outputNear(page, '#profile-width', 115);
          await page.locator('#reset-view').click();
          await noOverflow(page, width);
          await screenshot(page, `shoe-studio-${width}`);
          assert.deepEqual(errors, []);
        } finally { await context.close(); }
      });
      await t.test(`${width}px concept is visible with Model and sources closed by default`, async () => {
        const {page, context, errors, consoleErrors} = await openDesignPage(width);
        try {
          await ready(page);
          const details = page.locator('#research-details');
          const summary = details.locator(':scope > summary');
          await expect(details).toHaveJSProperty('open', false);
          await expect(summary).toBeVisible();
          await expect(summary).toHaveText('Model and sources');
          await expect(page.locator('#concept-width')).toBeHidden();
          await expect(page.locator('[data-base-flare="10"]')).toBeVisible();
          await expect(page.locator('[data-base-flare="39.5"]')).toHaveCount(0);
          await nonblank(page.locator('#shoe-viewer canvas').first(), `${width}px concept-first canvas`);
          await noOverflow(page, width);
          await screenshot(page, `shoe-concept-first-${width}`);
          await openResearch(page);
          await expect(page.locator('#concept-width')).toBeVisible();
          await noOverflow(page, width);
          await summary.click();
          await expect(details).toHaveJSProperty('open', false);
          await expect(page.locator('#concept-width')).toBeHidden();
          assert.deepEqual(errors, []);
          assert.deepEqual(consoleErrors, []);
        } finally { await context.close(); }
      });

      await t.test(`${width}px Concept preset, custom flare and resets stay synchronized`, async () => {
        const {page, context, errors, consoleErrors} = await openDesignPage(width);
        try {
          await ready(page);
          assert.equal(await page.locator('#flare-mm').inputValue(), '10',
            'page default must be revised 10mm flare, independent of archived model defaults');
          const revised = page.locator('[data-base-flare="10"]');
          await expect(revised).toBeVisible();
          await expect(revised).toHaveJSProperty('tagName', 'BUTTON');
          await expect(revised).toHaveAccessibleName(/concept/i);
          const checkProfile = async (flare, selected) => {
            await expect(page.locator('#flare-mm')).toHaveValue(String(flare));
            await outputNear(page, '#profile-width', 95 + 2 * flare);
            await outputNear(page, '#concept-width', 95 + 2 * flare);
            await outputNear(page, '#standard-margin', -16.35508568141009);
            await outputNear(page, '#concept-margin', -16.35508568141009 + flare);
            await expect(revised).toHaveAttribute('aria-pressed', String(selected === 'revised'));
            await noOverflow(page, width);
          };
          await checkProfile(10, 'revised');
          const canvas = page.locator('#shoe-viewer canvas').first();
          const defaultShoe = await nonblank(canvas, `${width}px revised default`);
          await screenshot(page, `shoe-revised-default-${width}`);
          await setRange(page, '#flare-mm', 20);
          await checkProfile(20, null);
          const customShoe = await changed(canvas, defaultShoe, `${width}px custom base`);
          await revised.click();
          await checkProfile(10, 'revised');
          await changed(canvas, customShoe, `${width}px Concept preset selection`);
          for (const reset of ['#model-reset', '#reset-view']) {
            await setRange(page, '#flare-mm', 20);
            await checkProfile(20, null);
            const custom = await nonblank(canvas, `${width}px custom flare before ${reset}`);
            if (reset === '#reset-view') {
              await page.locator('[data-view="top"]').click();
              await changed(canvas, custom, `${width}px custom top view before reset`);
            }
            await page.locator(reset).click();
            if (reset === '#model-reset') {
              await checkProfile(10, 'revised');
              await changed(canvas, custom, `${width}px ${reset} restores revised geometry`);
              await expect(async () => {
                assert.ok(imageDifference(defaultShoe, await capture(canvas)) < 0.015,
                  'Reset assumptions must restore revised geometry');
              }).toPass({timeout: 15000});
            } else {
              await checkProfile(20, null);
              await selectedView(page, 'perspective');
              await expect(async () => {
                assert.ok(imageDifference(custom, await capture(canvas)) < 0.015,
                  'Reset view must restore perspective while preserving custom flare geometry');
              }).toPass({timeout: 15000});
            }
          }
          await screenshot(page, `shoe-custom-view-reset-${width}`);
          assert.deepEqual(errors, [], 'uncaught base-profile errors');
          assert.deepEqual(consoleErrors, [], 'base-profile console errors');
        } finally { await context.close(); }
      });

      await t.test(`${width}px Cutaway changes the nonblank canvas and view selection`, async () => {
        const {page, context, errors, consoleErrors} = await openDesignPage(width);
        try {
          await ready(page);
          const canvas = page.locator('#shoe-viewer canvas').first();
          const original = await nonblank(canvas, `${width}px closed perspective`);
          const section = page.locator('[data-view="section"]');
          assert.equal(await section.count(), 1, 'Cutaway view control must exist');
          await expect(section).toHaveAccessibleName(/cutaway/i);
          await expect(section).toHaveJSProperty('tagName', 'BUTTON');
          await section.click();
          await selectedView(page, 'section');
          await changed(canvas, original, `${width}px Cutaway geometry`);
          await noOverflow(page, width);
          await screenshot(page, `shoe-cutaway-${width}`);
          await page.locator('[data-view="perspective"]').click();
          await selectedView(page, 'perspective');
          await expect(async () => {
            assert.ok(imageDifference(original, await capture(canvas)) < 0.002,
              'leaving Cutaway must restore the closed perspective geometry');
          }).toPass({timeout: 15000});
          assert.deepEqual(errors, [], 'uncaught Cutaway errors');
          assert.deepEqual(consoleErrors, [], 'Cutaway console errors');
        } finally { await context.close(); }
      });

      await t.test(`${width}px opening fastening changes perspective geometry and reset closes it`, async () => {
        const {page, context, errors, consoleErrors} = await openDesignPage(width);
        try {
          await ready(page);
          const canvas = page.locator('#shoe-viewer canvas').first();
          const original = await nonblank(canvas, `${width}px closed fastening`);
          const fastening = page.locator('#open-fastening');
          assert.equal(await fastening.count(), 1, 'Open fastening checkbox must exist');
          await expect(fastening).toHaveAttribute('type', 'checkbox');
          await expect(fastening).toHaveAccessibleName(/open.*fastening/i);
          await expect(fastening).not.toBeChecked();
          await fastening.check();
          await expect(fastening).toBeChecked();
          await selectedView(page, 'perspective');
          const opened = await changed(canvas, original, `${width}px opened fastening geometry`);
          await screenshot(page, `shoe-open-fastening-${width}`);
          await page.locator('#reset-view').click();
          await expect(fastening).not.toBeChecked();
          await selectedView(page, 'perspective');
          await changed(canvas, opened, `${width}px reset fastening geometry`);
          await expect(async () => {
            assert.ok(imageDifference(original, await capture(canvas)) < 0.002,
              'reset must restore actual closed fastening geometry, not just uncheck the control');
          }).toPass({timeout: 15000});
          await noOverflow(page, width);
          await screenshot(page, `shoe-fastening-reset-${width}`);
          assert.deepEqual(errors, [], 'uncaught fastening errors');
          assert.deepEqual(consoleErrors, [], 'fastening console errors');
        } finally { await context.close(); }
      });

      await t.test(`${width}px comparison plus Cutaway stays framed at 0/60mm flare`, async () => {
        const {page, context, errors, consoleErrors} = await openDesignPage(width);
        try {
          await ready(page);
          const canvas = page.locator('#shoe-viewer canvas').first();
          const section = page.locator('[data-view="section"]');
          assert.equal(await section.count(), 1, 'Cutaway view control must exist');
          await section.click();
          const single = await nonblank(canvas, `${width}px single Cutaway`);
          const compare = page.locator('#compare-bases');
          await compare.check();
          let previous = await changed(canvas, single, `${width}px comparison Cutaway`);
          // Exercise the full span: 10 -> 0 is too subtle in a side-on cutaway
          // to satisfy the same pixel-change threshold as the archived default.
          for (const flare of [60, 0]) {
            await setRange(page, '#flare-mm', flare);
            await outputNear(page, '#concept-width', 95 + 2 * flare);
            await outputNear(page, '#standard-margin', -16.35508568141009);
            await outputNear(page, '#concept-margin', -16.35508568141009 + flare);
            await selectedView(page, 'section');
            await expect(compare).toBeChecked();
            previous = await changed(canvas, previous, `${width}px Cutaway flare ${flare}`);
            await expect(async () => {
              assertFramed(await capture(canvas), `${width}px comparison Cutaway flare ${flare}`);
            }).toPass({timeout: 15000});
            await noOverflow(page, width);
            await screenshot(page, `shoe-compare-cutaway-flare-${flare}-${width}`);
          }
          assert.deepEqual(errors, [], 'uncaught combined-view errors');
          assert.deepEqual(consoleErrors, [], 'combined-view console errors');
        } finally { await context.close(); }
      });
    }

    await t.test('component notes start closed and their source links reveal research targets', async () => {
      const {page, context, errors} = await openPage({viewport: {width: 320, height: 900}});
      try {
        await ready(page);
        const notes = page.locator('.component-notes');
        const research = page.locator('#research-details');
        await expect(notes).toHaveJSProperty('open', false);
        await expect(page.locator('#part-source')).toBeHidden();
        await notes.locator(':scope > summary').click();
        for (const part of ['base', 'upper', 'heel', 'strap', 'outsole']) {
          if (await research.evaluate(element => element.open)) {
            await research.locator(':scope > summary').click();
          }
          await page.locator(`[data-part="${part}"]`).click();
          const source = page.locator('#part-source');
          await expect(source).toBeVisible();
          const target = await source.getAttribute('href');
          assert.ok(['#model', '#evidence'].includes(target), `${part} source must point into research`);
          await source.click();
          await expect(research).toHaveJSProperty('open', true);
          await expect(page.locator(target)).toBeVisible();
          await expect.poll(() => new URL(page.url()).hash).toBe(target);
          await noOverflow(page, 320);
        }
        assert.deepEqual(errors, []);
      } finally { await context.close(); }
    });

    if (process.env.SHOE_POSTER_PATH) {
      await t.test('export an original claim-neutral poster from a dedicated default scene', async () => {
        const output = path.resolve(process.env.SHOE_POSTER_PATH);
        await assert.rejects(stat(output), {code: 'ENOENT'},
          'Poster already exists; omit SHOE_POSTER_PATH to avoid regenerating the approved asset');
        const {page, context, errors} = await openPage({
          viewport: {width: 600, height: 1000}, deviceScaleFactor: 2, reducedMotion: 'reduce',
        });
        try {
          await ready(page);
          await expect(page.locator('[data-view="perspective"]')).toHaveAttribute('aria-pressed', 'true');
          await expect(page.locator('#compare-bases')).not.toBeChecked();
          await expect(page.locator('#flare-mm')).toHaveValue('10');
          await outputNear(page, '#profile-width', 115);
          const canvas = page.locator('#shoe-viewer canvas').first();
          await nonblank(canvas, 'default poster scene');
          await mkdir(path.dirname(output), {recursive: true});
          const exported = PNG.sync.read(await canvas.screenshot({path: output, animations: 'disabled'}));
          const bounds = assertNonblank(exported, 'exported concept poster');
          assert.equal(exported.width, 1200, 'poster must use a 600px canvas at 2x DPR');
          near(exported.height, 1040, 'poster uses the 52svh desktop canvas at 2x DPR', 2);
          assert.ok(bounds.maxX - bounds.minX > exported.width * 0.45 &&
            bounds.maxY - bounds.minY > exported.height * 0.3, 'shoe must fill a useful share of the poster');
          assert.deepEqual(errors, []);
          t.diagnostic(`Exported original ${exported.width}x${exported.height} canvas to ${output}`);
        } finally { await context.close(); }
      });
    }

    await t.test('WebGL context restoration unhides the canvas and resumes a usable scene', async () => {
      const {page, context, errors} = await openPage({reducedMotion: 'no-preference'});
      let extension;
      try {
        await ready(page);
        const canvas = page.locator('#shoe-viewer canvas').first();
        const spin = page.locator('#spin-shoe');
        const caption = page.locator('#comparison-caption');
        await page.locator('#compare-bases').check();
        await expect(caption).toBeVisible();
        await nonblank(canvas, 'before context loss');
        await spin.check();
        extension = await canvas.evaluateHandle(element => {
          const gl = element.getContext('webgl2') || element.getContext('webgl');
          const loss = gl?.getExtension('WEBGL_lose_context');
          if (!loss) throw new Error('WEBGL_lose_context is required for the restoration regression');
          return loss;
        });
        await extension.evaluate(loss => loss.loseContext());
        await expect(page.locator('#shoe-viewer')).toHaveAttribute('data-viewer-state', 'fallback');
        await poster(page);
        await expect(canvas).toBeHidden();
        await expect(page.locator('#reset-view')).toBeHidden();
        await expect(caption).toBeHidden();
        await expect(spin).not.toBeChecked();
        await setRange(page, '#flare-mm', 0);
        await outputNear(page, '#concept-width', 95);
        await outputNear(page, '#concept-margin', -16.35508568141009);
        // Bring the host back into view before restoring: rendering may pause
        // while the model controls have scrolled the viewer out of the viewport.
        await page.locator('#shoe-viewer').scrollIntoViewIfNeeded();
        await extension.evaluate(loss => loss.restoreContext());
        await ready(page);
        await expect(canvas).toHaveJSProperty('hidden', false);
        await expect(page.locator('#reset-view')).toBeVisible();
        await expect(page.locator('#compare-bases')).toBeChecked();
        await expect(caption).toBeVisible();
        await outputNear(page, '#concept-width', 95);
        const restored = await nonblank(canvas, 'restored context');
        await page.locator('[data-view="top"]').click();
        await changed(canvas, restored, 'restored view controls');
        await setRange(page, '#flare-mm', 60);
        await outputNear(page, '#concept-width', 215);
        assert.deepEqual(errors, [], 'context loss must not escape as an uncaught error');
        await screenshot(page, 'shoe-context-restored');
      } finally {
        if (extension) await extension.dispose();
        await context.close();
      }
    });

    await t.test('320/390/1440px: visible geometry, responsive canvas, no page overflow', async () => {
      const session = await openPage({viewport: {width: 320, height: 900}});
      try {
        await ready(session.page);
        const canvas = session.page.locator('#shoe-viewer canvas').first();
        let narrow;
        for (const width of [320, 390, 1440]) {
          await session.page.setViewportSize({width, height: 900});
          await noOverflow(session.page, width);
          if (width === 320) {
            const controls = await session.page.locator('.viewer-options').evaluate(element => {
              const reset = element.querySelector('#reset-view').getBoundingClientRect();
              const compare = element.querySelector('#compare-bases').parentElement.getBoundingClientRect();
              return Math.abs((reset.top + reset.height / 2) - (compare.top + compare.height / 2));
            });
            assert.ok(controls < 4, '320px camera actions must not leave reset on an orphaned row');
          }
          await expect.poll(() => canvas.evaluate(element =>
            Math.abs(element.width / devicePixelRatio - element.getBoundingClientRect().width))).toBeLessThan(2);
          const pixels = await nonblank(canvas, `${width}px shoe`);
          await openResearch(session.page);
          await nonblank(session.page.locator('#model-plot'), `${width}px model plot`);
          if (width === 320) narrow = pixels;
          if (width === 1440) {
            assert.ok(pixels.width > narrow.width, 'canvas must resize beyond its mobile drawing buffer');
            assert.ok(imageDifference(narrow, pixels) > 0.005, 'resize must reframe/redraw geometry');
          }
          await screenshot(session.page, `shoe-${width}`);
        }
        assert.deepEqual(session.errors, [], 'uncaught browser errors');
        assert.deepEqual(session.failures, [], 'same-origin requests must not fail');
      } finally { await session.context.close(); }
    });

    for (const width of [320, 390]) {
      await t.test(`${width}px selected comparison stays framed in side, top and exploded views`, async () => {
        const {page, context, errors} = await openPage({viewport: {width, height: 900}});
        try {
          await ready(page);
          const canvas = page.locator('#shoe-viewer canvas').first();
          await setRange(page, '#flare-mm', 60);
          await page.locator('#compare-bases').check();
          const part = page.locator('[data-part="upper"]');
          await part.click();
          await expect(part).toHaveAttribute('aria-pressed', 'true');
          await expect(page.locator('#part-title')).toContainText(/upper/i);
          let previous = await nonblank(canvas, `${width}px selected comparison`);
          for (const view of ['side', 'top', 'exploded']) {
            const button = page.locator(`[data-view="${view}"]`);
            await button.click();
            await expect(button).toHaveAttribute('aria-pressed', 'true');
            await expect(page.locator('#compare-bases')).toBeChecked();
            await expect(part).toHaveAttribute('aria-pressed', 'true');
            previous = await changed(canvas, previous, `${width}px ${view} selected comparison`);
            await expect(async () => {
              assertFramed(await capture(canvas), `${width}px ${view} selected comparison`);
            }).toPass({timeout: 15000});
            await noOverflow(page, width);
            await screenshot(page, `shoe-compare-${view}-${width}`);
          }
          assert.deepEqual(errors, []);
        } finally { await context.close(); }
      });
    }

    await t.test('all views, comparison, part selection and reset alter the actual scene', async () => {
      const {page, context, errors} = await openPage();
      try {
        await ready(page);
        const canvas = page.locator('#shoe-viewer canvas').first();
        await page.locator('[data-view="perspective"]').click();
        const perspective = await nonblank(canvas, 'perspective');
        let previous = perspective;
        for (const view of ['side', 'top', 'exploded']) {
          const button = page.locator(`[data-view="${view}"]`);
          await expect(button).toHaveJSProperty('tagName', 'BUTTON');
          await button.click();
          await expect(button).toHaveAttribute('aria-pressed', 'true');
          previous = await changed(canvas, previous, `${view} view`);
        }
        for (const part of ['base', 'upper', 'heel', 'strap', 'outsole']) {
          const button = page.locator(`[data-part="${part}"]`);
          await expect(button).toHaveJSProperty('tagName', 'BUTTON');
          const before = await page.locator('#part-title').innerText();
          await button.click();
          await expect(button).toHaveAttribute('aria-pressed', 'true');
          await expect(page.locator('#part-title')).toContainText(new RegExp(part, 'i'));
          if (part !== 'base') await expect(page.locator('#part-title')).not.toHaveText(before);
        }
        await page.locator('[data-view="perspective"]').click();
        const compare = page.locator('#compare-bases');
        await expect(compare).toHaveAttribute('type', 'checkbox');
        await compare.uncheck();
        const single = await nonblank(canvas, 'single base');
        await compare.check();
        await changed(canvas, single, 'comparison bases');
        await compare.uncheck();
        await page.locator('[data-view="top"]').click();
        const top = await changed(canvas, perspective, 'top before reset');
        await page.locator('#reset-view').click();
        await changed(canvas, top, 'reset perspective');
        await expect(page.locator('[data-view="perspective"]')).toHaveAttribute('aria-pressed', 'true');
        await expect(compare).not.toBeChecked();
        await expect(page.locator('#spin-shoe')).not.toBeChecked();
        await expect(page.locator('#part-title')).toContainText(/base/i);
        await expect(async () => {
          assert.ok(imageDifference(perspective, await capture(canvas)) < 0.015, 'reset must restore the original perspective');
        }).toPass({timeout: 15000});
        assert.deepEqual(errors, []);
      } finally { await context.close(); }
    });

    await t.test('ranges update scientific outputs, shoe geometry, plot and reset defaults', async () => {
      const {page, context, errors} = await openPage();
      try {
        await ready(page);
        await openResearch(page);
        const tradeoffDetails = page.locator('#penalty-weight').locator('xpath=ancestor::details[1]');
        if (await tradeoffDetails.count() && !await tradeoffDetails.evaluate(element => element.open)) {
          await tradeoffDetails.locator(':scope > summary').click();
        }
        for (const [id, min, max, value] of [
          ['#flare-mm', 0, 60, 10], ['#height-m', 0.7, 1.3, 1],
          ['#velocity-cms', 0, 40, 20], ['#penalty-weight', 0.5, 3, 1],
        ]) {
          await expect(page.locator(id)).toHaveAttribute('type', 'range');
          near(Number(await page.locator(id).getAttribute('min')), min, `${id} min`);
          near(Number(await page.locator(id).getAttribute('max')), max, `${id} max`);
          near(Number(await page.locator(id).inputValue()), value, `${id} default`);
        }
        await outputNear(page, '#concept-width', 115);
        await outputNear(page, '#standard-margin', -16.35508568141009);
        await outputNear(page, '#concept-margin', -6.35508568141009);
        const canvas = page.locator('#shoe-viewer canvas').first();
        const initialShoe = await nonblank(canvas, 'initial geometry');
        const plot = page.locator('#model-plot');
        const initialPlot = await nonblank(plot, 'initial plot');
        await setRange(page, '#flare-mm', 0);
        await outputNear(page, '#concept-width', 95);
        await outputNear(page, '#concept-margin', -16.35508568141009);
        await changed(canvas, initialShoe, 'zero flare geometry');
        await changed(plot, initialPlot, 'zero flare plot');
        await setRange(page, '#flare-mm', 60);
        await outputNear(page, '#concept-width', 215);
        await outputNear(page, '#concept-margin', 43.64491431858991);
        await setRange(page, '#height-m', 1.3);
        await outputNear(page, '#standard-margin', -25.30599946154362);
        await outputNear(page, '#concept-margin', 34.69400053845638);
        await setRange(page, '#velocity-cms', 0);
        await outputNear(page, '#standard-margin', 47.5);
        await outputNear(page, '#concept-margin', 107.5);
        await page.locator('#model-reset').click();
        for (const [id, value] of [['#flare-mm', '10'], ['#height-m', '1'], ['#velocity-cms', '20']]) {
          await expect(page.locator(id)).toHaveValue(value);
        }
        await outputNear(page, '#concept-width', 115);
        await outputNear(page, '#concept-margin', -6.35508568141009);
        await outputNear(page, '#tradeoff-net', 0.84, 0.011);
        await setRange(page, '#penalty-weight', 3);
        await outputNear(page, '#tradeoff-net', 0.52, 0.011);
        await expect(page.getByText(/assumed penalty/i).first()).toBeVisible();
        assert.deepEqual(errors, []);
      } finally { await context.close(); }
    });

    await t.test('spin visibly moves the scene and stops when unchecked', async () => {
      const {page, context, errors} = await openPage({reducedMotion: 'no-preference'});
      try {
        await expect(page.locator('#shoe-viewer')).toHaveAttribute('data-viewer-state', 'ready');
        const spin = page.locator('#spin-shoe');
        await expect(spin).toHaveAttribute('type', 'checkbox');
        await spin.uncheck();
        const canvas = page.locator('#shoe-viewer canvas').first();
        const still = await nonblank(canvas, 'spin disabled');
        await spin.check();
        await changed(canvas, still, 'spin enabled');
        await spin.uncheck();
        await expect(async () => {
          const stopped = await capture(canvas);
          const next = await capture(canvas);
          assert.ok(imageDifference(stopped, next) < 0.001, 'unchecked spin must stop motion');
        }).toPass({timeout: 15000});
        assert.deepEqual(errors, []);
      } finally { await context.close(); }
    });

    await t.test('presets reset post-spin orientation and keep both comparison shoes aligned', async () => {
      const {page, context, errors} = await openPage({reducedMotion: 'no-preference'});
      try {
        await ready(page);
        const canvas = page.locator('#shoe-viewer canvas').first();
        const side = page.locator('[data-view="side"]');
        const compare = page.locator('#compare-bases');
        const spin = page.locator('#spin-shoe');
        await side.click();
        const baseline = await nonblank(canvas, 'clean side preset');
        await compare.check();
        const aligned = await changed(canvas, baseline, 'clean aligned comparison');
        assertFramed(aligned, 'clean aligned comparison');
        await compare.uncheck();
        await page.locator('[data-view="perspective"]').click();
        const beforeSpin = await nonblank(canvas, 'before rotation');
        await spin.check();
        await expect(async () => {
          assert.ok(imageDifference(beforeSpin, await capture(canvas)) > 0.025,
            'rotate enough to expose a preset that leaves the object transform behind');
        }).toPass({timeout: 15000});
        await spin.uncheck();
        await side.click();
        await expect(spin).not.toBeChecked();
        await expect(async () => {
          assert.ok(imageDifference(baseline, await capture(canvas)) < 0.002,
            'spin, stop, Side must return to the original side projection');
        }).toPass({timeout: 15000});
        await compare.check();
        await expect(async () => {
          const pixels = await capture(canvas);
          assertFramed(pixels, 'comparison after rotation');
          assert.ok(imageDifference(aligned, pixels) < 0.002,
            'both comparison shoes must match their original aligned side projection');
        }).toPass({timeout: 15000});
        await spin.check();
        await changed(canvas, aligned, 'rotating comparison');
        await side.click();
        await expect(spin).not.toBeChecked();
        await expect(async () => {
          assert.ok(imageDifference(aligned, await capture(canvas)) < 0.002,
            'selecting a preset must stop rotation and restore comparison alignment');
        }).toPass({timeout: 15000});
        assert.deepEqual(errors, []);
      } finally { await context.close(); }
    });

    await t.test('Tab and Enter operate named zoom buttons and change the rendered shoe size', async () => {
      const {page, context, errors} = await openPage();
      try {
        await ready(page);
        const canvas = page.locator('#shoe-viewer canvas').first();
        const before = await nonblank(canvas, 'before keyboard zoom');
        let previous = before;
        let previousBounds = assertNonblank(before, 'original zoom bounds');
        for (const [id, name] of [['#zoom-in', /zoom in/i], ['#zoom-out', /zoom out/i]]) {
          const button = page.locator(id);
          await expect(button).toHaveJSProperty('tagName', 'BUTTON');
          await expect(button).toHaveAccessibleName(name);
          await expect(button).toBeEnabled();
          await page.locator('[data-view="perspective"]').focus();
          for (let tabs = 0; tabs < 20; tabs++) {
            if (await button.evaluate(element => element === document.activeElement)) break;
            await page.keyboard.press('Tab');
          }
          await expect(button).toBeFocused();
          await page.keyboard.press('Enter');
          const pixels = await changed(canvas, previous, `keyboard ${id.slice(1)}`);
          const bounds = assertNonblank(pixels, `${id} bounds`);
          if (id === '#zoom-in') {
            assert.ok(bounds.maxX - bounds.minX > (previousBounds.maxX - previousBounds.minX) * 1.04 &&
              bounds.maxY - bounds.minY > (previousBounds.maxY - previousBounds.minY) * 1.04,
            'zoom in must enlarge geometry, not only change a label or camera angle');
          } else {
            assert.ok(bounds.maxX - bounds.minX < (previousBounds.maxX - previousBounds.minX) * 0.96 &&
              bounds.maxY - bounds.minY < (previousBounds.maxY - previousBounds.minY) * 0.96,
            'zoom out must visibly shrink the enlarged shoe');
          }
          previous = pixels;
          previousBounds = bounds;
        }
        assert.deepEqual(errors, []);
      } finally { await context.close(); }
    });

    await t.test('reduced motion disables automatic rotation while the model remains usable', async () => {
      const {page, context, errors} = await openPage({reducedMotion: 'reduce'});
      try {
        await ready(page);
        await expect(page.locator('#spin-shoe')).toBeDisabled();
        assert.ok(await page.evaluate(() => matchMedia('(prefers-reduced-motion: reduce)').matches));
        const canvas = page.locator('#shoe-viewer canvas').first();
        await nonblank(canvas, 'reduced motion');
        await expect(async () => {
          assert.ok(imageDifference(await capture(canvas), await capture(canvas)) < 0.001,
            'reduced motion must not auto-rotate');
        }).toPass({timeout: 15000});
        await setRange(page, '#flare-mm', 0);
        await outputNear(page, '#concept-width', 95);
        assert.deepEqual(errors, []);
      } finally { await context.close(); }
    });

    await t.test('live reduced-motion changes stop rotation, disable the checkbox and preserve manual control', async () => {
      const {page, context, errors} = await openPage({reducedMotion: 'no-preference'}, async page => {
        await page.clock.install({time: new Date('2026-01-01T00:00:00Z')});
      });
      try {
        await ready(page);
        // Software WebGL can starve screenshot stability checks while spinning.
        // Advance real animation callbacks explicitly, then capture paused frames.
        await page.clock.pauseAt(new Date('2026-01-01T00:01:00Z'));
        pausedClocks.add(page);
        const spin = page.locator('#spin-shoe');
        const canvas = page.locator('#shoe-viewer canvas').first();
        const frame = async () => {
          await page.clock.runFor(32);
          return capture(canvas);
        };
        const rotates = async label => {
          const before = await frame(); // Exclude the spin control's camera reframe.
          await page.clock.runFor(500);
          const after = await capture(canvas);
          assertNonblank(after, label);
          assert.ok(imageDifference(before, after) > 0.005, `${label}: canvas did not visibly change`);
        };
        const stationary = async label => {
          const before = await frame();
          await page.clock.runFor(500);
          assert.ok(imageDifference(before, await capture(canvas)) < 0.001, label);
        };
        await expect(spin).toBeEnabled();
        await spin.check();
        await rotates('rotation before reduced motion');
        await page.emulateMedia({reducedMotion: 'reduce'});
        await expect(spin).toBeDisabled();
        await expect(spin).not.toBeChecked();
        await stationary('changing to reduced motion must stop an already rotating scene');
        const stopped = await capture(canvas);
        await page.locator('[data-view="side"]').click();
        await page.clock.runFor(32);
        await changed(canvas, stopped, 'manual view under reduced motion');
        await page.emulateMedia({reducedMotion: 'no-preference'});
        await expect(spin).toBeEnabled();
        await expect(spin).not.toBeChecked();
        await stationary('restoring motion preference must not restart rotation without consent');
        await spin.check();
        await rotates('explicit rotation after preference restoration');
        assert.deepEqual(errors, []);
      } finally { await context.close(); }
    });

    for (const mode of ['offline-scene', 'no-webgl']) {
      await t.test(`${mode}: visible poster and functioning model survive unavailable WebGL`, async () => {
        const {page, context, errors} = await openPage({}, async page => {
          if (mode === 'offline-scene') {
            await page.route('**/scene.mjs*', route => route.abort('internetdisconnected'));
          } else {
            await page.addInitScript(() => {
              const original = HTMLCanvasElement.prototype.getContext;
              HTMLCanvasElement.prototype.getContext = function (type, ...args) {
                return /webgl/i.test(type) ? null : original.call(this, type, ...args);
              };
            });
          }
        });
        try {
          await expect(page.locator('#shoe-viewer')).toHaveAttribute('data-viewer-state', 'fallback');
          await poster(page);
          await setRange(page, '#flare-mm', 0);
          await outputNear(page, '#concept-width', 95);
          await outputNear(page, '#concept-margin', -16.35508568141009);
          await nonblank(page.locator('#model-plot'), `${mode} plot`);
          await screenshot(page, `shoe-${mode}`);
          assert.deepEqual(errors, [], 'failure must be handled, not an uncaught exception');
        } finally { await context.close(); }
      });
    }

    await t.test('without JavaScript the poster and native research disclosure remain usable', async () => {
      const {page, context} = await openPage({javaScriptEnabled: false, viewport: {width: 320, height: 900}});
      try {
        await poster(page);
        await noOverflow(page, 320);
        await expect(page.locator('#research-details')).toHaveJSProperty('open', false);
        await expect(page.locator('#research-details > summary')).toHaveText('Model and sources');
        await expect(page.locator('#concept-width')).toBeHidden();
        await openResearch(page);
        const caveat = page.locator('#model-caveat');
        await expect(caveat).toBeVisible();
        await expect(caveat).toContainText('Negative values do not predict a fall');
        await expect(caveat).toContainText('positive values do not establish safety');
        await outputNear(page, '#concept-width', 115);
        await outputNear(page, '#concept-margin', -6.35508568141009);
        await noOverflow(page, 320);
        await screenshot(page, 'shoe-no-js-320');
      } finally { await context.close(); }
    });

    await t.test('runtime model, scene and transitive imports return 200 with correct MIME types', async () => {
      const {page, context, errors, responses, failures} = await openPage();
      try {
        await ready(page);
        const graph = await labModuleGraph();
        for (const file of graph) {
          const relative = path.relative(root, file).split(path.sep).join('/');
          const url = new URL(relative, pageURL);
          const response = await context.request.get(url.href);
          assert.equal(response.status(), 200, `packaged runtime dependency ${relative}`);
          const mime = mimeTypes[path.extname(file)]?.split(';')[0];
          if (/\.(?:mjs|js)$/.test(file)) {
            assert.match(response.headers()['content-type'] || '', /(?:text|application)\/javascript/);
          } else if (mime) assert.ok(response.headers()['content-type']?.includes(mime), `wrong MIME for ${relative}`);
        }
        for (const name of ['model.mjs', 'scene.mjs']) {
          const pathname = new URL(`${labPath}/${name}`, pageURL).pathname;
          await expect.poll(() => responses.get(pathname)?.status).toBe(200);
          assert.match(responses.get(pathname).type, /(?:text|application)\/javascript/);
        }
        for (const [pathname, response] of responses) {
          if (/\.(?:mjs|js|css|png)$/.test(pathname)) {
            assert.equal(response.status, 200, `runtime asset ${pathname}`);
            const mime = mimeTypes[path.extname(pathname)]?.split(';')[0];
            if (/\.(?:mjs|js)$/.test(pathname)) assert.match(response.type, /(?:text|application)\/javascript/);
            else assert.ok(response.type.includes(mime), `${pathname}: wrong MIME ${response.type}`);
          }
        }
        assert.deepEqual(failures, []);
        assert.deepEqual(errors, []);
      } finally { await context.close(); }
    });
  } finally {
    if (browser) await browser.close();
    if (server) await server.close();
  }
}

if (process.argv.includes('--browser')) {
  test('EXP-011 browser acceptance', {timeout: 300000}, browserTests);
}
