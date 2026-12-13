/*
 * Homepage "Projects organised for you" card: cross-fade through project photos (Task 24).
 *
 * Markup: systemsetup/_audience_bento.html ([data-aud-rotator]). The first image is
 * server-rendered; the rest come from a JSON list ({src, name, url}) and are created
 * after window "load", each one a step before it is shown.
 *
 * - Every 5 s; the caption link follows the image to that project.
 * - Only the visible College/School panel rotates (the hidden one is inert).
 * - Pauses on hover/focus and while the tab is hidden; off for reduced motion.
 * - Images go through wsrv.nl like the image_tags helper, with the original as fallback.
 */
(function () {
  "use strict";

  var INTERVAL_MS = 5000;
  if (window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

  function cdn(url, w) {
    if (!/^https?:\/\//i.test(url) || /^https:\/\/wsrv\.nl\//.test(url)) return url;
    return "https://wsrv.nl/?url=" + encodeURIComponent(url) + "&w=" + w + "&we&output=webp&q=75";
  }

  function setup(card) {
    var data = card.querySelector('script[type="application/json"]');
    var stage = card.querySelector("[data-rot-stage]");
    var first = stage && stage.querySelector("[data-rot-img]");
    if (!data || !first) return;
    var slides;
    try { slides = JSON.parse(data.textContent) || []; } catch (e) { return; }
    if (slides.length < 2) return;

    var caption = card.querySelector("[data-rot-caption]");
    var name = card.querySelector("[data-rot-name]");
    var panel = card.closest("[data-audience-panel]");
    var imgs = [first];
    var i = 0, paused = false;

    function make(n) {
      if (imgs[n]) return imgs[n];
      var s = slides[n], img = first.cloneNode(false);
      img.removeAttribute("onerror");
      img.removeAttribute("loading");
      img.style.opacity = "0";
      img.onerror = function () { img.onerror = null; img.removeAttribute("srcset"); img.src = s.src; };
      img.srcset = cdn(s.src, 320) + " 320w, " + cdn(s.src, 640) + " 640w, " + cdn(s.src, 960) + " 960w";
      img.src = cdn(s.src, 640);
      stage.appendChild(img);
      imgs[n] = img;
      return img;
    }

    function show(n) {
      var next = make(n);
      // "" falls back to the opacity-60 class; "0" hides the others (CSS transition cross-fades).
      imgs.forEach(function (img) { if (img) img.style.opacity = img === next ? "" : "0"; });
      if (caption) caption.href = slides[n].url;
      if (name) name.textContent = slides[n].name;
      make((n + 1) % slides.length); // fetch the following image ahead of time
      i = n;
    }

    function visible() {
      return !document.hidden && !(panel && panel.hasAttribute("inert"));
    }

    card.addEventListener("mouseenter", function () { paused = true; });
    card.addEventListener("mouseleave", function () { paused = false; });
    card.addEventListener("focusin", function () { paused = true; });
    card.addEventListener("focusout", function () { paused = false; });

    if (visible()) make(1);
    setInterval(function () {
      if (!paused && visible()) show((i + 1) % slides.length);
    }, INTERVAL_MS);
  }

  function init() {
    document.querySelectorAll("[data-aud-rotator]").forEach(setup);
  }
  if (document.readyState === "complete") init();
  else window.addEventListener("load", init);
})();
