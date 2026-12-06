# Task 15 — Pending-items cleanup, page-load optimization, live hero images

Status: **done** (2026-12-02)

## 0. Verification of the pending list (done during planning)

These were listed as pending in the Task 5/6 files, but the code already implements them. No work is planned; they will only be re-checked in QA:

| Item | Evidence |
|------|----------|
| Phone number centralized | `settings.CONTACT_*` + `mainapp.context_processors.contact_info`; partials `_contact_phone_links.html`, `_call_whatsapp_buttons.html` (2 stragglers remain → step 2) |
| Automated tests | `mainapp/tests/` — 82 tests, all passing |
| Pagination | `views/_shared.py` Paginator + `_pagination.html` on products, shops, interns, AI content, accessories |
| Image sitemap | `seo_views.py` emits `<image:image>` |
| Old-design pages | accessories / AI content / video / earn-task pages already use the new Tailwind + dark-mode design |
| Product gallery lightbox | `productinfo.html` `lightbox-trigger` |
| Back-to-top, floating Call/WhatsApp, cookie consent | `base.html` |
| 404/500 pages, privacy and terms pages | `templates/404.html`, `500.html`, `privacy_policy.html`, `terms_of_service.html` |
| Nav active-page highlight | `{% nav_active %}` tag in `base.html` |
| Global search scope | `views/search.py` covers products, interns, shops, team, accessories, AI content |
| Price thousands separator | `\|price` filter (2 stragglers remain → step 2) |
| Dark mode | `base.html` |

## Page-load review (measured on the local server, 2026-12-01)

| # | Cause | Measured | Impact |
|---|-------|----------|--------|
| P1 | Images served full-size from `raw.githubusercontent.com` (not a CDN, `max-age=300`, no resizing/WebP) | Home IoT card PNG **2.69 MB**, product photo **552 KB**; /gallery has 33 imgs, /productlist 25 | **Largest cost by far**, especially on mobile data |
| P2 | `cdn.tailwindcss.com` runtime compiler — render-blocking JS that compiles CSS in the browser on every page | 407 KB raw / 126 KB br + CPU time | Blocks first paint; heavy on low-end phones |
| P3 | Google Fonts CSS + Font Awesome 6 full CSS (102 KB + webfonts) are render-blocking; only ~31 icons used | — | Delays first paint |
| P4 | HTML responses not gzip-compressed | 20–63 KB per page uncompressed | Minor–moderate |
| P5 | Above-the-fold images not prioritized; some pages have no `loading="lazy"` / `width`/`height` (allshops 0/6 lazy, internship 0/3) | — | Layout shift, wasted bandwidth |
| P6 | `DEBUG=True` in production (slower templates — no cached loader — plus memory growth) | — | Server response time |
| P7 | Render free plan sleeps after ~15 min idle → **30–60 s cold start** on the first visit | — | The "slow site" most visitors feel |
| P8 | `render.yaml` build command doesn't run `collectstatic` (needed for WhiteNoise compressed/hashed files with far-future cache) | — | Static assets may not be compressed/cached |
| P9 | Logo/favicon hotlinked from github.io (51 KB PNG, `max-age=600`) | — | Small |
| P10 | /productlist and /search ~0.2–0.26 s server time locally — check for N+1 queries | — | Server response time |

## Steps

