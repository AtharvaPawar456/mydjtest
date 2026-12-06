"""Task 15 steps 9-10: wsrv.nl image filters and the live homepage hero."""
import json
import re
from urllib.parse import parse_qs, urlparse

from django.core.cache import cache
from django.template import Context, Template
from django.test import TestCase

from .. import hero_images
from ..templatetags.image_tags import (
    cdn_url,
    html_imgs,
    img_fallback,
    img_onerror,
    img_srcset,
)
from . import factories

REMOTE = "https://raw.githubusercontent.com/u/r/main/a%20b/photo.jpg"


class ImageFilterTests(TestCase):
    def test_remote_url_goes_through_cdn_resized_webp(self):
        out = cdn_url(REMOTE, 400)
        self.assertTrue(out.startswith("https://wsrv.nl/?url="))
        q = parse_qs(urlparse(out).query, keep_blank_values=True)
        self.assertEqual(q["url"], [REMOTE])  # round-trips exactly, %20 included
        self.assertEqual(q["w"], ["400"])
        self.assertEqual(q["output"], ["webp"])
        self.assertIn("we", q)  # never upscale

    def test_data_uri_static_and_relative_urls_unchanged(self):
        for url in (
            "data:image/png;base64,iVBORw0KGgo=",
            "/static/mainapp/img/logo-96.webp",
            "images/x.png",
            "",
            None,
        ):
            self.assertEqual(cdn_url(url, 400), url or "")
            self.assertEqual(img_srcset(url), "")
            self.assertEqual(img_fallback(url), "")

    def test_svg_and_already_cdn_urls_unchanged(self):
        self.assertEqual(cdn_url("https://x.org/logo.svg", 400), "https://x.org/logo.svg")
        already = cdn_url(REMOTE, 400)
        self.assertEqual(cdn_url(already, 800), already)

    def test_srcset_lists_each_width(self):
        srcset = img_srcset(REMOTE, "320,640")
        parts = [p.strip() for p in srcset.split(",")]
        self.assertEqual(len(parts), 2)
        self.assertTrue(parts[0].endswith(" 320w"))
        self.assertTrue(parts[1].endswith(" 640w"))

    def test_fallback_loads_original(self):
        handler = str(img_fallback(REMOTE))
        self.assertIn(REMOTE, handler)
        self.assertIn("this.onerror=null", handler)

    def test_onerror_original_then_placeholder(self):
        handler = str(img_onerror(REMOTE, "https://placehold.co/1x1"))
        self.assertIn(REMOTE, handler)
        self.assertIn("https://placehold.co/1x1", handler)
        # Non-remote: straight to the placeholder.
        self.assertIn("placehold.co", str(img_onerror("data:image/png;base64,x", "https://placehold.co/1x1")))

    def test_template_usage_escapes_ampersands(self):
        html = Template('{% load image_tags %}<img src="{{ u|img:320 }}">').render(Context({"u": REMOTE}))
        self.assertIn("&amp;w=320", html)

    def test_html_imgs_rewrites_only_remote_images(self):
        src_html = (
            '<p>Hi</p><img src="https://example.com/d.png" alt="Block diagram" class="w-full">'
            '<img src="data:image/png;base64,abc">'
        )
        out = html_imgs(src_html)
        self.assertIn("<p>Hi</p>", out)
        self.assertIn('src="https://wsrv.nl/?url=https%3A%2F%2Fexample.com%2Fd.png', out)
        self.assertIn('loading="lazy"', out)
        self.assertIn('alt="Block diagram"', out)
        self.assertIn('class="w-full"', out)
        self.assertIn('<img src="data:image/png;base64,abc">', out)
        self.assertEqual(html_imgs("<p>no images</p>"), "<p>no images</p>")


def _hero_json(response, element_id):
    m = re.search(
        r'<script id="%s" type="application/json">(.*?)</script>' % element_id,
        response.content.decode(),
        re.S,
    )
    return json.loads(m.group(1)) if m else None


class HeroImagesTests(TestCase):
    def setUp(self):
        cache.delete(hero_images.CACHE_KEY)

    def tearDown(self):
        cache.delete(hero_images.CACHE_KEY)

    def test_hero_uses_real_project_photos_and_skips_placeholders(self):
        hw = factories.make_product(
            productname="Smart Pill Reminder",
            mainimgbasetxt="https://example.com/hw-main.jpg",
            gallery="https://example.com/hw-g1.jpg;https://example.com/hw-g2.jpg",
        )
        factories.make_product(
            productname="Placeholder Only",
            mainimgbasetxt="https://example.com/siteimages/promoimg.png",
        )
        for i in range(3):
            factories.make_product(
                category_slug="software",
                productname=f"Ai Tool {i}",
                mainimgbasetxt=f"https://example.com/sw-{i}.jpg",
            )

        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        body = response.content.decode()

        self.assertNotIn("homepageimg/", body)  # static template images replaced
        self.assertNotIn("promoimg.png", body.split('id="domains"')[0])

        sw = response.context["hero_software_slides"]
        hw_slides = response.context["hero_hardware_slides"]
        self.assertEqual(len(sw), 3)
        # 3 hardware photos exist, but MAX_PER_PROJECT caps one project at 2.
        self.assertEqual(len(hw_slides), hero_images.MAX_PER_PROJECT)
        self.assertTrue(all("promoimg" not in s["src"] for s in hw_slides))
        for s in hw_slides:  # each slide links to its project page
            self.assertIn(f"/productinfo/hardware/{hw.prodid}", s["url"])
            self.assertEqual(self.client.get(s["url"], follow=True).status_code, 200)

        # First slide is markup (through the CDN); the rest are compact JSON.
        self.assertIn('src="https://wsrv.nl/?url=https%3A%2F%2Fexample.com%2Fsw-', body)
        self.assertEqual(len(_hero_json(response, "hero-software-slides")), 2)
        self.assertEqual(len(_hero_json(response, "hero-hardware-slides")), 1)
        self.assertIn("hero-rotator.js", body)
        self.assertEqual(body.count('fetchpriority="high"'), 1)

    def test_selection_is_random_per_request(self):
        for i in range(12):
            factories.make_product(
                category_slug="software",
                productname=f"Project {i}",
                mainimgbasetxt=f"https://example.com/p{i}.jpg",
            )
        firsts = {self.client.get("/").context["hero_software_slides"][0]["src"] for _ in range(8)}
        self.assertGreater(len(firsts), 1)

    def test_falls_back_to_static_image_when_pools_empty(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        body = response.content.decode()
        self.assertEqual(response.context["hero_software_slides"], [])
        self.assertIn("SoftwareAi-projects.png", body)
        self.assertIn("IoT-hardware-kits.png", body)
        self.assertNotIn("data-hero-rotator", body)
