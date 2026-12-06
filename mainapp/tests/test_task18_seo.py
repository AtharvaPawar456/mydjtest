"""Task 18: titles, descriptions, verification/GA4 tags, live stats, section hiding."""
import re
from html import unescape
from urllib.parse import urlsplit

from django.core.cache import cache
from django.test import TestCase, override_settings

from mainapp.models import AccessoriesProd, AicontentProd, EarnTask, YTvideos
from mainapp.seo_text import fix_acronyms, seo_description, seo_title, smart_case
from mainapp.site_stats import live_stats, nice_floor, section_has_content

from .factories import (
    make_accessory,
    make_aicontent,
    make_earn_task,
    make_intern,
    make_product,
    make_shop,
    make_video,
)

TITLE_RE = re.compile(r"<title>(.*?)</title>", re.S)
DESC_RE = re.compile(r'<meta name="description" content="(.*?)"', re.S)
ROBOTS_RE = re.compile(r'<meta name="robots" content="(.*?)"', re.S)


def head_bits(html):
    title = unescape(TITLE_RE.search(html).group(1)).strip()
    desc_m = DESC_RE.search(html)
    desc = unescape(desc_m.group(1)).strip() if desc_m else ""
    robots_m = ROBOTS_RE.search(html)
    return title, desc, (robots_m.group(1) if robots_m else "")


class TextHelperTests(TestCase):
    def test_smart_case_keeps_acronyms_and_small_words(self):
        self.assertEqual(smart_case("lemon battery lighting an led"), "Lemon Battery Lighting an LED")
        self.assertEqual(smart_case("IOT BASED SMART HOME USING ESP32"), "IoT Based Smart Home Using ESP32")
        self.assertEqual(smart_case("iot-based mppt charger"), "IoT-Based MPPT Charger")
        self.assertEqual(fix_acronyms("Smart pcb with gps"), "Smart PCB with GPS")

    def test_seo_title_limits_and_brand(self):
        self.assertEqual(seo_title("About Us | HandMadeProjects"), "About Us | HandMadeProjects")
        long = seo_title("A Very Long Project Name That Goes On And On About Many Things | Guide | HandMadeProjects")
        self.assertLessEqual(len(long), 60)
        self.assertFalse(long.endswith(" "))
        self.assertEqual(seo_title("Science Projects | HandMadeProjects", page=2),
                         "Science Projects – Page 2 | HandMadeProjects")
        self.assertEqual(seo_title("HandMadeProjects"), "HandMadeProjects")

    def test_seo_description_pads_and_trims(self):
        short = seo_description("Tiny.")
        self.assertTrue(120 <= len(short) <= 155, short)
        long = seo_description("word " * 80)
        self.assertLessEqual(len(long), 155)
        self.assertTrue(long.endswith("…"))
        self.assertNotIn("<", seo_description("<p>Hello <b>world</b></p>"))

    def test_filters_escape_for_attributes(self):
        from mainapp.templatetags.seo_tags import seo_desc_filter, seo_title_filter
        self.assertNotIn('"', seo_desc_filter('Watch "x" & learn'))
        self.assertIn("&quot;", seo_title_filter('Say "hi" | HandMadeProjects'))

    def test_nice_floor_never_overstates(self):
        self.assertEqual(nice_floor(7), "7")
        self.assertEqual(nice_floor(199), "190+")
        self.assertEqual(nice_floor(200), "200")
        self.assertEqual(nice_floor(1234), "1,200+")


class LiveStatsAndSectionsTests(TestCase):
    def setUp(self):
        cache.clear()

    def test_live_stats_counts_projects(self):
        make_product(productname="Smart Fan Controller")
        make_product(productname="Lemon Battery", category_slug="science")
        stats = live_stats()
        self.assertEqual(stats["projects"], 2)
        self.assertEqual(stats["categories"], 2)
        self.assertEqual(stats["display"]["projects"], "2")

    def test_home_shows_live_count_not_hardcoded(self):
        make_product(productname="Smart Fan Controller")
        html = self.client.get("/").content.decode()
        self.assertNotIn("250+", html)
        self.assertIn("Project guides", html)

    def test_empty_sections_render_noindex_coming_soon(self):
        for url in ("/accessories/", "/aicontent/", "/youtube-projects/", "/earn-tasks/"):
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 200, url)
            html = resp.content.decode()
            self.assertIn("Coming soon", html, url)
            self.assertIn("noindex, follow", head_bits(html)[2], url)
            self.assertIn('href="/productlist/"', html, url)

    def test_sections_with_content_render_normally_and_hit_sitemap(self):
        make_accessory()
        make_aicontent()
        make_video()
        make_earn_task(estatus="active")
        cache.clear()
        for name in ("accessories", "aicontent", "youtube", "earntasks"):
            self.assertTrue(section_has_content(name), name)
        for url in ("/accessories/", "/aicontent/", "/youtube-projects/", "/earn-tasks/"):
            html = self.client.get(url).content.decode()
            self.assertNotIn("Coming soon", html, url)
        sitemap = self.client.get("/sitemap.xml").content.decode()
        for path in ("/accessories/", "/aicontent/", "/youtube-projects/"):
            self.assertIn(path + "</loc>", sitemap)

    def test_empty_sections_left_out_of_sitemap(self):
        self.assertFalse(AccessoriesProd.objects.exists() or AicontentProd.objects.exists()
                         or YTvideos.objects.exists())
        sitemap = self.client.get("/sitemap.xml").content.decode()
        for path in ("/accessories/", "/aicontent/", "/youtube-projects/"):
            self.assertNotIn(path + "</loc>", sitemap)

    def test_inactive_earn_task_counts_as_empty(self):
        make_earn_task(estatus="inactive")
        self.assertFalse(EarnTask.objects.filter(estatus="active").exists())
        self.assertFalse(section_has_content("earntasks"))