### A. Fixes from the pending list
- [x] 1. **Admin gating** — add a single `is_site_admin` helper (`user.is_staff or is_superuser`) and `@site_admin_required` decorator; replace all 8 `username != 'atharva'` checks in `views/admin_views.py` and the 8 template checks (`base.html` ×2, `productinfo`, `internship_listing`, `herosection`, `ourteam`, `ourteam_profile`, `youtube_projects`). Delete the unused `views/admin_views_recovered.py` (not imported anywhere). Confirm the `atharva` account is `is_staff` in the DB first so you're not locked out. Tests: non-staff → redirected, staff → 200.
- [x] 2. **Stragglers** — move the remaining hardcoded phone numbers in `500.html` and `productinfo.html` to the context processor (500.html renders without context processors, so it gets a static fallback); apply `\|price` in `active_earn_tasks.html` and `affiliateInfo.html`.
- [x] 3. **Contactus** — remove the model, its admin registration and test factory; add a migration that drops the table (0 rows, so no data loss).
- [x] 4. **Narrow `except Exception`** in public views (`accessories`, `aicontent`, `business`, `earntask`, `product`) to `ObjectDoesNotExist` / `ValueError` etc., and log unexpected errors instead of swallowing them. Admin form views: catch `ValidationError` / `IntegrityError` / `ValueError`.
- [x] 5. **Slug URLs** — `productinfo/<category>/<id>-<slug>/` (slug derived from the name, no DB change). Old `/productinfo/<category>/<id>/` and `/productinfo/<id>/` **301-redirect** to the new URL; a wrong slug also 301-redirects to the canonical one. The same pattern for intern, accessories and AI-content detail pages. Sitemap + canonical tags emit the new URLs. Tests for each redirect.
- [x] 6. **ItemList / CollectionPage JSON-LD** on listing pages (productlist, engineering-projects, allshops, internship, accessories, aicontent, youtube) via one shared include.
- [x] 7. **Sitemap caps** — log a warning when a table reaches its cap; split into a sitemap index when needed (only the warning now — volume is far below the cap).
- [x] 8. **Inner team/shop cards** restyled to match the merge-v1 card design (T2 optional). *Verified: ourteam, allshops and shop.html cards already use the exact merge-v1 classes (rounded-2xl, border, shadow-sm, hover:shadow-lg, hover lift, dark variants) — no markup change needed.*

### B. Homepage hero — live project images (new request)
- [x] 9. Replace the two static AI-template images (Software & AI, IoT & hardware cards) with **real project photos**, chosen at random on every page load and cross-fading every ~4 s.
  - Pools built server-side (cached 10 min): **Hardware/IoT** = 30 real thumbnails + 75 gallery photos → pick ~25; **Software/AI** = 14 real thumbnails + AI-content images (**only 14 real software images exist — fewer than the 20–30 asked for**). Placeholder/promo images are excluded.
  - Each slide is a link to that project and shows its name as a small caption, so the visitor sees what was actually built.
  - Only the first image of each card loads eagerly; the rest load lazily in the background after page load; honors `prefers-reduced-motion`; keeps the current card layout and dark styling.

### C. Page-load optimization
- [x] 10. **P1 Images** — serve all remote images through a resizing/WebP layer via one template filter `\|img:width` that rewrites to the **wsrv.nl** free image CDN (WebP, resized; `onerror` falls back to the original URL), with `srcset` for mobile/desktop; add `loading="lazy"`, `decoding="async"` and width/height everywhere below the fold; `fetchpriority="high"` for the first hero image.
- [x] 11. **P2 Tailwind** — replace the CDN compiler with a prebuilt, minified CSS file made with the Tailwind **standalone CLI** (no Node/npm needed); same config (brand colors, `darkMode: 'class'`); served by WhiteNoise with a hashed filename and a 1-year cache. Expected ~25–40 KB instead of 400 KB JS. Visual diff check of every page in light and dark mode.
- [x] 12. **P3 Fonts/icons** — load Google Fonts and Font Awesome non-blocking (preload + swap); self-host the Inter font files.
- [x] 13. **P4/P6** — add `GZipMiddleware`; read `DEBUG`, `SECRET_KEY` and `ALLOWED_HOSTS` from env vars (default `DEBUG=False` on Render) so production gets the cached template loader; `CONN_MAX_AGE`.
- [x] 14. **P8** — fix `render.yaml` build command: `pip install -r requirements.txt && python manage.py collectstatic --noinput`; gunicorn with 2 workers + threads suited to the free plan's 512 MB.
- [x] 15. **P9** — copy the logo/favicon into `static/` (resized, WebP + PNG fallback).
- [x] 16. **P10** — profile query counts on /productlist, /search, /, /gallery; fix N+1 / unneeded large-field loads (`.only()` / `.defer()` on big text fields in listings).
- ~~17. P7 cold start~~ — accepted as is (no pinger).

