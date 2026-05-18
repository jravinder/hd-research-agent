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
    '<div class="flex justify-between items-center max-w-7xl mx-auto px-6 h-20">' +
      '<div class="flex items-center gap-4 md:gap-8">' +
        '<a href="index.html" class="text-2xl font-bold tracking-tighter text-amber-700" style="text-decoration:none;">HD Research Hub</a>' +
        '<button onclick="document.getElementById(\'mobile-nav\').classList.toggle(\'active\')" class="md:hidden p-2" aria-label="Open menu">' +
          '<span class="material-symbols-outlined">menu</span>' +
        '</button>' +
        '<div id="mobile-nav" class="mobile-menu hidden md:flex items-center gap-8 text-sm font-medium">' +
          '<a href="index.html#how-it-works" class="text-stone-800 hover:text-amber-700 transition-colors">Start Here</a>' +
          '<a href="index.html#pillars" class="text-stone-800 hover:text-amber-700 transition-colors">How It Helps</a>' +
          '<a href="index.html#trials" class="text-stone-800 hover:text-amber-700 transition-colors">Trials</a>' +
          '<a href="index.html#ideas" class="text-stone-800 hover:text-amber-700 transition-colors">Ideas</a>' +
          '<a href="research.html" class="text-stone-800 hover:text-amber-700 transition-colors">Our Work</a>' +
          '<a href="about.html" class="text-stone-800 hover:text-amber-700 transition-colors">About</a>' +
        '</div>' +
      '</div>' +
      '<div class="flex items-center gap-4">' +
        '<div id="google_translate_element"></div>' +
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
