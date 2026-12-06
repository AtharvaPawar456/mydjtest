"""
Attach real project photos once they are uploaded (Task 18, item 1b).

CSV columns: table, prodid, image_url[, gallery_urls]
  table        model name (Project_Hardware) or category slug (hardware)
  image_url    https URL -> becomes mainimgbasetxt
  gallery_urls optional, extra https URLs separated by ';' or whitespace;
               image_url and these are appended to `gallery` (no duplicates)

    python manage.py attach_project_images project-ideas/image-urls.csv --dry-run
    python manage.py attach_project_images project-ideas/image-urls.csv

Idempotent: re-running with the same CSV changes nothing. Rows with an empty
image_url are skipped, so the prompt-pack CSV can be filled in gradually.
"""
import csv
import re
from urllib.parse import urlparse

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from mainapp.product_catalog import ALL_PRODUCT_MODELS, get_product_model

_EMPTY_GALLERY = {"", "*"}


def valid_https(url: str) -> bool:
    try:
        u = urlparse(url)
    except ValueError:
        return False
    return u.scheme == "https" and bool(u.netloc) and not re.search(r"\s", url)


def resolve_model(table: str):
    t = (table or "").strip()
    for Model in ALL_PRODUCT_MODELS:
        if t.lower() in (Model.__name__.lower(), Model._meta.db_table.lower()):
            return Model
    return get_product_model(t.lower())


def merge_gallery(current: str, urls: list[str]) -> str:
    cur = (current or "").strip()
    items = [] if cur in _EMPTY_GALLERY else [x.strip() for x in cur.split(";") if x.strip()]
    for u in urls:
        if u not in items:
            items.append(u)
    return ";".join(items) if items else (current or "")


class Command(BaseCommand):
    help = "Set mainimgbasetxt (and extend gallery) from a CSV of uploaded image URLs."

    def add_arguments(self, parser):
        parser.add_argument("csv_path")
        parser.add_argument("--dry-run", action="store_true", help="Validate and report; write nothing.")

    def handle(self, *args, csv_path, dry_run=False, **opts):
        try:
            fh = open(csv_path, newline="", encoding="utf-8-sig")
        except OSError as exc:
            raise CommandError(f"Cannot read {csv_path}: {exc}")
        with fh:
            reader = csv.DictReader(fh)
            missing = {"table", "prodid", "image_url"} - set(reader.fieldnames or [])
            if missing:
                raise CommandError(f"CSV is missing column(s): {', '.join(sorted(missing))}")
            rows = list(reader)

        updated = unchanged = skipped = 0
        errors = []
        with transaction.atomic():
            for n, row in enumerate(rows, start=2):  # line 1 is the header
                image = (row.get("image_url") or "").strip()
                if not image:
                    skipped += 1
                    continue
                extra = [u for u in re.split(r"[;\s]+", row.get("gallery_urls") or "") if u]
                bad = [u for u in [image, *extra] if not valid_https(u)]
                if bad:
                    errors.append(f"line {n}: not an https URL: {', '.join(bad)}")
                    continue
                Model = resolve_model(row.get("table"))
                if Model is None:
                    errors.append(f"line {n}: unknown table {row.get('table')!r}")
                    continue
                try:
                    obj = Model.objects.get(pk=int(str(row.get("prodid")).strip()))
                except (ValueError, Model.DoesNotExist):
                    errors.append(f"line {n}: no {Model.__name__} with prodid {row.get('prodid')!r}")
                    continue

                new_gallery = merge_gallery(obj.gallery, [image, *extra])
                if obj.mainimgbasetxt == image and obj.gallery == new_gallery:
                    unchanged += 1
                    continue
                verb = "would update" if dry_run else "updated"
                self.stdout.write(f"{verb} {Model.__name__} #{obj.pk}: {obj.productname}")
                if not dry_run:
                    obj.mainimgbasetxt = image
                    obj.gallery = new_gallery
                    obj.save(update_fields=["mainimgbasetxt", "gallery"])
                updated += 1

        for e in errors:
            self.stderr.write(self.style.ERROR(e))
        label = "Dry run — " if dry_run else ""
        self.stdout.write(self.style.SUCCESS(
            f"{label}{updated} {'to update' if dry_run else 'updated'}, "
            f"{unchanged} already current, {skipped} without image_url, {len(errors)} rejected."
        ))
        if errors and not dry_run:
            raise CommandError(f"{len(errors)} row(s) rejected; valid rows were applied.")
