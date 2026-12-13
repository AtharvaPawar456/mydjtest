/* Photo grid: <dialog> lightbox + instant album chips (Task 22 F6; shared with /model-craft/, Task 23). */
(function () {
  var grid = document.querySelector('[data-gal-grid]'), dlg = document.querySelector('[data-gal-dialog]');
  if (!grid || !dlg) return;
  var img = dlg.querySelector('[data-gal-img]'), cap = dlg.querySelector('[data-gal-caption]'),
      link = dlg.querySelector('[data-gal-link]'), list = [], i = 0;
  function visible() { return [].filter.call(grid.querySelectorAll('[data-gal-open]'), function (a) { return !a.closest('[data-gal-item]').hidden; }); }
  function show(n) {
    i = (n + list.length) % list.length;
    var a = list[i], orig = a.getAttribute('data-orig');
    img.onerror = orig ? function () { img.onerror = null; img.src = orig; } : null;
    img.src = a.getAttribute('data-full'); img.alt = a.getAttribute('data-alt');
    cap.textContent = a.getAttribute('data-caption') || a.getAttribute('data-alt');
    var href = a.getAttribute('data-link');
    link.hidden = !href; if (href) link.href = href;
  }
  grid.addEventListener('click', function (e) {
    var a = e.target.closest('[data-gal-open]');
    if (!a || !dlg.showModal) return;
    e.preventDefault(); list = visible(); show(list.indexOf(a)); dlg.showModal();
  });
  dlg.querySelector('[data-gal-prev]').onclick = function () { show(i - 1); };
  dlg.querySelector('[data-gal-next]').onclick = function () { show(i + 1); };
  dlg.querySelector('[data-gal-close]').onclick = function () { dlg.close(); };
  dlg.addEventListener('click', function (e) { if (e.target === dlg) dlg.close(); });
  dlg.addEventListener('keydown', function (e) {
    if (e.key === 'ArrowLeft') show(i - 1); else if (e.key === 'ArrowRight') show(i + 1);
  });
  dlg.addEventListener('close', function () { img.src = ''; });
  // Instant album filtering when the page holds every album (no reload).
  var chips = document.querySelector('[data-gal-chips]');
  var ON = ['border-brand-600', 'bg-brand-600', 'text-white'],
      OFF = ['border-slate-200', 'bg-white', 'text-slate-700', 'dark:border-slate-700', 'dark:bg-slate-900', 'dark:text-slate-200'];
  if (chips && grid.hasAttribute('data-all')) chips.addEventListener('click', function (e) {
    var c = e.target.closest('[data-album]'); if (!c) return;
    e.preventDefault();
    var slug = c.getAttribute('data-album');
    grid.querySelectorAll('[data-gal-item]').forEach(function (li) { li.hidden = !!slug && li.getAttribute('data-album') !== slug; });
    chips.querySelectorAll('[data-album]').forEach(function (x) {
      var on = x === c;
      ON.forEach(function (k) { x.classList.toggle(k, on); });
      OFF.forEach(function (k) { x.classList.toggle(k, !on); });
      if (on) x.setAttribute('aria-current', 'page'); else x.removeAttribute('aria-current');
    });
    history.replaceState(null, '', c.getAttribute('href'));
  });
})();
