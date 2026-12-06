# Task 16 — "College / School" audience filter

Status: **done** (2026-12-02)

## What exists today (checked 2026-12-01)
- Projects live in 7 category tables (Software 14, Hardware 71, Electrical 52, Mechanical 20, Simulation 1, Science **0**, Craft **1**). Filtering on `/productlist/` is by category, search text and quick tag chips (AJAX partial `_product_results.html`).
- There is **no audience, education level or branch data**. `difficulty` exists, but all 159 projects are `intermediate` (the default).
- `/kids-projects/` is a static page with no project data. `/engineering-projects/` is a static grid of category cards.
- **The School side has almost no content** (1 craft project). A School filter would show an empty page unless content is added (decision 2).

## Information architecture (proposal)

```
I'm a…  ┌─ College student
        │    Level:  Diploma · Engineering (BE/BTech) · Final-year / Major project · Postgraduate (ME/MTech)
        │    Branch: Computer / IT · AI & Data Science · Electronics & Telecom (EXTC/ECE) ·
        │            Electrical (EE/EEE) · Mechanical · Instrumentation · Civil (later, when content exists)
        │    Then:   category chips (Software, Hardware/IoT, …), difficulty, build time, budget
        └─ School student
             Level:  Class 1–4 (Primary) · Class 5–7 (Middle) · Class 8–10 (High school) · Class 11–12 (Senior)
             Type:   Science experiment · Working model · Craft / Art · Simple electronics · Coding for kids
             Then:   exhibition-ready, time, budget, adult help needed
```
- Branch is derived automatically from the category (e.g. Electrical → EE; Hardware → EXTC/ECE + Computer IoT; Software → Computer/IT/AI-DS; Mechanical → ME). It is stored as data so the admin can override it per project.
- One project can belong to several levels and branches (for example, an ESP32 project fits both Diploma and BE, and both EXTC and EE).

## Where it appears on the site
1. **Homepage, directly under the hero:** an "I'm a… College student | School student" audience switch with a sliding pill. Below it, a bento grid that changes with the choice: branch tiles for College, class-band tiles for School. Each tile shows a live project count and a thumbnail strip from that segment.
2. **Landing pages (SEO-friendly):** `/college/`, `/college/<branch>/` (e.g. `/college/electrical/`, `/college/diploma/`), `/school/`, `/school/<class-band>/`. `/kids-projects/` 301-redirects to `/school/`, and `/engineering-projects/` becomes the College hub (old URL kept as a redirect).
3. **`/productlist/`:** a sticky filter bar with the audience switch, then level and branch chips (horizontal scroll on mobile), then the existing category and tag chips. On mobile, "Filters" opens a bottom sheet. Filters are kept in the URL (shareable, back-button safe) and remembered in `localStorage`, so returning visitors start in their own segment.
4. **Header nav:** "Projects" becomes a small mega-menu with two columns (College: branches; School: class bands).
5. **Project cards and detail page:** badges for level, branch, difficulty meter (●●○), build time and budget. On the detail page, a "Suitable for" line (e.g. "Diploma · BE EXTC/EE · Final year").

## UX and visual treatment (2026 patterns, kept lightweight)
- Segmented audience switch with an animated pill. Results cross-fade using the **View Transitions API** (falls back to an instant swap); no layout shift.
- **Filter chips with live counts** ("Electrical · 52"); chips with 0 results are disabled rather than hidden. An active-filter summary row with one-tap ✕ and a "Clear all" button.
- **Instant filtering** through the existing AJAX partial, with **skeleton cards** while loading and a debounced search.
- **Bento grid** on the landing pages: a large featured project, plus smaller tiles for the "Most built", "Under ₹1,500" and "Weekend builds (< 8 h)" curated shelves.
- **Empty states that help:** "No Class 5–7 electronics projects yet — try Science experiments (12)" plus a WhatsApp "Request this project" button.
- Mobile first: thumb-reachable bottom sheet, 44 px tap targets, sticky "Show 24 projects" button.
- Accessibility: the switch is a `radiogroup` with arrow-key support, chips are `aria-pressed`, and animations respect `prefers-reduced-motion`.
- Performance (from Task 15): no new libraries; small vanilla JS; images through the wsrv filter.

