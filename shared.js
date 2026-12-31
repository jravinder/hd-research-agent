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

/* Hide navigation when this site frames its own page (workspace shell).
   Disclaimers, the HDSA footer and "not medical advice" always stay visible,
   and a page framed by another site is left untouched (agy r4 #1). */
(function() {
  var sameOriginFrame = false;
  try {
    sameOriginFrame = window.self !== window.top && window.top.location.origin === window.location.origin;
  } catch (e) {
    sameOriginFrame = false;  // A cross-origin parent cannot be read.
  }
  if (!sameOriginFrame) return;
  document.documentElement.classList.add('in-workspace');
  document.addEventListener('DOMContentLoaded', function() {
    var els = document.querySelectorAll('header, [data-universal-nav], nav.sticky, nav.fixed');
    for (var i = 0; i < els.length; i++) {
      els[i].style.display = 'none';
    }
    var main = document.querySelector('main');
    if (main) main.style.paddingTop = '1.5rem';
  });
})();

/* Accessibility: skip-to-content link.
   Keyboard and screen-reader users (relevant for HD patients with motor
   impairment) otherwise have to tab through the whole nav on every page.
   Injected once, hidden until focused, jumps to <main>. Skipped inside the
   workspace iframe shell (which provides its own chrome). */
(function() {
  if (window.self !== window.top) return;  // inside workspace shell
  function addSkipLink() {
    if (document.getElementById('hd-skip-link')) return;
    var main = document.querySelector('main');
    if (main && !main.id) main.id = 'main-content';
    var targetId = (main && main.id) || 'main-content';
    var a = document.createElement('a');
    a.id = 'hd-skip-link';
    a.href = '#' + targetId;
    a.textContent = 'Skip to main content';
    // Visually hidden until keyboard focus, then a clear amber pill top-left.
    a.style.cssText = [
      'position:absolute', 'left:-9999px', 'top:8px', 'z-index:9999',
      'background:#92400e', 'color:#fff', 'padding:10px 16px',
      'border-radius:8px', 'font:600 14px/1 Inter,system-ui,sans-serif',
      'text-decoration:none'
    ].join(';');
    a.addEventListener('focus', function () { a.style.left = '8px'; });
    a.addEventListener('blur', function () { a.style.left = '-9999px'; });
    a.addEventListener('click', function () {
      if (main) { main.setAttribute('tabindex', '-1'); main.focus(); }
    });
    document.body.insertBefore(a, document.body.firstChild);
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', addSkipLink);
  } else {
    addSkipLink();
  }
})();

/* Favicon — inject once so no page 404s on /favicon.ico */
(function() {
  if (document.querySelector('link[rel="icon"]')) return;
  var link = document.createElement('link');
  link.rel = 'icon';
  link.type = 'image/svg+xml';
  link.href = 'favicon.svg';
  document.head.appendChild(link);
})();

