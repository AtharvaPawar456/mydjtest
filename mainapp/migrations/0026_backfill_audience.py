"""
Task 16 step 2: back-fill audience / levels / branches / project_types and
re-grade difficulty (+ fill unset est_time_hours) for every existing project.

Source of truth: project-ideas/audience-backfill.json (one entry per project,
with a one-line reason; reviewed by the site owner via
ai-space/task-16-backfill-review.csv).

Rows are matched on BOTH prodid and productname, so a row that was renamed or
re-used after the JSON was written is skipped (with a warning) rather than
mis-tagged. Rows not in the JSON keep the field defaults. Reverse is a no-op.
"""
import json
from pathlib import Path

from django.db import migrations

BACKFILL_PATH = Path(__file__).resolve().parents[2] / "project-ideas" / "audience-backfill.json"

TABLES = [
    "Project_Software",
    "Project_Hardware",
    "Project_Electrical",
    "Project_Mechanical",
    "Project_Simulation",
    "Project_Science",
    "Project_Craft",
]


def _csv(values):
    return ",".join(v.strip().lower() for v in values if v and v.strip())


def apply_backfill(apps, schema_editor):
    if not BACKFILL_PATH.exists():
        print(f"\n  [0026] {BACKFILL_PATH} not found — skipping audience back-fill.")
        return
    entries = json.loads(BACKFILL_PATH.read_text(encoding="utf-8"))
    models = {name: apps.get_model("mainapp", name) for name in TABLES}
    updated = skipped = 0
    for e in entries:
        Model = models.get(e.get("table"))
        if Model is None:
            skipped += 1
            continue
        row = Model.objects.filter(prodid=e["prodid"]).first()
        if row is None:
            # Fresh/empty DB (e.g. the test database): nothing to tag, stay quiet.
            skipped += 1
            continue
        if (row.productname or "").strip() != (e.get("productname") or "").strip():
            print(f"\n  [0026] skip {e.get('table')}#{e.get('prodid')} — name differs ('{row.productname}')")
            skipped += 1
            continue
        row.audience = _csv(e.get("audience") or ["college"])
        row.levels = _csv(e.get("levels") or [])
        row.branches = _csv(e.get("branches") or [])
        row.project_types = _csv(e.get("project_types") or [])
        if e.get("difficulty") in ("beginner", "intermediate", "advanced"):
            row.difficulty = e["difficulty"]
        fields = ["audience", "levels", "branches", "project_types", "difficulty"]
        if e.get("est_time_hours") and (row.est_time_hours or "*").strip() in ("", "*"):
            row.est_time_hours = e["est_time_hours"]
            fields.append("est_time_hours")
        row.save(update_fields=fields)
        updated += 1
    if updated:
        print(f"\n  [0026] audience back-fill: {updated} updated, {skipped} skipped")


class Migration(migrations.Migration):
    dependencies = [
        ("mainapp", "0025_product_audience_fields"),
    ]

    operations = [
        migrations.RunPython(apply_backfill, migrations.RunPython.noop),
    ]
