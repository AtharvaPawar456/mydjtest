"""Task 27: stay inside Render's free 5 GB/month — images from GitHub, CSS/JS cached a year."""
import gzip
import re
from pathlib import Path

from django.conf import settings
from django.test import TestCase, override_settings

from mainapp import remote_assets as ra
from mainapp.storage import VersionedStaticFilesStorage
from mainapp.tests.factories import make_product

# Site-relative /static/ only: an external URL that merely contains "/static/"
# (e.g. ...github.io/HandMadeProjects/static/...) is not served by Render.
LOCAL_MEDIA = re.compile(r'(?<![\w.])/static/[^"\s\']+\.(?:png|jpe?g|webp|gif|ico|svg|avif|pdf)\b', re.I)
PAGES = ["/", "/productlist/", "/productlist/?productcat=electrical", "/college/", "/school/",
         "/workshops/", "/gallery/", "/ourteam/", "/model-craft/", "/offline/"]


def body(resp):
    raw = resp.content
    return (gzip.decompress(raw) if resp.get("Content-Encoding") == "gzip" else raw).decode("utf-8", "ignore")


class NoImagesFromRenderTests(TestCase):
    def setUp(self):
        make_product(category_slug="electrical", prodid=1, productname="Cover Project",
                     mainimgbasetxt="https://raw.githubusercontent.com/AtharvaPawar456/HandMadeProjects/refs/heads/main/siteimages/promoimg.png")

    def test_pages_reference_no_local_images_or_pdfs(self):
        for url in PAGES:
            with self.subTest(url):
                html = body(self.client.get(url, follow=True))
                self.assertEqual(LOCAL_MEDIA.findall(html), [])

    def test_cover_cards_are_resized_through_wsrv(self):
        html = body(self.client.get("/productlist/?productcat=electrical"))
        self.assertRegex(html, r"wsrv\.nl/\?url=https%3A%2F%2Fraw\.githubusercontent\.com%2F[^\"]*covers%2Felectrical%2F1\.webp")


class ManifestTests(TestCase):
    def test_manifest_lists_site_images(self):
        paths = ra.uploaded()
        for prefix in ("mainapp/covers/", "mainapp/img/workshops/", "mainapp/brochures/"):
            self.assertTrue(any(p.startswith(prefix) for p in paths), prefix)
        self.assertIn("mainapp/img/logo-96.webp", paths)

    def test_local_static_has_no_moved_files(self):
        static = Path(settings.BASE_DIR) / "mainapp" / "static"
        for top in ra.REMOTE_DIRS:
            self.assertFalse(any((static / top).rglob("*.*")), top)

    def test_every_listed_file_exists_in_checkout(self):
        site = ra.site_dir()
        if not site.is_dir():
            self.skipTest("hmp_assets checkout not available")
        missing = [p for p in ra.uploaded() if not (site / p).is_file()]
        self.assertEqual(missing, [])

    def test_remote_url_and_fallback(self):
        self.assertTrue(ra.remote_url("mainapp/img/logo-96.webp").startswith(ra.REMOTE_BASE))
        self.assertIsNone(ra.remote_url("mainapp/img/not-there.png"))
        self.assertEqual(ra.site_image("mainapp/css/site.css").split("?")[0], "/static/mainapp/css/site.css")


class LongCacheTests(TestCase):
    def test_versioned_urls(self):
        s = VersionedStaticFilesStorage()
        self.assertRegex(s.url("mainapp/css/site.css"), r"site\.css\?v=[0-9a-f]{12}$")
        self.assertRegex(s.url("mainapp/js/gallery.js"), r"gallery\.js\?v=[0-9a-f]{12}$")
        self.assertNotIn("?", s.url("mainapp/fonts/inter-latin-var.woff2"))

    def test_cache_header_function(self):
        from handmadeprojects.settings import static_cache_headers
        for url in ("/static/mainapp/css/site.css", "/static/mainapp/js/x.js", "/static/mainapp/fonts/fa/a.woff2"):
            headers = {}
            static_cache_headers(headers, "", url)
            with self.subTest(url):
                self.assertEqual(headers.get("Cache-Control"), "public, max-age=31536000, immutable")
        headers = {}
        static_cache_headers(headers, "", "/static/mainapp/i18n/labels.json")
        self.assertNotIn("Cache-Control", headers)

    def test_css_and_js_links_are_all_versioned(self):
        html = body(self.client.get("/"))
        refs = re.findall(r'(?:href|src)="(/static/[^"]+\.(?:css|js)(?:\?[^"]*)?)"', html)
        self.assertTrue(refs)
        for ref in refs:
            self.assertRegex(ref, r"\?v=[0-9a-f]{12}$")

    @override_settings(DEBUG=False)
    def test_static_css_served_gzipped_with_year_cache(self):
        url = VersionedStaticFilesStorage().url("mainapp/css/site.css")
        resp = self.client.get(url, HTTP_ACCEPT_ENCODING="gzip")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp["Cache-Control"], "public, max-age=31536000, immutable")
        self.assertEqual(resp.get("Content-Encoding"), "gzip")
