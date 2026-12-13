"""Task 23: route fixes — /productinfo/<category>/ and /ourteam/profile/."""
from django.test import TestCase

from mainapp.models import ProductCategory


class CategoryRedirectTests(TestCase):
    def test_category_url_redirects_to_list(self):
        ProductCategory.objects.get_or_create(slug="craft", defaults={"name": "Craft"})
        r = self.client.get("/productinfo/craft/")
        self.assertEqual(r.status_code, 301)
        self.assertEqual(r["Location"], "/productlist/?productcat=craft")

    def test_legacy_category_alias_redirects_to_canonical(self):
        ProductCategory.objects.get_or_create(slug="craft", defaults={"name": "Craft"})
        r = self.client.get("/productinfo/kidscraft/")
        self.assertEqual(r["Location"], "/productlist/?productcat=craft")

    def test_unknown_category_is_404(self):
        self.assertEqual(self.client.get("/productinfo/not-a-category/").status_code, 404)

    def test_redirect_target_loads(self):
        ProductCategory.objects.get_or_create(slug="craft", defaults={"name": "Craft"})
        self.assertEqual(self.client.get("/productinfo/craft/", follow=True).status_code, 200)


class TeamProfileRedirectTests(TestCase):
    def test_no_name_redirects_to_team_page(self):
        r = self.client.get("/ourteam/profile/")
        self.assertRedirects(r, "/ourteam/", fetch_redirect_response=False)

    def test_unknown_name_is_still_404(self):
        self.assertEqual(self.client.get("/ourteam/profile/?name=Nobody").status_code, 404)


class LoadOrigamiTests(TestCase):
    def run_loader(self):
        from io import StringIO
        from django.core.management import call_command
        call_command("load_origami", stdout=StringIO())

    def test_loader_is_idempotent_and_fixes_parrot(self):
        from mainapp.models import Project_Craft
        Project_Craft.objects.create(
            productname="Orgami Parrot", prodtags="origami",
            mainimgbasetxt="https://raw.githubusercontent.com/x/origamiImgs/origami_parrot.jpeg")
        self.run_loader()
        n = Project_Craft.objects.count()
        self.assertEqual(n, 24)
        self.run_loader()
        self.assertEqual(Project_Craft.objects.count(), n)
        self.assertFalse(Project_Craft.objects.filter(productname__icontains="orgami").exists())
        fox = Project_Craft.objects.get(productname="Origami Fox")
        self.assertIn("hmp_assets", fox.mainimgbasetxt)
        self.assertEqual(fox.offering, "guide")
        self.assertEqual(fox.prodcost, "*")

    def test_origami_projects_listed_and_detail_ok(self):
        from mainapp.models import Project_Craft
        self.run_loader()
        fox = Project_Craft.objects.get(productname="Origami Fox")
        self.assertEqual(self.client.get(fox.get_absolute_url()).status_code, 200)
        r = self.client.get("/productlist/?productcat=craft")
        self.assertContains(r, "Origami Fox")


class CraftBuildTypeTests(TestCase):
    def test_craft_has_no_hardware_type(self):
        from mainapp.models import Project_Craft
        p = Project_Craft.objects.create(productname="Origami Fox", prodtags="origami")
        self.assertEqual(p.build_type_value, "")
        self.assertEqual(p.build_type_label, "")
        r = self.client.get("/productlist/?productcat=craft")
        self.assertEqual(r.status_code, 200)
        self.assertNotContains(r, "Hardware</span>")
        self.assertEqual(self.client.get(p.get_absolute_url()).status_code, 200)


class ModelCraftTests(TestCase):
    def test_page_lists_images_with_concept_note_and_pagination(self):
        from mainapp.views.model_craft import PER_PAGE, model_craft_items
        items = model_craft_items()
        self.assertGreater(len(items), 250)
        r = self.client.get("/model-craft/")
        self.assertEqual(r.status_code, 200)
        html = r.content.decode()
        self.assertIn("Concept render", html)
        self.assertIn("data-concept-note", html)
        self.assertEqual(html.count("data-gal-open"), PER_PAGE)
        self.assertEqual(html.count('loading="eager"'), 1)
        self.assertIn("not a real student build", html)
        self.assertIn("data-gal-dialog", html)

    def test_second_page_is_noindex_with_page_canonical(self):
        r = self.client.get("/model-craft/?page=2")
        html = r.content.decode()
        self.assertIn("noindex", html)
        self.assertIn("/model-craft/?page=2", html)
        self.assertEqual(self.client.get("/model-craft/?page=9999").status_code, 200)  # clamps to last page

    def test_excluded_files_not_listed(self):
        from mainapp.views.model_craft import _manifest
        _, files = _manifest()
        self.assertNotIn("pop.png", files)
        self.assertFalse(any(f.startswith("hmp-") for f in files))

    def test_old_category_urls_redirect(self):
        for url in ("/productlist/?productcat=model-craft", "/productinfo/model-craft/"):
            r = self.client.get(url)
            self.assertEqual((r.status_code, r["Location"]), (301, "/model-craft/"), url)

    def test_linked_from_menu_footer_sitemap_llms(self):
        home = self.client.get("/").content.decode()
        self.assertIn("data-nav-model-craft", home)
        self.assertIn('href="/model-craft/"', home)
        self.assertIn("/model-craft/", self.client.get("/sitemap.xml").content.decode())
        self.assertIn("/model-craft/", self.client.get("/llms.txt").content.decode())
