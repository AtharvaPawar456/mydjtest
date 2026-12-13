# Task 25 — Remove the "Science experiment" school category and its projects

Request (2026-12-13): "http://127.0.0.1:8000/school/science-experiment/ — remove this cat and items from our site".

## Findings

- `/school/science-experiment/` is a school **project type** (`SCHOOL_PROJECT_TYPES` in `mainapp/audience_data.py`), not a product category. It is driven by the `project_types` field.
- 10 products carry it, all in `Project_Science` (31 science products in total, so the Science category itself stays):
  - Science experiment only (9): Paper Chromatography, Measuring g with a Simple Pendulum, Electrolysis of Water with a 9V Battery, Red Cabbage pH Indicator, Rain Gauge and Weather Chart, Floating and Sinking Sorting Game, Seed Germination in a Glass Jar, Dancing Raisins with Soda Water, Rainbow Walking Water Experiment.
  - Also tagged Simple electronics (1): Lemon Battery Lighting an LED.
- The projects come from `project-ideas/school-ideas.json` via `load_school_ideas`. Re-running that command would bring them back unless the JSON is edited too.
- Other references: a "Science experiments" chip in `sections/science_exhibition_guide.html`, the school card blurb in `_audience_bento.html`, the help text on `ProductBase.project_types`, and tests in `test_task16_backend.py`.

## Decisions (confirmed by the user, 2026-12-13)

1. Lemon Battery: **delete it too** — all 10 projects go.
2. Old URL `/school/science-experiment/`: **301 to `/school/`**.

## Steps

- [x] Remove `science-experiment` from `SCHOOL_PROJECT_TYPES` (filters, school hub, mega menu, sitemap all read this list).
- [x] Redirect `/school/science-experiment/` per decision 2 (`?ptype=science-experiment` is simply ignored as an unknown value).
- [x] Delete the products from `db.sqlite3` with a data migration (so it is repeatable and runs on Render too).
- [x] Remove those ideas from `project-ideas/school-ideas.json` and the review doc so `load_school_ideas` can't re-add them.
- [x] Update the science-exhibition guide chip, the school card blurb and the field help text.
- [x] Update tests; add tests that the type and products are gone and the old URL behaves as decided.
- [x] Clear the segment cache; run the full suite; browser check of `/school/`, `/productlist/?aud=school`, the homepage and the guide.
- [x] Archive the task.

## Outcome

- Type removed from `SCHOOL_PROJECT_TYPES`; `RETIRED_SEGMENTS` in `audience_data.py` drives the 301 from `/school/science-experiment/` to `/school/`.
- Migration `0030_task25_remove_science_experiment` deletes the 10 projects (applied locally; runs on Render via `migrate`). Their old `/productinfo/science/<id>-…/` pages now 404.
- `school-ideas.json` and `school-ideas-review.md` now hold 30 ideas.
- The "School: first science models" learning path no longer starts with the Lemon Battery (JSON + DB via `load_content --only paths`).
- Guide chip now points to Simple electronics; school card blurb, hub copy and field help text updated.
- Tests: `test_task25.py` added, Task 16 tests updated; full suite 426 OK. HTTP check of affected pages clean.
