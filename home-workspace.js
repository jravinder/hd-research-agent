(function () {
  'use strict';

  function init() {
    const main = document.querySelector('.home-main');
    if (!main || main.dataset.homeReady) return;
    const byId = id => document.getElementById(id);
    const panels = [...main.querySelectorAll('section[data-home-view]')];
    const links = [...main.querySelectorAll('a[data-view-link]')];
    const search = byId('home-search');
    const coverage = byId('home-coverage');
    if (!panels.length || !search || !coverage) return;
    main.dataset.homeReady = 'true';

    const views = new Set(panels.map(panel => panel.id));
    const aliases = {pillars: 'papers', ideas: 'experiments'};
    const coverages = new Set(['indexed', 'all', 'full_text', 'abstract', 'unknown', 'discovered']);
    const pageSize = 12;
    const records = new Map(panels.map(panel => [panel.id, [...panel.querySelectorAll('[data-home-record]')]]));
    const linkViews = new Map(links.map(link => [link, new URL(link.href, location.href).hash.slice(1)]));
    let state;

    function readLocation() {
      const url = new URL(location.href);
      const hash = url.hash.slice(1);
      const view = aliases[hash] || hash;
      const requestedPage = Number(url.searchParams.get('page'));
      state = {
        view: views.has(view) ? view : 'papers',
        search: url.searchParams.get('search') || '',
        coverage: coverages.has(url.searchParams.get('coverage')) ? url.searchParams.get('coverage') : 'indexed',
        page: Number.isSafeInteger(requestedPage) && requestedPage > 0 ? requestedPage : 1,
      };
    }

    function stateUrl(view = state.view, page = state.page) {
      const url = new URL(location.href);
      url.hash = view;
      for (const [key, value] of [['search', state.search], ['coverage', state.coverage], ['page', String(page)]]) {
        url.searchParams.set(key, value);
      }
      return url;
    }

    function render(historyMode = 'replace', syncUrl = true) {
      search.value = state.search;
      coverage.value = state.coverage;
      const terms = state.search.toLowerCase().trim().split(/\s+/).filter(Boolean);
      const active = records.get(state.view) || [];
      const filtered = active.filter(record => {
        const text = (record.dataset.search || record.textContent).toLowerCase();
        if (!terms.every(term => text.includes(term))) return false;
        if (state.view !== 'papers' || state.coverage === 'all') return true;
        return state.coverage === 'indexed'
          ? ['full_text', 'abstract', 'unknown'].includes(record.dataset.coverage)
          : record.dataset.coverage === state.coverage;
      });
      const pages = Math.max(1, Math.ceil(filtered.length / pageSize));
      state.page = Math.min(state.page, pages);
      const start = (state.page - 1) * pageSize;
      const visible = new Set(filtered.slice(start, start + pageSize));
      for (const panel of panels) {
        panel.hidden = panel.id !== state.view;
        for (const record of records.get(panel.id)) record.hidden = !visible.has(record);
      }
      for (const link of links) {
        const view = linkViews.get(link);
        if (view === state.view) link.setAttribute('aria-current', 'page');
        else link.removeAttribute('aria-current');
        link.href = stateUrl(view, 1).href;
      }
      if (byId('coverage-control')) byId('coverage-control').hidden = state.view !== 'papers';
      if (byId('home-search-label')) byId('home-search-label').textContent = 'Search ' + state.view;
      if (byId('home-result-count')) byId('home-result-count').textContent = filtered.length
        ? `${start + 1}-${Math.min(start + pageSize, filtered.length)} of ${filtered.length} ${state.view}`
        : `0 ${state.view}`;
      if (byId('home-empty')) byId('home-empty').hidden = filtered.length > 0;
      if (byId('home-prev')) byId('home-prev').disabled = state.page === 1;
      if (byId('home-next')) byId('home-next').disabled = state.page === pages;
      if (byId('home-page')) byId('home-page').textContent = `Page ${state.page} of ${pages}`;
      const pagination = main.querySelector('.home-pagination');
      if (pagination) pagination.hidden = pages <= 1;
      const url = stateUrl();
      if (syncUrl && url.href !== location.href) history[historyMode === 'push' ? 'pushState' : 'replaceState'](null, '', url);
    }

    for (const link of links) link.addEventListener('click', event => {
      if (event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      state.view = linkViews.get(link);
      state.page = 1;
      render('push');
    });
    search.addEventListener('input', () => {
      state.search = search.value;
      state.page = 1;
      render();
    });
    coverage.addEventListener('change', () => {
      state.coverage = coverage.value;
      state.page = 1;
      render('push');
    });
    byId('home-reset')?.addEventListener('click', event => {
      event.preventDefault();
      state.search = '';
      state.coverage = 'indexed';
      state.page = 1;
      render('push');
      search.focus();
    });
    for (const [id, step] of [['home-prev', -1], ['home-next', 1]]) {
      byId(id)?.addEventListener('click', event => {
        event.preventDefault();
        state.page = Math.max(1, state.page + step);
        render('push');
      });
    }
    const restore = () => { readLocation(); render(); };
    window.addEventListener('popstate', restore);
    window.addEventListener('hashchange', restore);
    readLocation();
    render('replace', false);
    if (byId('home-controls')) byId('home-controls').hidden = false;
    // Avoid a native fragment jump while the initial document is still loading.
    const syncInitialUrl = () => history.replaceState(null, '', stateUrl());
    if (document.readyState === 'complete') syncInitialUrl();
    else window.addEventListener('load', syncInitialUrl, {once: true});
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init, {once: true});
  else init();
})();
