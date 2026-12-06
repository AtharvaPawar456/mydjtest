"""Task 17: Workshops — model, loader, listing/detail pages, SEO, booking, sitemap, nav, teaser."""
import io
import json
import re
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from django.conf import settings
from django.contrib import admin
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from mainapp.models import Project_Software, Workshop, WorkshopProgram
from mainapp.views.workshops import seo_description, seo_title

JSON_FILE = Path(settings.BASE_DIR) / "project-ideas" / "workshop-ideas.json"
ROWS = json.loads(JSON_FILE.read_text(encoding="utf-8"))
FIRST = ROWS[0]  # Task 19: tests don't depend on a particular workshop slug


def load(verbosity_out=None, *args):
    out = verbosity_out or io.StringIO()
    call_command("load_workshops", *args, stdout=out)
    return out.getvalue()


def json_ld_blocks(html):
    """Typed JSON-LD blocks on the page (skips the site-wide @graph block from base.html)."""
    blocks = [json.loads(m) for m in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)]
    return [b for b in blocks if "@type" in b]


class LoaderTests(TestCase):
    def test_dry_run_writes_nothing(self):
        out = load(None, "--dry-run")
        self.assertIn("created", out)
        self.assertEqual(Workshop.objects.count(), 0)

    def test_load_is_idempotent(self):
        n = len(json.loads(JSON_FILE.read_text(encoding="utf-8")))
        load()
        self.assertEqual(Workshop.objects.count(), n)
        out = load()
        self.assertIn(f"0 created, 0 updated, {n} unchanged", out)
        self.assertEqual(WorkshopProgram.objects.count(), 1)

    def test_load_updates_changed_rows(self):
        load()
        w = Workshop.objects.order_by("sort_order").first()
        w.tagline = "edited"
        w.save()
        out = load()
        self.assertIn("1 updated", out)
        w.refresh_from_db()
        self.assertNotEqual(w.tagline, "edited")

    def test_fields_mapped(self):
        load()
        w = Workshop.objects.get(slug=FIRST["slug"])
        self.assertEqual(w.audience_list, FIRST["audience"])
        self.assertEqual((w.batch_min, w.batch_max), (FIRST["batch_size"]["min"], FIRST["batch_size"]["max"]))
        self.assertEqual(w.duration_minutes, FIRST["duration_minutes"])
        self.assertTrue(w.modules and w.faq and w.trainer_notes)

    def test_multi_audience_row(self):
        load()
        both = [r for r in ROWS if len(r["audience"]) > 1]
        self.assertTrue(both)
        w = Workshop.objects.get(slug=both[0]["slug"])
        self.assertEqual(set(w.audience_list), {"college", "school"})

    def test_replace_deletes_stale_rows(self):
        Workshop.objects.create(slug="old-two-day-bootcamp", title="Old", duration_minutes=720)
        out = load(None, "--replace")
        self.assertIn("1 deleted", out)
        self.assertFalse(Workshop.objects.filter(slug="old-two-day-bootcamp").exists())

    def test_duration_label(self):
        self.assertEqual(Workshop(duration_minutes=45).duration_label, "45 min")
        self.assertEqual(Workshop(duration_minutes=60).duration_label, "1 hour")


class ProgramTests(TestCase):
    def test_counter(self):
        p = WorkshopProgram.current()
        self.assertEqual(p.free_sessions_total, 20)
        self.assertEqual(p.free_sessions_left, 20)
        self.assertTrue(p.is_free_open)
        p.free_sessions_used = 25
        p.save()
        self.assertEqual(WorkshopProgram.current().free_sessions_left, 0)
        self.assertFalse(WorkshopProgram.current().is_free_open)
        self.assertEqual(WorkshopProgram.objects.count(), 1)

    def test_admin_registered(self):
        self.assertIn(Workshop, admin.site._registry)
        self.assertIn(WorkshopProgram, admin.site._registry)


class SeoHelperTests(TestCase):
    def setUp(self):
        load()

    def test_titles_within_60_and_no_dangling_words(self):
        for w in Workshop.objects.all():
            t = seo_title(w.title)
            self.assertLessEqual(len(t), 60, t)
            self.assertTrue(t.endswith("| HandMadeProjects"), t)
            head = t.split(" | ")[0].replace(" Workshop", "")
            self.assertNotRegex(head, r"\b(and|with|for|on|in|of|to|the|a)$", t)

    def test_descriptions_120_to_155(self):
        for w in Workshop.objects.all():
            d = seo_description(w)
            self.assertGreaterEqual(len(d), 120, d)
            self.assertLessEqual(len(d), 155, d)


