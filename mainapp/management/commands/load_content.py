"""
Load starter guides, glossary terms and learning paths (Task 22, A4).

    python manage.py load_content [--dir project-ideas/content] [--only guides,glossary,paths]

Reads guides.json, glossary.json and learning_paths.json and upserts by slug,
so running it again updates the rows instead of duplicating them. Rows added
in the admin are left alone.
"""
import json
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from mainapp.models import GlossaryTerm, Guide, LearningPath
from mainapp.views.content import reading_minutes

DEFAULT_DIR = Path(settings.BASE_DIR) / "project-ideas" / "content"
KINDS = ("guides", "glossary", "paths")


def _text(value) -> str:
    """JSON bodies may be a string or a list of lines (easier to edit)."""
    if isinstance(value, list):
        return "\n".join(value)
    return value or ""


class Command(BaseCommand):
    help = "Load guides, glossary terms and learning paths from project-ideas/content/*.json (idempotent)."

    def add_arguments(self, parser):
        parser.add_argument("--dir", default=str(DEFAULT_DIR))
        parser.add_argument("--only", default=",".join(KINDS), help="Comma list of: " + ", ".join(KINDS))

    def _read(self, folder: Path, name: str):
        path = folder / name
        if not path.exists():
            raise CommandError(f"Missing {path}")
        with path.open(encoding="utf-8") as fh:
            return json.load(fh)

    @transaction.atomic
    def handle(self, *args, **opts):
        folder = Path(opts["dir"])
        only = {k.strip() for k in opts["only"].split(",") if k.strip()}
        unknown = only - set(KINDS)
        if unknown:
            raise CommandError(f"Unknown kind(s): {', '.join(sorted(unknown))}")

        if "guides" in only:
            created = 0
            for row in self._read(folder, "guides.json"):
                body = _text(row["body"])
                _, was_created = Guide.objects.update_or_create(
                    slug=row["slug"],
                    defaults={
                        "title": row["title"],
                        "summary": row["summary"],
                        "body": body,
                        "audience": row.get("audience", "college"),
                        "reading_minutes": reading_minutes(body),
                        "sort_order": row.get("sort_order", 100),
                        "is_published": row.get("is_published", True),
                    },
                )
                created += was_created
            self.stdout.write(f"guides: {Guide.objects.count()} total ({created} new)")

        if "glossary" in only:
            created = 0
            for row in self._read(folder, "glossary.json"):
                _, was_created = GlossaryTerm.objects.update_or_create(
                    slug=row["slug"],
                    defaults={
                        "term": row["term"],
                        "short": row["short"],
                        "detail": _text(row.get("detail", "")),
                        "related_url": row.get("related_url", ""),
                    },
                )
                created += was_created
            self.stdout.write(f"glossary: {GlossaryTerm.objects.count()} total ({created} new)")

        if "paths" in only:
            created = 0
            for row in self._read(folder, "learning_paths.json"):
                steps = "\n".join(
                    " | ".join([s["title"], s.get("url", ""), s.get("note", "")]).rstrip(" |")
                    for s in row["steps"]
                )
                _, was_created = LearningPath.objects.update_or_create(
                    slug=row["slug"],
                    defaults={
                        "title": row["title"],
                        "intro": _text(row.get("intro", "")),
                        "audience": row.get("audience", "college"),
                        "steps": steps,
                        "sort_order": row.get("sort_order", 100),
                        "is_published": row.get("is_published", True),
                    },
                )
                created += was_created
            self.stdout.write(f"learning paths: {LearningPath.objects.count()} total ({created} new)")
