"""Task 18, item 1: branded covers for placeholder projects + image prompt pack."""
import csv
import io
import re
import tempfile
from pathlib import Path

from django.conf import settings
from django.core.management import CommandError, call_command
from django.test import TestCase

from ..covers import COVER_H, COVER_W, cover_file, smart_title
from ..image_prompts import PROMPT_COLUMNS, build_prompt, suggested_filename
from .factories import make_product

PLACEHOLDER = (
    "https://raw.githubusercontent.com/AtharvaPawar456/HandMadeProjects/"
    "refs/heads/main/siteimages/promoimg.png"
)
REAL = "https://raw.githubusercontent.com/AtharvaPawar456/hmp_assets/refs/heads/main/assets/x/file_1.jpg"
PROMPT_CSV = Path(settings.BASE_DIR) / "project-ideas" / "image-prompts.csv"
COVER_PROD = ("electrical", 1)  # a committed cover file used by the view tests


def _og_image(html):
    m = re.search(r'<meta[^>]+property="og:image"[^>]+content="([^"]*)"', html)
    return m.group(1) if m else None


class CoverFilesTests(TestCase):
    def test_every_placeholder_project_in_the_pack_has_a_cover(self):
        """image-prompts.csv lists every placeholder project; each needs a cover."""
        rows = list(csv.DictReader(open(PROMPT_CSV, encoding="utf-8")))
        self.assertGreater(len(rows), 0)
        missing = [f"{r['category']}/{r['prodid']}" for r in rows
                   if not cover_file(r["category"], r["prodid"]).exists()]
        self.assertEqual(missing, [], f"covers missing: {missing[:10]}")

    def test_covers_are_small_webp_at_cover_size(self):
        from PIL import Image

        # Task 27: covers live in the hmp_assets checkout (served from GitHub).
        from ..remote_assets import site_dir, uploaded

        self.assertTrue(any(p.startswith("mainapp/covers/") for p in uploaded()))
        root = site_dir() / "mainapp/covers"
        if not root.is_dir():
            self.skipTest("hmp_assets checkout not available")
        files = list(root.rglob("*.webp"))
        self.assertGreater(len(files), 0)
        for f in files:
            self.assertLessEqual(f.stat().st_size, 45 * 1024, f)
        with Image.open(files[0]) as im:
            self.assertEqual((im.format, im.size), ("WEBP", (COVER_W, COVER_H)))

    def test_smart_title_keeps_acronyms_and_mixed_case(self):
        self.assertEqual(smart_title("iot based smart LED system"), "IoT Based Smart LED System")
        self.assertEqual(smart_title("ScratchJr story of the day"), "ScratchJr Story of the Day")
        self.assertEqual(smart_title("esp32 mppt controller"), "ESP32 MPPT Controller")


class DisplayImageTests(TestCase):
    def test_real_image_is_used_as_is(self):
        p = make_product(category_slug="hardware", mainimgbasetxt=REAL)
        self.assertFalse(p.is_placeholder_image)
        self.assertEqual(p.display_image, REAL)

    def test_placeholder_with_cover_uses_github_cover(self):
        cat, pid = COVER_PROD
        p = make_product(category_slug=cat, prodid=pid, mainimgbasetxt=PLACEHOLDER)
        self.assertTrue(p.is_placeholder_image)
        self.assertTrue(p.display_image.endswith(f"mainapp/covers/{cat}/{pid}.webp"))
        # Task 27: hosted on GitHub, not served by Render.
        self.assertTrue(p.display_image.startswith("https://raw.githubusercontent.com/"))
        self.assertNotIn("promoimg", p.display_image)

    def test_placeholder_without_cover_falls_back_to_placeholder(self):
        p = make_product(category_slug="hardware", prodid=987654, mainimgbasetxt=PLACEHOLDER)
        self.assertEqual(p.display_image, PLACEHOLDER)


class CoverPagesTests(TestCase):
    def setUp(self):
        cat, pid = COVER_PROD
        self.product = make_product(
            category_slug=cat, prodid=pid, productname="DC Motor Speed Controller",
            mainimgbasetxt=PLACEHOLDER,
        )

    def test_list_page_has_no_placeholder(self):
        html = self.client.get("/productlist/?productcat=electrical").content.decode()
        self.assertIn("mainapp/covers/electrical/1.webp", html)
        self.assertNotIn("promoimg", html)

    def test_search_results_have_no_placeholder(self):
        html = self.client.get("/productlist/?q=motor").content.decode()
        self.assertIn("mainapp/covers/electrical/1.webp", html)
        self.assertNotIn("promoimg", html)

    def test_detail_page_has_no_placeholder_and_absolute_og_image(self):
        resp = self.client.get(self.product.get_absolute_url())
        self.assertEqual(resp.status_code, 200)
        html = resp.content.decode()
        self.assertNotIn("promoimg", html)
        og = _og_image(html)
        self.assertIsNotNone(og)
        self.assertTrue(og.startswith("https://raw.githubusercontent.com/"), og)
        self.assertTrue(og.endswith("mainapp/covers/electrical/1.webp"), og)
        self.assertIn(f'"image": "{og}"', html.replace("\\u002D", "-").replace("\\/", "/"))

    def test_real_image_detail_og_image_unchanged(self):
        p = make_product(category_slug="hardware", mainimgbasetxt=REAL)
        html = self.client.get(p.get_absolute_url()).content.decode()
        self.assertEqual(_og_image(html), REAL)


