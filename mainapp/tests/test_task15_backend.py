"""
Task 15 backend: slug URLs + 301 redirects (step 5), narrowed exception
handling (step 4), sitemap cap warning (step 7) and query efficiency (step 16).
"""
from unittest import mock

from django.db import DatabaseError
from django.test import TestCase
from django.test.utils import CaptureQueriesContext
from django.db import connection

from . import factories
from ..models import url_slug


class UrlSlugTests(TestCase):
    def test_slugifies_title(self):
        self.assertEqual(url_slug("Smart Pill Reminder"), "smart-pill-reminder")

    def test_placeholder_and_empty_use_fallback(self):
        self.assertEqual(url_slug("*", fallback="project"), "project")
        self.assertEqual(url_slug("", fallback="project"), "project")
        self.assertEqual(url_slug("!!!", fallback="project"), "project")

    def test_long_titles_are_trimmed_without_trailing_dash(self):
        slug = url_slug("word " * 40)
        self.assertLessEqual(len(slug), 60)
        self.assertFalse(slug.endswith("-"))


class ProductSlugUrlTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.product = factories.make_product(productname="Smart Pill Reminder")

    @property
    def canonical(self):
        p = self.product
        return f"/productinfo/{p.category_slug}/{p.prodid}-smart-pill-reminder/"

    def test_get_absolute_url_is_slugged(self):
        self.assertEqual(self.product.get_absolute_url(), self.canonical)

    def test_canonical_url_renders(self):
        response = self.client.get(self.canonical)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.canonical)  # JSON-LD / canonical link

    def assertPermanentRedirectToCanonical(self, path, expected=None):
        response = self.client.get(path)
        self.assertEqual(response.status_code, 301, path)
        self.assertEqual(response["Location"], expected or self.canonical)

    def test_previous_category_url_301s(self):
        p = self.product
        self.assertPermanentRedirectToCanonical(f"/productinfo/{p.category_slug}/{p.prodid}/")

    def test_legacy_id_only_url_301s_in_one_hop(self):
        self.assertPermanentRedirectToCanonical(f"/productinfo/{self.product.prodid}/")

    def test_stale_slug_301s(self):
        p = self.product
        self.assertPermanentRedirectToCanonical(
            f"/productinfo/{p.category_slug}/{p.prodid}-old-name/"
        )

    def test_legacy_category_alias_301s(self):
        p = self.product
        self.assertPermanentRedirectToCanonical(
            f"/productinfo/hardwareprojects/{p.prodid}-smart-pill-reminder/"
        )

    def test_query_string_is_kept(self):
        p = self.product
        self.assertPermanentRedirectToCanonical(
            f"/productinfo/{p.category_slug}/{p.prodid}/?ref=wa",
            expected=self.canonical + "?ref=wa",
        )

    def test_rename_changes_canonical_and_old_slug_redirects(self):
        p = self.product
        p.productname = "Pill Reminder v2"
        p.save()
        new = p.get_absolute_url()
        self.assertTrue(new.endswith(f"/{p.prodid}-pill-reminder-v2/"))
        self.assertPermanentRedirectToCanonical(self.canonical, expected=new)

    def test_missing_product_is_404(self):
        self.assertEqual(self.client.get("/productinfo/hardware/999999-nope/").status_code, 404)
        self.assertEqual(self.client.get("/productinfo/999999/").status_code, 404)

    def test_listing_search_and_sitemap_link_to_canonical(self):
        self.assertContains(self.client.get("/productlist/"), f'href="{self.canonical}"')
        self.assertContains(self.client.get("/search/?q=pill"), f'href="{self.canonical}"')
        self.assertContains(self.client.get("/sitemap.xml"), f"http://testserver{self.canonical}")

    def test_edit_product_url_still_works_and_saves_to_canonical(self):
        factories.make_admin_user()
        self.client.login(username="atharva", password="test-pass-123")
        p = self.product
        edit_url = f"/edit-product/{p.category_slug}/{p.prodid}/"
        self.assertEqual(self.client.get(edit_url).status_code, 200)
        response = self.client.post(edit_url, {
            "productname": "Smart Pill Reminder",
            "productcat": p.category_slug,
            "difficulty": "beginner",
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], self.canonical)


