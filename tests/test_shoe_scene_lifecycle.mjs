// node --experimental-vm-modules tests/test_shoe_scene_lifecycle.mjs
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import test from 'node:test';
import * as vm from 'node:vm';
import * as THREE from '../media/experiment-11/lab/vendor/three/build/three.module.min.js';

assert.equal(typeof vm.SourceTextModule, 'function', 'Run with --experimental-vm-modules');
const sceneURL = new URL('../media/experiment-11/lab/scene.mjs', import.meta.url);
const source = await readFile(sceneURL, 'utf8');

async function mount(t) {
  const frames = new Map();
  const treads = new Map();
  let camera, controls;
  let frameId = 0, now = 0, ready = 0;
  class Element extends EventTarget {
    style = {};
    setAttribute() {}
    remove() {}
  }
  const canvas = new Element();
  const win = Object.assign(new Element(), {
    devicePixelRatio: 1,
    performance: {now: () => now},
    matchMedia: () => ({matches: false}),
    requestAnimationFrame(callback) {
      frames.set(++frameId, callback);
      return frameId;
    },
    cancelAnimationFrame(id) { frames.delete(id); },
  });
  const doc = Object.assign(new Element(), {hidden: false, defaultView: win});
  const host = Object.assign(new Element(), {
    ownerDocument: doc,
    appendChild() {},
    getBoundingClientRect: () => ({width: 1280, height: 400}),
  });

  // Only the browser boundary is mocked. Disposal events come from real Three objects.
  class Renderer {
    domElement = canvas;
    shadowMap = {};
    ratio = 1;
    setPixelRatio(value) { this.ratio = value; }
    getPixelRatio() { return this.ratio; }
    setSize() {}
    getContext() { return {isContextLost: () => false}; }
    dispose() {}
    forceContextLoss() {}
    render(scene, renderedCamera) {
      camera = renderedCamera;
      scene.traverse(object => {
        if (!object.isInstancedMesh || treads.has(object)) return;
        const record = {instanceDisposals: 0, geometryDisposals: 0};
        treads.set(object, record);
        object.addEventListener('dispose', () => record.instanceDisposals++);
        object.geometry.addEventListener('dispose', () => record.geometryDisposals++);
      });
    }
  }
  class Controls extends THREE.EventDispatcher {
    constructor() { super(); controls = this; }
    target = new THREE.Vector3();
    touches = {};
    update() {}
    dispose() {}
  }
  const threeModule = new vm.SyntheticModule(Object.keys(THREE), function () {
    for (const key of Object.keys(THREE)) {
      this.setExport(key, key === 'WebGLRenderer' ? Renderer : THREE[key]);
    }
  });
  const controlsModule = new vm.SyntheticModule(['OrbitControls'], function () {
    this.setExport('OrbitControls', Controls);
  });
  // Link the production source unchanged, without exports or hooks added to it.
  const module = new vm.SourceTextModule(source, {identifier: sceneURL.href});
  await module.link(specifier => {
    if (specifier === './vendor/three/build/three.module.min.js') return threeModule;
    if (specifier === './vendor/three/examples/jsm/controls/OrbitControls.js') return controlsModule;
    throw new Error(`Unexpected scene dependency: ${specifier}`);
  });
  await module.evaluate();
  const api = module.namespace.createScene(host, {
    onReady: () => ready++,
    onError: error => { throw error; },
  });
  t.after(() => api.dispose());
  function renderFrame() {
    const callbacks = [...frames.values()];
    frames.clear();
    now += 16;
    callbacks.forEach(callback => callback(now));
  }
  renderFrame();
  assert.equal(ready, 1, 'Scene must initialize successfully');
  assert.equal(treads.size, 1, 'The concept must render an instanced tread');
  return {api, treads, frames, renderFrame, camera, controls};
}

test('focused width changes preserve the manually chosen camera direction', async t => {
  const {api, camera, controls, renderFrame} = await mount(t);
  api.focusPart('heel');
  const direction = new THREE.Vector3(1, 0.7, -1).normalize();
  camera.position.copy(controls.target).addScaledVector(direction, 900);
  api.setFlare(25);
  renderFrame();
  const actual = camera.position.clone().sub(controls.target).normalize();
  assert.ok(actual.distanceTo(direction) < 1e-9, 'Width changes must not snap back to the focus preset');
  api.focusPart(null);
  assert.ok(camera.position.clone().sub(controls.target).normalize().distanceTo(direction) > 0.1,
    'Whole shoe must restore its preset');
});

function assertDisposed(record, label) {
  assert.equal(record.geometryDisposals, 1, `${label}: dispose tread geometry once`);
  assert.equal(record.instanceDisposals, 1, `${label}: dispose the InstancedMesh once`);
}

test('flare changes dispose each replaced instanced tread exactly once', async t => {
  const {api, treads, renderFrame} = await mount(t);
  for (const flare of [0, 60, 20, 39.5]) {
    const previous = [...treads.values()];
    api.setFlare(flare);
    renderFrame();
    assert.equal(treads.size, previous.length + 1, 'Flare must rebuild the tread');
    for (const record of previous) assertDisposed(record, `flare ${flare}`);
    assert.deepEqual([...treads.values()].at(-1), {instanceDisposals: 0, geometryDisposals: 0},
      'The current tread must remain usable');
  }
  api.dispose();
  for (const record of treads.values()) assertDisposed(record, 'final dispose after flare');
});

test('reset disposes the replaced instanced tread', async t => {
  const {api, treads, renderFrame} = await mount(t);
  const original = [...treads.values()][0];
  api.reset();
  renderFrame();
  assert.equal(treads.size, 2, 'Reset must render its replacement tread');
  assertDisposed(original, 'reset');
  assert.deepEqual([...treads.values()][1], {instanceDisposals: 0, geometryDisposals: 0});
  api.dispose();
  for (const record of treads.values()) assertDisposed(record, 'final dispose after reset');
});

test('final disposal releases concept and hidden comparison treads exactly once', async t => {
  const {api, treads, frames, renderFrame} = await mount(t);
  api.setCompare(true);
  renderFrame();
  assert.equal(treads.size, 2, 'Comparison must create a second instanced tread');
  api.setCompare(false);
  renderFrame();
  api.selectPart('base');
  assert.ok(frames.size > 0, 'Schedule a render before disposal');
  api.dispose();
  assert.equal(frames.size, 0, 'Disposal must cancel the pending render');
  for (const record of treads.values()) assertDisposed(record, 'final dispose');
  api.dispose();
  for (const record of treads.values()) assertDisposed(record, 'repeated dispose');
});
