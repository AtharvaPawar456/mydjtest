"""
Point projects at their AI-generated thumbnails (Task 26).

    python manage.py set_project_thumbnails            # apply (idempotent)
    python manage.py set_project_thumbnails --dry-run

Reads project-ideas/diploma-thumbnail-map.json (one entry per project:
category, id, url). For each project the AI image becomes `mainimgbasetxt`.
A previous real image is not lost: it is kept in `gallery` (added as
"Project photo|<url>" when it was not already there). Placeholder images are
simply replaced. Re-running changes nothing.
"""
import json
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from mainapp.covers import is_placeholder
from mainapp.product_catalog import CATEGORY_PRODUCT_MODELS
from mainapp.product_media import parse_media_list

MAP_FILE = Path(settings.BASE_DIR) / "project-ideas" / "diploma-thumbnail-map.json"


def _gallery_with(old_gallery: str, old_main: str) -> str:
    """Existing gallery, plus the old main image if it was a real one not already listed."""
    items = (old_gallery or "").strip()
    if items == "*":
        items = ""
    old_main = (old_main or "").strip()
    if old_main and old_main != "*" and not is_placeholder(old_main):
        listed = {i["src"] for i in parse_media_list(items)}
        if old_main not in listed:
            items = f"Project photo|{old_main}" + (f";\n{items}" if items else "")
    return items or "*"


class Command(BaseCommand):
    help = "Set the AI-generated thumbnails listed in diploma-thumbnail-map.json."

    def add_arguments(self, parser):
        parser.add_argument("--file", default=str(MAP_FILE))
        parser.add_argument("--dry-run", action="store_true")

    def handle(self, *args, **opts):
        rows = json.loads(Path(opts["file"]).read_text(encoding="utf-8"))
        changed = unchanged = 0
        for row in rows:
            Model = CATEGORY_PRODUCT_MODELS.get(row["category"])
            if Model is None:
                raise CommandError(f"Unknown category {row['category']!r}")
            product = Model.objects.filter(pk=row["id"]).first()
            if product is None:
                self.stderr.write(f"missing: {row['category']}-{row['id']} {row['name']}")
                continue
            if product.mainimgbasetxt == row["url"]:
                unchanged += 1
                continue
            product.gallery = _gallery_with(product.gallery, product.mainimgbasetxt)
            product.mainimgbasetxt = row["url"]
            changed += 1
            if not opts["dry_run"]:
                product.save(update_fields=["mainimgbasetxt", "gallery"])
        if not opts["dry_run"] and changed:
            from mainapp.audience_query import invalidate_segment_summary
            invalidate_segment_summary()
        prefix = "DRY RUN: " if opts["dry_run"] else ""
        self.stdout.write(f"{prefix}{changed} updated, {unchanged} already set.")
