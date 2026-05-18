/* HD Research Studio — shared across all pages */

/* Stop Google Translate from translating Material Symbols icon names
   ("add_photo_alternate" -> "Optional Add Photo" etc). When the icon font
   hasn't painted, the raw string is visible to Google Translate; even after
   the font paints, Translate may still re-tag the element. Three-layer
   defense: shield the static DOM now, shield again after DOMContentLoaded
   for late nodes, and watch with MutationObserver for runtime additions
   (chat messages, injected nav, async cards). */
(function() {
  function shieldIcons(root) {
    var scope = root && root.querySelectorAll ? root : document;
    var els = scope.querySelectorAll('.material-symbols-outlined');
    for (var i = 0; i < els.length; i++) {
      if (!els[i].hasAttribute('translate')) els[i].setAttribute('translate', 'no');
      els[i].classList.add('notranslate');
    }
  }
  shieldIcons();

  function startObserver() {
    if (typeof MutationObserver === 'undefined' || !document.body) return;
    var observer = new MutationObserver(function(mutations) {
      for (var i = 0; i < mutations.length; i++) {
        var added = mutations[i].addedNodes;
        for (var j = 0; j < added.length; j++) {
          if (added[j].nodeType === 1) shieldIcons(added[j]);
        }
      }
    });
    observer.observe(document.body, { childList: true, subtree: true });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', function() {
      shieldIcons();
      startObserver();
    });
  } else {
    startObserver();
  }
})();

/* Hide page chrome when loaded inside workspace iframe */
(function() {
  if (window.self !== window.top) {
    // We're inside an iframe (workspace shell)
    document.documentElement.classList.add('in-workspace');
    // Hide headers, nav, footers — workspace provides these
    document.addEventListener('DOMContentLoaded', function() {
      var els = document.querySelectorAll('header, [data-universal-nav], [data-universal-footer], nav.sticky, nav.fixed');
      for (var i = 0; i < els.length; i++) {
        els[i].style.display = 'none';
      }
      // Remove top padding that was for the fixed nav
      var main = document.querySelector('main');
      if (main) main.style.paddingTop = '1.5rem';
      // Also hide any standalone footers at the end
      var footers = document.querySelectorAll('footer, .text-center.py-4');
      for (var j = 0; j < footers.length; j++) {
        var ft = footers[j];
        if (ft.textContent.indexOf('not medical advice') > -1 || ft.textContent.indexOf('hdsa.org') > -1) {
          ft.style.display = 'none';
        }
      }
    });
  }
})();

/* Google Analytics */
(function() {
  var GA_ID = 'G-N8BMJ7ZG5V'; // Replace with real measurement ID
  var s = document.createElement('script');
  s.async = true;
  s.src = 'https://www.googletagmanager.com/gtag/js?id=' + GA_ID;
  document.head.appendChild(s);
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
  gtag('config', GA_ID);
})();

/* Inject Google Translate (clean, no popups) */
function googleTranslateElementInit() {
  new google.translate.TranslateElement({
    pageLanguage: 'en',
    includedLanguages: 'en,hi,ta,te,bn,mr,kn,ml,gu,pa,ur,es,fr,de,ja,zh-CN,pt,ar,ko,it,ru',
    layout: google.translate.TranslateElement.InlineLayout.HORIZONTAL,
    autoDisplay: false,
    multilanguagePage: false
  }, 'google_translate_element');
}

/* Load Google Translate script */
(function() {
  var s = document.createElement('script');
  s.src = 'https://translate.google.com/translate_a/element.js?cb=googleTranslateElementInit';
  document.head.appendChild(s);
})();

/* Persona — single source of truth lives in localStorage under
   'hd-research-hub:persona'. shared.js owns the global switcher (injected
   into the universal nav on subpages) and emits the 'hd:persona-changed'
   event on document so other pages (chat.html, the homepage topic
   explorer) can react. Default = learner, persisted on first read. */
