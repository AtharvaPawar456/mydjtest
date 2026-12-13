"""Task 16 step 3: school project ideas JSON + load_school_ideas command."""
import json
from io import StringIO
from pathlib import Path

from django.conf import settings
from django.core.management import call_command
from django.test import TestCase

from ..audience_data import PROJECT_TYPE_SLUGS, SCHOOL_LEVEL_SLUGS
from ..product_catalog import get_product_model

IDEAS_FILE = Path(settings.BASE_DIR) / "project-ideas" / "school-ideas.json"


def _ideas():
    return json.loads(IDEAS_FILE.read_text(encoding="utf-8"))


def _school_rows():
    return {
        slug: list(get_product_model(slug).objects.filter(audience="school"))
        for slug in ("science", "craft", "software")
    }


class SchoolIdeasJsonTests(TestCase):
    def test_json_is_valid_against_taxonomy(self):
        ideas = _ideas()
        self.assertGreaterEqual(len(ideas), 30)  # 40 minus the 10 removed in Task 25
        names = [i["product_name"] for i in ideas]
        self.assertEqual(len(names), len(set(names)), "duplicate product names")
        for idea in ideas:
            with self.subTest(idea=idea["product_name"]):
                self.assertEqual(idea["audience"], "school")
                self.assertIn(idea["category_slug"], ("science", "craft", "software"))
                self.assertTrue(1 <= len(idea["levels"]) <= 2)
                self.assertLessEqual(set(idea["levels"]), SCHOOL_LEVEL_SLUGS)
                self.assertTrue(idea["project_types"])
                self.assertLessEqual(set(idea["project_types"]), PROJECT_TYPE_SLUGS)
                self.assertEqual(idea["branches"], [])
                self.assertIn(idea["difficulty"], ("beginner", "intermediate"))
                for key in ("materials", "build_steps", "safety_notes", "exhibition_points", "keywords"):
                    self.assertTrue(idea[key], key)
                self.assertTrue(idea["science_concept"])

    def test_every_band_and_type_is_covered(self):
        ideas = _ideas()
        self.assertEqual({lvl for i in ideas for lvl in i["levels"]}, SCHOOL_LEVEL_SLUGS)
        self.assertEqual({t for i in ideas for t in i["project_types"]}, PROJECT_TYPE_SLUGS)

    def test_craft_ideas_go_to_craft_and_coding_to_software(self):
        for idea in _ideas():
            if idea["project_types"] == ["craft-art"]:
                self.assertEqual(idea["category_slug"], "craft", idea["product_name"])
            if idea["category_slug"] == "software":
                self.assertIn("coding-for-kids", idea["project_types"], idea["product_name"])


class LoadSchoolIdeasCommandTests(TestCase):
    def _run(self, *args):
        out = StringIO()
        call_command("load_school_ideas", *args, stdout=out)
        return out.getvalue()

    def test_dry_run_writes_nothing(self):
        before = sum(len(v) for v in _school_rows().values())
        output = self._run("--dry-run")
        self.assertIn("DRY RUN", output)
        self.assertEqual(sum(len(v) for v in _school_rows().values()), before)

    def test_load_creates_school_rows_in_the_right_tables(self):
        self._run()
        ideas = _ideas()
        rows = _school_rows()
        for slug in ("science", "craft", "software"):
            expected = sum(1 for i in ideas if i["category_slug"] == slug)
            self.assertEqual(len(rows[slug]), expected, slug)
        row = get_product_model("science").objects.get(productname="Electric Circuit Quiz Board")
        self.assertEqual(row.audience, "school")
        self.assertEqual(row.branches, "")
        self.assertTrue(row.level_list)
        self.assertIn("simple-electronics", row.project_type_list)
        self.assertIn("hmp-full-project-details:v1", row.prodinfo)
        self.assertIn("Safety Notes", row.prodinfo)

    def test_load_is_idempotent(self):
        self._run()
        first = {k: len(v) for k, v in _school_rows().items()}
        output = self._run()
        self.assertEqual({k: len(v) for k, v in _school_rows().items()}, first)
        self.assertIn("0 created, 0 updated", output)

    def test_existing_craft_project_is_tagged_school(self):
        Craft = get_product_model("craft")
        Craft.objects.create(productname="Orgami Parrot", audience="college")
        self._run()
        row = Craft.objects.get(productname="Orgami Parrot")
        self.assertEqual(row.audience, "school")
        self.assertIn("craft-art", row.project_type_list)

    def test_school_project_page_renders(self):
        self._run()
        row = get_product_model("science").objects.get(productname="Electric Circuit Quiz Board")
        response = self.client.get(row.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "The Science Behind It")
