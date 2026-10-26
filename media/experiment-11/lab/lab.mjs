import {marginModel, tradeoffModel} from './model.mjs';

const byId = id => document.getElementById(id);
const host = byId('shoe-viewer');
let scene;
let selectedPart = 'base';
const parts = {
  base: ['01', 'Flared base', 'A low sole with a wider edge, exploring more lateral contact without a tall platform.', 'Ground contact, turning and toe clearance need testing.', '#model', 'Model'],
  upper: ['02', 'Upper', 'An open instep explores room for entry and fit adjustment beneath the straps.', 'Fit, pressure and ventilation need testing.', '#evidence', 'Sources'],
  heel: ['03', 'Heel support', 'A raised panel explores heel fit; the pull loop adds a handling point.', 'Stiffness and movement need testing.', '#evidence', 'Sources'],
  strap: ['04', 'Broad straps and pull loops', 'Two wide straps replace laces, exploring a larger fastening surface and opening.', 'Grip, release and pressure need testing.', '#evidence', 'Sources'],
  outsole: ['05', 'Outsole', 'Separate heel and forefoot regions explore where the sole could flex.', 'Friction, flex and durability need testing.', '#evidence', 'Sources'],
};

function selectPart(id) {
  const entry = parts[id];
  if (!entry) return;
  selectedPart = id;
  ['part-status', 'part-title', 'part-description', 'part-unknown'].forEach((key, i) => { byId(key).textContent = entry[i]; });
  const link = byId('part-source');
  link.href = entry[4];
  link.replaceChildren(document.createTextNode(entry[5] + ' '));
  const icon = document.createElement('span');
  icon.className = 'material-symbols-outlined';
  icon.setAttribute('aria-hidden', 'true');
  icon.textContent = 'arrow_downward';
  link.append(icon);
  document.querySelectorAll('[data-part]').forEach(button => button.setAttribute('aria-pressed', String(button.dataset.part === id)));
  scene?.selectPart(id);
}

byId('part-controls').hidden = false;
byId('part-source').addEventListener('click', () => { byId('research-details').open = true; });
function revealResearchHash() {
  if (['#model', '#evidence'].includes(location.hash)) byId('research-details').open = true;
}
revealResearchHash();
window.addEventListener('hashchange', revealResearchHash);
document.querySelectorAll('[data-part]').forEach(button => button.addEventListener('click', () => selectPart(button.dataset.part)));

const inputs = {flareMm: byId('flare-mm'), heightM: byId('height-m'), velocityCms: byId('velocity-cms')};
const state = () => Object.fromEntries(Object.entries(inputs).map(([key, input]) => [key, Number(input.value)]));
const signed = number => (number >= 0 ? '+' : '') + number.toFixed(1) + ' mm';
const plot = byId('model-plot');
const context = plot.getContext('2d');

function drawPlot() {
  if (!context || !plot.clientWidth) return;
  const width = plot.clientWidth, height = plot.clientHeight, dpr = Math.min(window.devicePixelRatio || 1, 2);
  plot.width = Math.round(width * dpr);
  plot.height = Math.round(height * dpr);
  context.setTransform(dpr, 0, 0, dpr, 0, 0);
  const left = 41, right = width - 8, top = 24, bottom = height - 32;
  const px = v => left + (right - left) * v / 40;
  const py = m => top + (bottom - top) * (115 - m) / 225;
  context.font = '10px Inter, sans-serif';
  context.fillStyle = '#606660';
  context.fillText('Margin (mm)', 0, 11);
  for (const value of [-100, -50, 0, 50, 100]) {
    context.strokeStyle = value === 0 ? '#919891' : '#dfe3df';
    context.setLineDash(value === 0 ? [3, 3] : []);
    context.beginPath(); context.moveTo(left, py(value)); context.lineTo(right, py(value)); context.stroke();
    context.fillText(String(value), 0, py(value) + 3);
  }
  context.setLineDash([]);
  for (const v of [0, 10, 20, 30, 40]) context.fillText(String(v), px(v) - 5, bottom + 15);
  context.fillText('Lateral velocity (cm/s)', Math.max(left, right - 120), height - 1);
  const values = state();
  for (const [key, color] of [['standardMarginMm', '#555f59'], ['conceptMarginMm', '#a53953']]) {
    context.strokeStyle = color; context.lineWidth = 2; context.beginPath();
    for (let v = 0; v <= 40; v++) {
      const y = marginModel({...values, velocityCms: v})[key];
      if (v === 0) context.moveTo(px(v), py(y)); else context.lineTo(px(v), py(y));
    }
    context.stroke();
    const y = marginModel(values)[key];
    context.fillStyle = color; context.beginPath(); context.arc(px(values.velocityCms), py(y), 4, 0, Math.PI * 2); context.fill();
  }
  context.lineWidth = 1;
}

function updateModel() {
  const values = state(), model = marginModel(values);
  byId('flare-value').textContent = values.flareMm.toFixed(1) + ' mm';
  byId('height-value').textContent = values.heightM.toFixed(2) + ' m';
  byId('velocity-value').textContent = values.velocityCms.toFixed(1) + ' cm/s';
  byId('concept-width').textContent = model.baseWidthMm.toFixed(0);
  byId('comparison-width').textContent = model.baseWidthMm.toFixed(0);
  byId('profile-width').textContent = model.baseWidthMm.toFixed(0);
  byId('studio-flare').value = String(values.flareMm);
  document.querySelectorAll('[data-base-flare]').forEach(button => {
    button.setAttribute('aria-pressed', String(Number(button.dataset.baseFlare) === values.flareMm));
  });
  byId('standard-margin').textContent = signed(model.standardMarginMm);
  byId('concept-margin').textContent = signed(model.conceptMarginMm);
  byId('standard-boundary').textContent = model.standardBoundaryCms.toFixed(1) + ' cm/s';
  byId('concept-boundary').textContent = model.conceptBoundaryCms.toFixed(1) + ' cm/s';
  const penaltyWeight = Number(byId('penalty-weight').value);
  byId('penalty-value').textContent = penaltyWeight.toFixed(1);
  byId('tradeoff-net').textContent = tradeoffModel({flareMm: values.flareMm, penaltyWeight}).net.toFixed(2);
  scene?.setFlare(values.flareMm);
  drawPlot();
}

