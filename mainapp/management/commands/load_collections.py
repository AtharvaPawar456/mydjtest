"""
Load curated project collections (PL-07/PL-08) from project-ideas/collections.json.

    python manage.py load_collections            # create / update by slug
    python manage.py load_collections --min 3    # skip (and unpublish) lists with < 3 projects
    python manage.py load_collections --dry-run  # only print counts

Rules are evaluated live on every page view, so counts stay current. Rule
tokens in tag_contains: plain words (OR, matched in title/tags), plus AND-ed
special tokens tech:<slug>, type:<slug>, scale:<mini|major>, ptype:<slug>, hours<=N.
"""
import json
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand

from mainapp.models import Collection
from mainapp.product_catalog import collection_products, list_products

FIELDS = ("title", "intro", "kind", "category", "audience", "level", "branch",
          "tag_contains", "difficulty", "max_price", "items", "limit", "sort_order", "is_published")


class Command(BaseCommand):
    help = "Create or update project collections from project-ideas/collections.json."

    def add_arguments(self, parser):
        parser.add_argument("--file", default=str(Path(settings.BASE_DIR) / "project-ideas" / "collections.json"))
        parser.add_argument("--min", type=int, default=3, help="Minimum projects for a list to be published.")
        parser.add_argument("--dry-run", action="store_true")

    def handle(self, *args, **opts):
        rows = json.loads(Path(opts["file"]).read_text(encoding="utf-8"))
        pool = list_products()
        for row in rows:
            values = {k: row[k] for k in FIELDS if k in row}
            values.setdefault("is_published", True)
            probe = Collection(slug=row["slug"], **values)
            count = len(collection_products(probe, pool))
            ok = count >= opts["min"]
            if not ok:
                values["is_published"] = False
            self.stdout.write(f"{'ok  ' if ok else 'SKIP'} {row['slug']}: {count} projects")
            if opts["dry_run"]:
                continue
            if ok or Collection.objects.filter(slug=row["slug"]).exists():
                Collection.objects.update_or_create(slug=row["slug"], defaults=values)