class ListingTests(TestCase):
    def setUp(self):
        load()
        self.url = reverse("workshop_list")

    def test_listing_renders_all_with_counter_and_schema(self):
        r = self.client.get(self.url)
        self.assertEqual(r.status_code, 200)
        html = r.content.decode()
        self.assertEqual(len(r.context["workshops"]), Workshop.objects.count())
        self.assertIn("Free — community initiative", html)
        self.assertIn("20 of 20</strong> free workshop sessions left", html)
        self.assertNotIn("NGO", html)
        self.assertIn("<title>Workshops for Colleges &amp; Schools | HandMadeProjects</title>", html)
        blocks = json_ld_blocks(html)
        page = next(b for b in blocks if b.get("@type") == "CollectionPage")
        self.assertEqual(page["mainEntity"]["numberOfItems"], Workshop.objects.count())
        self.assertIn('rel="canonical"', html)
        self.assertIn("workshop-og.webp", html)

    def test_audience_filter_and_chip_counts(self):
        r = self.client.get(self.url, {"aud": "school"})
        ws = r.context["workshops"]
        self.assertTrue(ws)
        self.assertTrue(all(w.is_school for w in ws))
        chips = {c["slug"]: c for c in r.context["aud_chips"]}
        self.assertTrue(chips["school"]["active"])
        self.assertEqual(chips["school"]["count"], len(ws))
        self.assertEqual(chips[""]["count"], Workshop.objects.count())

    def test_topic_and_length_filters(self):
        r = self.client.get(self.url, {"topic": "iot"})
        self.assertTrue(all("iot" in w.topic_slugs for w in r.context["workshops"]))
        for slug, lo, hi in (("up-to-45", 0, 45), ("50-60", 46, 60)):
            r = self.client.get(self.url, {"length": slug})
            self.assertTrue(r.context["workshops"])
            self.assertTrue(all(lo <= w.duration_minutes <= hi for w in r.context["workshops"]))
            self.assertEqual(len(r.context["active_filters"]), 1)
        chips = self.client.get(self.url).context["length_chips"]
        self.assertEqual(sum(c["count"] for c in chips), Workshop.objects.count())

    def test_invalid_params_ignored(self):
        r = self.client.get(self.url, {"aud": "teachers", "topic": "<x>", "length": "9-day"})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(r.context["workshops"]), Workshop.objects.count())
        self.assertFalse(r.context["active_filters"])

    def test_unpublished_hidden(self):
        slug = ROWS[-1]["slug"]
        Workshop.objects.filter(slug=slug).update(is_published=False)
        r = self.client.get(self.url)
        self.assertNotContains(r, f"/workshops/{slug}/")
        self.assertEqual(self.client.get(f"/workshops/{slug}/").status_code, 404)

    def test_quote_mode_after_free_slots_used(self):
        p = WorkshopProgram.current()
        p.free_sessions_used = p.free_sessions_total
        p.save()
        r = self.client.get(self.url)
        self.assertContains(r, "Request a quote")
        self.assertNotContains(r, "Free — community initiative")


