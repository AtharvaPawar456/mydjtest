"""
Load school project ideas (Task 16) from project-ideas/school-ideas.json.

    python manage.py load_school_ideas            # create/update rows
    python manage.py load_school_ideas --dry-run  # report only, no DB writes
    python manage.py load_school_ideas --file other.json

Idempotent: rows are matched by (category table, productname) and updated in
place, so running it twice never duplicates projects. It also tags the existing
school-type craft project ("Orgami Parrot") as a school project.

The product page renders `prodinfo` HTML in the same style as the engineering
idea loader (project-ideas/idea-loaded.py) and carries the same enriched marker,
but with school-specific sections (science concept, materials with cost,
build steps, safety, exhibition talking points) instead of a BOM/report list.
"""
from __future__ import annotations

import json
from html import escape
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from mainapp.audience_data import PROJECT_TYPE_SLUGS, SCHOOL_LEVEL_SLUGS, join_slugs
from mainapp.models import ProductCategory
from mainapp.product_catalog import get_product_model

DEFAULT_FILE = Path(settings.BASE_DIR) / "project-ideas" / "school-ideas.json"
PLACEHOLDER_IMG = (
    "https://raw.githubusercontent.com/AtharvaPawar456/HandMadeProjects/"
    "refs/heads/main/siteimages/promoimg.png"
)
ENRICHED_COMMENT = "<!-- hmp-full-project-details:v1 -->"
ALLOWED_TABLES = ("science", "craft", "software")
DIFFICULTIES = ("beginner", "intermediate", "advanced")

# Existing catalogue projects that are school-type and get tagged as such.
EXISTING_SCHOOL_TAGS = [
    {
        "table": "craft",
        "productname": "Orgami Parrot",
        "levels": ["class-1-4", "class-5-7"],
        "project_types": ["craft-art"],
        "difficulty": "beginner",
    },
]


# --- HTML (same classes as project-ideas/idea-loaded.py's product-33 layout) ---
def _h2(title: str, first: bool = False) -> str:
    mt = "" if first else " mt-6"
    return (
        f'<h2 class="text-lg font-bold border-b border-gray-300 '
        f'dark:border-slate-600 pb-1{mt}">{escape(title)}</h2>'
    )


def _p(text: str) -> str:
    return f'<p class="mt-2">{escape(text or "—", quote=False)}</p>'


def _ul(items, ordered: bool = False) -> str:
    items = [str(i) for i in (items or []) if str(i).strip()]
    if not items:
        return '<p class="mt-2 text-gray-500 dark:text-slate-400">—</p>'
    tag, cls = ("ol", "list-decimal") if ordered else ("ul", "list-disc")
    lis = "\n".join(f"    <li>{escape(i, quote=False)}</li>" for i in items)
    return f'<{tag} class="{cls} pl-6 mt-2 space-y-1">\n{lis}\n  </{tag}>'


def idea_to_html(idea: dict) -> str:
    materials = [
        f"{m['item']} — approx. ₹{m['approx_cost_inr']}" for m in idea.get("materials", [])
    ]
    specs = [
        f"Suitable for: {', '.join(_band_label(b) for b in idea['levels'])}",
        f"Difficulty: {idea['difficulty'].title()}",
        f"Estimated time: {idea['est_time_hours']}",
        f"Approximate total cost: ₹{idea.get('approx_total_cost_inr', '—')}",
    ]
    sections = [
        ("Materials", _p(idea.get("tech"))),
        ("Abstract", _p(idea.get("abstract"))),
        ("Keywords", _p(", ".join(idea.get("keywords", [])))),
        ("Project Description", _p(idea.get("project_description"))),
        ("The Science Behind It", _p(idea.get("science_concept"))),
        ("Project Features", _ul(idea.get("project_features"))),
        ("Specifications", _ul(specs)),
        ("Materials Needed (with approximate cost)", _ul(materials)),
        ("Step-by-Step Build", _ul(idea.get("build_steps"), ordered=True)),
        ("Safety Notes", _ul(idea.get("safety_notes"))),
        ("What to Say at the Exhibition", _ul(idea.get("exhibition_points"))),
        ("Applications", _ul(idea.get("applications"))),
        ("Advantages", _ul(idea.get("advantages"))),
        ("Limitations", _ul(idea.get("limitations"))),
        ("Future Scope", _ul(idea.get("future_scope"))),
        ("Conclusion", _p(idea.get("conclusion"))),
    ]
    parts = [
        ENRICHED_COMMENT,
        '<div class="py-8 text-gray-800 dark:text-slate-100 font-sans bg-white dark:bg-transparent">',
    ]
    for i, (title, body) in enumerate(sections):
        parts += ["", _h2(title, first=(i == 0)), body]
    parts += ["", "</div>"]
    return "\n".join(parts) + "\n"


def _band_label(slug: str) -> str:
    from mainapp.audience_data import label_for

    return label_for(slug)


