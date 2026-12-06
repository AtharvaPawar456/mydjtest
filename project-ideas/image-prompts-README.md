# Project image prompt pack

`image-prompts.csv` lists every project whose main image is still the generic
placeholder (`promoimg`), one row each. Until a real photo exists, the site shows
a branded cover from `mainapp/static/mainapp/covers/<category>/<prodid>.webp`
(see `ProductBase.display_image`).

| Column | Meaning |
|---|---|
| `table` | Model name (`Project_Hardware`, …) |
| `prodid` | Project id in that table |
| `category` | Category slug |
| `productname` | Project name |
| `suggested_filename` | Where to put the photo in the `hmp_assets` repo (`assets/project_data/<cat>/_<id>_<Name>/file_1.jpg`) |
| `prompt` | Text-to-image prompt built from the house template in `ai-img-gen.txt` and the project's own parts list |
| `image_url` | **Blank.** Fill in once the photo is uploaded |
| `gallery_urls` | **Optional, blank.** Extra photos, separated by `;` |

## Prompt styles

- **Hardware, mechanical and most electrical projects** use the first template in `ai-img-gen.txt`: a DIY prototype on a white tabletop, with the project's real components named.
- **School projects (science, craft, school-level rows)** get a science-fair version: a handmade model on a cardboard or thermocol base, labelled, built from the listed materials.
- **Software, simulation, and MATLAB/Simulink-style electrical projects** get a laptop-on-desk shot that shows the dashboard or simulation output.

## Workflow

1. Regenerate the pack, so it only lists projects that still need a photo:
   ```
   python manage.py make_project_covers --prompts project-ideas/image-prompts.csv
   ```
2. Generate an image for each row from its `prompt`. Use a 4:3 ratio, about 1200×900.
3. Save the image to the `suggested_filename` path in the `hmp_assets` repo and push it.
4. Put the `raw.githubusercontent.com/…/refs/heads/main/<suggested_filename>` URL in `image_url`.
   - The URL must be `https://`; anything else is rejected.
   - URL-encode spaces as `%20`.
5. Check the changes first. Nothing is written in this step:
   ```
   python manage.py attach_project_images project-ideas/image-prompts.csv --dry-run
   ```
6. Apply the changes:
   ```
   python manage.py attach_project_images project-ideas/image-prompts.csv
   ```

## What step 6 does

- Each filled row sets `mainimgbasetxt` and appends the URLs to `gallery`, skipping any already there.
- Rows with an empty `image_url` are skipped, so you can fill the sheet in gradually.
- Re-running the same CSV changes nothing.

Once a project has a real image, its cover is no longer used. Re-run step 1 to drop it from the pack. Old cover files are harmless, and `make_project_covers` only renders covers for placeholder rows.

`make_project_covers --force` re-renders all covers, for example after a project is renamed. `--only <category>` limits the run to one category.