window.HDPersona = (function() {
  var KEY = 'hd-research-hub:persona';
  var VALID = { learner: 1, patient: 1, researcher: 1 };
  var LABELS = {
    learner: 'Just learning',
    patient: 'Patient or caregiver',
    researcher: 'Researcher'
  };
  var SHORT = { learner: 'Learner', patient: 'Patient', researcher: 'Researcher' };
  var ORDER = ['learner', 'patient', 'researcher'];

  function get() {
    try {
      var v = window.localStorage.getItem(KEY);
      if (v && VALID[v]) return v;
    } catch (_) {}
    // First read with nothing stored — persist the default so the rest of
    // the site can rely on a real value being present.
    try { window.localStorage.setItem(KEY, 'learner'); } catch (_) {}
    return 'learner';
  }
  function set(v, opts) {
    if (!VALID[v]) v = 'learner';
    try { window.localStorage.setItem(KEY, v); } catch (_) {}
    try {
      document.dispatchEvent(new CustomEvent('hd:persona-changed', {
        detail: { persona: v, source: (opts && opts.source) || 'shared.js' }
      }));
    } catch (_) {}
    return v;
  }
  return { get: get, set: set, KEY: KEY, LABELS: LABELS, SHORT: SHORT, ORDER: ORDER };
})();

/* Inject persona switcher styles once. Kept inline so the picker works
   even if shared.css fails to load. */
(function() {
  if (document.getElementById('hd-persona-switcher-styles')) return;
  var css =
    '.hd-persona-switcher{display:inline-flex;align-items:baseline;gap:6px;font-size:13px;color:#78716c;white-space:nowrap;flex-wrap:nowrap;}' +
    '.hd-persona-switcher .hd-persona-label{color:#78716c;font-weight:500;margin-right:2px;}' +
    '.hd-persona-switcher .hd-persona-btn{background:transparent;border:0;padding:2px 4px;cursor:pointer;font-size:13px;font-weight:500;color:#78716c;transition:color .15s ease;line-height:1.3;border-radius:4px;}' +
    '.hd-persona-switcher .hd-persona-btn:hover{color:#92400e;}' +
    '.hd-persona-switcher .hd-persona-btn[aria-pressed="true"]{color:#b45309;font-weight:600;}' +
    '.hd-persona-switcher .hd-persona-btn:focus-visible{outline:2px solid #f59e0b;outline-offset:2px;}' +
    '.hd-persona-switcher .hd-persona-sep{color:#d6d3d1;}' +
    /* Mobile: collapse to a single chip that expands the three options inline */
    '.hd-persona-mobile{display:none;}' +
    '.hd-persona-mobile-trigger{display:inline-flex;align-items:center;gap:4px;background:#fbf3df;border:1px solid #f5deb3;color:#92400e;padding:4px 10px;border-radius:999px;font-size:12px;font-weight:600;cursor:pointer;}' +
    '.hd-persona-mobile-trigger:focus-visible{outline:2px solid #f59e0b;outline-offset:2px;}' +
    '.hd-persona-mobile-trigger .hd-persona-caret{font-size:14px;line-height:1;color:#b45309;}' +
    '.hd-persona-mobile.is-open .hd-persona-mobile-options{display:inline-flex;}' +
    '.hd-persona-mobile-options{display:none;gap:6px;margin-left:6px;align-items:center;}' +
    '.hd-persona-mobile-options .hd-persona-btn{padding:2px 6px;}' +
    '@media (max-width:767px){' +
      '.hd-persona-switcher{display:none;}' +
      '.hd-persona-mobile{display:inline-flex;align-items:center;}' +
    '}';
  var style = document.createElement('style');
  style.id = 'hd-persona-switcher-styles';
  style.textContent = css;
  document.head.appendChild(style);
})();