byId('model-controls').hidden = false;
byId('studio-flare').addEventListener('input', event => {
  inputs.flareMm.value = event.target.value;
  updateModel();
});
byId('tradeoff-controls').hidden = false;
byId('plot-figure').hidden = !context;
Object.values(inputs).forEach(input => input.addEventListener('input', updateModel));
byId('penalty-weight').addEventListener('input', updateModel);
byId('model-controls').addEventListener('submit', event => event.preventDefault());
byId('model-reset').addEventListener('click', () => {
  inputs.flareMm.value = inputs.flareMm.defaultValue; inputs.heightM.value = '1'; inputs.velocityCms.value = '20';
  byId('penalty-weight').value = '1';
  updateModel();
});
const plotResize = new ResizeObserver(drawPlot);
plotResize.observe(plot);
updateModel();

document.querySelectorAll('[data-base-flare]').forEach(button => button.addEventListener('click', () => {
  inputs.flareMm.value = button.dataset.baseFlare;
  updateModel();
}));

function fallback() {
  host.dataset.viewerState = 'fallback';
  byId('shoe-fallback').hidden = false;
  byId('viewer-status').textContent = '3D view unavailable. Concept image shown.';
  byId('viewer-tools').hidden = true;
  byId('detail-actions').hidden = true;
  byId('studio-width').hidden = true;
  byId('comparison-caption').hidden = true;
  byId('spin-shoe').checked = false;
  host.querySelectorAll('canvas').forEach(canvas => { canvas.hidden = true; });
  scene?.setSpin(false);
}

document.querySelectorAll('[data-view]').forEach(button => button.addEventListener('click', () => {
  scene?.setView(button.dataset.view);
  byId('spin-shoe').checked = false;
  byId('section-caption').hidden = button.dataset.view !== 'section';
  document.querySelectorAll('[data-view]').forEach(item => item.setAttribute('aria-pressed', String(item === button)));
  syncMotionPreference();
}));
byId('open-fastening').addEventListener('change', event => scene?.setOpenFastening(event.target.checked));
byId('compare-bases').addEventListener('change', event => {
  scene?.setCompare(event.target.checked);
  byId('comparison-caption').hidden = !event.target.checked;
});
byId('spin-shoe').addEventListener('change', event => scene?.setSpin(event.target.checked));
byId('zoom-in').addEventListener('click', () => scene?.zoomBy(1.2));
byId('zoom-out').addEventListener('click', () => scene?.zoomBy(1 / 1.2));
byId('focus-part').addEventListener('click', () => {
  document.querySelector('[data-view="perspective"]').click();
  byId('compare-bases').checked = false;
  byId('comparison-caption').hidden = true;
  scene?.setCompare(false);
  scene?.focusPart(selectedPart);
  if (matchMedia('(max-width: 680px)').matches) host.scrollIntoView({block: 'center'});
});
byId('whole-shoe').addEventListener('click', () => {
  byId('spin-shoe').checked = false;
  scene?.focusPart(null);
  if (matchMedia('(max-width: 680px)').matches) host.scrollIntoView({block: 'center'});
});
const motionPreference = window.matchMedia('(prefers-reduced-motion: reduce)');
function syncMotionPreference() {
  const section = document.querySelector('[data-view="section"]').getAttribute('aria-pressed') === 'true';
  byId('spin-shoe').disabled = motionPreference.matches || section;
  byId('spin-shoe').parentElement.title = motionPreference.matches ? 'Rotation disabled by reduced-motion preference' : section ? 'Rotation paused for cutaway inspection' : 'Rotate the concept';
  if (motionPreference.matches) { byId('spin-shoe').checked = false; scene?.setSpin(false); }
}
syncMotionPreference();
motionPreference.addEventListener('change', syncMotionPreference);
byId('reset-view').addEventListener('click', () => {
  scene?.reset();
  byId('spin-shoe').checked = false; byId('compare-bases').checked = false;
  byId('open-fastening').checked = false;
  byId('section-caption').hidden = true;
  byId('comparison-caption').hidden = true;
  document.querySelectorAll('[data-view]').forEach(item => item.setAttribute('aria-pressed', String(item.dataset.view === 'perspective')));
  syncMotionPreference();
  selectPart('base');
  scene?.setFlare(state().flareMm);
});

try {
  const {createScene} = await import('./scene.mjs');
  scene = createScene(host, {
    onSelect: selectPart,
    onReady: () => {
      host.dataset.viewerState = 'ready';
      host.querySelectorAll('canvas').forEach(canvas => { canvas.hidden = false; });
      byId('shoe-fallback').hidden = true;
      byId('viewer-tools').hidden = false;
      byId('detail-actions').hidden = false;
      byId('studio-width').hidden = false;
      byId('comparison-caption').hidden = !byId('compare-bases').checked;
    },
    onError: fallback,
  });
  scene.setFlare(state().flareMm);
} catch {
  fallback();
}
window.addEventListener('pagehide', event => {
  if (!event.persisted) { scene?.dispose(); plotResize.disconnect(); motionPreference.removeEventListener('change', syncMotionPreference); }
});
