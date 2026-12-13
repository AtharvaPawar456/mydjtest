/*
 * Header search suggestions (Task 22, GS-02/GS-03). Any <input data-suggest="/search/suggest/">
 * inside a <form> gets an accessible combobox listbox: top 5 matches while typing
 * (debounced, min 2 chars) and "popular searches" chips (data-popular="A|B|C") when empty.
 * Keys: ArrowUp/Down move, Enter opens the active option (else submits), Esc closes.
 */
(function () {
  var KIND = { project: 'Project', workshop: 'Workshop', guide: 'Guide' };
  var n = 0;

  function setup(input) {
    var id = 'hmpSuggest' + (++n), wrap = input.parentNode, timer, seq = 0, active = -1, cache = {};
    var box = document.createElement('div');
    box.id = id; box.setAttribute('role', 'listbox'); box.hidden = true;
    box.className = 'absolute left-0 top-full w-[min(28rem,calc(100vw-2rem))] min-w-full z-[60] mt-2 overflow-hidden rounded-2xl border border-slate-200 bg-white p-1.5 text-left shadow-xl dark:border-slate-700 dark:bg-slate-900';
    if (getComputedStyle(wrap).position === 'static') wrap.style.position = 'relative';
    wrap.appendChild(box);
    input.setAttribute('role', 'combobox'); input.setAttribute('aria-autocomplete', 'list');
    input.setAttribute('aria-expanded', 'false'); input.setAttribute('aria-controls', id);
    input.setAttribute('autocomplete', 'off');
    var popular = (input.getAttribute('data-popular') || '').split('|').filter(Boolean);

    function opts() { return box.querySelectorAll('[role=option]'); }
    function close() { box.hidden = true; active = -1; input.setAttribute('aria-expanded', 'false'); input.removeAttribute('aria-activedescendant'); }
    function open() { box.hidden = false; input.setAttribute('aria-expanded', 'true'); }
    function mark(i) {
      var o = opts(); if (!o.length) return;
      active = (i + o.length) % o.length;
      for (var k = 0; k < o.length; k++) {
        var on = k === active;
        o[k].setAttribute('aria-selected', on ? 'true' : 'false');
        o[k].classList.toggle('bg-brand-50', on); o[k].classList.toggle('dark:bg-brand-900/40', on);
      }
      input.setAttribute('aria-activedescendant', o[active].id);
    }
    function opt(i, href, html, cls) {
      return '<a role="option" aria-selected="false" tabindex="-1" id="' + id + 'o' + i + '" href="' + href + '" class="' + cls + '">' + html + '</a>';
    }
    function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }

    function showPopular() {
      if (!popular.length) return close();
      box.innerHTML = '<p class="px-2.5 pb-1.5 pt-1 text-[11px] font-semibold uppercase tracking-wide text-slate-400 dark:text-slate-500" data-i18n="search.popular">Popular searches</p><div class="flex flex-wrap gap-1.5 px-1.5 pb-1.5">' +
        popular.map(function (t, i) {
          return opt(i, '/search/?q=' + encodeURIComponent(t), esc(t), 'rounded-full border border-slate-200 px-3 py-1 text-xs font-semibold text-slate-700 hover:border-brand-300 hover:text-brand-700 dark:border-slate-700 dark:text-slate-200 dark:hover:text-brand-300');
        }).join('') + '</div>';
      if (window.hmpSetLang) try { window.hmpSetLang(localStorage.getItem('hmp-lang') || 'en'); } catch (e) {}
      open();
    }
    function render(q, items) {
      if (input.value.trim() !== q) return;
      if (!items.length) {
        box.innerHTML = '<p class="px-3 py-2 text-sm text-slate-500 dark:text-slate-400">No quick matches — press Enter to search everything.</p>';
        return open();
      }
      box.innerHTML = items.map(function (it, i) {
        return opt(i, esc(it.url), '<span class="min-w-0 flex-1 truncate">' + esc(it.title) + '</span><span class="shrink-0 text-[11px] font-semibold uppercase tracking-wide text-slate-400 dark:text-slate-500">' + (KIND[it.kind] || '') + '</span>',
          'flex items-center gap-3 rounded-xl px-3 py-2 text-sm text-slate-700 hover:bg-slate-50 dark:text-slate-200 dark:hover:bg-slate-800');
      }).join('');
      active = -1; open();
    }
    function update() {
      var q = input.value.trim();
      if (q.length < 2) return showPopular();
      if (cache[q]) return render(q, cache[q]);
      var my = ++seq;
      fetch(input.getAttribute('data-suggest') + '?q=' + encodeURIComponent(q), { headers: { Accept: 'application/json' } })
        .then(function (r) { return r.ok ? r.json() : []; })
        .then(function (d) { cache[q] = d; if (my === seq) render(q, d); })
        .catch(function () {});
    }

    input.addEventListener('input', function () { clearTimeout(timer); timer = setTimeout(update, 200); });
    input.addEventListener('focus', update);
    input.addEventListener('blur', function () { setTimeout(close, 150); });
    box.addEventListener('mousedown', function (e) { e.preventDefault(); });
    input.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
        if (box.hidden) update();
        else mark(active + (e.key === 'ArrowDown' ? 1 : -1));
        e.preventDefault();
      } else if (e.key === 'Escape' && !box.hidden) {
        close(); e.preventDefault(); e.stopPropagation();
      } else if (e.key === 'Enter' && !box.hidden && active > -1) {
        e.preventDefault(); window.location.href = opts()[active].href;
      }
    });
  }

  Array.prototype.forEach.call(document.querySelectorAll('input[data-suggest]'), setup);
})();
