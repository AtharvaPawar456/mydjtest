"""Task 16 step 2: audience back-fill JSON + data migration 0026."""
import importlib
import json
from collections import Counter
from pathlib import Path

from django.apps import apps as django_apps
from django.conf import settings
from django.test import TestCase

from .. import audience_data as ad
from . import factories

BACKFILL = Path(settings.BASE_DIR) / "project-ideas" / "audience-backfill.json"
migration_0026 = importlib.import_module("mainapp.migrations.0026_backfill_audience")


def load_rows():
    return json.loads(BACKFILL.read_text(encoding="utf-8"))


class BackfillJsonValidityTests(TestCase):
    def test_json_loads_and_covers_existing_catalogue(self):
        rows = load_rows()
        self.assertGreaterEqual(len(rows), 159)
        keys = {(r["table"], r["prodid"]) for r in rows}
        self.assertEqual(len(keys), len(rows), "duplicate (table, prodid) entries")

    def test_every_slug_is_known(self):
        for r in load_rows():
            tag = f"{r['table']}#{r['prodid']}"
            self.assertTrue(set(r["audience"]) <= ad.AUDIENCE_SLUGS, tag)
            self.assertTrue(set(r["levels"]) <= ad.LEVEL_SLUGS, tag)
            self.assertTrue(set(r["branches"]) <= ad.BRANCH_SLUGS, tag)
            self.assertTrue(set(r["project_types"]) <= ad.PROJECT_TYPE_SLUGS, tag)
            self.assertIn(r["difficulty"], ("beginner", "intermediate", "advanced"), tag)
            self.assertTrue(r["reason"].strip(), tag)

    def test_levels_and_branches_present_and_consistent(self):
        for r in load_rows():
            tag = f"{r['table']}#{r['prodid']}"
            self.assertGreaterEqual(len(r["levels"]), 1, tag)
            if "college" in r["audience"]:
                self.assertGreaterEqual(len(r["branches"]), 1, tag)
                self.assertLessEqual(len(r["branches"]), 3, tag)
                self.assertTrue(set(r["levels"]) <= ad.COLLEGE_LEVEL_SLUGS, tag)
            if r["audience"] == ["school"]:
                self.assertEqual(r["branches"], [], tag)
                self.assertTrue(set(r["levels"]) <= ad.SCHOOL_LEVEL_SLUGS, tag)
                self.assertGreaterEqual(len(r["project_types"]), 1, tag)

    def test_difficulty_is_a_real_spread(self):
        counts = Counter(r["difficulty"] for r in load_rows())
        self.assertEqual(set(counts), {"beginner", "intermediate", "advanced"})
        self.assertLess(max(counts.values()) / sum(counts.values()), 0.8)


class BackfillMigrationTests(TestCase):
    """Runs the migration function against rows created in the test DB."""

    def run_backfill(self):
        migration_0026.apply_backfill(django_apps, None)

    def _row(self, slug, prodid):
        r = next(x for x in load_rows() if x["table"] == {
            "hardware": "Project_Hardware", "craft": "Project_Craft",
            "electrical": "Project_Electrical", "software": "Project_Software"}[slug] and x["prodid"] == prodid)
        return r

    def make(self, slug, prodid):
        r = self._row(slug, prodid)
        return factories.make_product(category_slug=slug, prodid=prodid, productname=r["productname"])

    def test_known_projects_get_expected_tags(self):
        weather = self.make("hardware", 17)          # DHT11 weather station
        ecg = self.make("electrical", 25)            # AD8232 ECG
        rag = self.make("software", 28)              # RAG Q&A
        parrot = self.make("craft", 24)              # origami parrot
        self.run_backfill()
        for p in (weather, ecg, rag, parrot):
            p.refresh_from_db()
        self.assertEqual(weather.difficulty, "beginner")
        self.assertIn("diploma", weather.level_list)
        self.assertEqual(weather.branch_list[0], "extc-ece")
        self.assertIn("biomedical", ecg.branch_list)
        self.assertIn("ai-ds", rag.branch_list)
        self.assertEqual(rag.difficulty, "advanced")
        self.assertTrue(parrot.is_school)
        self.assertEqual(parrot.branch_list, [])
        self.assertIn("craft-art", parrot.project_type_list)

    def test_name_mismatch_is_skipped_not_mistagged(self):
        p = factories.make_product(category_slug="hardware", prodid=17, productname="Something renamed")
        before = (p.audience, p.levels, p.branches, p.difficulty)
        self.run_backfill()
        p.refresh_from_db()
        self.assertEqual((p.audience, p.levels, p.branches, p.difficulty), before)

    def test_existing_est_time_is_kept(self):
        r = self._row("hardware", 17)
        p = factories.make_product(category_slug="hardware", prodid=17, productname=r["productname"], est_time_hours="3 hrs")
        self.run_backfill()
        p.refresh_from_db()
        self.assertEqual(p.est_time_hours, "3 hrs")
