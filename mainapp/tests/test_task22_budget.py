"""Task 22: page-weight budget (PF-05) and sitemap coverage of the new pages (H6)."""
import gzip
import re
from io import StringIO

from django.contrib.staticfiles import finders
from django.core.cache import cache
from django.core.management import call_command
from django.test import TestCase

from mainapp.models import Collection

from .factories import make_product

# Budgets have headroom over the measured values (Dec 2026: HTML ~21-26 KB gz,
# local CSS+JS ~20-25 KB gz). A failure means a page grew a lot: check before raising.
HTML_GZ_BUDGET = 40 * 1024
ASSETS_GZ_BUDGET = 50 * 1024
ALLOWED_EXTERNAL = {"https://analytics.ahrefs.com/analytics.js"}

ASSET_RE = re.compile(r'(?:href|src)="/static/([^"?]+\.(?:css|js))')
EXTERNAL_RE = re.compile(r'<(?:script|link)\b[^>]*\b(?:src|href)="(https?://[^"]+\.(?:css|js)[^"]*)"')
HEAD_SCRIPT_RE = re.compile(r"<script\b[^>]*\bsrc=[^>]*>")


class PageWeightBudgetTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.product = make_product()

    def setUp(self):
        cache.clear()

    def pages(self):
        return ["/", "/productlist/", "/model-craft/", self.product.get_absolute_url()]

    def test_html_and_assets_within_budget(self):
        for url in self.pages():
            with self.subTest(url=url):
                resp = self.client.get(url)
                self.assertEqual(resp.status_code, 200)
                html = resp.content
                self.assertLessEqual(len(gzip.compress(html)), HTML_GZ_BUDGET)
                total = 0
                for asset in set(ASSET_RE.findall(html.decode())):
                    path = finders.find(asset)
                    self.assertIsNotNone(path, f"missing static asset {asset}")
                    with open(path, "rb") as fh:
                        total += len(gzip.compress(fh.read()))
                self.assertLessEqual(total, ASSETS_GZ_BUDGET)

    def test_no_unexpected_third_party_css_or_js(self):
        for url in self.pages():
            with self.subTest(url=url):
                html = self.client.get(url).content.decode()
                external = set(EXTERNAL_RE.findall(html)) - ALLOWED_EXTERNAL
                self.assertEqual(external, set())

    def test_head_scripts_do_not_block_rendering(self):
        for url in self.pages():
            with self.subTest(url=url):
                head = self.client.get(url).content.decode().split("</head>")[0]
                for tag in HEAD_SCRIPT_RE.findall(head):
                    self.assertRegex(tag, r"\b(defer|async)\b|type=\"module\"", tag)


class SitemapTask22Tests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("load_content", stdout=StringIO())
        Collection.objects.create(slug="arduino-picks", title="Arduino picks", kind="curated")
        Collection.objects.create(slug="titles-2026", title="Titles 2026", kind="year")

    def setUp(self):
        cache.clear()

    def locs(self):
        xml = self.client.get("/sitemap.xml").content.decode()
        return {re.sub(r"^https?://[^/]+", "", loc) for loc in re.findall(r"<loc>(.*?)</loc>", xml)}

    def test_new_pages_listed(self):
        locs = self.locs()
        for path in ("/project-titles-2026-27/", "/science-exhibition-guide/", "/for-teachers/",
                     "/tools/", "/tools/resistor-colour-code/", "/project-report-templates/",
                     "/challenges/", "/policies/", "/guides/", "/glossary/", "/learning-paths/",
                     "/collections/"):
            self.assertIn(path, locs)
        self.assertIn("/collections/arduino-picks/", locs)

    def test_noindex_and_redirecting_pages_left_out(self):
        locs = self.locs()
        for path in ("/compare/", "/shortlist/", "/offline/"):
            self.assertNotIn(path, locs)
        self.assertFalse(any(loc.startswith("/poster/") for loc in locs))
        for year in Collection.objects.filter(kind="year"):
            self.assertNotIn(year.get_absolute_url(), locs)

    def test_every_listed_task22_page_returns_200(self):
        prefixes = ("/guides/", "/glossary/", "/learning-paths/", "/tools/", "/collections/",
                    "/project-titles-2026-27/", "/science-exhibition-guide/", "/for-teachers/",
                    "/project-report-templates/", "/challenges/", "/policies/")
        for loc in sorted(self.locs()):
            if loc.startswith(prefixes):
                with self.subTest(loc=loc):
                    self.assertEqual(self.client.get(loc).status_code, 200)


class IconFontTests(TestCase):
    """The self-hosted Font Awesome subset must point at real woff2 files."""

    def test_font_face_urls_resolve_to_existing_files(self):
        import posixpath

        css_path = finders.find("mainapp/css/fa-subset.css")
        self.assertIsNotNone(css_path)
        with open(css_path, encoding="utf-8") as fh:
            css = fh.read()
        urls = re.findall(r"@font-face\{[^}]*?src:url\(([^)]+)\)", css)
        self.assertEqual(len(urls), 3)
        for url in urls:
            # ?v=<content hash> so the year-long font cache is safe (Task 27).
            self.assertRegex(url, r"\.woff2\?v=[0-9a-f]{10}$")
            url = url.split("?", 1)[0]
            asset = posixpath.normpath(posixpath.join("mainapp/css", url))
            self.assertIsNotNone(finders.find(asset), f"missing font {asset}")