class PromptPackTests(TestCase):
    def test_prompt_uses_real_components_and_asset_naming(self):
        p = make_product(
            category_slug="hardware", prodid=45, productname="Smart Plant Irrigation System",
            mainimgbasetxt=PLACEHOLDER,
            prodinfo='<h2 class="x">Tech</h2>\n<p class="mt-2">Arduino Nano, Soil Moisture Sensor, DC Pump</p>',
        )
        prompt = build_prompt(p)
        self.assertIn("Smart Plant Irrigation System", prompt)
        self.assertIn("Soil Moisture Sensor", prompt)
        self.assertNotIn("[DEVICE NAME]", prompt)
        self.assertEqual(
            suggested_filename(p),
            "assets/project_data/hardware/_45_Smart_Plant_Irrigation_System/file_1.jpg",
        )

    def test_school_project_gets_adapted_prompt(self):
        p = make_product(
            category_slug="science", productname="Paper Plate Sundial", mainimgbasetxt=PLACEHOLDER,
            prodinfo="<h2>Materials</h2><p>Paper plate, Pencil (sharpened)</p>",
        )
        prompt = build_prompt(p)
        self.assertIn("science-fair", prompt)
        self.assertIn("Paper plate, Pencil", prompt)

    def test_prompt_csv_columns(self):
        with open(PROMPT_CSV, encoding="utf-8") as fh:
            self.assertEqual(tuple(csv.DictReader(fh).fieldnames), PROMPT_COLUMNS)


class AttachProjectImagesTests(TestCase):
    def setUp(self):
        self.p = make_product(category_slug="hardware", mainimgbasetxt=PLACEHOLDER, gallery="*")
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def _csv(self, rows, header=("table", "prodid", "image_url", "gallery_urls")):
        path = Path(self.tmp.name) / "urls.csv"
        with open(path, "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(header)
            w.writerows(rows)
        return str(path)

    def _run(self, path, *args):
        out, err = io.StringIO(), io.StringIO()
        call_command("attach_project_images", path, *args, stdout=out, stderr=err)
        return out.getvalue(), err.getvalue()

    def test_dry_run_writes_nothing(self):
        path = self._csv([["Project_Hardware", self.p.pk, REAL, ""]])
        out, _ = self._run(path, "--dry-run")
        self.assertIn("would update", out)
        self.p.refresh_from_db()
        self.assertEqual(self.p.mainimgbasetxt, PLACEHOLDER)
        self.assertEqual(self.p.gallery, "*")

    def test_real_run_updates_row_and_is_idempotent(self):
        extra = "https://example.com/side.jpg"
        path = self._csv([["hardware", self.p.pk, REAL, extra]])
        self._run(path)
        self.p.refresh_from_db()
        self.assertEqual(self.p.mainimgbasetxt, REAL)
        self.assertEqual(self.p.gallery, f"{REAL};{extra}")
        self.assertFalse(self.p.is_placeholder_image)

        out, _ = self._run(path)
        self.assertIn("0 updated, 1 already current", out)
        self.p.refresh_from_db()
        self.assertEqual(self.p.gallery, f"{REAL};{extra}")

    def test_appends_to_existing_gallery(self):
        self.p.gallery = "https://example.com/old.jpg"
        self.p.save()
        self._run(self._csv([["hardware", self.p.pk, REAL, ""]]))
        self.p.refresh_from_db()
        self.assertEqual(self.p.gallery, f"https://example.com/old.jpg;{REAL}")

    def test_non_https_urls_are_rejected(self):
        for bad in ("http://example.com/a.jpg", "ftp://example.com/a.jpg",
                    "javascript:alert(1)", "/static/a.jpg"):
            with self.subTest(bad=bad):
                with self.assertRaises(CommandError):
                    self._run(self._csv([["hardware", self.p.pk, bad, ""]]))
                self.p.refresh_from_db()
                self.assertEqual(self.p.mainimgbasetxt, PLACEHOLDER)

    def test_bad_gallery_url_rejects_whole_row(self):
        with self.assertRaises(CommandError):
            self._run(self._csv([["hardware", self.p.pk, REAL, "http://insecure/x.jpg"]]))
        self.p.refresh_from_db()
        self.assertEqual(self.p.mainimgbasetxt, PLACEHOLDER)

    def test_blank_image_url_rows_are_skipped(self):
        out, _ = self._run(self._csv([["hardware", self.p.pk, "", ""]]))
        self.assertIn("1 without image_url", out)

    def test_missing_columns_error(self):
        with self.assertRaises(CommandError):
            self._run(self._csv([["hardware", self.p.pk]], header=("table", "prodid")))