### D. Verification and wrap-up
- [x] 18. New tests for steps 1, 4, 5, 6, 9 and the image filter; the full suite passes.
- [x] 19. Before/after measurements: page weight, number of requests and Lighthouse mobile + desktop scores for /, /productlist, /productinfo/hardware/16, /gallery.
- [x] 20. Task 9 QA (I10) on hardware/16 + a product with no gallery + dark mode → tick the Task 9 boxes; tick finished items in Tasks 5/6.
- [x] 21. Archive tasks 1–10 and 15 to `archive-task/`; update `task-index.md`.

## Decisions (answered 2026-12-01)
1. No checkpoint commit — work on top of the current uncommitted tree.
2. Contactus — remove the model (step 3).
3. Images — wsrv.nl free image CDN with fallback to the original (step 10).
4. Render cold start — accept it; not addressed.

## Results (2026-12-02)

Lighthouse (simulated throttling; "before" = last commit `85daca3` run from a worktree with the same DB, "after" = this task in production mode, DEBUG off):

| Page | Device | Score before → after | LCP before → after | Page weight before → after | CLS after |
|------|--------|----------------------|--------------------|----------------------------|-----------|
| Home | mobile | 63 → **79** | 42.6 s → **4.3 s** | 8.1 MB → **0.55 MB** | 0 |
| Home | desktop | 97 → **98** | 1.0 s → 1.0 s | 9.8 MB → **0.51 MB** | 0 |
| Product list | mobile | 68 → **83** | 5.3 s → **3.6 s** | 576 KB → **363 KB** | 0 |
| Product list | desktop | 96 → **99** | 1.1 s → **0.8 s** | 576 KB → **363 KB** | 0 |
| Product 16 | mobile | 63 → **81** | 10.8 s → **4.0 s** | 3.5 MB → **0.44 MB** | 0 |
| Product 16 | desktop | 87 → **95**¹ | 2.0 s → **1.1 s**¹ | 3.5 MB → **0.45 MB** | 0.027² |
| Gallery | mobile | 70 → **75** | 5.2 s → **4.9 s** | 16.5 MB → **1.5 MB** | 0 |
| Gallery | desktop | 95 → 83¹ | 1.1 s → 1.2 s¹ | 16.5 MB → **1.1 MB** | 0² |

¹ Measured before the layout-shift fixes; the final re-runs of these two desktop pages failed repeatedly with a Lighthouse trace bug (`NO_NAVSTART`, a tooling issue). The gallery-desktop score of 83 was pulled down by CLS 0.272, which the fixes removed.
² CLS from the Playwright layout-shift probe after the fixes.

Other measurements:
- Homepage HTML 51 KB → 11.8 KB gzipped; Tailwind 407 KB compiler JS → 53.7 KB CSS (≈8 KB compressed, 1-year cache).
- Images via wsrv.nl: 14 sample images 6.3 MB → 317 KB (−95%); hero image 2.1 MB → 19.5 KB.
- Queries: /search 22 → 12; /productlist no longer loads ~1 MB of description text.
- Layout shift: found and fixed after the sub-agents finished (Inter metric-matched fallback font, reserved Font Awesome icon boxes, `main` min-height 100vh, 4:3 product carousel frame) → CLS 0 on all measured pages except product 16 desktop 0.027 (good < 0.1).
- Playwright UI QA (conda base env, Chromium): 17 pages × mobile/desktop × light/dark — all correct status codes, no JS errors, no broken images (the only flags were the hero's not-yet-loaded slides, which are lazy by design, and the intentional 404), no horizontal overflow, CSS/Inter/icons applied, dark mode dark, hero rotating real project photos with correct captions and slug links.
- Crawl: 197 sitemap + legacy URLs on the DEBUG-off server — no errors; legacy product URLs 301 to slug URLs.
- Extra fixes during QA: product meta keywords no longer contain raw HTML; brand-200/300/400/800 colours defined (dark-mode active-nav text had poor contrast).
- Tests: 147, all passing.

## Deploy notes for the user
- If the Render service is not created from `render.yaml`: set `SECRET_KEY` (long random) and `DEBUG=false`, and copy the build/start commands from `render.yaml` (they now run `collectstatic` and `migrate`, needed for migrations 0023/0024).
- After changing templates, rebuild CSS with `sh tools/build_css.sh` (or `powershell -File tools/build_css.ps1`) and commit `mainapp/static/mainapp/css/site.css`.
- Render free plan cold start (30–60 s after ~15 min idle) is not addressed, by decision.
