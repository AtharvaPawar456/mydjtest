"""Task 24: rotating homepage audience card + "Browse by category" strip with Model Craft."""
import json
import re

from django.core.cache import cache
from django.test import TestCase

from mainapp.audience_query import _pick_slides, build_segment_summary

from .factories import make_product


class PickSlidesTests(TestCase):
    def test_round_robin_across_categories_and_skips_placeholders(self):
        hw = [make_product(productname=f"HW {i}", audience="college", mainimgbasetxt=f"https://e.com/h{i}.jpg") for i in range(4)]
        sw = [make_product(productname=f"SW {i}", category_slug="software", audience="college",
                           mainimgbasetxt=f"https://e.com/s{i}.jpg") for i in range(2)]
        make_product(productname="Promo", audience="college", mainimgbasetxt="https://e.com/promoimg.png")
        names = [s["name"] for s in _pick_slides(hw + sw, n=5)]
        self.assertEqual(names, ["HW 0", "SW 0", "HW 1", "SW 1", "HW 2"])
        self.assertNotIn("Promo", names)

    def test_cap_and_shape(self):
        ps = [make_product(productname=f"P {i}", mainimgbasetxt=f"https://e.com/{i}.jpg") for i in range(12)]
        slides = _pick_slides(ps, n=8)
        self.assertEqual(len(slides), 8)
        self.assertEqual(set(slides[0]), {"src", "name", "url"})

    def test_cover_falls_back_when_no_real_images(self):
        make_product(productname="Only promo", audience="school", mainimgbasetxt="https://e.com/promoimg.png")
        school = build_segment_summary()["school"]
        self.assertEqual(school["slides"], [])
        self.assertEqual(school["cover"], school["thumbs"][0] if school["thumbs"] else None)


class RotatingCardTests(TestCase):
    def setUp(self):
        cache.clear()
        self.items = [make_product(productname=f"College {i}", audience="college", levels="final-year",
                                   mainimgbasetxt=f"https://e.com/c{i}.jpg") for i in range(3)]

    def test_homepage_renders_rotator_with_slides_and_caption(self):
        html = self.client.get("/").content.decode()
        self.assertIn("data-aud-rotator", html)
        self.assertIn("audience-rotator.js", html)
        m = re.search(r'<script id="aud-slides-college" type="application/json">(.*?)</script>', html, re.S)
        self.assertIsNotNone(m)
        slides = json.loads(m.group(1))
        self.assertEqual(len(slides), 3)
        self.assertIn(f'href="{slides[0]["url"]}"', html)  # caption links to the shown project
        self.assertIn("data-rot-caption", html)
        self.assertIn('href="/college/"', html)  # card still goes to the hub

    def test_no_slides_json_for_single_image(self):
        for p in self.items[1:]:
            p.delete()
        cache.clear()
        html = self.client.get("/").content.decode()
        self.assertNotIn('id="aud-slides-college"', html)


class CategoryStripTests(TestCase):
    def setUp(self):
        cache.clear()
        make_product(productname="Craft thing", category_slug="craft")
        make_product(productname="HW thing")

    def test_strip_on_list_includes_model_craft(self):
        html = self.client.get("/productlist/").content.decode()
        self.assertIn("data-category-strip", html)
        self.assertIn('href="/model-craft/"', html)
        self.assertIn("data-model-craft-link", html)
        self.assertIn('href="/productlist/?productcat=craft"', html)

    def test_active_category_marked(self):
        html = self.client.get("/productlist/?productcat=craft").content.decode()
        strip = html[html.index("data-category-strip"):html.index("</nav>", html.index("data-category-strip"))]
        self.assertRegex(strip, r'href="/productlist/\?productcat=craft" aria-current="page"')

    def test_callout_on_craft_and_model_search_only(self):
        self.assertContains(self.client.get("/productlist/?productcat=craft"), "data-model-craft-callout")
        self.assertContains(self.client.get("/productlist/?productcat=craft&q=models"), "data-model-craft-callout")
        self.assertContains(self.client.get("/productlist/?q=Model"), "data-model-craft-callout")
        self.assertNotContains(self.client.get("/productlist/?productcat=hardware"), "data-model-craft-callout")

    def test_model_craft_page_has_strip_with_itself_active(self):
        html = self.client.get("/model-craft/").content.decode()
        self.assertIn("data-category-strip", html)
        self.assertRegex(html, r'href="/model-craft/" aria-current="page"')

    def test_homepage_links_to_model_craft(self):
        html = self.client.get("/").content.decode()
        self.assertGreaterEqual(html.count('href="/model-craft/"'), 3)  # menu, domain tile, featured chip