class DashboardTests(TestCase):
    def test_dashboard_noindex_and_not_in_sitemap(self):
        resp = self.client.get("/dashboard/")
        self.assertEqual(resp.status_code, 200)
        title, _, robots = head_bits(resp.content.decode())
        self.assertEqual(title, "Gallery Highlights | HandMadeProjects")
        self.assertIn("noindex", robots)
        self.assertNotIn("/dashboard/", self.client.get("/sitemap.xml").content.decode())


class VerificationTagTests(TestCase):
    def test_nothing_rendered_when_unset(self):
        with self.settings(GOOGLE_SITE_VERIFICATION="", BING_SITE_VERIFICATION="", GA4_MEASUREMENT_ID=""):
            html = self.client.get("/aboutus/").content.decode()
        self.assertNotIn("google-site-verification", html)
        self.assertNotIn("msvalidate.01", html)
        self.assertNotIn("googletagmanager", html)

    @override_settings(GOOGLE_SITE_VERIFICATION="gsc-token-123", BING_SITE_VERIFICATION="bing-456",
                       GA4_MEASUREMENT_ID="G-TEST123")
    def test_tags_rendered_when_set_and_ga4_waits_for_consent(self):
        html = self.client.get("/aboutus/").content.decode()
        self.assertIn('<meta name="google-site-verification" content="gsc-token-123">', html)
        self.assertIn('<meta name="msvalidate.01" content="bing-456">', html)
        self.assertIn("G-TEST123", html)
        self.assertIn("analytics_storage: 'denied'", html)
        self.assertIn("cookieConsentAccepted", html)
        # gtag.js is never in the static markup — it is injected only after consent.
        self.assertNotIn('<script async src="https://www.googletagmanager.com', html)


class SitemapCrawlTests(TestCase):
    """Every sitemap URL: title ≤ 60 chars, titles unique, description 70–160 chars."""

    def setUp(self):
        cache.clear()
        names = [
            ("hardware", "iot based smart irrigation system using esp32 and soil moisture sensor with blynk app"),
            ("hardware", "RFID Attendance System"),
            ("electrical", "solar mppt charge controller for 12v battery with lcd display and data logging"),
            ("software", "AI resume screening tool using nlp"),
            ("science", "lemon battery lighting an led"),
            ("science", "Volcano Model"),
            ("mechanical", "Pedal Powered Water Pump"),
        ]
        for cat, name in names:
            make_product(productname=name, category_slug=cat,
                         highlighttitle=f"Build a {name} step by step.")
        make_shop()
        make_intern()
        make_video()
        make_accessory()
        make_aicontent()
        cache.clear()

    def test_titles_and_descriptions(self):
        sitemap = self.client.get("/sitemap.xml").content.decode()
        locs = re.findall(r"<loc>(.*?)</loc>", sitemap)
        self.assertGreater(len(locs), 15)
        titles, problems = {}, []
        for loc in locs:
            parts = urlsplit(unescape(loc))
            path = parts.path + (f"?{parts.query}" if parts.query else "")
            resp = self.client.get(path, follow=True)
            if resp.status_code != 200:
                problems.append(f"{path}: HTTP {resp.status_code}")
                continue
            title, desc, _ = head_bits(resp.content.decode())
            if len(title) > 60:
                problems.append(f"{path}: title {len(title)} chars: {title}")
            if not 70 <= len(desc) <= 160:
                problems.append(f"{path}: description {len(desc)} chars: {desc}")
            if title in titles:
                problems.append(f"{path}: duplicate title of {titles[title]}: {title}")
            titles.setdefault(title, path)
        self.assertEqual(problems, [], "\n".join(problems))

    def test_paginated_listing_gets_page_suffix(self):
        html = self.client.get("/productlist/?productcat=science&page=2").content.decode()
        title, _, _ = head_bits(html)
        self.assertIn("Page 2", title)


class DemoteStoredH1Tests(TestCase):
    def test_stored_h1_becomes_h2(self):
        from mainapp.templatetags.seo_tags import demote_h1
        out = demote_h1('<h1 class="x">Tech</h1><p>a</p><H1>B</H1>')
        self.assertEqual(out, '<h2 class="x">Tech</h2><p>a</p><h2>B</h2>')
        self.assertEqual(demote_h1(""), "")