## Steps
- [x] 1. **Data:** add `audience` (college/school, multi), `levels` and `branches` (comma-separated slugs, like `also_in_categories`) to `ProductBase`; one migration across the 7 tables; constants module `audience_data.py` with labels and icons; admin and edit-product form fields with checkboxes.
- [x] 2. **Back-fill:** a data migration that auto-tags all 159 existing projects from category and tags (rules listed in the migration), plus a review report (CSV in `ai-space/`) for you to spot-check before deploy. *(Decision 1: difficulty and level accuracy.)*
- [x] 3. **School content:** ~40 school project ideas across the 4 class bands × types (JSON in `project-ideas/school-ideas.json` → load command), tagged audience=school with level and type.
- [x] 4. **Filtering backend:** extend the `productlist` view and AJAX partial with `aud`, `level`, `branch`, `difficulty` and `maxcost` params; counts per chip in one aggregated query; tests.
- [x] 5. **Landing pages** `/college/…` and `/school/…` with redirects from `/kids-projects/` and `/engineering-projects/`; sitemap entries; CollectionPage/ItemList schema (reusing Task 15's include); tests.
- [x] 6. **Homepage audience switch + bento grid.**
- [x] 7. **`/productlist/` sticky filter bar, chips with counts, mobile bottom sheet, URL and localStorage state, skeletons, View Transitions.**
- [x] 8. **Nav mega-menu.**
- [x] 9. **Card and detail-page badges** (level, branch, difficulty meter, time, budget).
- [x] 10. **QA:** tests pass; manual check on mobile and desktop widths in light and dark mode; Lighthouse isn't worse than the Task 15 result; rebuild the Tailwind CSS.
- [x] 11. Archive the task and update the index.

## Decisions (answered 2026-12-01)
1. **Back-fill:** auto rules for branch, **plus re-grading difficulty and level per project** from its description and components; CSV report for the user's spot-check before deploy.
2. **School content:** generate **~40 starter school ideas** across the class bands (JSON → load, as in Tasks 12/14), with placeholder images until photos are added.
3. **Branches:** the 6 defaults **+ Civil, Automobile, Biomedical** (9 total). A branch with no projects shows the helpful empty state.
4. **Scope:** **full plan** (homepage switch + bento, landing pages, productlist filter bar + bottom sheet, nav mega-menu, badges).

## Implementation contract (shared by the sub-agents)
- Taxonomy: `mainapp/audience_data.py` (slugs, labels, icons, `split_slugs`, `label_for`). Fields on `ProductBase` (migration 0025): `audience`, `levels`, `branches`, `project_types` — comma-separated slugs; helpers `audience_list`, `level_list`, `branch_list`, `project_type_list`, `level_labels`, `branch_labels`, `is_school`.
- Query params: `aud`, `level`*, `branch`*, `ptype`*, `difficulty`*, `maxcost` (* = repeatable).
- `mainapp/audience_query.py` (owner: backend agent):
  - `AudienceFilter` dataclass + `parse_audience_params(querydict) -> AudienceFilter`
  - `apply_audience_filter(products, f) -> list`
  - `audience_facets(products, f, request) -> dict` → `{"aud": [...], "level": [...], "branch": [...], "ptype": [...], "difficulty": [...]}`; each item `{slug, label, icon, count, active, url}` (url toggles that value, keeps the other params, drops `page`)
  - `active_filter_chips(f, request) -> list[{label, remove_url}]`, `clear_filters_url(request) -> str`
  - `segment_summary() -> dict` (cached 10 min): per audience → total count, per level/branch/ptype counts, and up to 6 thumbnail `{src, name, url}` per segment, for the homepage bento.
- Context added to `/productlist/` and the landing pages: `audience_filter`, `facets`, `active_filters`, `clear_filters_url`, `result_count`.
- Shared partials (owner: frontend agent): `systemsetup/_audience_switch.html` (College | School radiogroup), `systemsetup/_audience_filter_bar.html` (sticky bar + chips + mobile bottom sheet; uses the context above), `ProductSection/_audience_badges.html` (takes `product`). JS: `mainapp/static/mainapp/js/audience-filter.js`.
- Landing URLs (owner: backend agent): `/college/`, `/college/<level-or-branch>/`, `/school/`, `/school/<level-or-ptype>/`; `/kids-projects/` → 301 `/school/`; `/engineering-projects/` → 301 `/college/`.

## Results (2026-12-02)
- Data: migration 0025 (fields) + 0026 (back-fill of all 159 projects from `project-ideas/audience-backfill.json`, matched by id + name). Difficulty re-graded: beginner 28 · intermediate 83 · advanced 48. Spot-check sheet: `ai-space/task-16-backfill-review.csv`.
- School content: 40 ideas loaded by `python manage.py load_school_ideas` (idempotent, `--dry-run`); review doc `project-ideas/school-ideas-review.md`. Live counts: college 158, school 41.
- Pages: homepage "I'm a… College | School" switch + bento; `/college/`, `/school/` hubs and level/branch/class-band/type segments; `/productlist/` filter bar with live-count chips, mobile bottom sheet, AJAX + View Transitions; nav mega-menu; card badges and a "Suitable for" line. `/engineering-projects/` → 301 `/college/`, `/kids-projects/` → 301 `/school/`.
- Review: the sub-agents' code was checked after the rate-limit interruption — no raw SQL, no unescaped output, query params whitelisted against the taxonomy, `innerHTML` only receives same-origin server-rendered partials; external URLs limited to the project's own GitHub image host and wa.me.
- QA: 203 tests pass; 253 sitemap URLs return 200 with DEBUG off; Playwright: 27 pages × mobile/desktop × light/dark — no broken images, no horizontal overflow, correct status codes; CLS 0–0.003 on the new pages; Lighthouse mobile: home 79 (476 KB, unchanged score), /college/ 75.
