from django.test import TestCase

from mainapp.models import Project_Electrical, Project_Hardware
from mainapp.product_catalog import count_products, list_products


class CrossListingTests(TestCase):
    """A project stored in one category table can also be listed under another."""

    @classmethod
    def setUpTestData(cls):
        cls.both = Project_Electrical.objects.create(
            productname="IoT Energy Meter", also_in_categories="hardware"
        )
        cls.elec_only = Project_Electrical.objects.create(productname="Sine Inverter")
        cls.hw_only = Project_Hardware.objects.create(productname="LED Blinker")

    def names(self, slug, **kw):
        return {p.productname for p in list_products(category_slug=slug, **kw)}

    def test_electrical_lists_own_projects_only_once(self):
        self.assertEqual(self.names("electrical"), {"IoT Energy Meter", "Sine Inverter"})

    def test_hardware_lists_cross_listed_electrical_project(self):
        self.assertEqual(self.names("hardware"), {"LED Blinker", "IoT Energy Meter"})

    def test_all_products_has_no_duplicates(self):
        self.assertEqual(len(list_products()), 3)

    def test_counts_include_cross_listed(self):
        self.assertEqual(count_products(category_slug="hardware"), 2)
        self.assertEqual(count_products(category_slug="electrical"), 2)

    def test_search_applies_to_cross_listed(self):
        self.assertEqual(self.names("hardware", search_query="Energy"), {"IoT Energy Meter"})

    def test_college_branch_page_includes_cross_listed_project_once(self):
        # Task 16: /engineering-projects/ became /college/; branch pages list
        # every table's projects, cross-listed ones exactly once.
        Project_Electrical.objects.filter(pk=self.both.pk).update(branches="electrical,extc-ece")
        Project_Electrical.objects.filter(pk=self.elec_only.pk).update(branches="electrical")
        response = self.client.get("/college/electrical/")
        self.assertEqual(response.status_code, 200)
        names = [p.productname for p in response.context["productList"]]
        self.assertEqual(sorted(names), ["IoT Energy Meter", "Sine Inverter"])
