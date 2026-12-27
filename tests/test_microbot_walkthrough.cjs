// MICROBOT_BASE_URL may be an origin or the complete microbot-delivery.html URL.
// PLAYWRIGHT_MODULE optionally points to an external Playwright installation.
const assert = require('node:assert/strict');
const {mkdir} = require('node:fs/promises');
const path = require('node:path');
const {test, before, after} = require('node:test');
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || 'playwright');

const base = process.env.MICROBOT_BASE_URL || 'http://127.0.0.1:8824/microbot-delivery.html';
const url = new URL(base);
if (!url.pathname.endsWith('.html')) {
  url.pathname = `${url.pathname.replace(/\/$/, '')}/microbot-delivery.html`;
}
const evidenceDir = path.resolve(__dirname, '../docs/evidence/microbot-378');
const widths = [320, 390, 1440];
const steps = ['navigate', 'access', 'release', 'clear'];
const routes = ['vascular', 'direct'];
const fields = ['stage-title', 'stage-text', 'stage-evidence', 'route-note'];
const stepButton = step => `#stage-navigation button[data-delivery-step="${step}"]`;
const routeButton = route => `#route-controls button[data-delivery-route="${route}"]`;
const motionSelector = [
  '#delivery-stage', '#delivery-stage *', '#delivery-scene', '#delivery-scene *',
  '#stage-navigation', '#stage-navigation *', '#route-controls', '#route-controls *',
  '#walkthrough-prev', '#walkthrough-next', ...fields.map(id => `#${id}`),
].join(', ');
let browser;

before(async () => {
  console.log(`Microbot walkthrough target: ${url.href}`);
  await mkdir(evidenceDir, {recursive: true});
  browser = await chromium.launch({headless: true});
});

after(async () => {
  if (browser) await browser.close();
});

async function withPage(width, options, run) {
  const context = await browser.newContext({
    viewport: {width, height: 900}, deviceScaleFactor: 1, ...options,
  });
  const page = await context.newPage();
  page.setDefaultTimeout(6000);
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  try {
    const response = await page.goto(url.href, {waitUntil: 'load', timeout: 25000});
    assert.ok(response && response.ok(), `Page must load successfully: ${response?.status()}`);
    await page.evaluate(() => document.fonts.ready);
    await run(page, errors);
    assert.deepEqual(errors, [], `No uncaught page errors at ${width}px`);
  } finally {
    await context.close();
  }
}

async function ready(page) {
  await page.locator('#stage-navigation').waitFor({state: 'visible'});
  await page.locator('#route-controls').waitFor({state: 'visible'});
  await page.locator('#delivery-scene').waitFor({state: 'visible'});
  assert.equal(await page.locator('#stage-navigation button[data-delivery-step]').count(), 4);
  assert.equal(await page.locator('#route-controls button[data-delivery-route]').count(), 2);
}

async function noOverflow(page, label) {
  const layout = await page.evaluate(() => ({
    viewport: innerWidth,
    document: document.documentElement.scrollWidth,
    body: document.body.scrollWidth,
  }));
  assert.ok(Math.max(layout.document, layout.body) <= layout.viewport + 1,
    `${label}: horizontal page overflow: ${JSON.stringify(layout)}`);
  const clipped = await page.locator(
    '#stage-navigation button, #route-controls button, #walkthrough-prev, #walkthrough-next, ' +
    fields.map(id => `#${id}`).join(', ')
  ).evaluateAll(elements => elements.filter(element => {
    const box = element.getBoundingClientRect();
    return box.width && box.height && (box.left < -1 || box.right > innerWidth + 1 ||
      element.scrollWidth > element.clientWidth + 1);
  }).map(element => element.id || element.textContent.trim()));
  assert.deepEqual(clipped, [], `${label}: controls and copy must fit without clipping`);
}

async function checkState(page, step, route) {
  await page.waitForFunction(({step, route}) => {
    const stage = document.querySelector('#delivery-stage');
    return stage?.dataset.step === step && stage.dataset.route === route;
  }, {step, route});
  const label = `${route}/${step}`;
  for (const value of steps) {
    const button = page.locator(stepButton(value));
    assert.ok(await button.isVisible(), `${label}: stage button ${value} visible`);
    assert.equal(await button.getAttribute('aria-pressed'), String(value === step),
      `${label}: stage button ${value} pressed state`);
    const group = page.locator(`#delivery-scene [data-scene-step="${value}"]`);
    assert.equal(await group.count(), 1, `${label}: exactly one SVG group for ${value}`);
    assert.equal(await group.evaluate(element => element.tagName.toLowerCase()), 'g');
    assert.equal(await group.getAttribute('aria-hidden'), String(value !== step),
      `${label}: SVG group ${value} accessibility state`);
    if (value === step) assert.ok(await group.isVisible(), `${label}: active scene visible`);
  }
  for (const value of routes) {
    const button = page.locator(routeButton(value));
    assert.ok(await button.isVisible(), `${label}: route button ${value} visible`);
    assert.equal(await button.getAttribute('aria-pressed'), String(value === route),
      `${label}: route button ${value} pressed state`);
  }
  assert.equal(await page.locator('#walkthrough-prev').isDisabled(), step === steps[0],
    `${label}: previous disabled only at the first step`);
  assert.equal(await page.locator('#walkthrough-next').isDisabled(), step === steps.at(-1),
    `${label}: next disabled only at the final step`);
  const copy = {};
  for (const id of fields) {
    const field = page.locator(`#${id}`);
    assert.ok(await field.isVisible(), `${label}: #${id} visible`);
    copy[id] = (await field.innerText()).replace(/\s+/g, ' ').trim();
    assert.ok(copy[id], `${label}: #${id} is not empty`);
  }
  await noOverflow(page, label);
  return copy;
}

