(function(root) {
  'use strict';
  const stateLabels = {completed: 'Completed analysis', partial: 'Partial analysis', design: 'Design study', blocked: 'Not run yet (blocked)'};

  function filterPublications(records, query, state, order) {
    const terms = query.toLowerCase().trim().split(/\s+/).filter(Boolean);
    return records.filter(record => {
      if (state !== 'all' && record.run_state !== state) return false;
      const text = [record.id, record.title, record.question, record.method, record.summary, record.model, ...(record.limitations || [])].join(' ').toLowerCase();
      return terms.every(term => text.includes(term));
    }).sort((a, b) => {
      const date = a.published_date.localeCompare(b.published_date) || a.id.localeCompare(b.id);
      return order === 'oldest' ? date : -date;
    });
  }

  function safeArtifact(value) {
    if (typeof value !== 'string' || value.includes('..')) return null;
    return /^(?:data\/[a-zA-Z0-9_/-]+\.(?:json|md)|media\/[a-zA-Z0-9_/-]+\.(?:png|jpg|webp)|experiment-\d+\.html)$/.test(value) ? value : null;
  }

  function init() {
    const $ = id => document.getElementById(id);
    if (!$('research-filters')) return;
    let records = [];
    let selected = new URLSearchParams(location.search).get('experiment');
    const initialSelection = selected;
    const element = (tag, text, className) => {
      const node = document.createElement(tag);
      if (text != null) node.textContent = text;
      if (className) node.className = className;
      return node;
    };
    const icon = name => {
      const node = element('span', name, 'material-symbols-outlined');
      node.setAttribute('aria-hidden', 'true');
      return node;
    };
    const link = (href, label, symbol) => {
      const node = element('a', label);
      node.href = href;
      if (symbol) node.append(icon(symbol));
      return node;
    };
    const date = value => new Date(value + 'T12:00:00Z').toLocaleDateString('en-US', {year: 'numeric', month: 'short', day: 'numeric', timeZone: 'UTC'});

    function renderDetail(record) {
      const detail = $('study-detail');
      detail.replaceChildren();
      detail.hidden = !record;
      if (!record) return;
      const meta = element('div', null, 'study-meta');
      const state = (stateLabels[record.run_state] || 'Saved run') + (record.superseded_by ? ' · superseded' : '');
      meta.append(element('span', record.id), element('span', date(record.published_date)), element('span', state, 'run-state ' + record.run_state));
      if (record.version) meta.append(element('span', 'v' + record.version));
      const title = element('h2', record.title); title.id = 'study-title';
      detail.append(meta, title, element('p', record.question, 'study-question'));
      if (record.superseded_by) detail.append(element('p', 'Superseded by ' + record.superseded_by + '. This run is kept as history and is not the featured version.', 'record-date'));
      const actions = element('div', null, 'study-actions');
      if (safeArtifact(record.page)) {
        const writeup = link(record.page, 'Read write-up', 'arrow_forward');
        writeup.dataset.hdEvent = 'source_click'; actions.append(writeup);
      }
      const question = `What did ${record.id} (${record.title}) investigate, what was saved, and what are its limitations?`;
      const chat = link('chat.html?q=' + encodeURIComponent(question), 'Ask about this study', 'chat');
      chat.dataset.hdEvent = 'contextual_chat';
      chat.id = 'study-chat'; chat.className = 'primary-action'; actions.append(chat); detail.append(actions);
      for (const [label, content] of [['Recorded findings', record.summary], ['Method', record.method]]) {
        const section = element('section', null, 'study-section');
        section.append(element('h3', label), element('p', content));
        if (label === 'Method') section.append(element('p', 'Model / approach: ' + record.model, 'record-date'));
        if (label === 'Recorded findings' && safeArtifact(record.image)) {
          const figure = element('figure'); const image = element('img');
          image.src = record.image; image.alt = record.image_alt || record.title;
          figure.append(image, element('figcaption', record.image_alt || 'Figure from the saved design study.'));
          section.append(figure);
        }
        detail.append(section);
      }
      const limits = element('section', null, 'study-section study-limitations');
      const list = element('ul');
      for (const limitation of record.limitations || []) list.append(element('li', limitation));
      limits.append(element('h3', 'Limitations'), list); detail.append(limits);
      const sources = element('section', null, 'study-section');
      const links = element('div', null, 'source-links');
      for (const [key, label] of [['report', 'Research report (.md)'], ['results', 'Raw results (.json)']]) {
        if (safeArtifact(record[key])) {
          const source = link(record[key], label, 'download'); source.dataset.source = key; links.append(source);
          source.dataset.hdEvent = 'source_click';
        }
      }
      sources.append(element('h3', 'Source artifacts'), links, element('p', 'Recorded publication: ' + date(record.published_date) + '. These files document the run, not independent validation.', 'record-date'));
      detail.append(sources);
    }

    function render() {
      const filtered = filterPublications(records, $('research-search').value, $('research-state').value, $('research-sort').value);
      if (!filtered.some(record => record.id === selected)) selected = filtered[0]?.id || null;
      const url = new URL(location.href);
      if (selected) url.searchParams.set('experiment', selected);
      else url.searchParams.delete('experiment');
      if (url.href !== location.href) history.replaceState(null, '', url);
      $('result-count').textContent = filtered.length + ' of ' + records.length;
      $('no-results').hidden = filtered.length > 0;
      const list = $('experiment-list'); list.replaceChildren();
      for (const record of filtered) {
        const row = link('?experiment=' + encodeURIComponent(record.id), '');
        row.dataset.id = record.id;
        row.setAttribute('aria-current', String(record.id === selected));
        const meta = element('span', null, 'experiment-label');
        meta.append(element('span', record.id), element('span', date(record.published_date)));
        const label = (stateLabels[record.run_state] || 'Saved run') + (record.superseded_by ? ' · superseded' : '');
        row.append(meta, element('span', record.title, 'experiment-title'), element('span', label, 'experiment-type'));
        row.addEventListener('click', event => {
          root.HDAnalytics?.track('research_item_select');
          if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
          event.preventDefault(); selected = record.id;
          const url = new URL(location.href); url.searchParams.set('experiment', selected);
          history.pushState(null, '', url); render();
          if (matchMedia('(max-width: 760px)').matches) {
            $('experiment-browser').open = false;
            $('study-detail').focus({preventScroll: true});
            $('study-detail').scrollIntoView({block: 'start'});
          }
        });
        list.append(row);
      }
      renderDetail(filtered.find(record => record.id === selected));
    }

    async function load() {
      $('loading-state').hidden = false; $('load-error').hidden = true;
      $('workspace-content').hidden = true;
      try {
        const response = await fetch('data/research_workspace.json');
        if (!response.ok) throw new Error('Unavailable');
        const data = await response.json();
        if (data.schema_version !== 1 || !Array.isArray(data.publications) || !data.stats) throw new Error('Invalid records');
        records = data.publications;
        const stats = data.stats;
        $('workspace-summary').textContent = `${stats.experiments} experiments / ${stats.publications} published records`;
        $('corpus-summary').textContent = `${stats.papers} papers in the knowledge base: ${stats.full_text_papers} with full text, ${stats.abstract_only_papers} abstract-only. ${stats.passages.toLocaleString()} distinct passages. ${stats.corpus_papers} papers in the broader corpus.`;
        render(); $('workspace-content').hidden = false;
        if (initialSelection && records.some(record => record.id === initialSelection) && matchMedia('(max-width: 760px)').matches) $('experiment-browser').open = false;
      } catch (error) {
        $('load-error').hidden = false;
      } finally { $('loading-state').hidden = true; }
    }
    $('research-filters').addEventListener('submit', event => event.preventDefault());
    function filterChanged() {
      render();
      $('experiment-browser').open = true;
    }
    $('research-search').addEventListener('input', filterChanged);
    $('research-state').addEventListener('change', filterChanged);
    $('research-sort').addEventListener('change', filterChanged);
    $('clear-filters').addEventListener('click', () => {
      $('research-search').value = ''; $('research-state').value = 'all'; filterChanged(); $('research-search').focus();
    });
    $('retry-load').addEventListener('click', load);
    window.addEventListener('popstate', () => {
      selected = new URLSearchParams(location.search).get('experiment');
      $('research-search').value = ''; $('research-state').value = 'all'; render();
    });
    load();
  }

  if (typeof module !== 'undefined' && module.exports) module.exports = {filterPublications, safeArtifact};
  else { root.HDResearchWorkspace = {filterPublications, safeArtifact}; init(); }
})(typeof window !== 'undefined' ? window : globalThis);
