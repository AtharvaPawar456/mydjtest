"""
Load workshops from project-ideas/workshop-ideas.json into the Workshop table.

Idempotent: rows are matched by slug and only updated when a field changed.

    python manage.py load_workshops            # load / update
    python manage.py load_workshops --dry-run  # report only, write nothing
    python manage.py load_workshops --replace  # also delete workshops not in the file
    python manage.py load_workshops --file path/to/other.json
"""
import json
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from mainapp.audience_data import AUDIENCE_SLUGS, BRANCH_SLUGS, LEVEL_SLUGS, join_slugs
from mainapp.models import Workshop, WorkshopProgram

DEFAULT_FILE = Path(settings.BASE_DIR) / "project-ideas" / "workshop-ideas.json"


class _DryRun(Exception):
    pass


def _as_list(value):
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


def row_to_fields(row: dict, sort_order: int) -> dict:
    audiences = [str(a).strip().lower() for a in _as_list(row.get("audience") or "college")]
    unknown = [a for a in audiences if a not in AUDIENCE_SLUGS]
    if unknown or not audiences:
        raise CommandError(f"{row.get('slug')}: unknown audience {unknown!r}")
    minutes = int(row.get("duration_minutes") or 0)
    if not 1 <= minutes <= 600:
        raise CommandError(f"{row.get('slug')}: duration_minutes must be set (got {minutes!r})")
    levels = [s for s in _as_list(row.get("levels")) if s in LEVEL_SLUGS]
    branches = [s for s in _as_list(row.get("branches")) if s in BRANCH_SLUGS]
    batch = row.get("batch_size") or {}
    return {
        "title": str(row.get("title") or "").strip(),
        "tagline": str(row.get("tagline") or "").strip(),
        "audience": join_slugs(audiences),
        "levels": join_slugs(levels),
        "branches": join_slugs(branches),
        "topic_tags": _as_list(row.get("topic_tags")),
        "duration_minutes": minutes,
        "mode": _as_list(row.get("mode")),
        "batch_min": int(batch.get("min") or 0),
        "batch_max": int(batch.get("max") or 0),
        "prerequisites": _as_list(row.get("prerequisites")),
        "overview": str(row.get("overview") or "").strip(),
        "modules": _as_list(row.get("modules")),
        "hands_on_lab": row.get("hands_on_lab") or {},
        "what_students_build": _as_list(row.get("what_students_build")),
        "take_home": _as_list(row.get("take_home")),
        "learning_outcomes": _as_list(row.get("learning_outcomes")),
        "tools_software": _as_list(row.get("tools_software")),
        "hardware_kit_per_team": _as_list(row.get("hardware_kit_per_team")),
        "institution_requirements": _as_list(row.get("institution_requirements")),
        "trainer_notes": row.get("trainer_notes") or {},
        "follow_on_projects": _as_list(row.get("follow_on_projects")),
        "faq": _as_list(row.get("faq")),
        "image": str(row.get("image") or "").strip(),
        "sort_order": sort_order,
    }


class Command(BaseCommand):
    help = "Load / update workshops from project-ideas/workshop-ideas.json (idempotent by slug)."

    def add_arguments(self, parser):
        parser.add_argument("--file", default=str(DEFAULT_FILE))
        parser.add_argument("--dry-run", action="store_true", help="Report changes without writing.")
        parser.add_argument("--replace", action="store_true",
                            help="Delete workshops whose slug is not in the file.")

    def handle(self, *args, **opts):
        path = Path(opts["file"])
        if not path.exists():
            raise CommandError(f"File not found: {path}")
        rows = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(rows, list):
            raise CommandError("Expected a JSON list of workshops.")

        stats = {"created": 0, "updated": 0, "unchanged": 0, "deleted": 0}
        try:
            with transaction.atomic():
                for i, row in enumerate(rows):
                    slug = str(row.get("slug") or "").strip()
                    if not slug:
                        raise CommandError(f"Row {i} has no slug.")
                    fields = row_to_fields(row, sort_order=(i + 1) * 10)
                    obj = Workshop.objects.filter(slug=slug).first()
                    if obj is None:
                        Workshop.objects.create(slug=slug, **fields)
                        stats["created"] += 1
                        continue
                    changed = [k for k, v in fields.items() if getattr(obj, k) != v]
                    if changed:
                        for k in changed:
                            setattr(obj, k, fields[k])
                        obj.save()
                        stats["updated"] += 1
                    else:
                        stats["unchanged"] += 1
                if opts["replace"]:
                    keep = {str(r.get("slug") or "").strip() for r in rows}
                    stale = Workshop.objects.exclude(slug__in=keep)
                    stats["deleted"] = stale.count()
                    stale.delete()
                WorkshopProgram.current()  # make sure the settings row exists
                if opts["dry_run"]:
                    raise _DryRun()
        except _DryRun:
            self.stdout.write(self.style.WARNING("Dry run — nothing written."))

        self.stdout.write(
            self.style.SUCCESS(
                f"Workshops: {stats['created']} created, {stats['updated']} updated, "
                f"{stats['unchanged']} unchanged, {stats['deleted']} deleted ({len(rows)} in file)."
            )
        )
