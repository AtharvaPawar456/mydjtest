/*
 * EN / हिं / मरा label toggle (Task 22, GS-07). Key labels + WhatsApp text only;
 * no reload, no library. Loaded with `defer` from base.html.
 *
 * Opt-in convention for any template:
 *   data-i18n="key"              swap the element's text (put it on a <span> that
 *                                holds only text, never on an element with icons)
 *   data-i18n-placeholder="key"  swap the placeholder attribute
 *   data-i18n-aria="key"         swap aria-label (and title, if present)
 *   data-wa-en / data-wa-hi / data-wa-mr = full wa.me URLs: the element's href
 *                                follows the chosen language. If the href was
 *                                changed by the page (it no longer equals data-wa-en)
 *                                the element is left alone.
 *   [data-lang-set="hi"]         buttons that switch language (aria-pressed is kept).
 * Keys live in static/mainapp/i18n/labels.json ({"hi": {key: text}, "mr": {…}});
 * English is whatever the template rendered. Missing keys keep the English text.
 * The choice is stored in localStorage "hmp-lang"; <html lang> follows it.
 */
(function () {
  var LANGS = ['en', 'hi', 'mr'];
  var KEY = 'hmp-lang', DKEY = 'hmp-i18n';
  var me = document.currentScript;
  var src = me && me.getAttribute('data-dict');
  var dict = null;

  function store(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
  function load(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }

  // Dictionary is cached per version (the asset URL) so later pages swap at once.
  try {
    var cached = JSON.parse(load(DKEY) || 'null');
    if (cached && cached.v === src) dict = cached.d;
  } catch (e) {}

  function each(sel, fn) { Array.prototype.forEach.call(document.querySelectorAll(sel), fn); }

  function swap(el, attr, key, table) {
    var orig = 'i18nEn' + attr.replace('-', '');
    var cur = attr === 'text' ? el.textContent : el.getAttribute(attr);
    if (el.dataset[orig] === undefined) el.dataset[orig] = cur || '';
    var next = (table && table[key]) || el.dataset[orig];
    if (attr === 'text') { if (el.textContent !== next) el.textContent = next; }
    else el.setAttribute(attr, next);
  }

  function apply(lang) {
    var t = lang === 'en' ? null : (dict && dict[lang]);
    each('[data-i18n]', function (el) { swap(el, 'text', el.getAttribute('data-i18n'), t); });
    each('[data-i18n-placeholder]', function (el) { swap(el, 'placeholder', el.getAttribute('data-i18n-placeholder'), t); });
    each('[data-i18n-aria]', function (el) {
      var k = el.getAttribute('data-i18n-aria');
      swap(el, 'aria-label', k, t);
      if (el.hasAttribute('title')) swap(el, 'title', k, t);
    });
    each('[data-wa-en]', function (el) {
      var en = el.getAttribute('data-wa-en');
      if (el.dataset.waBase === undefined) el.dataset.waBase = el.getAttribute('href') || '';
      if (el.dataset.waBase !== en) return; // page supplied its own message
      el.setAttribute('href', el.getAttribute('data-wa-' + lang) || en);
    });
    each('[data-lang-set]', function (b) {
      b.setAttribute('aria-pressed', b.getAttribute('data-lang-set') === lang ? 'true' : 'false');
    });
    document.documentElement.lang = lang;
  }

  function setLang(lang) {
    if (LANGS.indexOf(lang) < 0) lang = 'en';
    store(KEY, lang);
    if (lang === 'en' || dict || !src) return apply(lang);
    fetch(src).then(function (r) { return r.json(); }).then(function (d) {
      dict = d; store(DKEY, JSON.stringify({ v: src, d: d }));
      apply(load(KEY) || lang);
    }).catch(function () { apply('en'); });
  }

  window.hmpSetLang = setLang;
  document.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('[data-lang-set]');
    if (b) setLang(b.getAttribute('data-lang-set'));
  });
  var saved = load(KEY);
  if (saved && saved !== 'en') setLang(saved);
  else apply('en');
})();
