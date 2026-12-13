"""
Load the origami craft projects (Task 23) from project-ideas/origami.json.

    python manage.py load_origami            # create / update (idempotent)
    python manage.py load_origami --dry-run

Items are matched on their image file name, so re-running never duplicates. The
existing "Orgami Parrot" row is updated in place (typo fixed, image moved to hmp_assets).
No prices, times or claims are invented: guide-only, beginner, school audience.
"""
import json
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand

from mainapp.models import Project_Craft

COMMON = {
    "prodcost": "*",
    "difficulty": "beginner",
    "audience": "school",
    "levels": "class-1-4,class-5-7",
    "project_types": "craft-art",
    "offering": "guide",
}


class Command(BaseCommand):
    help = "Create or update origami projects in the Craft category."

    def add_arguments(self, parser):
        parser.add_argument("--file", default=str(Path(settings.BASE_DIR) / "project-ideas" / "origami.json"))
        parser.add_argument("--dry-run", action="store_true")

    def handle(self, *args, **opts):
        data = json.loads(Path(opts["file"]).read_text(encoding="utf-8"))
        base = data["base"]
        created = updated = 0
        for row in data["items"]:
            name, stem = row["name"], row["file"].rsplit(".", 1)[0]
            existing = Project_Craft.objects.filter(mainimgbasetxt__contains=f"/{stem}.").first()
            fields = {
                **COMMON,
                "productname": name,
                "mainimgbasetxt": base + row["file"],
                "prodtags": f"origami, paperCraft, {row['kind']}",
                "highlighttitle": f"{name}: a beginner-friendly paper-folding craft.",
                "prodinfo": f"<p>{name} is a paper-folding (origami) craft for beginners. Use the photo as a reference for the finished model.</p>",
            }
            if opts["dry_run"]:
                self.stdout.write(f"{'update' if existing else 'create'} {name}")
                continue
            if existing:
                for k, v in fields.items():
                    setattr(existing, k, v)
                existing.save()
                updated += 1
            else:
                Project_Craft.objects.create(**fields)
                created += 1
        self.stdout.write(f"origami: {created} created, {updated} updated")
