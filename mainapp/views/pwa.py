"""
Service worker + offline page (Task 22, PF-06).

The worker is served from /sw.js (root scope) by Django so it can control every
page. Strategy, kept deliberately small:
  - /static/* : stale-while-revalidate (CSS, fonts, icons, images we host)
  - page loads: network first; if the network fails, the cached copy of that
    page, else the /offline/ page
  - everything else (POST, admin, other origins): untouched
CACHE_VERSION changes whenever site.css changes, so a deploy refreshes caches.
"""
import os

from django.conf import settings
from django.contrib.staticfiles import finders
from django.http import HttpResponse
from django.shortcuts import render
from django.templatetags.static import static
from django.views.decorators.cache import cache_control


def _cache_version() -> str:
    path = finders.find("mainapp/css/site.css")
    try:
        return str(int(os.path.getmtime(path))) if path else "1"
    except OSError:
        return "1"


SW_TEMPLATE = """/* HandMadeProjects service worker (Task 22, PF-06) */
const VERSION = 'hmp-%(version)s';
const PRECACHE = [%(precache)s];
self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(VERSION).then((c) => c.addAll(PRECACHE)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', (e) => {
  e.waitUntil(caches.keys().then((keys) => Promise.all(
    keys.filter((k) => k !== VERSION).map((k) => caches.delete(k))
  )).then(() => self.clients.claim()));
});
self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin || /^\/(hpmadmin|admin|dashboard|edit-|add|logout|analysis)/.test(url.pathname)) return;
  if (url.pathname.startsWith('%(static_url)s')) {
    e.respondWith(caches.open(VERSION).then((c) => c.match(req).then((hit) => {
      const net = fetch(req).then((res) => { if (res.ok) c.put(req, res.clone()); return res; }).catch(() => hit);
      return hit || net;
    })));
    return;
  }
  if (req.mode === 'navigate') {
    e.respondWith(fetch(req).then((res) => {
      if (res.ok) { const copy = res.clone(); caches.open(VERSION).then((c) => c.put(req, copy)); }
      return res;
    }).catch(() => caches.match(req).then((hit) => hit || caches.match('/offline/'))));
  }
});
"""


@cache_control(no_cache=True, max_age=0)
def service_worker(request):
    precache = ["/offline/", static("mainapp/css/site.css"), static("mainapp/css/fa-subset.css"),
                static("mainapp/fonts/inter-latin-var.woff2"), static("mainapp/img/logo-192.png")]
    body = SW_TEMPLATE % {
        "version": _cache_version(),
        "precache": ", ".join(f"'{u}'" for u in precache),
        "static_url": "/" + settings.STATIC_URL.strip("/") + "/",
    }
    resp = HttpResponse(body, content_type="application/javascript; charset=utf-8")
    resp["Service-Worker-Allowed"] = "/"
    return resp


def offline(request):
    return render(request, "systemsetup/offline.html")
