"""Task 22 global shell: search suggest, mega-menu tech row, bottom bar, footer,
announcement bar, language toggle, breadcrumbs on the search page."""
import json
from pathlib import Path

from django.conf import settings
from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse

from ..menu_card import TECH_LABELS
from ..models import SiteAnnouncement, Workshop
from ..templatetags.nav_tags import tech_nav, wa_general_i18n
from .factories import make_product

STATIC_JS = Path(settings.BASE_DIR) / "mainapp" / "static" / "mainapp"


class SuggestEndpointTests(TestCase):
    def setUp(self):
        cache.clear()

    def test_url_name(self):
        self.assertEqual(reverse("search_suggest"), "/search/suggest/")

    def test_min_length_returns_empty_list(self):
        make_product(productname="Esp32 Weather Station")
        for q in ("", "e", " e "):
            r = self.client.get("/search/suggest/", {"q": q})
            self.assertEqual(r.status_code, 200)
            self.assertEqual(r.json(), [])

    def test_json_shape_and_limit(self):
        for i in range(8):
            make_product(productname=f"ESP32 Project {i}")
        r = self.client.get("/search/suggest/", {"q": "esp32"})
        self.assertEqual(r["Content-Type"], "application/json")
        data = r.json()
        self.assertEqual(len(data), 5)
        for item in data:
            self.assertEqual(set(item), {"title", "url", "kind"})
            self.assertEqual(item["kind"], "project")
            self.assertTrue(item["url"].startswith("/productinfo/"))

    def test_workshops_included_and_unpublished_hidden(self):
        Workshop.objects.create(slug="iot-bootcamp", title="IoT Bootcamp", is_published=True)
        Workshop.objects.create(slug="iot-draft", title="IoT Draft", is_published=False)
        data = self.client.get("/search/suggest/", {"q": "iot"}).json()
        titles = [d["title"] for d in data if d["kind"] == "workshop"]
        self.assertEqual(titles, ["IoT Bootcamp"])

    def test_title_matches_rank_first_and_cached(self):
        make_product(productname="Line Follower", prodtags="solar")
        make_product(productname="Solar Tracker")
        data = self.client.get("/search/suggest/", {"q": "solar"}).json()
        self.assertEqual(data[0]["title"], "Solar Tracker")
        make_product(productname="Solar Charger")
        again = self.client.get("/search/suggest/", {"q": "SOLAR"}).json()
        self.assertEqual(again, data)  # served from the 5-minute cache

    def test_post_not_allowed(self):
        self.assertEqual(self.client.post("/search/suggest/", {"q": "esp"}).status_code, 405)


class ShellRenderTests(TestCase):
    def setUp(self):
        cache.clear()

    def html(self, url="/aboutus/"):
        r = self.client.get(url)
        self.assertEqual(r.status_code, 200)
        return r.content.decode()

    def test_skip_link_and_main_target(self):
        html = self.html()
        self.assertIn('href="#main"', html)
        self.assertIn('id="main"', html)

    def test_search_input_wired_for_suggestions(self):
        html = self.html()
        self.assertIn('data-suggest="/search/suggest/"', html)
        self.assertIn("search-suggest.js", html)
        self.assertIn("Class 8 model", html)  # popular chips in the dropdown data

    def test_mega_menu_tech_group(self):
        links = tech_nav()
        self.assertEqual(len(links), 8)
        for link in links:
            self.assertIn(link["slug"], TECH_LABELS)
        html = self.html()
        self.assertIn("By technology", html)
        self.assertIn("/productlist/?tech=esp32", html)
        self.assertIn("/college/computer-it/", html)  # by branch

    def test_mobile_bottom_bar(self):
        html = self.html()
        self.assertIn("data-mobile-bar", html)
        bar = html.split("data-mobile-bar", 1)[1].split("</nav>", 1)[0]
        self.assertIn("md:hidden", html.split("data-mobile-bar", 1)[0][-400:] + bar[:200])
        self.assertIn("wa.me/", bar)
        self.assertIn("tel:", bar)
        self.assertIn('href="/productlist/"', bar)
        self.assertIn("data-wa-hi=", bar)
        # floating icons are desktop-only now
        self.assertIn("hidden md:flex h-11 w-11", html)

    def test_footer_services_menu_and_trust_line(self):
        make_product(productname="Footer Count Project")
        html = self.html()
        footer = html.split("<footer", 1)[1]
        for path in ("/college/", "/school/", "/collections/", "/shortlist/", "/workshops/",
                     "/for-teachers/", "/for-teachers/#packages", "/internship/", "/guides/",
                     "/glossary/", "/tools/", "/project-report-templates/", "/learning-paths/",
                     "/challenges/", "/contactus/", "/policies/", "/aboutus/"):
            self.assertIn(f'href="{path}"', footer, path)
        self.assertIn("data-trust-line", footer)
        self.assertIn("2022", footer)
        self.assertIn("project guides", footer)
        self.assertIn("Office hours", footer)
        # empty sections stay hidden
        self.assertNotIn('href="/accessories/"', footer)
        self.assertNotIn('href="/aicontent/"', footer)

    def test_static_promo_bar_without_announcements(self):
        html = self.html()
        self.assertNotIn("data-announce=", html)
        self.assertIn("Final-year ready kits", html)

    def test_announcement_bar_shows_live_items(self):
        a = SiteAnnouncement.objects.create(text="New: ESP32 kits", url="/productlist/?tech=esp32")
        SiteAnnouncement.objects.create(text="Hidden one", is_active=False)
        html = self.html()
        self.assertIn(f'data-announce="{a.pk}"', html)
        self.assertIn("New: ESP32 kits", html)
        self.assertNotIn("Hidden one", html)
        self.assertIn("announce.js", html)
        self.assertNotIn("Final-year ready kits", html)

    def test_language_toggle_and_script(self):
        html = self.html()
        for lang in ("en", "hi", "mr"):
            self.assertIn(f'data-lang-set="{lang}"', html)
        self.assertIn("i18n.js", html)
        self.assertIn("i18n/labels.json", html)
        self.assertGreaterEqual(html.count("data-i18n"), 60)

    def test_dictionary_covers_every_key_used(self):
        import re
        d = json.loads((STATIC_JS / "i18n" / "labels.json").read_text(encoding="utf-8"))
        self.assertEqual(set(d["hi"]), set(d["mr"]))
        html = self.html()
        keys = set(re.findall(r'data-i18n(?:-placeholder|-aria)?="([^"]+)"', html))
        self.assertTrue(keys)
        self.assertEqual(keys - set(d["hi"]), set())

    def test_wa_variants(self):
        wa = wa_general_i18n()
        self.assertTrue(all(v.startswith("https://wa.me/") for v in wa.values()))
        self.assertNotEqual(wa["hi"], wa["en"])

    def test_js_stays_small(self):
        for name in ("search-suggest.js", "i18n.js", "announce.js"):
            size = (STATIC_JS / "js" / name).stat().st_size
            self.assertLess(size, 7000, name)


class SearchPageTests(TestCase):
    def test_breadcrumbs_json_ld_and_chips(self):
        r = self.client.get("/search/", {"q": "esp32"})
        html = r.content.decode()
        self.assertIn('aria-label="Breadcrumb"', html)
        self.assertIn('"@type": "BreadcrumbList"', html)
        self.assertIn("data-popular-chips", html)
        self.assertIn("?q=Class%208%20model", html)

    def test_empty_search_page_has_breadcrumbs(self):
        html = self.client.get("/search/").content.decode()
        self.assertIn('"@type": "BreadcrumbList"', html)