/* Build the persona switcher node (used by the injected nav). */
function _hdBuildPersonaSwitcher() {
  var wrap = document.createElement('div');
  wrap.className = 'hd-persona-switcher-wrap flex items-center';

  // Desktop / tablet: full inline switcher.
  var desk = document.createElement('div');
  desk.className = 'hd-persona-switcher';
  desk.setAttribute('role', 'group');
  desk.setAttribute('aria-label', 'Reading level');
  desk.innerHTML = '';  // No prefix — the three buttons read as a toggle on their own
  var order = window.HDPersona.ORDER;
  for (var i = 0; i < order.length; i++) {
    var p = order[i];
    var btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'hd-persona-btn';
    btn.setAttribute('data-persona', p);
    btn.setAttribute('aria-pressed', 'false');
    btn.textContent = window.HDPersona.SHORT[p];
    desk.appendChild(btn);
    if (i < order.length - 1) {
      var sep = document.createElement('span');
      sep.className = 'hd-persona-sep';
      sep.setAttribute('aria-hidden', 'true');
      sep.textContent = '·';
      desk.appendChild(sep);
    }
  }

  // Mobile: collapsed trigger that expands inline.
  var mob = document.createElement('div');
  mob.className = 'hd-persona-mobile';
  mob.setAttribute('role', 'group');
  mob.setAttribute('aria-label', 'Reading level');
  var trigger = document.createElement('button');
  trigger.type = 'button';
  trigger.className = 'hd-persona-mobile-trigger';
  trigger.setAttribute('aria-expanded', 'false');
  trigger.setAttribute('aria-label', 'Change reading level');
  trigger.innerHTML = '<span class="material-symbols-outlined" style="font-size:14px;line-height:1;" translate="no">menu_book</span><span class="hd-persona-mobile-current">Learner</span><span class="hd-persona-caret" aria-hidden="true">▾</span>';
  var opts = document.createElement('span');
  opts.className = 'hd-persona-mobile-options';
  for (var j = 0; j < order.length; j++) {
    var p2 = order[j];
    var b2 = document.createElement('button');
    b2.type = 'button';
    b2.className = 'hd-persona-btn';
    b2.setAttribute('data-persona', p2);
    b2.setAttribute('aria-pressed', 'false');
    b2.textContent = window.HDPersona.SHORT[p2];
    opts.appendChild(b2);
  }
  mob.appendChild(trigger);
  mob.appendChild(opts);

  trigger.addEventListener('click', function() {
    var open = mob.classList.toggle('is-open');
    trigger.setAttribute('aria-expanded', open ? 'true' : 'false');
  });

  wrap.appendChild(desk);
  wrap.appendChild(mob);

  function syncUI(active) {
    var btns = wrap.querySelectorAll('.hd-persona-btn');
    for (var k = 0; k < btns.length; k++) {
      var isActive = btns[k].getAttribute('data-persona') === active;
      btns[k].setAttribute('aria-pressed', isActive ? 'true' : 'false');
      btns[k].classList.toggle('font-semibold', isActive);
      btns[k].classList.toggle('text-amber-700', isActive);
      btns[k].classList.toggle('text-stone-500', !isActive);
      btns[k].classList.toggle('hover:text-amber-700', !isActive);
      btns[k].classList.toggle('cursor-pointer', !isActive);
    }
    var cur = wrap.querySelector('.hd-persona-mobile-current');
    if (cur) cur.textContent = window.HDPersona.SHORT[active] || 'Learner';
  }

  wrap.addEventListener('click', function(e) {
    var t = e.target;
    while (t && t !== wrap && !(t.classList && t.classList.contains('hd-persona-btn'))) t = t.parentNode;
    if (!t || t === wrap) return;
    var p = t.getAttribute('data-persona');
    if (!p) return;
    window.HDPersona.set(p, { source: 'nav-switcher' });
    syncUI(p);
    // Auto-collapse mobile after pick.
    if (mob.classList.contains('is-open')) {
      mob.classList.remove('is-open');
      trigger.setAttribute('aria-expanded', 'false');
    }
  });

  // Keyboard arrows: roving focus across the three buttons (desktop only;
  // mobile is one chip + collapse).
  desk.addEventListener('keydown', function(e) {
    if (e.key !== 'ArrowLeft' && e.key !== 'ArrowRight') return;
    var btns = desk.querySelectorAll('.hd-persona-btn');
    var idx = -1;
    for (var k = 0; k < btns.length; k++) if (btns[k] === document.activeElement) idx = k;
    if (idx === -1) return;
    e.preventDefault();
    var next = e.key === 'ArrowRight' ? (idx + 1) % btns.length : (idx - 1 + btns.length) % btns.length;
    btns[next].focus();
  });

  // Honor any later changes to the persona (e.g. homepage topic toggle).
  document.addEventListener('hd:persona-changed', function(e) {
    var p = e && e.detail && e.detail.persona;
    if (p) syncUI(p);
  });

  // Initial sync.
  syncUI(window.HDPersona.get());

  return wrap;
}

/* Universal nav — injected on every subpage so it matches index.html.
   Skips index.html itself (it owns the canonical nav markup) and skips
   anything explicitly opted out via data-skip-universal-nav. */
