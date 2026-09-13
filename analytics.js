(function(root) {
  'use strict';
  if (root.HDAnalytics) return;
  const GA_ID = 'G-N8BMJ7ZG5V';
  const origins = new Set(['https://hdresearch.xyz', 'https://hd-research-agent.vercel.app']);
  if (root.HD_ANALYTICS_ENABLED !== true || !origins.has(root.location.origin)) {
    root.HDAnalytics = Object.freeze({track: function() {}});
    return;
  }
  const pages = new Set(['/', '/index.html', '/chat.html', '/research.html', '/about.html', '/privacy.html', '/terms.html', '/start.html']);
  const events = new Set(['research_item_select', 'contextual_chat', 'chat_request', 'chat_complete', 'source_click']);
  const outcomes = new Set(['complete', 'source_fallback', 'unknown', 'http_error', 'error', 'empty_response']);

  // Unknown routes and numbered experiments collapse to a fixed aggregate route.
  function safeLocation(value) {
    try {
      const url = new URL(value);
      if (!origins.has(url.origin)) return '';
      const pathname = pages.has(url.pathname) ? url.pathname : '/';
      return url.origin + pathname;
    } catch (_) { return ''; }
  }
  const metadata = {
    page_location: safeLocation(root.location.href) || 'https://hdresearch.xyz/',
    page_referrer: safeLocation(root.document.referrer),
    page_title: 'HD Research Hub',
  };
  root.dataLayer = root.dataLayer || [];
  root.gtag = root.gtag || function() { root.dataLayer.push(arguments); };

  function send(name, detail) {
    try { root.gtag('event', name, Object.assign({}, metadata, detail)); }
    catch (_) { /* Analytics must never interrupt the research workflow. */ }
  }
  function track(name, detail) {
    if (!events.has(name)) return;
    if (name === 'chat_complete') {
      if (!detail || !outcomes.has(detail.outcome)) return;
      send(name, {outcome: detail.outcome});
    } else send(name);
  }
  root.HDAnalytics = Object.freeze({track});
  root.gtag('js', new Date());
  root.gtag('config', GA_ID, Object.assign({}, metadata, {
    send_page_view: false,
    allow_google_signals: false,
    allow_ad_personalization_signals: false,
    ignore_referrer: true,
  }));
  send('page_view');
  const script = root.document.createElement('script');
  script.async = true;
  script.src = 'https://www.googletagmanager.com/gtag/js?id=' + GA_ID;
  root.document.head.appendChild(script);

  // Only authored markers are observed; never inspect link URLs, text or forms.
  root.document.addEventListener('click', function(event) {
    const link = event.target.closest && event.target.closest('a[data-hd-event]');
    if (!link) return;
    const name = link.getAttribute('data-hd-event');
    if (name === 'source_click' || name === 'contextual_chat') track(name);
  });
})(window);
