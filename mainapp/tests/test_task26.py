"""Task 26: AI thumbnails for the 64 diploma projects."""
import json
import re
from io import StringIO

from django.core.management import call_command
from django.test import TestCase

from mainapp.management.commands.set_project_thumbnails import MAP_FILE, _gallery_with
from mainapp.models import Project_Hardware, Project_Mechanical
from mainapp.product_catalog import CATEGORY_PRODUCT_MODELS
from mainapp.product_media import build_carousel_images, is_ai_image, parse_media_list

BASE = "https://raw.githubusercontent.com/AtharvaPawar456/hmp_assets/refs/heads/main/assets/project_data/"
PLACEHOLDER = "https://raw.githubusercontent.com/AtharvaPawar456/HandMadeProjects/refs/heads/main/siteimages/promoimg.png"


def rows():
    return json.loads(MAP_FILE.read_text(encoding="utf-8"))


class MapFileTests(TestCase):
    def test_64_unique_projects_and_images(self):
        data = rows()
        self.assertEqual(len(data), 64)
        self.assertEqual(len({(r["category"], r["id"]) for r in data}), 64)
        self.assertEqual(len({r["source"] for r in data}), 64)
        self.assertEqual(len({r["url"] for r in data}), 64)

    def test_urls_follow_asset_convention(self):
        for r in rows():
            self.assertIn(r["category"], CATEGORY_PRODUCT_MODELS)
            self.assertTrue(r["url"].startswith(BASE + r["category"] + "/"), r["url"])
            self.assertRegex(r["file"], r"^file_\d+\.jpg$")
            self.assertNotIn(" ", r["url"])


class CommandTests(TestCase):
    def setUp(self):
        self.r_new = next(r for r in rows() if r["category"] == "mechanical")
        self.r_old = next(r for r in rows() if r["category"] == "hardware" and r["id"] == 11)
        Project_Mechanical.objects.create(prodid=self.r_new["id"], productname="M", mainimgbasetxt=PLACEHOLDER)
        self.real = BASE + "hardware/_11_MIT_Transform_Smart_Desk/file_1.jpg"
        Project_Hardware.objects.create(prodid=11, productname="Desk", mainimgbasetxt=self.real,
                                        gallery=BASE + "hardware/_11_MIT_Transform_Smart_Desk/file_2.jpg")

    def run_cmd(self, *args):
        out = StringIO()
        call_command("set_project_thumbnails", *args, stdout=out, stderr=StringIO())
        return out.getvalue()

    def test_sets_thumbnail_keeps_real_photo_and_is_idempotent(self):
        self.assertIn("2 updated", self.run_cmd())
        m = Project_Mechanical.objects.get(pk=self.r_new["id"])
        self.assertEqual(m.mainimgbasetxt, self.r_new["url"])
        self.assertEqual(m.gallery, "*")  # placeholder is not kept
        h = Project_Hardware.objects.get(pk=11)
        self.assertEqual(h.mainimgbasetxt, self.r_old["url"])
        srcs = [i["src"] for i in parse_media_list(h.gallery)]
        self.assertEqual(srcs[0], self.real)
        self.assertEqual(len(srcs), 2)
        self.assertIn("0 updated, 2 already set", self.run_cmd())

    def test_dry_run_writes_nothing(self):
        self.run_cmd("--dry-run")
        self.assertEqual(Project_Hardware.objects.get(pk=11).mainimgbasetxt, self.real)

    def test_gallery_helper_does_not_duplicate(self):
        self.assertEqual(_gallery_with(self.real, self.real), self.real)
        self.assertEqual(_gallery_with("*", "*"), "*")


class IllustrativeNoteTests(TestCase):
    def test_ai_slides_are_flagged(self):
        ai = rows()[0]["url"]
        self.assertTrue(is_ai_image(ai))
        slides = build_carousel_images(ai, parse_media_list(BASE + "x/file_1.jpg"))
        self.assertEqual([s["is_ai"] for s in slides], [True, False])

    def test_product_page_shows_note(self):
        r = next(r for r in rows() if r["category"] == "mechanical")
        p = Project_Mechanical.objects.create(prodid=r["id"], productname="Pipe Cutter", mainimgbasetxt=r["url"])
        html = self.client.get(p.get_absolute_url()).content.decode()
        self.assertEqual(len(re.findall(r"data-ai-note", html)), 1)
        self.assertIn("Illustrative image", html)

    def test_real_photo_has_no_note(self):
        p = Project_Mechanical.objects.create(productname="Real", mainimgbasetxt=BASE + "x/file_1.jpg")
        self.assertNotContains(self.client.get(p.get_absolute_url()), "data-ai-note")
