/*
 * Homepage hero cards: cross-fade through real project photos.
 *
 * Markup: systemsetup/_hero_rotator.html. The first slide is real markup that
 * loads with the page. The remaining slides arrive as a compact JSON list
 * ({o: original image URL, t: title, u: link}) and are turned into slides
 * after the window "load" event, each image fetched one step before it is
 * shown, so the rotation costs nothing on the critical path.
 *
 * - Images go through the wsrv.nl CDN (resized WebP), with the original URL as
 *   the fallback; keep this in sync with mainapp/templatetags/image_tags.py.
 * - Advances every ~4 s (the two cards are offset so they don't change together).
 * - Pauses while hovered/focused and while the tab is hidden.
 * - No auto-rotation when the visitor prefers reduced motion.
 */
(function () {
  "use strict";

  var INTERVAL_MS = 4000;
  var WIDTHS = [320, 640, 960];
  var reduceMotion =
    window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  function cdn(url, w) {
    if (!/^https?:\/\//i.test(url) || /^https:\/\/wsrv\.nl\//.test(url)) return url;
    return "https://wsrv.nl/?url=" + encodeURIComponent(url) + "&w=" + w + "&we&output=webp&q=75";
  }

  function readSlides(id) {
    var el = document.getElementById(id);
    if (!el) return [];
    try { return JSON.parse(el.textContent) || []; } catch (e) { return []; }
  }

  // Build a hidden slide by cloning the first one (same classes/caption styling).
  function makeSlide(template, data) {
    var a = template.cloneNode(true);
    a.href = data.u;
    a.title = data.t;
    a.classList.remove("opacity-100");
    a.classList.add("opacity-0", "pointer-events-none");
    a.setAttribute("aria-hidden", "true");
    a.setAttribute("tabindex", "-1");
    var img = a.querySelector("img");
    img.removeAttribute("srcset");
    img.removeAttribute("fetchpriority");
    img.removeAttribute("src");
    img.onerror = null;
    img.removeAttribute("onerror");
    img.alt = data.t;
    img.dataset.orig = data.o;
    var cap = a.querySelector(".hero-caption");
    if (cap) cap.textContent = data.t;
    return a;
  }

  function loadSlide(slide) {
    var img = slide && slide.querySelector("img");
    if (!img || !img.dataset.orig || img.getAttribute("src")) return;
    var orig = img.dataset.orig;
    img.onerror = function () {
      img.onerror = null;
      img.removeAttribute("srcset");
      img.src = orig;
    };
    img.srcset = WIDTHS.map(function (w) { return cdn(orig, w) + " " + w + "w"; }).join(", ");
    img.src = cdn(orig, 640);
  }

  function isReady(slide) {
    var img = slide.querySelector("img");
    return !!img.getAttribute("src") && img.complete && img.naturalWidth > 0;
  }

  function show(from, to) {
    from.classList.remove("opacity-100");
    from.classList.add("opacity-0", "pointer-events-none");
    from.setAttribute("aria-hidden", "true");
    from.setAttribute("tabindex", "-1");
    to.classList.remove("opacity-0", "pointer-events-none");
    to.classList.add("opacity-100");
    to.removeAttribute("aria-hidden");
    to.removeAttribute("tabindex");
  }

  function start(root, offset) {
    var first = root.querySelector(".hero-slide");
    var data = readSlides(root.getAttribute("data-hero-rotator"));
    if (!first || !data.length) return;

    var slides = [first];
    data.forEach(function (d) {
      var s = makeSlide(first, d);
      root.appendChild(s);
      slides.push(s);
    });

    var current = 0;
    var paused = false;
    var card = root.closest(".group") || root;

    loadSlide(slides[1]); // preload the next one so the first fade is seamless

    card.addEventListener("mouseenter", function () { paused = true; });
    card.addEventListener("mouseleave", function () { paused = false; });
    card.addEventListener("focusin", function () { paused = true; });
    card.addEventListener("focusout", function () { paused = false; });

    function tick() {
      if (paused || document.hidden) return;
      var next = (current + 1) % slides.length;
      if (isReady(slides[next])) {
        show(slides[current], slides[next]);
        current = next;
        loadSlide(slides[(current + 1) % slides.length]);
      } else {
        // Not loaded yet (slow network) or failed: load it and try again next tick;
        // skip it if it has definitely failed.
        var img = slides[next].querySelector("img");
        if (next !== 0 && img.getAttribute("src") && img.complete && img.naturalWidth === 0 && !img.onerror) {
          slides.splice(next, 1);
          if (slides.length < 2) return;
          loadSlide(slides[(current + 1) % slides.length]);
        } else {
          loadSlide(slides[next]);
        }
      }
    }

    setTimeout(function () {
      tick();
      setInterval(tick, INTERVAL_MS);
    }, INTERVAL_MS + offset);
  }

  function init() {
    if (reduceMotion) return;
    var roots = document.querySelectorAll("[data-hero-rotator]");
    for (var i = 0; i < roots.length; i++) start(roots[i], i * 1500);
  }

  if (document.readyState === "complete") {
    init();
  } else {
    window.addEventListener("load", init);
  }
})();
