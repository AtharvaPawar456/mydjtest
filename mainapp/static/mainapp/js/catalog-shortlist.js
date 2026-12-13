/* Task 22 PL-10 shortlist (localStorage, no account) + PD-15 print button. Keep tiny. */
(function () {
  var KEY = 'hmp-shortlist', MAX = 20;
  function get() { try { return JSON.parse(localStorage.getItem(KEY)) || []; } catch (e) { return []; } }
  function put(a) { try { localStorage.setItem(KEY, JSON.stringify(a.slice(0, MAX))); } catch (e) {} }
  function sync() {
    var s = get();
    document.querySelectorAll('[data-shortlist-btn]').forEach(function (b) {
      var on = s.indexOf(b.dataset.ref) > -1;
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
      var l = b.querySelector('[data-shortlist-label]');
      if (l) l.textContent = on ? 'Saved' : 'Save';
    });
    document.querySelectorAll('[data-shortlist-count]').forEach(function (c) { c.textContent = s.length; });
  }
  var page = document.querySelector('[data-shortlist-page]');
  function load() {
    if (!page) return;
    var s = get(), empty = document.querySelector('[data-shortlist-empty]');
    if (empty) empty.hidden = s.length > 0;
    if (!s.length) { page.innerHTML = ''; return; }
    fetch(page.dataset.endpoint + '?ids=' + encodeURIComponent(s.join(',')))
      .then(function (r) { return r.ok ? r.text() : ''; })
      .then(function (h) { page.innerHTML = h; sync(); });
  }
  document.addEventListener('click', function (e) {
    var b = e.target.closest('[data-shortlist-btn]');
    if (b) {
      e.preventDefault();
      var s = get(), i = s.indexOf(b.dataset.ref);
      if (i > -1) s.splice(i, 1); else s.unshift(b.dataset.ref);
      put(s); sync();
      if (page) load();
      return;
    }
    if (e.target.closest('[data-print-btn]')) window.print();
  });
  var t;
  if (window.MutationObserver) new MutationObserver(function () { clearTimeout(t); t = setTimeout(sync, 50); })
    .observe(document.body, { childList: true, subtree: true });
  sync(); load();
})();