// Use actual Tab events, never focus(), dispatchEvent(), or element.click().
async function nativeTab(page, selector) {
  for (let attempt = 0; attempt < 120; attempt++) {
    await page.keyboard.press('Tab');
    if (await page.locator(selector).evaluate(element => element === document.activeElement)) return;
  }
  assert.fail(`Native Tab could not reach ${selector}`);
}

async function enter(page, selector) {
  await nativeTab(page, selector);
  await page.keyboard.press('Enter');
  if (!(await page.locator(selector).isDisabled())) {
    assert.ok(await page.locator(selector).evaluate(element => element === document.activeElement),
      `Activation must preserve focus on enabled ${selector}`);
  }
}

async function keyboardChecks(page) {
  await enter(page, routeButton('vascular'));
  await enter(page, stepButton('navigate'));
  await checkState(page, 'navigate', 'vascular');
  await enter(page, '#walkthrough-next');
  await checkState(page, 'access', 'vascular');
  await enter(page, '#walkthrough-prev');
  await checkState(page, 'navigate', 'vascular');
  for (const route of routes) {
    await enter(page, routeButton(route));
    for (const step of steps) {
      await enter(page, stepButton(step));
      await checkState(page, step, route);
    }
  }
}

async function noAnimatedTransitions(page, label) {
  const moving = await page.locator(motionSelector).evaluateAll(elements => {
    const seconds = value => value.split(',').map(part => {
      const text = part.trim();
      return parseFloat(text) / (text.endsWith('ms') ? 1000 : 1);
    });
    return elements.flatMap(element => {
      const styles = [null, '::before', '::after'].map(pseudo => ({
        pseudo, style: getComputedStyle(element, pseudo),
      }));
      return styles.filter(({pseudo, style}) => {
        if (pseudo && (style.content === 'none' || style.content === 'normal')) return false;
        return (style.transitionProperty !== 'none' &&
          seconds(style.transitionDuration).some(duration => duration > 0.01)) ||
          (style.animationName !== 'none' &&
          seconds(style.animationDuration).some(duration => duration > 0.01));
      }).map(({pseudo, style}) => ({
        element: element.id || element.tagName, pseudo,
        transition: style.transitionDuration, animation: style.animationDuration,
      }));
    });
  });
  assert.deepEqual(moving, [], `${label}: reduced motion must remove animated transitions`);
  const running = await page.locator('#delivery-scene').evaluate(element =>
    element.getAnimations({subtree: true}).filter(animation =>
      animation.playState === 'running' && Number(animation.effect?.getTiming().duration) > 10
    ).length
  );
  assert.equal(running, 0, `${label}: reduced motion must not leave a running scene animation`);
}