def validate_idea(idea: dict) -> list[str]:
    errors = []
    name = idea.get("product_name") or "?"
    if idea.get("category_slug") not in ALLOWED_TABLES:
        errors.append(f"{name}: category_slug must be one of {ALLOWED_TABLES}")
    if idea.get("audience") != "school":
        errors.append(f"{name}: audience must be 'school'")
    if not idea.get("levels") or not set(idea["levels"]) <= SCHOOL_LEVEL_SLUGS:
        errors.append(f"{name}: invalid levels {idea.get('levels')}")
    if not idea.get("project_types") or not set(idea["project_types"]) <= PROJECT_TYPE_SLUGS:
        errors.append(f"{name}: invalid project_types {idea.get('project_types')}")
    if idea.get("difficulty") not in DIFFICULTIES:
        errors.append(f"{name}: invalid difficulty {idea.get('difficulty')}")
    return errors


def idea_to_fields(idea: dict) -> dict:
    return {
        "mainimgbasetxt": PLACEHOLDER_IMG,
        "prodtags": ", ".join(idea.get("keywords", [])[:32]) or "*",
        "prodcost": "*",
        "highlighttitle": idea.get("highlighttitle") or idea["product_name"],
        "prodinfo": idea_to_html(idea),
        "gallery": "*",
        "ytlinks": "*",
        "documents": "*",
        "audience": "school",
        "levels": join_slugs(idea["levels"]),
        "branches": "",
        "project_types": join_slugs(idea["project_types"]),
        "difficulty": idea["difficulty"],
        "est_time_hours": idea.get("est_time_hours") or "*",
    }


class Command(BaseCommand):
    help = "Load school project ideas from JSON into the Science/Craft/Software tables (idempotent)."

    def add_arguments(self, parser):
        parser.add_argument("--file", default=str(DEFAULT_FILE), help="Path to the school ideas JSON.")
        parser.add_argument("--dry-run", action="store_true", help="Report what would change; write nothing.")

    def handle(self, *args, **opts):
        path = Path(opts["file"])
        if not path.exists():
            raise CommandError(f"File not found: {path}")
        ideas = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(ideas, list):
            raise CommandError("Expected a JSON list of ideas.")

        errors = [e for idea in ideas for e in validate_idea(idea)]
        if errors:
            raise CommandError("Invalid ideas:\n  " + "\n  ".join(errors))

        dry = opts["dry_run"]
        counts = {"created": 0, "updated": 0, "unchanged": 0, "tagged": 0}

        with transaction.atomic():
            for slug in sorted({i["category_slug"] for i in ideas}):
                Model = get_product_model(slug)
                if not dry:
                    ProductCategory.objects.get_or_create(
                        slug=Model.category_slug,
                        defaults={"name": Model.category_name, "sort_order": 50, "is_active": True},
                    )

            for idea in ideas:
                Model = get_product_model(idea["category_slug"])
                fields = idea_to_fields(idea)
                name = idea["product_name"]
                existing = Model.objects.filter(productname=name).first()
                if existing is None:
                    counts["created"] += 1
                    action = "create"
                    if not dry:
                        Model.objects.create(productname=name, **fields)
                else:
                    changed = {k: v for k, v in fields.items() if getattr(existing, k) != v}
                    if not changed:
                        counts["unchanged"] += 1
                        action = "unchanged"
                    else:
                        counts["updated"] += 1
                        action = "update"
                        if not dry:
                            for k, v in changed.items():
                                setattr(existing, k, v)
                            existing.save(update_fields=list(changed))
                self.stdout.write(f"  {action:9} [{idea['category_slug']}] {name}")

            for tag in EXISTING_SCHOOL_TAGS:
                Model = get_product_model(tag["table"])
                row = Model.objects.filter(productname=tag["productname"]).first()
                if row is None:
                    continue
                wanted = {
                    "audience": "school",
                    "levels": join_slugs(tag["levels"]),
                    "project_types": join_slugs(tag["project_types"]),
                    "branches": "",
                    "difficulty": tag["difficulty"],
                }
                changed = {k: v for k, v in wanted.items() if getattr(row, k) != v}
                if changed:
                    counts["tagged"] += 1
                    if not dry:
                        for k, v in changed.items():
                            setattr(row, k, v)
                        row.save(update_fields=list(changed))
                self.stdout.write(
                    f"  {'tag' if changed else 'unchanged':9} [{tag['table']}] {tag['productname']} (existing)"
                )

            if dry:
                transaction.set_rollback(True)

        prefix = "DRY RUN — " if dry else ""
        self.stdout.write(self.style.SUCCESS(
            f"{prefix}{len(ideas)} ideas: {counts['created']} created, {counts['updated']} updated, "
            f"{counts['unchanged']} unchanged; {counts['tagged']} existing project(s) tagged as school."
        ))
