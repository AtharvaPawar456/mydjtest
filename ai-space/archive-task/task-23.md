# Task 23 — Route audit, origami images in Craft, new "Model Craft" category

## Findings (2026-12-13, local server)
- 271 routes registered (admin excluded: ~79 public). Probed every static public route: all 200 except
  - `/productinfo/craft/` → **404** (no route; URL needs `<id>`). Same for `/productinfo/<any category>/`.
  - `/ourteam/profile/` → **404** (route exists with no id; to inspect).
  - 302s are login-protected admin pages and 301s are legacy redirects — expected, not failures.
- Parameterised routes were swept earlier with real IDs (home links + sitemap, 309 URLs): all 200.
- Craft category has 6 projects; only "Orgami Parrot" is origami. hmp_assets `origamiImgs/` = 24 images (~1.3 MB).
- hmp_assets `pop-art/` = 311 images (~345 MB, mostly 1024×1024 PNG), UUID/timestamp filenames (no titles);
  samples are AI-generated-looking renders of cardboard/paper models.
- Model Craft is image-only, so no new product model or migration is needed.

## Decisions needed before executing
- [x] D1 (user) Pop-art = **image grid only** — one `/model-craft/` page, lightbox, no product pages.
- [x] D2 (user) Label as **concept renders / inspiration**, not real student builds.

## Steps
### A. Route audit + fixes
- [x] A1 `/productinfo/<category>/` → 301 to `/productlist/?productcat=<category>` (unknown category → 404).
- [x] A2 Inspect `/ourteam/profile/`; fix (redirect to `/ourteam/`) or confirm intended.
- [x] A3 Re-run full route probe incl. parameterised routes; write route list to `strategy/routes.md`.
- [x] A4 Tests for A1/A2.
### B. Origami images in Craft
- [x] B1 Add 24 origami items as Craft projects (title from filename, images via jsDelivr hmp_assets URLs,
      "Guide only", no invented prices/claims, tag `origami`); fix "Orgami" typo on existing item.
- [x] B2 Check listing, detail pages, thumbnails, tests.
### C. New category "Model Craft" (slug `model-craft`) — image grid, no product model
- [x] C1 `/model-craft/` page (reuses gallery grid + `<dialog>` lightbox, lazy loading, resized thumbnails via the
      existing `img` helper, alt text "Concept render: …", visible "Concept renders — inspiration, not real student builds" note).
- [x] C2 Image manifest `project-ideas/model_craft.json` generated from the 311 hmp_assets files (jsDelivr URLs, skips `pop.png`
      and the one `hmp-…png` file if they are not model images); no invented titles.
- [x] C3 Add to mega-menu, footer, sitemap, breadcrumbs, `llms.txt`; `/productlist/?productcat=model-craft` redirects to it.
- [x] C4 Tests, Playwright check (mobile/desktop, light/dark), page-weight check (first paint must not load all 311).
### D. Verify
- [x] D1 Full suite green; summary (nothing committed unless asked).

## Outcome (2026-12-13)
- Fixed `/productinfo/<category>/` (301 → category list; `model-craft` → `/model-craft/`; unknown → 404) and `/ourteam/profile/` without a name (→ `/ourteam/`). Route list: `strategy/routes.md` (80 public routes, 0 failing).
- Origami: `manage.py load_origami` + `project-ideas/origami.json` → 23 new Craft projects + "Orgami Parrot" fixed (24 total; guide-only, no prices). Craft items no longer show a "Hardware" type (`menu_card.build_type`).
- Model Craft: `/model-craft/` image grid (309 of 311 files; `pop.png` and the `hmp-Smart Kitchen…` file excluded), 48 per page, lazy thumbnails, concept-render note, linked from menu/footer/sitemap/llms.txt. Viewer script now shared: `static/mainapp/js/gallery.js`.
- Also fixed this session: gallery shows whole images (object-contain); icon-font `@font-face` URLs were malformed (broken icons) + test.
- Suite: 410 tests OK; Playwright (Edge) mobile/desktop × light/dark clean on model-craft, gallery, craft list, home, policies.
