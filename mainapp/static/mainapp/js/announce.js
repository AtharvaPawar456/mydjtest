/*
 * Announcement bar (Task 22, GS-06): rotates [data-announce-item] every 5 s inside
 * [data-announce]; pauses on hover/focus; no rotation with prefers-reduced-motion;
 * the close button hides it for this browser session (sessionStorage).
 */
(function () {
  var bar = document.querySelector('[data-announce]');
  if (!bar) return;
  var KEY = 'hmp-announce-off';
  try { if (sessionStorage.getItem(KEY) === bar.getAttribute('data-announce')) { bar.remove(); return; } } catch (e) {}
  var items = bar.querySelectorAll('[data-announce-item]'), i = 0, paused = false;
  var close = bar.querySelector('[data-announce-close]');
  if (close) close.addEventListener('click', function () {
    try { sessionStorage.setItem(KEY, bar.getAttribute('data-announce')); } catch (e) {}
    bar.remove();
  });
  var still = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (items.length < 2 || still) return;
  ['mouseenter', 'focusin'].forEach(function (t) { bar.addEventListener(t, function () { paused = true; }); });
  ['mouseleave', 'focusout'].forEach(function (t) { bar.addEventListener(t, function () { paused = false; }); });
  setInterval(function () {
    if (paused || document.hidden) return;
    items[i].hidden = true;
    i = (i + 1) % items.length;
    items[i].hidden = false;
  }, 5000);
})();
