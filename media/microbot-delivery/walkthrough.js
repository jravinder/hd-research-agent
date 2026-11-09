(() => {
  'use strict';
  const root = document.getElementById('delivery-stage');
  if (!root) return;
  const steps = ['navigate', 'access', 'release', 'clear'];
  const copy = {
    navigate: {
      title: 'Navigate inside a vessel', label: 'Vessel navigation', evidence: 'Navigation evidence',
      text: 'Magnetic fields steer a carrier toward a location. Model and animal navigation studies support investigating this step, not assuming brain-tissue delivery.',
      directTitle: 'Navigate after surgical access', directLabel: 'Direct-access navigation',
      directText: 'A carrier enters through surgical access, then travels toward a target. The cited sheep study examined navigation and tissue responses, not HD treatment.',
    },
    access: {
      title: 'Reach tissue beyond the vessel', label: 'Unresolved barrier access', evidence: 'Access route matters',
      text: 'The blood-brain barrier is not an open doorway. Vascular navigation does not establish that the carrier or its payload can reach the target tissue.',
      directTitle: 'Use direct surgical access', directLabel: 'Surgical access, not BBB crossing',
      directText: 'Direct access bypasses the need to enter through the vessel wall. It introduces an invasive procedure and separate tissue-distribution and injury questions.',
    },
    release: {
      title: 'Release an intact payload', label: 'Hypothetical local release', evidence: 'Delivery to be tested',
      text: 'A carrier near the target is not enough. The payload must be released, remain active and reach the intended cells. This illustration does not establish any of those outcomes.',
    },
    clear: {
      title: 'Account for what remains', label: 'Retrieval or breakdown?', evidence: 'Material fate to be tested',
      text: 'Retrieval and material breakdown are different strategies. Neither is guaranteed by guidance: retention, breakdown products and repeat-dose effects need their own evidence.',
    },
  };
  let current = 0;
  let route = 'vascular';
  const byId = id => document.getElementById(id);

  function render() {
    const step = steps[current];
    const entry = copy[step];
    const direct = route === 'direct';
    const title = direct && entry.directTitle || entry.title;
    const text = direct && entry.directText || entry.text;
    root.dataset.step = step;
    root.dataset.route = route;
    byId('stage-title').textContent = title;
    byId('stage-text').textContent = text;
    byId('stage-evidence').textContent = entry.evidence;
    byId('scene-state').textContent = direct && entry.directLabel || entry.label;
    byId('scene-title').textContent = title;
    byId('scene-description').textContent = text;
    byId('stage-count').textContent = `${String(current + 1).padStart(2, '0')} / 04`;
    byId('route-note').textContent = direct
      ? 'Direct access requires a procedure. It is not evidence of blood-brain barrier crossing.'
      : 'The bloodstream route still needs a way from the vessel into the target tissue.';
    byId('walkthrough-prev').disabled = current === 0;
    byId('walkthrough-next').disabled = current === steps.length - 1;
    root.querySelectorAll('[data-delivery-step]').forEach(button => {
      button.setAttribute('aria-pressed', String(button.dataset.deliveryStep === step));
    });
    root.querySelectorAll('[data-delivery-route]').forEach(button => {
      button.setAttribute('aria-pressed', String(button.dataset.deliveryRoute === route));
    });
    root.querySelectorAll('[data-scene-step]').forEach(group => {
      group.setAttribute('aria-hidden', String(group.dataset.sceneStep !== step));
    });
  }

  root.querySelectorAll('[data-delivery-step]').forEach(button => {
    button.addEventListener('click', () => { current = steps.indexOf(button.dataset.deliveryStep); render(); });
  });
  root.querySelectorAll('[data-delivery-route]').forEach(button => {
    button.addEventListener('click', () => { route = button.dataset.deliveryRoute; render(); });
  });
  byId('walkthrough-prev').addEventListener('click', () => { current = Math.max(0, current - 1); render(); });
  byId('walkthrough-next').addEventListener('click', () => { current = Math.min(steps.length - 1, current + 1); render(); });
  render();
  root.hidden = false;
  document.querySelector('.delivery-figure').hidden = true;
})();
