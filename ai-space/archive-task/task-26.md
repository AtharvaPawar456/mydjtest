# Task 26 — Label, organise and publish the 64 AI thumbnails for the diploma projects

Request (2026-12-13): the images generated from `project-ideas/diploma-thumbnail-prompts.txt` are in
`hmp_assets/assets/project_data/new-project-images/` (64 `.webp` files with random UUID names, 267 MB in total).
Label each one, organise them like the existing per-project folders
(reference: `hardware/_70_Iot-Based_Smart_Street_Lighting_Monitoring_And_Adaptive_Control_System/file_N.jpg`),
show them on the site, verify, and report.

## Findings

- **Labelling done (by eye, contact sheets):** every image matches exactly one prompt; all 64 prompts are covered, no duplicates or misses. The mapping is recorded in `project-ideas/diploma-thumbnail-map.json` (written in step 1).
- **Asset convention:** `assets/project_data/<category>/_<id>_<Title_Words>/file_<n>.<ext>`. The product's `mainimgbasetxt` holds the full URL of the thumbnail, and `gallery` holds a list of URLs (`*` = none).
- **Current state of the 64 projects:**
  - 38 use the placeholder `promoimg.png`. They include all electrical, mechanical and simulation projects, plus 16 hardware projects. `electrical/`, `mechanical/` and `simulation/` folders don't exist yet in hmp_assets.
  - 23 already have images in hmp_assets. Twenty are hardware (#2, 11, 12, 16–20, 22, 33–36, 39–43, 61); some of these are real photos of student builds. Three are software (Keyword Research, Resume Parser, Password Manager), which have old graphic thumbnails.
- The images are about 4 MB each. They will be converted to JPG at most 1600 px wide (about 150–300 KB each), so the repo stays light. The site resizes them through wsrv anyway.
- The site loads images from GitHub/jsDelivr, so they only appear after the `hmp_assets` repo is **committed and pushed**. That is an outward action and needs your OK.

## Decisions (confirmed by the user, 2026-12-13)

1. The AI image **becomes the thumbnail**; any previous real image is kept in the gallery.
2. **Yes**: a small "Illustrative image" note on AI slides of the project page carousel (cards stay clean).
3. **Yes**: commit and push the image files to `hmp_assets`.

## Steps

- [x] 1. Write the image → project mapping file.
- [x] 2. Convert each image to `file_<n>.jpg` (≤1600 px) in its project folder, creating new folders as `_<id>_<Title_Words>`; for existing folders use the next free number.
- [x] 3. ~~Remove `new-project-images/`~~ — left in place (untracked originals, 267 MB); the user can delete it.
- [x] 4. Commit + push `hmp_assets` (after approval).
- [x] 5. Management command `set_project_thumbnails` (idempotent, reads the mapping) to update `mainimgbasetxt`/`gallery` per decision 1; run it locally (updates `db.sqlite3`).
- [x] 6. If decision 2 = yes: add the note on the product page.
- [x] 7. Tests (mapping covers 64 unique projects, URLs follow the convention, command idempotent); full suite.
- [x] 8. Verify: every new URL returns 200 from the CDN; browser check of `/college/diploma/` and several product pages (mobile + desktop), no broken images.
- [x] 9. Archive the task, final verdict to the user.

## Outcome

- Mapping: `project-ideas/diploma-thumbnail-map.json` (64 entries: prompt number, category, id, source file, folder, file, url). Labels double-checked on a captioned contact sheet.
- hmp_assets commit `1134301` "Add thumbnail images for the 64 diploma projects" (64 JPGs, 23.8 MB, ≤1600 px), pushed to main.
- `python manage.py set_project_thumbnails` (idempotent) applied locally: 64 updated; old real images moved into `gallery` as "Project photo|…".
- `product_media.is_ai_image()` + `data-ai-note` badge "Illustrative image" on AI carousel slides only.
- Found while verifying: jsDelivr now refuses hmp_assets files it hasn't cached ("Package size exceeded the configured limit of 50 MB"), so 14 Model Craft/origami images were broken. Switched `model_craft.json` and `origami.json` to raw GitHub URLs (served via wsrv like all project images) and re-ran `load_origami`. The shop seed data still uses jsDelivr (cached today, at risk for new files).
- Verification: all 64 URLs 200 on GitHub and via wsrv; 333 Model Craft/origami originals 200; browser check (Edge, mobile + desktop) of `/college/diploma/` (both pages), `/model-craft/`, Craft list and all 64 project pages: 80 page loads, 0 broken images, 0 overflow, 0 JS errors, note shown exactly once per project page. Full suite 434 OK.