(function() {
  var path = window.location.pathname;
  if (path === '/' || path.endsWith('/index.html') || path.endsWith('index.html')) return;
  if (document.querySelector('[data-skip-universal-nav]')) return;
  // On chat.html, swap the "Ask HD Research" CTA for a "Home" link so the
  // top-right click doesn't reload chat.html and wipe the in-memory history.
  var isChat = path.endsWith('/chat.html') || path.endsWith('chat.html');
  var ctaHtml = isChat
    ? '<a href="index.html" class="bg-amber-500 text-white px-5 py-2 rounded-lg font-semibold text-sm hover:shadow-[0_0_15px_rgba(245,158,11,0.4)] transition-all active:scale-95" style="text-decoration:none;">Home</a>'
    : '<a href="chat.html" class="bg-amber-500 text-white px-5 py-2 rounded-lg font-semibold text-sm hover:shadow-[0_0_15px_rgba(245,158,11,0.4)] transition-all active:scale-95" style="text-decoration:none;">Ask HD Research</a>';

  // The injected nav mirrors the rich nav on index.html (max-w-7xl, gold CTA,
  // mobile hamburger), with anchor links rewritten to absolute paths so they
  // jump back into the landing page sections from any subpage.
  var nav = document.createElement('nav');
  nav.setAttribute('data-universal-nav', 'true');
  nav.className = 'bg-[#fdf9e9]/80 backdrop-blur-xl sticky top-0 z-50 shadow-sm';
  nav.innerHTML =
    '<div class="flex justify-between items-center max-w-7xl mx-auto px-4 md:px-6 h-20 gap-3">' +
      '<div class="flex items-center gap-3 md:gap-8 min-w-0">' +
        '<a href="index.html" class="text-lg md:text-2xl font-bold tracking-tighter text-amber-700 shrink-0 whitespace-nowrap" style="text-decoration:none;"><span class="hidden md:inline">HD Research Hub</span><span class="md:hidden">HD Hub</span></a>' +
        '<button onclick="document.getElementById(\'mobile-nav\').classList.toggle(\'active\')" class="md:hidden p-2" aria-label="Open menu">' +
          '<span class="material-symbols-outlined">menu</span>' +
        '</button>' +
        '<div id="mobile-nav" class="mobile-menu hidden md:flex items-center gap-4 lg:gap-6 text-sm font-medium whitespace-nowrap">' +
          '<a href="index.html#how-it-works" class="text-stone-800 hover:text-amber-700 transition-colors">Start Here</a>' +
          '<a href="index.html#pillars" class="text-stone-800 hover:text-amber-700 transition-colors hidden lg:inline">How It Helps</a>' +
          '<a href="index.html#trials" class="text-stone-800 hover:text-amber-700 transition-colors">Trials</a>' +
          '<a href="index.html#ideas" class="text-stone-800 hover:text-amber-700 transition-colors">Ideas</a>' +
          '<a href="research.html" class="text-stone-800 hover:text-amber-700 transition-colors hidden lg:inline">Our Work</a>' +
          '<a href="about.html" class="text-stone-800 hover:text-amber-700 transition-colors hidden xl:inline">About</a>' +
        '</div>' +
      '</div>' +
      '<div class="flex items-center gap-2 md:gap-4 shrink-0">' +
        '<div id="hd-persona-slot" class="hidden lg:block"></div>' +
        '<div id="google_translate_element" class="hidden sm:block"></div>' +
        ctaHtml +
      '</div>' +
    '</div>';

  // Replace any existing top header/nav (including pages that have a
  // legacy <header data-universal-nav> from the older minimal design).
  var existing = document.querySelector('header[data-universal-nav], header.sticky, nav.sticky, header, nav');
  if (existing && existing.parentNode) {
    existing.parentNode.replaceChild(nav, existing);
  } else {
    document.body.insertBefore(nav, document.body.firstChild);
  }

  // Drop the persona switcher into its slot.
  var slot = nav.querySelector('#hd-persona-slot');
  if (slot) slot.appendChild(_hdBuildPersonaSwitcher());

  // Prime persona (writes default to localStorage if unset).
  window.HDPersona.get();
})();

/* Universal footer — injected on every page */
(function() {
  // Only add if no footer already exists
  if (document.querySelector('[data-universal-footer]')) return;

  var footer = document.createElement('div');
  footer.setAttribute('data-universal-footer', 'true');
  footer.style.textAlign = 'center';
  footer.style.padding = '16px';
  footer.innerHTML = '<p style="font-size:12px;color:#a8a29e;">This is a research and educational tool, not medical advice. For HD support, visit <a href="https://hdsa.org" style="color:#78716c;text-decoration:underline;">hdsa.org</a>.</p>';
  document.body.appendChild(footer);
})();
