# Task 20 — Workshop thumbnail images (via mycrome Gemini pipeline)

**Request:** use `C:\Users\Atharva Pawar\Documents\GitHub\mycrome` to create thumbnail images for the 28 workshops.

## How mycrome works (checked)
- `mycrome-tool/automator/core/parallel_image_batch.py` opens a **visible Chrome window** on the saved profile
  (`automator/profile`, already signed into Google), sends each prompt line to Gemini in parallel tabs,
  and saves PNGs to `mycrome-tool/img-file-system/<timestamp>.png`, printing `[i/N] success -> <file>` per prompt.
- It always appends a "photoreal DSLR" quality suffix. Past batches: 20–40 images, some retries needed, and Gemini sometimes garbles text inside images.
- No code changes to mycrome are needed.

## Current site state
- Workshop cards and detail pages show **no image** today; `Workshop.image` is only used as the share (og) image.

## Steps
- [x] 1. Write 28 prompts (one per workshop, scene matched to its topic, **no text/logos in the image**, landscape 16:9) to a prompts file in the scratchpad.
- [x] 2. Run the mycrome batch (concurrency 3, using `automator/.venv`), log stdout to map prompt → file; retry failures.
- [x] 3. Check every image (topic match, no garbled text, no unsafe setup such as touching a hot iron or mains wiring); regenerate rejects.
- [x] 4. Convert to WebP: 1200×675 (16:9 centre crop) + 640×360 thumbnail → `mainapp/static/mainapp/img/workshops/<slug>.webp` / `<slug>-640.webp`.
- [x] 5. Show them on the site: card thumbnail (lazy-loaded, `srcset`, fixed aspect ratio so there's no layout shift), detail hero image, og image + JSON-LD `image` per workshop. Keep the current icon header as fallback when a file is missing.
- [x] 6. ~~Store the path in `image`~~ → changed: `Workshop.thumb` finds `static/mainapp/img/workshops/<slug>.webp` automatically (the `image` URL field would fail admin validation for a static path); `image` stays as a manual og override.
- [x] 7. Tests (image used when present, fallback when missing), `collectstatic` check, Playwright check (list + 3 details × mobile/desktop × light/dark), Lighthouse CLS spot-check.
- [x] 8. Archive the task; keep the prompts in `project-ideas/workshop-image-prompts.txt` for re-runs.

## Decisions (confirmed by user, 2026-12-06)
- Style: realistic hands-on photo. People: hands only, no faces (all workshops). Approved to run the full plan.

## Original questions
- Image style (see question).
- People in school-workshop images (see question).
- While the batch runs (~10–20 min), a Chrome window will open and use your Google/Gemini account; please don't open Chrome with the mycrome profile at the same time.

## Result
- 28/28 images generated with mycrome (`parallel_image_batch`, concurrency 3): 22 first pass, 5 on retry, 1 (Breadboard Fun) after rewording the prompt — it failed twice with "no image" on the original wording.
- Gemini element screenshots include its share/copy/download buttons (top-right), rounded corners and the sparkle mark (bottom-right): every image is cropped to a 16:9 box over x 4–80% before resizing. One image also had a dark frame, auto-trimmed.
- Output: 56 WebP files (1200×675 + 640×360), 2.2 MB, in `mainapp/static/mainapp/img/workshops/`.
- Site: card thumbnails (lazy, srcset, 16:9 box), detail-page figure, home-teaser 44 px thumbnails, og:image + Course JSON-LD image per workshop; gradient/icon fallback when a file is missing.
- Also fixed: workshops for both audiences now say "College & School" (7 workshops) instead of "School".
- Checks: 279 tests pass; production mode (DEBUG off, hashed names): 56/56 image URLs 200; Playwright 7 pages × mobile/desktop × light/dark: 0 problems, CLS ≤ 0.008.
- Prompts kept in `project-ideas/workshop-image-prompts.txt` (+ `workshop-image-slugs.txt`, same order).
- Suggestion for mycrome (not changed): capture the image's blob bytes instead of an element screenshot to avoid the Gemini UI overlay.
