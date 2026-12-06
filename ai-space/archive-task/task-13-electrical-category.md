# Task 13: Electrical projects category + full idea details + engineering-projects page update

Source request (from user message; `cp.txt` intentionally not read per CLAUDE.md):
1. Create the electrical project ideas "just like our hardware project ideas structure" (same JSON/product schema as `project-ideas/mechanical-ideas.json`).
2. At the bottom of `project-ideas/electrical-enginnering.md`, list all the links used for these ideas.
3. Update route `engineering-projects/`: Hardware card -> "ESP32, Arduino, IoT & sensors"; add an "Electrical" card.
4. Hide the Mechanical card but do not remove it.

## Findings (from code exploration)
- Route `engineering-projects/` -> `mainapp/views/category.py` -> `mainapp/templates/projectscategory/engineering_projects_category.html` (cards link to `/productlist/?productcat=<slug>`; Hardware card ~line 52, Mechanical ~line 65).
- Categories live in `mainapp/product_categories_data.py` (6 fixed: software, hardware, mechanical, simulation, science, craft); each has its own model in `mainapp/models.py` (`Project_Hardware`, ...) mapped in `mainapp/product_catalog.py`.
- Ideas are loaded into the DB by `project-ideas/idea-loaded.py` from a JSON array (schema: product_name, category_slug, tech, abstract, keywords, project_description, project_features, hardware_components, software_components, applications, advantages, limitations, future_scope, conclusion, highlighttitle, ...).

## Clarifications needed (please confirm before execution)
- [x] **Q1 – Electrical category implementation:** (a) **New `electrical` category** = new `Project_Electrical` model + migration + category seed + catalog mapping + sitemap/SEO entries (most consistent with "Hardware / Electrical" cards; touches `db.sqlite3` schema); or (b) reuse the `hardware` category and only add an "Electrical" card that filters hardware by a tag (no migration). Recommended: (a).
- [x] **Q2 – Detail depth:** full product-schema entries (abstract, features, components, etc.) for all 101 ideas is very large. Choose: (a) all 101 full entries (written in batches), (b) a first batch (e.g. 20 or 25) now, rest later. Recommended: (b) 25 first, so you can review the quality of the content before the rest.
- [x] **Q3 – Output file:** save as `project-ideas/electrical-ideas.json` (mirrors `mechanical-ideas.json`). OK?
- [x] **Q4 – Load into DB:** should I run `idea-loaded.py` to load them into `db.sqlite3` (it is tracked in git and already modified), or only produce the JSON and leave loading to you?
- [x] **Q5 – Mechanical card:** hide via template (comment out / `{% if false %}`-style flag) while keeping the category, data and `/productlist/?productcat=mechanical` working. Also hide "Mechanical" from the page title/meta text ("Software, Hardware, Mechanical & Simulation")? Default: yes, replace with Electrical in meta text.
- [x] **Q6 – Hardware card text:** exact subtitle/wording, e.g. title "Hardware" with line "ESP32, Arduino, IoT & sensors". Electrical card line, e.g. "Power, motors, renewable energy & power electronics". OK?
- [x] **Q7 – Links list:** "all links" = the de-duplicated set of citation URLs from the 101 ideas, appended at the bottom of `electrical-enginnering.md` under a "## Links" heading. OK?

## Steps
- [x] 1. Get answers to Q1–Q7
- [x] 2. Append de-duplicated "## Links" section to `project-ideas/electrical-enginnering.md`
- [x] 3. (Q1a) Add `electrical` category to `product_categories_data.py` (+ legacy map), `Project_Electrical` model, migration, `product_catalog.py` mapping; check other spots that enumerate categories (admin, sitemap, tests)
- [x] 4. Write `project-ideas/electrical-ideas.json` in the hardware/mechanical schema (batch size per Q2), using the cited sources as reference
- [x] 5. Update `engineering_projects_category.html`: Hardware card text, new Electrical card, hide Mechanical card (kept in file), update title/meta text
- [x] 6. Update `idea-loaded.py` if needed (default file / category handling) and, per Q4, load data
- [x] 7. Run tests (`mainapp/tests`) and dry-run the loader; view `engineering-projects/` renders
- [x] 8. Mark checkboxes done, move this file to `ai-space/archive-task/`, update `ai-space/task-index.md`

## Outcome / changes during execution
- Mid-task requirement: some projects must list under BOTH Hardware and Electrical. Implemented as `also_in_categories` (comma-separated slugs) on the shared ProductBase; a row lives in one table, `list_products`/`count_products` include cross-listed rows; loader reads `also_in` from JSON. Migration 0022 adds Project_Electrical + the field to all 7 tables.
- 27 ideas written (not 25) to `project-ideas/electrical-ideas.json`; 18 are cross-listed into hardware.
- Per Q4 (JSON only): `db.sqlite3` NOT migrated/loaded. Verified on a scratch copy (migrate + load 27 OK; electrical=27, hardware listing shows 18 cross-listed).
- Tests: new `mainapp/tests/test_cross_listing.py` (6 pass). 6 pre-existing errors in the suite are staticfiles-manifest (`mainapp/js/ajax-filters.js`), unrelated.
- To go live: `python manage.py migrate`, `python manage.py seed_product_categories`, `python project-ideas/idea-loaded.py --file project-ideas/electrical-ideas.json`.
- Remaining ideas (74 of 101) not yet written as JSON entries.