class DetailTests(TestCase):
    def setUp(self):
        load()
        self.w = Workshop.objects.get(slug=FIRST["slug"])
        self.url = self.w.get_absolute_url()

    def test_detail_sections(self):
        r = self.client.get(self.url)
        self.assertEqual(r.status_code, 200)
        html = r.content.decode()
        self.assertIn(f"<title>{seo_title(self.w.title)}</title>", html)
        for text in ("Step by step", f"{self.w.step_count} steps", "Hands-on lab", "What students build", "Students take home",
                     "What students will learn", "Frequently asked questions", "data-mobile-cta",
                     "Free — community initiative"):
            self.assertIn(text, html)
        self.assertIn(self.w.hands_on_lab["title"], html)
        for m in self.w.modules:
            self.assertIn(m["title"], html)

    def test_trainer_notes_never_public(self):
        html = self.client.get(self.url).content.decode()
        for value in self.w.trainer_notes.values():
            items = value if isinstance(value, list) else [value]
            for item in items:
                if isinstance(item, str) and len(item) > 12:
                    self.assertNotIn(item, html)
        self.assertNotIn("trainer", html.lower().replace("trainer notes", ""))

    def test_json_ld_course_faq_breadcrumb(self):
        blocks = json_ld_blocks(self.client.get(self.url).content.decode())
        types = {b["@type"] for b in blocks}
        self.assertEqual(types, {"Course", "FAQPage", "BreadcrumbList"})
        course = next(b for b in blocks if b["@type"] == "Course")
        self.assertEqual(course["provider"]["@type"], "Organization")
        self.assertEqual(course["hasCourseInstance"]["@type"], "CourseInstance")
        self.assertIn(course["hasCourseInstance"]["courseMode"], {"Onsite", "Blended", "Online"})
        self.assertEqual(course["offers"]["price"], 0)
        faq = next(b for b in blocks if b["@type"] == "FAQPage")
        self.assertEqual(len(faq["mainEntity"]), len(self.w.faq))

    def test_whatsapp_cta_prefilled_without_js(self):
        r = self.client.get(self.url)
        booking = r.context["booking"]
        url = urlparse(booking["url"])
        self.assertEqual(url.netloc, "wa.me")
        text = parse_qs(url.query)["text"][0]
        for label in ("Institution:", "City:", "Number of students:", "Preferred month:", self.w.title):
            self.assertIn(label, text)
        html = r.content.decode()
        # No-JS fallback: a GET form to wa.me carrying the full template in a hidden "text" field.
        self.assertRegex(html, r'<form[^>]+action="https://wa\.me/\d+"[^>]+method="get"')
        self.assertIn('name="text"', html)

    def test_follow_on_links_resolve_to_products(self):
        Project_Software.objects.create(productname=self.w.follow_on_projects[0])
        r = self.client.get(self.url)
        self.assertEqual(len(r.context["follow_on"]), 1)
        self.assertContains(r, r.context["follow_on"][0]["url"])

    def test_related_same_audience(self):
        related = self.client.get(self.url).context["related"]
        self.assertTrue(related)
        self.assertTrue(all(set(x.audience_list) & set(self.w.audience_list) and x.pk != self.w.pk
                            for x in related))

    def test_paid_offer_after_free_slots(self):
        p = WorkshopProgram.current()
        p.free_sessions_used = 20
        p.save()
        r = self.client.get(self.url)
        course = next(b for b in json_ld_blocks(r.content.decode()) if b["@type"] == "Course")
        self.assertEqual(course["offers"]["category"], "Paid")
        self.assertContains(r, "Request a quote")

    def test_missing_slug_404(self):
        self.assertEqual(self.client.get("/workshops/does-not-exist/").status_code, 404)


class SiteIntegrationTests(TestCase):
    def setUp(self):
        load()

    def test_sitemap_includes_workshops(self):
        xml = self.client.get("/sitemap.xml").content.decode()
        self.assertIn("/workshops/</loc>", xml)
        for w in Workshop.objects.all():
            self.assertIn(f"{w.get_absolute_url()}</loc>", xml)

    def test_nav_links_and_home_teaser(self):
        html = self.client.get(reverse("welcome")).content.decode()
        self.assertGreaterEqual(html.count('href="/workshops/"'), 3)  # header, mobile, footer (+ mega/teaser)
        self.assertIn("data-workshop-teaser", html)
        self.assertIn("Free for the first 20 institutions", html)
        bento = html.find("data-workshop-teaser")
        self.assertGreater(bento, 0)

    def test_home_teaser_hidden_without_workshops(self):
        Workshop.objects.all().delete()
        html = self.client.get(reverse("welcome")).content.decode()
        self.assertNotIn("data-workshop-teaser", html)


class ShortWorkshopContentTests(TestCase):
    """Task 19: every workshop is one short (40–60 min) step-by-step session."""

    def test_rows_are_short_single_topic_sessions(self):
        self.assertEqual(len(ROWS), 28)
        self.assertEqual(len({r["slug"] for r in ROWS}), len(ROWS))
        for r in ROWS:
            with self.subTest(r["slug"]):
                self.assertTrue(40 <= r["duration_minutes"] <= 60)
                steps = r["modules"]
                self.assertTrue(4 <= len(steps) <= 6)
                self.assertEqual(sum(m["duration_min"] for m in steps), r["duration_minutes"])
                self.assertTrue(all(len(m["topics"]) >= 2 for m in steps))
                self.assertLessEqual(len(r["title"]), 55)
                self.assertEqual(len(r["learning_outcomes"]), 3)
                self.assertEqual(len(r["faq"]), 2)
                self.assertNotIn("format", r)
                self.assertNotIn("duration_hours", r)

    def test_json_ld_time_required_in_minutes(self):
        load()
        w = Workshop.objects.get(slug=FIRST["slug"])
        blocks = json_ld_blocks(self.client.get(w.get_absolute_url()).content.decode())
        course = next(b for b in blocks if b["@type"] == "Course")
        self.assertEqual(course["timeRequired"], f"PT{w.duration_minutes}M")
