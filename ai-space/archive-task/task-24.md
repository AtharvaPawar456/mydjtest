# Task 24 — Rotating audience cards + visible Model Craft category button

## Findings
- Homepage "Projects organised for you": the big College / School card shows one fixed background image (`seg.thumbs.0`).
  The school list is newest-first, so it now shows origami only.
- `/productlist/` has **no category buttons** (only sub-category tags once a category is open), so Model Craft
  (added in Task 23 only to the Projects menu + footer) is hard to find. Homepage has a hand-written category-tile row
  (Software … Craft) and a "Featured guides" chip row; neither includes Model Craft.

## Steps
### A. Rotating audience card (homepage)
- [x] A1 `audience_query`: add `slides` per segment — up to 8 real project images, **round-robin across categories**
      (so school isn't all origami), each with name + project URL; bump cache key (`..._v2`).
- [x] A2 Template: the big card becomes a stretched-link tile: image layer cross-fades every **5 s**; a caption chip
      (project name) links to that project; "Browse … projects" CTA still goes to the hub.
- [x] A3 `audience-rotator.js` (~1.5 KB, deferred): first slide server-rendered, others loaded one step ahead after page load;
      only the visible panel rotates; pauses on hover/focus and when the tab is hidden; no rotation for reduced-motion;
      College/School switch keeps working; no layout shift.
- [x] A4 Tests (slides diversity/shape, markup, cache key) + Playwright (rotates after 5 s, switch works, no overflow).
### B. Model Craft as a first-class category
- [x] B1 `/productlist/`: add a "Browse by category" button strip — All · Software · Hardware · Electrical · Mechanical ·
      Simulation · Science · Craft · **Model Craft** (links to `/model-craft/`, with a small "images" tag). Active category highlighted.
- [x] B2 Craft category page: callout card "Looking for paper & cardboard model ideas? → Model Craft" (also shown when the search has "model").
- [x] B3 Homepage: Model Craft tile in the category row (+ chip in "Featured guides" row); Model Craft page gets the same
      category strip so you can jump back to the other categories.
- [x] B4 Tests + Playwright (mobile/desktop, light/dark); rebuild CSS; page-weight budget still green.
### C. Verify
- [x] C1 Full suite green; summary (nothing committed unless asked).

## Outcome (2026-12-13)
- Homepage College/School card cross-fades every 5 s (`static/mainapp/js/audience-rotator.js`); caption links to the shown project;
  pauses on hover/focus, hidden tab, reduced motion; only the visible panel rotates. Slides picked round-robin across categories
  (`audience_query._pick_slides`, cache key `_v2`). School rotation is origami-only for now: every science project still has the placeholder photo.
- "Browse by category" strip (`{% category_strip %}` in nav_tags) on /productlist/ and /model-craft/, incl. Model Craft ("Images" tag);
  Model Craft callout on the Craft list and on searches containing "model"; homepage domain tile + "Featured guides" chip.
- Icons rebuilt (added `cubes`, `image`); CSS rebuilt. Suite: 420 OK. Playwright: rotation/hover-pause/switch verified;
  6 pages × mobile/desktop × light/dark clean.