class OtherDetailSlugUrlTests(TestCase):
    def check(self, obj, old_path, expected_suffix):
        canonical = obj.get_absolute_url()
        self.assertTrue(canonical.endswith(expected_suffix), canonical)
        self.assertEqual(self.client.get(canonical).status_code, 200)
        response = self.client.get(old_path)
        self.assertEqual(response.status_code, 301)
        self.assertEqual(response["Location"], canonical)
        stale = canonical.replace(expected_suffix, expected_suffix.split("-")[0] + "-stale/")
        self.assertEqual(self.client.get(stale)["Location"], canonical)

    def test_intern_profile(self):
        intern = factories.make_intern(name="Janice D'Cruz")
        self.check(intern, f"/internship/profile/{intern.internid}/",
                   f"/{intern.internid}-janice-dcruz/")

    def test_accessory(self):
        item = factories.make_accessory(aptitle="ESP32 Starter Kit")
        self.check(item, f"/accessoriesview/{item.apid}/", f"/{item.apid}-esp32-starter-kit/")

    def test_aicontent(self):
        item = factories.make_aicontent(aititle="Prompt Pack")
        self.check(item, f"/aicontent/{item.aiid}/", f"/{item.aiid}-prompt-pack/")

    def test_missing_items_are_404(self):
        for path in ("/internship/profile/999999-x/", "/accessoriesview/999999/", "/aicontent/999999-x/"):
            self.assertEqual(self.client.get(path).status_code, 404, path)


class NarrowedExceptionTests(TestCase):
    """Step 4: expected DB errors are handled; programming errors are not swallowed."""

    def test_database_error_on_detail_page_returns_friendly_500(self):
        with mock.patch("mainapp.views.accessories.get_object_or_404", side_effect=DatabaseError("down")):
            response = self.client.get("/accessoriesview/1/")
        self.assertEqual(response.status_code, 500)
        self.assertContains(response, "temporarily unavailable", status_code=500)

    def test_unexpected_error_is_not_swallowed(self):
        # The test client re-raises unhandled view exceptions; in production
        # Django logs them and serves templates/500.html.
        with mock.patch("mainapp.views.accessories.get_object_or_404", side_effect=RuntimeError("bug")):
            with self.assertRaises(RuntimeError):
                self.client.get("/accessoriesview/1/")

    def test_earn_tasks_database_error_shows_empty_list(self):
        with mock.patch("mainapp.views.earntask.EarnTask.objects.filter", side_effect=DatabaseError("down")):
            response = self.client.get("/earn-tasks/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.context["tasks"]), [])

    def test_admin_form_database_error_shows_message(self):
        factories.make_admin_user()
        self.client.login(username="atharva", password="test-pass-123")
        factories.make_category()
        with mock.patch("mainapp.views.admin_views.get_product_model") as get_model:
            get_model.return_value.objects.create.side_effect = DatabaseError("locked")
            response = self.client.post("/addproduct/", {"productname": "X", "productcat": "hardware"}, follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "locked")


class SitemapCapWarningTests(TestCase):
    def test_warns_when_table_reaches_cap(self):
        from ..seo_views import _warn_if_truncated
        with self.assertLogs("mainapp.seo_views", level="WARNING") as logs:
            _warn_if_truncated("Products", 2000, 2000)
        self.assertIn("reached the 2000-row cap", logs.output[0])

    def test_silent_below_cap(self):
        from ..seo_views import _warn_if_truncated
        with self.assertNoLogs("mainapp.seo_views", level="WARNING"):
            _warn_if_truncated("Products", 56, 2000)


class QueryEfficiencyTests(TestCase):
    """Step 16."""

    def count_queries(self, path):
        with CaptureQueriesContext(connection) as ctx:
            self.assertEqual(self.client.get(path).status_code, 200)
        return len(ctx.captured_queries)

    def test_search_query_count_does_not_grow_with_matches(self):
        for i in range(3):
            factories.make_product(productname=f"Robot arm {i}")
        few = self.count_queries("/search/?q=robot")
        for i in range(8):
            factories.make_product(productname=f"Robot car {i}")
        self.assertEqual(self.count_queries("/search/?q=robot"), few)

    def test_productlist_query_count_does_not_grow_with_products(self):
        factories.make_product(productname="One")
        few = self.count_queries("/productlist/")
        for i in range(10):
            factories.make_product(productname=f"More {i}")
        self.assertEqual(self.count_queries("/productlist/"), few)

    def test_listing_does_not_load_large_text_fields(self):
        from ..product_catalog import list_products, LISTING_DEFERRED_FIELDS
        factories.make_product()
        product = list_products()[0]
        self.assertTrue(set(LISTING_DEFERRED_FIELDS) <= product.get_deferred_fields())
