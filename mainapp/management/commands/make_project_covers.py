"""
Render branded cover images for projects whose main image is the generic
placeholder (Task 18). Idempotent: existing covers are kept unless --force.

    python manage.py make_project_covers
    python manage.py make_project_covers --force --only electrical
    python manage.py make_project_covers --prompts project-ideas/image-prompts.csv
"""
from django.core.management.base import BaseCommand

from mainapp.covers import is_placeholder, write_cover
from mainapp.product_catalog import ALL_PRODUCT_MODELS


class Command(BaseCommand):
    help = "Render static WebP covers for projects that only have the placeholder image."

    def add_arguments(self, parser):
        parser.add_argument("--force", action="store_true", help="Re-render covers that already exist.")
        parser.add_argument("--only", default="", help="Only this category slug (e.g. electrical).")
        parser.add_argument("--prompts", default="", metavar="CSV",
                            help="Also write the AI image-prompt pack for placeholder projects to CSV.")

    def handle(self, *args, **opts):
        only = (opts["only"] or "").strip().lower()
        written = kept = total_bytes = 0
        for Model in ALL_PRODUCT_MODELS:
            if only and Model.category_slug != only:
                continue
            for p in Model.objects.all():
                if not is_placeholder(p.mainimgbasetxt):
                    continue
                path, did = write_cover(p, force=opts["force"])
                total_bytes += path.stat().st_size
                if did:
                    written += 1
                else:
                    kept += 1
        self.stdout.write(self.style.SUCCESS(
            f"Covers: {written} written, {kept} already present; "
            f"{written + kept} total, {total_bytes / 1024:.0f} KB."
        ))
        if opts["prompts"]:
            from mainapp.image_prompts import write_prompt_csv
            n = write_prompt_csv(opts["prompts"])
            self.stdout.write(self.style.SUCCESS(f"Prompt pack: {n} rows -> {opts['prompts']}"))
