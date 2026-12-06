# Task 18 — Trust and SEO quick wins (review items 1, 2, 3, 16, 17, 18)

Status: **done** (2026-12-06)

Source: the site review of 2026-12-02 (253 sitemap pages audited, Lighthouse SEO/a11y/BP, Playwright mobile measurements).

## Steps

### Item 1 — 154 product pages show the generic placeholder image (77%)
None of the 154 has a real gallery photo to fall back to.
- [x] 1a. **Branded auto-covers (immediate):** a management command `make_project_covers` renders one 1200×900 WebP cover per placeholder project with Pillow: category colour gradient, category/branch icon, the project name (wrapped, acronym-correct), level chips and the HandMadeProjects mark. Saved to `mainapp/static/mainapp/covers/<category>/<id>.webp` (≈25–40 KB each, ~5 MB total, 1-year cache via WhiteNoise). Product cards, the page hero, `og:image` and JSON-LD use the cover whenever `mainimgbasetxt` is the placeholder. Nothing in the DB changes, so a real photo added later wins automatically. *(decision A)*
- [x] 1b. **Real-photo prompt pack:** `project-ideas/image-prompts.csv` with one row per placeholder project: id, category, name, suggested file name, and a prompt filled from your `ai-img-gen.txt` template with the project's real components (from its description/BOM). You generate the images in your AI tool, drop them into the hmp_assets repo, then run `python manage.py attach_project_images <csv>` to set `mainimgbasetxt` (and gallery) for each project.
- [x] 1c. Tests: covers exist for every placeholder project; pages use the cover; `og:image` is never `promoimg`.

### Item 2 — test items live
- [x] 2a. Accessories and AI Content each hold only one row, "testitem". *(decision B)*
- [x] 2b. Sections with no real items are hidden automatically: nav/footer links, sitemap entries and the listing page (404 → noindex "coming soon" page) — also applies to YouTube (0 videos) and expired Earn Tasks.

### Item 3 — stats that don't match the site
- [x] 3. Replace "250+ Guides & resources" and "6 Domains" (homepage hero + About page) with live, cached counts: projects (199 today), domains/categories with projects, college branches covered, school class bands, workshops (once Task 17 lands). Rounded down for display ("190+"), so it is never overstated.

### Item 16 — Search Console / analytics
- [x] 16. Env-driven settings, inert until set: `GOOGLE_SITE_VERIFICATION`, `BING_SITE_VERIFICATION` (meta tags in `<head>`), and optional `GA4_MEASUREMENT_ID` (gtag loaded **only after** the cookie banner's "Got it"). A step-by-step note for you: verify in Search Console, submit `https://mydjtest.onrender.com/sitemap.xml`, the same in Bing Webmaster Tools.

### Item 17 — 209 of 253 titles longer than 60 characters
- [x] 17a. One title helper used by every page: `<Primary keyword phrase> | HMP`-style, ≤ 60 chars, brand shortened to "HandMadeProjects" only when it fits. Product pages: `<Project name> – <Category> Project` (e.g. "Ebike Speed Controller – Hardware Project | HandMadeProjects" → trimmed at word boundaries when too long). An acronym-aware title-case fixer (LED, IoT, AI, DC, MPPT, PCB, ESP32, RFID, GPS…) is applied to titles and H1s (fixes review item 5 as a side effect).
- [x] 17b. Listing pages: distinct titles/descriptions per category, segment and pagination page ("… – Page 2").
- [x] 17c. Meta descriptions normalised to 120–155 chars from the highlight text (covers the "2 Orgami Parrot"-type ones).
- [x] 17d. Tests: no title > 60 chars and no duplicate titles across the sitemap (an audit test over all pages).

### Item 18 — `/dashboard/` duplicates the homepage
- [x] 18. It is the old hero-images admin page, so it stays reachable but gets `noindex`, leaves the sitemap, and its `<title>` stops being "Home". 

### Wrap-up
- [x] 19. Rebuild the Tailwind CSS, run the full suite, re-run the SEO audit (titles, duplicates, placeholders) and the Playwright UI QA; record before/after.
- [x] 20. Archive the task and update the index.

## Decisions (answered 2026-12-06)
A. Placeholder images: **branded auto-covers now + real-photo prompt pack and attach command** (1a + 1b).
B. Test items: **delete the two "testitem" rows** and auto-hide empty sections (Accessories, AI Content, YouTube, expired Earn Tasks) from nav/footer/sitemap with a noindex "coming soon" page.
Plan approved 2026-12-06. Runs in parallel with Task 17's workshop pages (separate file ownership).

## Results (2026-12-06)
SEO audit of every sitemap URL (266 pages), before → after:
- titles > 60 chars 209 → **0**; duplicate titles 8 → **0**; duplicate descriptions 12 → **0**
- descriptions > 160 / < 70: 39 / 21 → **0 / 0**; acronym artefacts in H1s 47 → **0**
- pages without H1 1 → **0**; pages with several H1s → **0** (stored description HTML's `<h1>` demoted to `<h2>` at render, `demote_h1` filter)
- product pages showing the placeholder 154 → **0** (branded covers, 154 WebP, ~5.4 MB, `make_project_covers`); `og:image` placeholder 154 → **0**
- test rows deleted (AccessoriesProd apid=1, AicontentProd aiid=1); empty sections show a noindex "Coming soon" page and leave the sitemap
- homepage/About stats live and rounded down (190+ guides, 7 domains)
- Search Console / Bing / GA4 (consent-gated) settings in place, inert until set — see `ai-space/search-console-setup.md`
- `/dashboard/` noindex + out of the sitemap
- QA: 265 tests pass; 266 sitemap URLs 200 with DEBUG off; Playwright 31 pages × mobile/desktop × light/dark clean.
- Integration fix: filter bar — level chips limited to the audience in effect (no class bands on college lists); branch/type chips wrap on desktop instead of being clipped.

User actions: switch off the expired Earn Task (etid=1) in admin; do the Search Console steps; generate real photos from `project-ideas/image-prompts.csv` when ready and run `attach_project_images`.
Still open from the review (not selected): alt text on 241 images (item 21), and the rest of the list.
