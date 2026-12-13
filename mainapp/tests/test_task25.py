"""Task 25: the "science-experiment" school project type and its projects are removed."""
import json
from pathlib import Path

from django.conf import settings
from django.test import TestCase

from mainapp.audience_data import PROJECT_TYPE_SLUGS, RETIRED_SEGMENTS
from mainapp.product_catalog import ALL_PRODUCT_MODELS


class ScienceExperimentRemovedTests(TestCase):
    def test_type_is_gone_and_retired(self):
        self.assertNotIn("science-experiment", PROJECT_TYPE_SLUGS)
        self.assertEqual(RETIRED_SEGMENTS[("school", "science-experiment")], "/school/")

    def test_old_url_redirects(self):
        r = self.client.get("/school/science-experiment/")
        self.assertEqual((r.status_code, r.url), (301, "/school/"))

    def test_unknown_ptype_param_is_ignored(self):
        r = self.client.get("/productlist/", {"aud": "school", "ptype": "science-experiment"})
        self.assertEqual(r.status_code, 200)

    def test_school_hub_has_no_science_experiment_link(self):
        self.assertNotContains(self.client.get("/school/"), "/school/science-experiment/")

    def test_no_product_carries_the_type(self):
        for Model in ALL_PRODUCT_MODELS:
            self.assertFalse(Model.objects.filter(project_types__contains="science-experiment").exists())

    def test_ideas_file_cannot_reload_them(self):
        path = Path(settings.BASE_DIR) / "project-ideas" / "school-ideas.json"
        ideas = json.loads(path.read_text(encoding="utf-8"))
        self.assertFalse([i for i in ideas if "science-experiment" in i["project_types"]])
