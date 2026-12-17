# Task 27 — Keep the site inside Render's free 5 GB/month bandwidth

Request (2026-12-17): the Render Hobby workspace was suspended after using the 5 GB of free monthly bandwidth.
Analyse what uses the bandwidth and propose how to stay well under 5 GB/month on the free plan.

## Findings (measured locally, 2026-12-17)

- **DNS:** `www.handmadeprojects.in` is a GoDaddy CNAME straight to `mydjtest.onrender.com`. There is no CDN or cache of our own in front, so every byte the site sends counts against the 5 GB.
- **Project photos are *not* the problem.** They are on GitHub (`raw.githubusercontent.com`), resized by wsrv.nl, and the fallback is raw GitHub, so they cost Render nothing. That covers all DB image URLs: products, hero, team, shops.
- **What Render does serve:**

| Item | Where | Size | Cost per view |
|---|---|---|---|
| Branded covers for the 102 projects without a photo | `/static/mainapp/covers/` (154 files, avg 35 KB) | 5.4 MB | **up to ~830 KB** on a list page (`/college/`, `?productcat=hardware`: 21–25 covers at full size, not resized) |
| Workshop images | `/static/mainapp/img/workshops/` (56 files) | 2.2 MB | **~690 KB** on `/workshops/` |
| Logo / OG / favicon | `/static/mainapp/img/` | ~200 KB | small; browsers cache it, but bots and share previews refetch |
| Workshop brochure PDFs | `/static/mainapp/brochures/` | 2.5 MB | 90 KB per download |
| HTML | every page | 185–240 KB raw, **11–29 KB gzipped** | ~20 KB |
| CSS + JS + icon font | `/static/` | ~80 KB site.css raw + JS + fonts | once per visitor *if* hashed/cached |

- So a list-page view costs about 0.4–0.9 MB, and **5 GB ≈ 6,000–12,000 list views a month**, before counting search-engine and AI crawlers that also fetch the covers.
- If the Render build doesn't run `collectstatic`, the site falls back to serving `/static/` without hashing or precompression, with a 7-day cache. That makes CSS/JS heavier and refetched more often. `render.yaml` runs it, but the dashboard build command may override that.
- No base64 images in the DB; GZip is on for HTML; the service worker precache is small (offline page + CSS + JS).

## Proposed approach (approved 2026-12-17: implement only 1 and 2)

1. **Move every image Render serves to hmp_assets and send it through wsrv, like the photos.** This covers the covers, workshop images, logo/OG images and brochure PDFs. Pages request resized WebP (~8–15 KB per card instead of 35 KB), and Render serves **0 bytes of images**. The cover generator writes into hmp_assets instead of `static/`. *Biggest win: removes 80–95% of current usage.*
2. **Make sure static files are hashed and cached for a year.** Confirm the Render dashboard build command includes `collectstatic`, then add a test or check so pages never fall back to unhashed static. CSS/JS/fonts are then downloaded once per visitor, brotli-compressed.
3. **Put free Cloudflare in front (optional, but strongest safety net; done in GoDaddy and Cloudflare, by you).** Move nameservers to Cloudflare Free and proxy `www` to `mydjtest.onrender.com`. Cloudflare then caches `/static/` at the edge; a cache rule can also cache anonymous HTML for a few minutes. Its free "Block AI bots" and bot-fight settings stop scraper traffic before it reaches Render. Render egress then becomes mostly cache misses.
4. **Crawler hygiene:** block bulk scrapers that bring no visitors (e.g. Bytespider, CCBot) in robots.txt. Keep Google/Bing, and keep AI assistants allowed since `llms.txt` exists.
5. **Small HTML trims:** the raw HTML is large mainly because the menu is repeated for mobile and desktop. Gzip already makes this ~20 KB, so this is low priority.
6. **A guard:** a test that fails if any page references a `/static/` image larger than a few KB, so this can't creep back.

**Expected result after 1 + 2:** ~20 KB per page view, plus ~30 KB per new visitor (CSS/JS/fonts, compressed), so **5 GB ≈ 150,000–200,000 page views/month**. Adding step 3 gives several times more headroom.

## Steps (approved scope: approach 1 + 2)

- [x] Upload covers, workshop images, logos/favicons and brochures to hmp_assets (`assets/site/<static path>`, commit `f0b8b5d`, pushed); `mainapp/remote_assets.py` + `remote_assets.json` manifest; covers, workshop thumbnails, brochures, logos/OG/favicons and JSON-LD now use GitHub URLs (covers via wsrv).
- [x] Cover generator (`covers.cover_file`) and `build_brochures` write into the hmp_assets checkout; `manage.py sync_remote_assets [--prune-local]` copies files and rebuilds the manifest.
- [x] Removed the 245 moved files from `mainapp/static/`.
- [x] One-year cache in every mode: `mainapp/storage.VersionedStaticFilesStorage` adds `?v=<content hash>` when collectstatic didn't run; `static_cache_headers` sets `public, max-age=31536000, immutable` on CSS/JS/fonts; FA font URLs get `?v=` from `tools/build_icons.py`; GZip moved above WhiteNoise so fallback static files are compressed.
- [x] Guard tests (`test_task27.py`): no site-relative images/PDFs on key pages, versioned CSS/JS links, cache header, gzip.
- [x] Measured again; tests; commit + push.
- Not in scope (owner's choice): Cloudflare, robots.txt bot blocking, HTML trims.

## Outcome

- Local images per page: **0 KB** on every page (was up to 830 KB on `/college/` and `?productcat=hardware`, 690 KB on `/workshops/`).
- Browser check in production mode (DEBUG off, WhiteNoise, Edge mobile + desktop, 10 pages): first visit downloads ~20 KB HTML per page + ~55 KB CSS/JS/fonts once; second visit downloads 0 KB CSS/JS/fonts. 0 broken images, 0 JS errors.
- `collectstatic` mode checked too: hashed names, `immutable` year cache, gzip/brotli, FA font URLs rewritten with hashes.
- Estimate: ~20 KB per page view, so 5 GB ≈ 200,000+ page views/month (previously ~6,000–12,000 list views).
- Full suite: 444 OK.