/* Pages without a head loader share the same idempotent analytics setup. */
(function() {
  if (window.HDAnalytics || document.querySelector('script[src="analytics.js"]')) return;
  var s = document.createElement('script');
  s.src = 'analytics.js';
  document.head.appendChild(s);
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

/* Inject persona-dropdown + Google-Translate styling once.
   Both controls render as white pill triggers in the nav, with
   matching dropdown menus below. */
(function() {
  if (document.getElementById('hd-persona-switcher-styles')) return;
  var css = [
    /* --- Persona dropdown --- */
    '.hd-persona-dd{position:relative;display:inline-block;}',
    '.hd-persona-trigger{display:inline-flex;align-items:center;gap:6px;background:#fff;border:1px solid #d9d9d5;color:#121214;padding:6px 10px 6px 12px;border-radius:999px;font-size:13px;font-weight:600;line-height:1;cursor:pointer;transition:background .15s ease,border-color .15s ease;white-space:nowrap;}',
    '.hd-persona-trigger:hover{background:#f7f7f5;border-color:#6c6c73;}',
    '.hd-persona-trigger:focus-visible{outline:2px solid #8a1c1c;outline-offset:2px;}',
    '.hd-persona-trigger .hd-persona-icon{font-size:14px;line-height:1;}',
    '.hd-persona-trigger .hd-persona-caret{font-size:14px;line-height:1;color:#8a1c1c;transition:transform .15s ease;}',
    '.hd-persona-dd.is-open .hd-persona-trigger .hd-persona-caret{transform:rotate(180deg);}',
    '.hd-persona-menu{position:absolute;top:calc(100% + 6px);right:0;min-width:220px;background:#fff;border:1px solid #d9d9d5;border-radius:14px;box-shadow:0 12px 36px rgba(18,18,20,0.14);padding:6px;z-index:60;display:none;}',
    '.hd-persona-dd.is-open .hd-persona-menu{display:block;}',
    '.hd-persona-option{display:flex;align-items:center;gap:10px;width:100%;background:transparent;border:0;border-radius:10px;padding:8px 10px;font-size:14px;font-weight:500;color:#44403c;cursor:pointer;text-align:left;transition:background .12s ease,color .12s ease;}',
    '.hd-persona-option:hover{background:#f7f7f5;color:#121214;}',
    '.hd-persona-option:focus-visible{outline:2px solid #8a1c1c;outline-offset:0;}',
    '.hd-persona-option[aria-selected="true"]{color:#8a1c1c;font-weight:700;}',
    '.hd-persona-option .hd-persona-check{margin-left:auto;color:#8a1c1c;font-size:18px;line-height:1;opacity:0;}',
    '.hd-persona-option[aria-selected="true"] .hd-persona-check{opacity:1;}',
    '.hd-persona-option .hd-persona-opt-icon{font-size:18px;line-height:1;}',
    /* --- Google Translate select polish --- */
    '#google_translate_element .goog-te-combo{appearance:none;-webkit-appearance:none;-moz-appearance:none;background-color:#fff;background-image:url("data:image/svg+xml;utf8,<svg xmlns=\\\'http://www.w3.org/2000/svg\\\' width=\\\'12\\\' height=\\\'8\\\' viewBox=\\\'0 0 12 8\\\'><path fill=\\\'%238a1c1c\\\' d=\\\'M6 8 0 0h12L6 8z\\\'/></svg>");background-repeat:no-repeat;background-position:right 10px center;background-size:9px 6px;border:1px solid #d9d9d5 !important;border-radius:999px !important;padding:0 26px 0 12px !important;font-size:13px !important;font-weight:600 !important;height:32px;margin:0 !important;color:#121214 !important;cursor:pointer;line-height:normal;transition:background-color .15s ease,border-color .15s ease;}',
    '#google_translate_element .goog-te-combo:hover{background-color:#f7f7f5;border-color:#6c6c73 !important;}',
    '#google_translate_element .goog-te-combo:focus-visible{outline:2px solid #8a1c1c;outline-offset:2px;}',
  ].join('');
  var style = document.createElement('style');
  style.id = 'hd-persona-switcher-styles';
  style.textContent = css;
  document.head.appendChild(style);
})();

/* Confirm a reading level choice. Only the home page and the chat reword
   themselves, so on every other page the choice would look like it did nothing. */
function _hdPersonaNotice(persona) {
  var note = document.getElementById('hd-persona-notice');
  if (!note) {
    note = document.createElement('div');
    note.id = 'hd-persona-notice';
    note.setAttribute('role', 'status');
    note.style.cssText = 'position:fixed;left:50%;bottom:24px;transform:translateX(-50%);z-index:200;width:max-content;max-width:calc(100vw - 32px);background:#121214;color:#fff;padding:12px 18px;border-radius:4px;font-size:15px;line-height:1.4;';
    document.body.appendChild(note);
  }
  note.textContent = 'Reading level: ' + window.HDPersona.LABELS[persona] + '. This changes the home page and chat answers.';
  note.hidden = false;
  clearTimeout(_hdPersonaNotice.timer);
  _hdPersonaNotice.timer = setTimeout(function() { note.hidden = true; }, 5000);
}

/* Build the persona switcher as a single dropdown. Same trigger/menu pattern
   at every viewport (desktop and mobile both get the dropdown — simpler than
   the previous inline-vs-collapsed split). */
function _hdBuildPersonaSwitcher() {
  var ICONS = { learner: '🌱', patient: '💙', researcher: '🔬' };
  var order = window.HDPersona.ORDER;

  var wrap = document.createElement('div');
  wrap.className = 'hd-persona-dd';

  // Trigger
  var trigger = document.createElement('button');
  trigger.type = 'button';
  trigger.className = 'hd-persona-trigger';
  trigger.setAttribute('aria-haspopup', 'listbox');
  trigger.setAttribute('aria-expanded', 'false');
  trigger.setAttribute('aria-label', 'Reading level');
  trigger.innerHTML =
    '<span class="hd-persona-icon" translate="no">📖</span>' +
    '<span class="hd-persona-current">Learner</span>' +
    '<span class="hd-persona-caret" aria-hidden="true">▾</span>';
  wrap.appendChild(trigger);

  // Menu
  var menu = document.createElement('div');
  menu.className = 'hd-persona-menu';
  menu.setAttribute('role', 'listbox');
  for (var i = 0; i < order.length; i++) {
    var p = order[i];
    var opt = document.createElement('button');
    opt.type = 'button';
    opt.className = 'hd-persona-option';
    opt.setAttribute('role', 'option');
    opt.setAttribute('data-persona', p);
    opt.setAttribute('aria-selected', 'false');
    opt.innerHTML =
      '<span class="hd-persona-opt-icon" translate="no">' + ICONS[p] + '</span>' +
      '<span>' + window.HDPersona.LABELS[p] + '</span>' +
      '<span class="hd-persona-check material-symbols-outlined" translate="no">check</span>';
    menu.appendChild(opt);
  }
  wrap.appendChild(menu);

  function isOpen() { return wrap.classList.contains('is-open'); }
  function openMenu() {
    wrap.classList.add('is-open');
    trigger.setAttribute('aria-expanded', 'true');
    document.addEventListener('click', onDocClick);
    wrap.addEventListener('keydown', onDocKey);
  }
  function closeMenu() {
    wrap.classList.remove('is-open');
    trigger.setAttribute('aria-expanded', 'false');
    document.removeEventListener('click', onDocClick);
    wrap.removeEventListener('keydown', onDocKey);
  }
  function onDocClick(e) { if (!wrap.contains(e.target)) closeMenu(); }
  function onDocKey(e) {
    if (e.key === 'Escape') {
      e.stopPropagation();
      closeMenu();
      trigger.focus();
    }
  }

  trigger.addEventListener('click', function(e) {
    e.stopPropagation();
    if (isOpen()) closeMenu(); else openMenu();
  });

  menu.addEventListener('click', function(e) {
    var t = e.target;
    while (t && t !== menu && !(t.classList && t.classList.contains('hd-persona-option'))) t = t.parentNode;
    if (!t || t === menu) return;
    var p = t.getAttribute('data-persona');
    if (!p) return;
    syncUI(p);
    closeMenu();
    trigger.focus();
    window.HDPersona.set(p, { source: 'nav-switcher' });
    _hdPersonaNotice(p);
  });

  function syncUI(active) {
    var opts = menu.querySelectorAll('.hd-persona-option');
    for (var k = 0; k < opts.length; k++) {
      var isActive = opts[k].getAttribute('data-persona') === active;
      opts[k].setAttribute('aria-selected', isActive ? 'true' : 'false');
    }
    var cur = wrap.querySelector('.hd-persona-current');
    if (cur) cur.textContent = window.HDPersona.SHORT[active] || 'Learner';
    var ic = wrap.querySelector('.hd-persona-trigger .hd-persona-icon');
    if (ic) ic.textContent = ICONS[active] || '📖';
  }

  document.addEventListener('hd:persona-changed', function(e) {
    var p = e && e.detail && e.detail.persona;
    if (p) syncUI(p);
  });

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
      '<div class="flex items-center gap-3 md:gap-5 lg:gap-7 min-w-0">' +
        '<a href="index.html" class="text-lg md:text-2xl font-bold tracking-tighter text-amber-700 shrink-0 whitespace-nowrap" style="text-decoration:none;"><span class="hidden md:inline">HD Research Hub</span><span class="md:hidden">HD Hub</span></a>' +
        '<button type="button" data-mobile-nav-toggle aria-controls="mobile-nav" aria-expanded="false" class="md:hidden p-2" aria-label="Open menu">' +
          '<span class="material-symbols-outlined" aria-hidden="true">menu</span>' +
        '</button>' +
        '<div id="mobile-nav" class="mobile-menu hidden md:flex items-center gap-3 lg:gap-5 text-sm font-medium whitespace-nowrap">' +
          '<a href="index.html#pillars" class="text-stone-800 hover:text-amber-700 transition-colors">Start Here</a>' +
          '<a href="index.html#trials" class="text-stone-800 hover:text-amber-700 transition-colors">Trials</a>' +
          '<a href="research.html" class="text-stone-800 hover:text-amber-700 transition-colors">Experiments</a>' +
          '<a href="hypotheses.html" class="text-stone-800 hover:text-amber-700 transition-colors">Drug ideas</a>' +
          '<a href="programmes.html" class="text-stone-800 hover:text-amber-700 transition-colors">Programmes</a>' +
          '<a href="claims.html" class="text-stone-800 hover:text-amber-700 transition-colors">Claim tree</a>' +
          '<a href="accuracy.html" class="text-stone-800 hover:text-amber-700 transition-colors">Accuracy</a>' +
          '<a href="outlook.html" class="text-stone-800 hover:text-amber-700 transition-colors">Outlook</a>' +
          '<a href="collaborate.html" class="text-stone-800 hover:text-amber-700 transition-colors">Collaborate</a>' +
        '</div>' +
      '</div>' +
      '<div class="flex items-center gap-2 md:gap-4 shrink-0">' +
        '<div id="hd-persona-slot" class="hidden md:block"></div>' +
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

/* One controller for injected navigation and the homepage's existing menu.
   Move preference controls, never clone them: Translate requires a unique ID. */
(function() {
  function initMobileNavigation() {
    var menu = document.getElementById('mobile-nav');
    var nav = menu && menu.closest('nav');
    if (!nav) return;
    var toggle = nav.querySelector('[data-mobile-nav-toggle], button[aria-controls="mobile-nav"], button[aria-label="Open menu"]');
    if (!toggle) return;
    // Retire the homepage's legacy inline toggle to avoid toggling twice.
    toggle.removeAttribute('onclick');
    toggle.type = 'button';
    toggle.setAttribute('aria-controls', menu.id);

    var style = document.createElement('style');
    style.textContent = '@media(max-width:1279px){' +
      '[aria-controls="mobile-nav"]{display:flex!important;}' +
      '#mobile-nav{display:none!important;}' +
      '#mobile-nav.active{display:flex!important;flex-direction:column;align-items:stretch;position:absolute;top:100%;left:0;right:0;gap:0;padding:12px 16px;background:#fff;box-shadow:0 4px 12px rgba(0,0,0,.08);max-height:calc(100dvh - 80px);overflow-y:auto;white-space:normal;}' +
      '#mobile-nav #hd-persona-slot,#mobile-nav #google_translate_element{display:block!important;}' +
      '#mobile-nav #hd-persona-slot,#mobile-nav #google_translate_element{margin-bottom:8px;}' +
      '#mobile-nav .hd-persona-dd{display:block;}' +
      '#mobile-nav .hd-persona-trigger,#mobile-nav .goog-te-combo{width:100%;height:44px;font-size:15px !important;}' +
      '#mobile-nav .hd-persona-caret{margin-left:auto;}' +
      '#mobile-nav .hd-persona-menu{position:static;min-width:0;margin-top:6px;box-shadow:none;}' +
      // Tighter spacing on desktop, so the links stop before the dropdowns
      // instead of running underneath them.
      '}@media(min-width:1280px){#mobile-nav{display:flex!important;gap:11px;}[aria-controls="mobile-nav"]{display:none!important;}' +
      'nav > div:has(#mobile-nav),nav > div > div:has(> #mobile-nav){gap:16px;}' +
      'nav > div > div:has(> #google_translate_element){gap:10px;}' +
      'nav > div > div:has(> #mobile-nav) > :first-child{font-size:18px;flex-shrink:0;overflow:visible;}' +
      '#google_translate_element .goog-te-combo{width:150px;}}';
    document.head.appendChild(style);

    var translate = nav.querySelector('#google_translate_element');
    var persona = nav.querySelector('#hd-persona-slot');
    if (!persona && translate) {
      persona = document.createElement('div');
      persona.id = 'hd-persona-slot';
      persona.className = 'hidden md:block';
      translate.parentNode.insertBefore(persona, translate);
    }
    if (persona && !persona.querySelector('.hd-persona-dd')) {
      persona.appendChild(_hdBuildPersonaSwitcher());
    }
    var controls = [persona, translate].filter(Boolean).map(function(control) {
      var home = document.createComment('Desktop preference control');
      control.parentNode.insertBefore(home, control);
      return { element: control, home: home };
    });

    function setOpen(open) {
      menu.classList.toggle('active', open);
      toggle.setAttribute('aria-expanded', String(open));
      toggle.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
      var icon = toggle.querySelector('.material-symbols-outlined');
      if (icon) {
        icon.textContent = open ? 'close' : 'menu';
        icon.setAttribute('aria-hidden', 'true');
      }
    }
    toggle.addEventListener('click', function() {
      setOpen(!menu.classList.contains('active'));
    });
    menu.addEventListener('click', function(event) {
      if (event.target.closest('a[href]')) setOpen(false);
    });
    // Picking a reading level or a language closes the phone menu, so the page
    // it just changed is visible.
    document.addEventListener('hd:persona-changed', function(event) {
      if (!event.detail || event.detail.source !== 'nav-switcher' || !menu.classList.contains('active')) return;
      setOpen(false);
      toggle.focus();
    });
    menu.addEventListener('change', function(event) {
      if (event.target.closest('#google_translate_element')) setOpen(false);
    });
    document.addEventListener('keydown', function(event) {
      if (event.key === 'Escape' && menu.classList.contains('active')) {
        setOpen(false);
        toggle.focus();
      }
    });
    var mobile = window.matchMedia('(max-width:1279px)');
    function placeControls() {
      setOpen(false);
      // The controls go above the links on phones: at the bottom of the menu
      // their options opened below the edge of the screen.
      var firstLink = menu.querySelector('a');
      controls.forEach(function(control) {
        if (mobile.matches) menu.insertBefore(control.element, firstLink);
        else control.home.parentNode.insertBefore(control.element, control.home.nextSibling);
      });
    }
    mobile.addEventListener('change', placeControls);
    placeControls();
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initMobileNavigation);
  } else {
    initMobileNavigation();
  }
})();

/* Universal footer — injected on every page */
(function() {
  // Only add if no footer already exists
  if (document.querySelector('[data-universal-footer]')) return;

  var footer = document.createElement('div');
  footer.setAttribute('data-universal-footer', 'true');
  footer.style.textAlign = 'center';
  footer.style.padding = '16px';
  footer.innerHTML = '<p style="font-size:12px;color:#78716c;">For education only, not medical advice. For HD support, visit <a href="https://hdsa.org" target="_blank" rel="noopener noreferrer" style="color:#57534e;text-decoration:underline;">hdsa.org</a>.</p>';
  document.body.appendChild(footer);
})();
