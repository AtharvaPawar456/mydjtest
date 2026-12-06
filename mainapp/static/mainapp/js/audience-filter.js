/**
 * College / School audience UI (Task 16). Progressive enhancement only:
 * every control is a link or works server-side without this file.
 *
 *  - [data-audience-switch]  segmented radiogroup with a sliding pill.
 *      data-mode="local": toggles [data-audience-panel] on the page (homepage bento)
 *      data-mode="link":  options are links that change ?aud= (filter bar)
 *    Arrow keys move between options; the choice is saved in localStorage
 *    (`hmp_audience`).
 *  - [data-audience-filter-bar]  chips / active filters / switch links update
 *    the results in place: an XHR to the same URL with X-Requested-With (the
 *    server returns the results partial, which includes this bar), skeleton
 *    cards while loading, history.pushState, and a View Transition when the
 *    browser supports it. popstate is handled by ajax-filters.js (same partial).
 *  - [data-filter-sheet]  mobile bottom sheet (<dialog>): open/close, Esc,
 *    backdrop click, focus trap; stays open while chips are toggled.
 */
(function () {
  'use strict';

  var STORAGE_KEY = 'hmp_audience';
  var reduceMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  function save(aud) {
    try { if (aud) localStorage.setItem(STORAGE_KEY, aud); } catch (e) { /* private mode */ }
  }

  function withTransition(update) {
    if (!reduceMotion && document.startViewTransition) {
      document.startViewTransition(update);
    } else {
      update();
    }
  }

  /* ------------------------------------------------------------ switch */

  function options(sw) {
    return Array.prototype.slice.call(sw.querySelectorAll('[data-audience-option]'));
  }

  function placePill(sw) {
    var pill = sw.querySelector('[data-audience-pill]');
    var current = sw.querySelector('[data-audience-option][aria-checked="true"]');
    if (!pill) return;
    if (!current) { pill.style.opacity = '0'; return; }
    var group = pill.parentElement;
    var x = current.offsetLeft - group.clientLeft - 4; // 4px = p-1 inset of the pill
    pill.style.opacity = '1';
    pill.style.width = current.offsetWidth + 'px';
    pill.style.transform = 'translateX(' + Math.max(0, x) + 'px)';
  }

  function setChecked(sw, slug) {
    options(sw).forEach(function (o) {
      var on = o.getAttribute('data-audience-option') === slug;
      o.setAttribute('aria-checked', on ? 'true' : 'false');
      o.setAttribute('tabindex', on ? '0' : '-1');
    });
    placePill(sw);
  }

  function showPanel(scope, slug) {
    scope.querySelectorAll('[data-audience-panel]').forEach(function (p) {
      var on = p.getAttribute('data-audience-panel') === slug;
      p.classList.toggle('invisible', !on);
      if (on) { p.removeAttribute('aria-hidden'); p.removeAttribute('inert'); }
      else { p.setAttribute('aria-hidden', 'true'); p.setAttribute('inert', ''); }
    });
  }

  function choose(sw, option, viaKeyboard) {
    var slug = option.getAttribute('data-audience-option');
    save(slug);
    if (sw.getAttribute('data-mode') === 'local') {
      var scope = sw.closest('[data-audience-bento]') || document;
      withTransition(function () {
        setChecked(sw, slug);
        showPanel(scope, slug);
      });
      if (viaKeyboard) option.focus();
    } else if (viaKeyboard) {
      option.focus();
      option.click(); // link mode: navigate / AJAX via the click handler
    }
  }

  function initSwitch(sw) {
    if (sw.__audienceInit) { placePill(sw); return; }
    sw.__audienceInit = true;
    placePill(sw);

    sw.addEventListener('click', function (e) {
      var opt = e.target.closest('[data-audience-option]');
      if (!opt || !sw.contains(opt)) return;
      if (sw.getAttribute('data-mode') === 'local') {
        e.preventDefault();
        choose(sw, opt, false);
      } else {
        save(opt.getAttribute('data-audience-option'));
        setChecked(sw, opt.getAttribute('data-audience-option')); // instant feedback
      }
    });

    sw.addEventListener('keydown', function (e) {
      var keys = ['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown', 'Home', 'End'];
      if (keys.indexOf(e.key) === -1) return;
      var opts = options(sw);
      var idx = opts.indexOf(document.activeElement);
      if (idx === -1) return;
      e.preventDefault();
      var next = idx;
      if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') next = (idx - 1 + opts.length) % opts.length;
      if (e.key === 'ArrowRight' || e.key === 'ArrowDown') next = (idx + 1) % opts.length;
      if (e.key === 'Home') next = 0;
      if (e.key === 'End') next = opts.length - 1;
      choose(sw, opts[next], true);
    });
  }

  /* ------------------------------------------------------------ results updates */

  function skeleton(target) {
    var grid = target.querySelector('.product-masonry');
    if (!grid) { target.setAttribute('aria-busy', 'true'); return; }
    var html = '';
    for (var i = 0; i < 6; i++) {
      html += '<div class="break-inside-avoid mb-6 rounded-2xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 overflow-hidden" aria-hidden="true">' +
        '<div class="aspect-[4/3] bg-slate-200 dark:bg-slate-800 motion-safe:animate-pulse"></div>' +
        '<div class="p-5 space-y-3"><div class="h-4 w-3/4 rounded bg-slate-200 dark:bg-slate-800 motion-safe:animate-pulse"></div>' +
        '<div class="h-3 w-full rounded bg-slate-100 dark:bg-slate-800/70 motion-safe:animate-pulse"></div>' +
        '<div class="h-3 w-2/3 rounded bg-slate-100 dark:bg-slate-800/70 motion-safe:animate-pulse"></div></div></div>';
    }
    grid.innerHTML = html;
    target.setAttribute('aria-busy', 'true');
  }

  function sheetIsOpen() {
    var d = document.querySelector('[data-filter-sheet]');
    return !!(d && d.open);
  }

  function load(url, target, push) {
    var reopenSheet = sheetIsOpen();
    if (!reopenSheet) skeleton(target);
    fetch(url, { headers: { 'X-Requested-With': 'XMLHttpRequest' } })
      .then(function (r) {
        if (!r.ok) throw new Error('HTTP ' + r.status);
        return r.text();
      })
      .then(function (html) {
        withTransition(function () {
          target.innerHTML = html;
          target.removeAttribute('aria-busy');
          init(target);
          if (reopenSheet) openSheet(true);
        });
        if (push) history.pushState({ ajaxFilter: true }, '', url);
        var bar = target.querySelector('[data-audience-filter-bar]');
        if (!reopenSheet && bar && bar.getBoundingClientRect().top < 0) {
          bar.scrollIntoView({ behavior: reduceMotion ? 'auto' : 'smooth', block: 'start' });
        }
      })
      .catch(function () { window.location.href = url; });
  }

  function initFilterBar(bar) {
    if (bar.__audienceInit) return;
    bar.__audienceInit = true;
    var container = bar.closest('[data-ajax-filter]');
    var target = container && document.querySelector(container.getAttribute('data-ajax-target'));
    // Only update in place when the server partial re-renders this bar.
    if (!target || !target.contains(bar)) return;

    function onClick(e) {
      var link = e.target.closest('a[href]');
      if (!link) return;
      if (!(link.hasAttribute('data-filter-chip') || link.hasAttribute('data-audience-option'))) return;
      if (e.metaKey || e.ctrlKey || e.shiftKey || e.button === 1) return;
      e.preventDefault();
      e.stopPropagation(); // ajax-filters.js would otherwise swap a second time
      var aud = new URL(link.href, window.location.href).searchParams.get('aud');
      if (aud) save(aud);
      load(link.getAttribute('href'), target, true);
    }
    // Capture phase so we run before ajax-filters.js' bubbling listener.
    bar.addEventListener('click', onClick, true);
    var sheet = document.getElementById('audienceFilterSheet');
    if (sheet && target.contains(sheet)) sheet.addEventListener('click', onClick, true);
  }

  /* ------------------------------------------------------------ bottom sheet */

  var lastOpener = null;

  function focusables(root) {
    return Array.prototype.slice.call(root.querySelectorAll(
      'a[href], button:not([disabled]), [tabindex]:not([tabindex="-1"])'
    )).filter(function (el) { return el.offsetParent !== null; });
  }

  function openSheet(keepFocus) {
    var d = document.querySelector('[data-filter-sheet]');
    if (!d || d.open) return;
    if (typeof d.showModal === 'function') d.showModal(); else d.setAttribute('open', '');
    document.documentElement.classList.add('overflow-hidden');
    if (!keepFocus) {
      var first = focusables(d)[0];
      if (first) first.focus();
    }
  }

  function closeSheet() {
    var d = document.querySelector('[data-filter-sheet]');
    if (!d) return;
    if (d.open) { if (typeof d.close === 'function') d.close(); else d.removeAttribute('open'); }
    document.documentElement.classList.remove('overflow-hidden');
    if (lastOpener && document.contains(lastOpener)) lastOpener.focus();
    else {
      var btn = document.querySelector('[data-filter-sheet-open]');
      if (btn) btn.focus();
    }
  }

  document.addEventListener('click', function (e) {
    var opener = e.target.closest('[data-filter-sheet-open]');
    if (opener) { lastOpener = opener; openSheet(false); return; }
    if (e.target.closest('[data-filter-sheet-close]')) { closeSheet(); return; }
    var d = e.target.closest('[data-filter-sheet]');
    if (d && e.target === d) closeSheet(); // click on the backdrop area
  });

  document.addEventListener('keydown', function (e) {
    var d = document.querySelector('[data-filter-sheet]');
    if (!d || !d.open) return;
    if (e.key === 'Escape') { e.preventDefault(); closeSheet(); return; }
    if (e.key !== 'Tab') return;
    var f = focusables(d);
    if (!f.length) return;
    var first = f[0], last = f[f.length - 1];
    if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
    else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
  });

  /* ------------------------------------------------------------ init */

  function init(root) {
    (root || document).querySelectorAll('[data-audience-switch]').forEach(initSwitch);
    (root || document).querySelectorAll('[data-audience-filter-bar]').forEach(initFilterBar);
  }

  function boot() {
    init(document);
    // Re-init after any other script (ajax-filters.js popstate) swaps results.
    document.querySelectorAll('[data-ajax-filter]').forEach(function (c) {
      var t = document.querySelector(c.getAttribute('data-ajax-target'));
      if (!t || !window.MutationObserver) return;
      new MutationObserver(function () { init(t); }).observe(t, { childList: true });
    });
    var resize;
    window.addEventListener('resize', function () {
      clearTimeout(resize);
      resize = setTimeout(function () { document.querySelectorAll('[data-audience-switch]').forEach(placePill); }, 100);
    });
    if (document.fonts && document.fonts.ready) {
      document.fonts.ready.then(function () { document.querySelectorAll('[data-audience-switch]').forEach(placePill); });
    }
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
