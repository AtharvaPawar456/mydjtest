"""Task 20: workshop thumbnails — <slug>.webp used when present, gradient fallback otherwise.
Since Task 27 the files are hosted on GitHub (hmp_assets) and listed in remote_assets.json."""
import io
import json
import re
from pathlib import Path
from unittest import mock

from django.conf import settings
from django.core.management import call_command
from django.test import TestCase

from mainapp.models import Workshop

from mainapp.remote_assets import uploaded  # noqa: E402
ROWS = json.loads((Path(settings.BASE_DIR) / "project-ideas" / "workshop-ideas.json").read_text(encoding="utf-8"))


def _load():
    call_command("load_workshops", stdout=io.StringIO())


def _no_thumbs():
    return frozenset(p for p in uploaded() if not p.startswith(Workshop.THUMB_DIR))


class ThumbFileTests(TestCase):
    def test_every_workshop_has_both_sizes(self):
        for r in ROWS:
            with self.subTest(r["slug"]):
                self.assertIn(f"{Workshop.THUMB_DIR}/{r['slug']}.webp", uploaded())
                self.assertIn(f"{Workshop.THUMB_DIR}/{r['slug']}-640.webp", uploaded())

    def test_no_orphan_files(self):
        slugs = {r["slug"] for r in ROWS}
        for p in uploaded():
            if p.startswith(Workshop.THUMB_DIR + "/"):
                stem = Path(p).stem.removesuffix("-640")
                self.assertIn(stem, slugs, p)


class ThumbRenderTests(TestCase):
    def setUp(self):
        _load()
        self.w = Workshop.objects.get(slug=ROWS[0]["slug"])

    def test_property(self):
        t = self.w.thumb
        self.assertTrue(t["src"].endswith(f"{self.w.slug}.webp"))
        self.assertTrue(t["src_sm"].endswith(f"{self.w.slug}-640.webp"))

    def test_card_detail_og_and_json_ld_use_thumbnail(self):
        html = self.client.get("/workshops/").content.decode()
        self.assertIn(f"{self.w.slug}-640.webp 640w", html)
        html = self.client.get(self.w.get_absolute_url()).content.decode()
        self.assertRegex(html, rf'<img src="[^"]*{self.w.slug}\.webp"')
        self.assertRegex(html, rf'property="og:image" content="https://raw\.githubusercontent\.com/[^"]*{self.w.slug}\.webp"')
        course = [json.loads(b) for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)]
        course = next(b for b in course if b.get("@type") == "Course")
        self.assertTrue(course["image"].endswith(f"{self.w.slug}.webp"))

    def test_images_have_dimensions_to_avoid_layout_shift(self):
        html = self.client.get("/workshops/").content.decode()
        for tag in re.findall(r"<img[^>]+workshops/[^>]+>", html):
            self.assertIn("width=", tag)
            self.assertIn("height=", tag)
            self.assertIn('loading="lazy"', tag)

    def test_manual_image_url_overrides_og(self):
        Workshop.objects.filter(pk=self.w.pk).update(image="https://example.com/x.jpg")
        html = self.client.get(self.w.get_absolute_url()).content.decode()
        self.assertIn('content="https://example.com/x.jpg"', html)

    def test_fallback_when_file_missing(self):
        with mock.patch("mainapp.remote_assets.uploaded", side_effect=_no_thumbs):
            self.assertIsNone(Workshop.objects.get(pk=self.w.pk).thumb)
            html = self.client.get("/workshops/").content.decode()
            self.assertNotIn("img/workshops/", html)
            self.assertIn("h-28", html)  # gradient header
            html = self.client.get(self.w.get_absolute_url()).content.decode()
            self.assertIn("workshop-og.webp", html)


class AudienceLabelTests(TestCase):
    def test_labels(self):
        self.assertEqual(Workshop(audience="college").audience_label, "College")
        self.assertEqual(Workshop(audience="school").audience_label, "School")
        self.assertEqual(Workshop(audience="college,school").audience_label, "College & School")
        self.assertEqual(Workshop(audience="school").audience_icon, "fa-solid fa-school")
        self.assertEqual(Workshop(audience="college,school").audience_icon, "fa-solid fa-graduation-cap")

    def test_both_audience_detail(self):
        _load()
        both = next(r for r in ROWS if len(r["audience"]) > 1)
        w = Workshop.objects.get(slug=both["slug"])
        self.assertContains(self.client.get(w.get_absolute_url()), "College &amp; School workshop")