for (const width of widths) {
  test(`${width}px: both routes, every stage, SVG pixels, buttons and native keyboard`,
    {timeout: 120000}, async () => {
      await withPage(width, {reducedMotion: 'no-preference'}, async (page, errors) => {
        await ready(page);
        await checkState(page, 'navigate', 'vascular');
        const copies = {};
        const stageHeights = [];
        const routeScenes = {};
        for (const route of routes) {
          await page.locator(routeButton(route)).click();
          copies[route] = {};
          routeScenes[route] = {};
          const scenes = [];
          for (const step of steps) {
            await page.locator(stepButton(step)).click();
            copies[route][step] = await checkState(page, step, route);
            stageHeights.push(await page.locator('#delivery-stage').evaluate(element =>
              element.getBoundingClientRect().height));
            const scene = page.locator('#delivery-scene');
            const screenshot = await scene.screenshot({animations: 'disabled'});
            assert.ok(screenshot.equals(await scene.screenshot({animations: 'disabled'})),
              `${width}px ${route}/${step}: scene capture must be stable before pixel comparison`);
            for (const previous of scenes) {
              assert.ok(!previous.png.equals(screenshot),
                `${width}px ${route}: ${previous.step} and ${step} must render different SVG pixels`);
            }
            scenes.push({step, png: screenshot});
            if (['navigate', 'access'].includes(step)) {
              // Compare illustration pixels, not changing labels within the SVG.
              routeScenes[route][step] = await scene.screenshot({
                animations: 'disabled',
                style: '#delivery-scene text { visibility: hidden !important; }',
              });
            }
            if (route === 'vascular' && ['access', 'release'].includes(step)) {
              await scene.screenshot({
                path: path.join(evidenceDir, `interactive-${width}-${step}.png`),
                animations: 'disabled',
              });
            }
            if (route === 'vascular' && step === 'access') {
              await page.screenshot({
                path: path.join(evidenceDir, `interactive-${width}.png`),
                fullPage: true, animations: 'disabled',
              });
            }
            assert.deepEqual(errors, [], `${width}px ${route}/${step}: no page errors`);
          }
          for (const field of ['stage-title', 'stage-text', 'stage-evidence']) {
            assert.equal(new Set(steps.map(step => copies[route][step][field])).size, 4,
              `${width}px ${route}: #${field} must change with each stage`);
          }
          for (let index = steps.length - 2; index >= 0; index--) {
            await page.locator('#walkthrough-prev').click();
            assert.deepEqual(await checkState(page, steps[index], route), copies[route][steps[index]],
              'Previous must restore the selected route and stage copy');
          }
          for (const step of steps.slice(1)) {
            await page.locator('#walkthrough-next').click();
            assert.deepEqual(await checkState(page, step, route), copies[route][step],
              'Next must restore the selected route and stage copy');
          }
        }
        for (const step of steps) {
          assert.notEqual(copies.vascular[step]['route-note'], copies.direct[step]['route-note'],
            `${width}px ${step}: route note must visibly change between routes`);
        }
        assert.ok(Math.max(...stageHeights) - Math.min(...stageHeights) < 1,
          `${width}px: stage changes must not move the controls (${stageHeights})`);
        for (const step of ['navigate', 'access']) {
          assert.ok(!routeScenes.vascular[step].equals(routeScenes.direct[step]),
            `${width}px ${step}: switching routes must change illustration pixels, not just labels`);
        }
        await page.locator(routeButton('vascular')).click();
        assert.deepEqual(await checkState(page, 'clear', 'vascular'), copies.vascular.clear,
          'Switching back to a route must restore its copy without resetting the stage');
        await keyboardChecks(page);
        console.log(`PASS ${width}px: 8 states, distinct stage and route SVG pixels, next/previous, Tab/Enter`);
      });
    });

  test(`${width}px: reduced motion preserves all states without animated transitions`,
    {timeout: 60000}, async () => {
      await withPage(width, {reducedMotion: 'reduce'}, async page => {
        await ready(page);
        assert.ok(await page.evaluate(() => matchMedia('(prefers-reduced-motion: reduce)').matches));
        for (const route of routes) {
          await page.locator(routeButton(route)).click();
          for (const step of steps) {
            await page.locator(stepButton(step)).click();
            await checkState(page, step, route);
            await noAnimatedTransitions(page, `${width}px ${route}/${step}`);
          }
        }
        console.log(`PASS ${width}px: reduced-motion preference, 8 states, no animated transitions`);
      });
    });

  test(`${width}px: JavaScript disabled keeps local image fallback and hides controls`,
    {timeout: 45000}, async () => {
      await withPage(width, {javaScriptEnabled: false}, async page => {
        const figure = page.locator('.delivery-figure');
        assert.ok(await figure.isVisible(), 'The static delivery figure must remain visible');
        const images = figure.locator('img');
        assert.ok(await images.count() > 0, 'The fallback contains an image');
        for (const image of await images.all()) {
          assert.ok(await image.isVisible(), 'The fallback image must be visible without JavaScript');
          await image.evaluate(element => element.decode());
          const info = await image.evaluate(element => ({
            src: element.currentSrc || element.src, alt: element.alt.trim(),
            width: element.naturalWidth, height: element.naturalHeight,
          }));
          assert.equal(new URL(info.src).origin, url.origin, 'The fallback image must be local');
          assert.ok(info.alt, 'The fallback needs an accessible image description');
          assert.ok(info.width > 0 && info.height > 0, 'The fallback image must actually load');
        }
        for (const selector of ['#stage-navigation', '#route-controls',
          '#walkthrough-prev', '#walkthrough-next']) {
          assert.equal(await page.locator(selector).count(), 1, `${selector} exists in static HTML`);
          assert.ok(!(await page.locator(selector).isVisible()), `${selector} hidden without JavaScript`);
        }
        const visibleButtons = await page.locator(
          '#stage-navigation button, #route-controls button'
        ).evaluateAll(elements => elements.filter(element => element.getClientRects().length).length);
        assert.equal(visibleButtons, 0, 'No dead walkthrough control is visible without JavaScript');
        await noOverflow(page, `${width}px no JavaScript`);
        console.log(`PASS ${width}px: JavaScript disabled, loaded local image, hidden controls, no overflow`);
      });
    });
}
