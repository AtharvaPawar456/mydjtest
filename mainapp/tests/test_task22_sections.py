"""Task 22 — homepage blocks, audiences, workshops (sessions/events/brochure), internships, accessories, gallery."""
import datetime
import json
import re
from unittest import mock

from django.core.cache import cache
from django.test import TestCase
from django.utils import timezone

from ..audience_content import BRANCH_CONTENT, SCHOOL_BAND_NOTES, SCHOOL_PACKAGES
from ..audience_data import BRANCH_SLUGS
from ..models import (
    Homeimgs, InternOpportunity, SiteSettings, Testimonial, Workshop, WorkshopSession,
)
from .factories import make_accessory, make_product

LD_RE = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)


def ld_blocks(html):
    return [json.loads(m) for m in LD_RE.findall(html)]


def make_workshop(slug="test-ws", **kw):
    defaults = dict(title="Test Workshop", tagline="Learn things", audience="college", duration_minutes=45,
                    modules=[{"title": "Intro", "duration_min": 45, "topics": ["a", "b"]}],
                    learning_outcomes=["Outcome one"], institution_requirements=["Projector"])
    defaults.update(kw)
    return Workshop.objects.update_or_create(slug=slug, defaults=defaults)[0]


def make_session(w=None, days=-10, **kw):
    defaults = dict(workshop=w, institution="ABC College of Engineering", city="Pune",
                    date=timezone.localdate() + datetime.timedelta(days=days))
    defaults.update(kw)
    return WorkshopSession.objects.create(**defaults)


class HomepageBlocksTests(TestCase):
    def setUp(self):
        cache.clear()

    def test_empty_state_hides_admin_blocks(self):
        Workshop.objects.update(featured=False)
        html = self.client.get("/").content.decode()
        for marker in ("data-testimonials", "data-held-at", "data-founder-video", "data-featured-month",
                       "youtube-nocookie"):
            self.assertNotIn(marker, html)
        # Always-on blocks
        self.assertIn("data-intent-tiles", html)
        self.assertIn("data-services-menu", html)
        self.assertIn("data-how-it-works", html)
        for k in ("how.step1", "how.step2", "how.step3", "how.step4"):
            self.assertIn(f'data-i18n="{k}"', html)

    def test_intent_tiles_and_ai_fallback(self):
        r = self.client.get("/")
        tiles = r.context["intent_tiles"]
        self.assertEqual(len(tiles), 6)
        urls = [t["url"] for t in tiles]
        self.assertIn("/productlist/?aud=college&scale=major", urls)
        self.assertIn("/productlist/?aud=college&scale=mini", urls)
        self.assertIn("/internship/opportunities/", urls)
        self.assertIn("/allshops/", urls)  # no AI content rows
        self.assertNotIn("/aicontent/", urls)

    def test_services_use_only_true_prices(self):
        r = self.client.get("/")
        prices = {c["price"] for c in r.context["service_cards"]}
        self.assertTrue(prices <= {"Free", "Quote"})
        html = r.content.decode()
        self.assertIn('data-wa-hi="https://wa.me/', html)

    def test_filled_state_shows_blocks(self):
        Testimonial.objects.create(name="Riya", role="BE EXTC student", institution="XYZ College",
                                   quote="The guide helped me finish on time.")
        Testimonial.objects.create(name="Hidden", quote="Not published", is_published=False)
        w = make_workshop(featured=True)
        make_session(w, institution="Named College")
        make_session(w, institution="Secret School", show_institution=False)
        make_product(productname="Featured Bot", featured=True)
        s = SiteSettings.current()
        s.founder_video_url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
        s.save()
        html = self.client.get("/").content.decode()
        self.assertIn("data-testimonials", html)
        self.assertIn("The guide helped me finish on time.", html)
        self.assertNotIn("Not published", html)
        self.assertIn("data-held-at", html)
        self.assertIn("Named College", html)
        self.assertNotIn("Secret School", html)
        self.assertIn("data-founder-video", html)
        self.assertIn("youtube-nocookie.com/embed/dQw4w9WgXcQ", html)
        self.assertNotIn("<iframe", html)  # facade: iframe only after click
        self.assertIn("data-featured-month", html)
        self.assertIn("Featured Bot", html)
        self.assertIn("Test Workshop", html)

    def test_featured_max_six(self):
        for i in range(8):
            make_product(productname=f"Feat {i}", featured=True)
        r = self.client.get("/")
        self.assertEqual(len(r.context["featured_items"]), 6)


class WorkshopSessionTests(TestCase):
    def setUp(self):
        self.w = make_workshop()

    def test_no_sessions_no_blocks_no_event(self):
        html = self.client.get(self.w.get_absolute_url()).content.decode()
        self.assertNotIn("data-recent-sessions", html)
        self.assertNotIn("data-upcoming-sessions", html)
        self.assertFalse(any(b.get("@type") == "Event" for b in ld_blocks(html)))
        self.assertNotIn("data-recent-sessions", self.client.get("/workshops/").content.decode())

    def test_recent_sessions_shown(self):
        make_session(self.w, photos="https://example.com/s1.jpg; https://example.com/s2.jpg", attendees=40)
        make_session(self.w, institution="Unnamed Inst", show_institution=False, city="Nashik")
        html = self.client.get(self.w.get_absolute_url()).content.decode()
        self.assertIn("data-recent-sessions", html)
        self.assertIn("ABC College of Engineering", html)
        self.assertIn("40 students", html)
        self.assertNotIn("Unnamed Inst", html)
        self.assertIn("Nashik", html)
        self.assertIn("data-recent-sessions", self.client.get("/workshops/").content.decode())

    def test_event_jsonld_only_when_eligible(self):
        make_session(self.w, days=20, is_public=False, booking_url="https://example.com/book",
                     venue_address="Main road")
        html = self.client.get(self.w.get_absolute_url()).content.decode()
        self.assertFalse(any(b.get("@type") == "Event" for b in ld_blocks(html)))

        make_session(self.w, days=15, is_public=True, booking_url="https://example.com/book?a=1&b=2",
                     venue_address="Main road, Pune", start_time=datetime.time(10, 30))
        html = self.client.get(self.w.get_absolute_url()).content.decode()
        events = [b for b in ld_blocks(html) if b.get("@type") == "Event"]
        self.assertEqual(len(events), 1)
        ev = events[0]
        self.assertTrue(ev["startDate"].endswith("T10:30:00+05:30"))
        self.assertEqual(ev["eventAttendanceMode"], "https://schema.org/OfflineEventAttendanceMode")
        self.assertEqual(ev["location"]["@type"], "Place")
        self.assertEqual(ev["location"]["address"]["streetAddress"], "Main road, Pune")
        self.assertEqual(ev["offers"]["url"], "https://example.com/book?a=1&b=2")
        self.assertEqual(ev["organizer"]["name"], "HandMadeProjects")
        self.assertIn("data-upcoming-sessions", html)

    def test_past_public_session_is_not_an_event(self):
        make_session(self.w, days=-3, is_public=True, booking_url="https://example.com/b", venue_address="X")
        html = self.client.get(self.w.get_absolute_url()).content.decode()
        self.assertFalse(any(b.get("@type") == "Event" for b in ld_blocks(html)))

    def test_workshop_cta_uses_enquiry_workshop_kind(self):
        html = self.client.get(self.w.get_absolute_url()).content.decode()
        self.assertIn("data-wa-mr=", html)
        self.assertIn("book%20this%20workshop", html)


class BrochureTests(TestCase):
    def setUp(self):
        self.w = make_workshop(slug="brochure-ws", title="Brochure Workshop")

    def test_brochure_page(self):
        r = self.client.get("/workshops/brochure-ws/brochure/")
        self.assertEqual(r.status_code, 200)
        html = r.content.decode()
        self.assertIn("Brochure Workshop", html)
        self.assertIn("<svg", html)  # QR code
        self.assertIn("@page { size: A4", html)
        self.assertIn("https://www.handmadeprojects.in/workshops/brochure-ws/", html)  # never a local host
        self.assertIn("Projector", html)
        self.assertEqual(self.client.get("/workshops/nope/brochure/").status_code, 404)

    def test_brochure_link_falls_back_to_print_page(self):
        with mock.patch("django.contrib.staticfiles.finders.find", return_value=None):
            r = self.client.get(self.w.get_absolute_url())
        self.assertEqual(r.context["brochure"], {"url": "/workshops/brochure-ws/brochure/", "is_pdf": False})
        self.assertIn("Print brochure (1 page)", r.content.decode())
        self.assertIn('/poster/workshop/brochure-ws/', r.content.decode())

    def test_brochure_link_uses_pdf_when_present(self):
        # Task 27: generated PDFs are hosted on GitHub and listed in remote_assets.json.
        listed = frozenset({f"mainapp/brochures/{self.w.slug}.pdf"})
        with mock.patch("mainapp.remote_assets.uploaded", return_value=listed):
            r = self.client.get(self.w.get_absolute_url())
        self.assertTrue(r.context["brochure"]["is_pdf"])
        self.assertTrue(r.context["brochure"]["url"].endswith(".pdf"))
        self.assertTrue(r.context["brochure"]["url"].startswith("https://raw.githubusercontent.com/"))
        self.assertIn("Download brochure (PDF)", r.content.decode())


class InternshipCardTests(TestCase):
    def test_fields_shown_only_when_set(self):
        InternOpportunity.objects.all().delete()
        InternOpportunity.objects.create(opid=901, title="Paid Role", track="IoT", mode="Remote",
                                         duration="2 months", stipend="Stipend", is_stipend=True,
                                         fee="Free", apply_by=datetime.date(2027, 1, 31), seats=4)
        InternOpportunity.objects.create(opid=902, title="Plain Role", track="IoT", mode="Hybrid",
                                         duration="1 month", stipend="*", is_stipend=False)
        r = self.client.get("/internship/opportunities/")
        ops = {o.opid: o for o in r.context["opportunities"]}
        f1 = {f["label"]: f["value"] for f in ops[901].facts}
        self.assertEqual(f1["Fee"], "Free")
        self.assertEqual(f1["Seats"], "4")
        self.assertEqual(f1["Apply by"], "31 Jan 2027")
        self.assertEqual(f1["Stipend"], "Stipend")
        f2 = {f["label"]: f["value"] for f in ops[902].facts}
        self.assertEqual(f2, {"Duration": "1 month", "Mode": "Hybrid", "Pay": "Unpaid"})
        html = r.content.decode()
        self.assertIn('datetime="2027-01-31"', html)
        self.assertIn("apply%20for%20this%20internship", html)
        jobs = {b["identifier"]["value"]: b for b in ld_blocks(html) if b.get("@type") == "JobPosting"}
        self.assertEqual(jobs["901"]["validThrough"], "2027-01-31T23:59:59+05:30")
        self.assertEqual(jobs["901"]["totalJobOpenings"], 4)
        self.assertNotIn("validThrough", jobs["902"])


class AccessoryTests(TestCase):
    def test_used_in_projects_and_stock_label(self):
        acc = make_accessory(aptitle="ESP32 Board", stock_status="in-stock", ships_in_days=2)
        other = make_accessory(aptitle="Other")
        make_product(productname="Uses It", bom=f"1 | ESP32 | controller | 450 | acc:{acc.apid}")
        make_product(productname="Uses Other", bom=f"1 | X | y | 1 | acc:{other.apid}{acc.apid}")
        r = self.client.get(acc.get_absolute_url())
        html = r.content.decode()
        self.assertEqual([p.productname for p in r.context["used_in"]], ["Uses It"])
        self.assertIn("data-used-in", html)
        self.assertIn("In stock", html)
        self.assertIn("Usually ships in 2 days", html)
        self.assertIn("Order on WhatsApp", html)
        self.assertIn("https://schema.org/InStock", html)

    def test_no_used_in_block_when_unused(self):
        acc = make_accessory(stock_status="out")
        html = self.client.get(acc.get_absolute_url()).content.decode()
        self.assertNotIn("data-used-in", html)
        self.assertIn("Out of stock", html)
        self.assertNotIn("Usually ships", html)


class AudienceContentTests(TestCase):
    def test_branch_content_lengths(self):
        self.assertEqual(set(BRANCH_CONTENT), BRANCH_SLUGS)
        for slug, c in BRANCH_CONTENT.items():
            with self.subTest(slug):
                words = len(c["intro"].split())
                self.assertTrue(150 <= words <= 250, f"{slug}: {words} words")
                self.assertEqual(len(c["faqs"]), 3)

    def test_branch_page_has_intro_and_faq(self):
        make_product(productname="EXTC Bot", branches="extc-ece", audience="college")
        html = self.client.get("/college/extc-ece/").content.decode()
        self.assertIn("data-branch-intro", html)
        self.assertIn("data-branch-faq", html)
        self.assertIn("data-top-projects", html)
        self.assertIn("EXTC Bot", html)
        self.assertTrue(any(b.get("@type") == "BreadcrumbList" for b in ld_blocks(html)))

    def test_college_hub_mini_major(self):
        html = self.client.get("/college/").content.decode()
        self.assertIn("data-scale-split", html)
        self.assertIn("/productlist/?aud=college&amp;scale=mini", html)
        self.assertIn("/productlist/?aud=college&amp;scale=major", html)

    def test_school_band_notes_and_syllabus_tags(self):
        self.assertEqual(set(SCHOOL_BAND_NOTES), {"class-1-4", "class-5-7", "class-8-10", "class-11-12"})
        make_product(productname="Pressure Model", audience="school", levels="class-8-10",
                     curriculum="CBSE Class 8 Science – Force and pressure")
        html = self.client.get("/school/class-8-10/").content.decode()
        self.assertIn("data-band-note", html)
        self.assertIn("Force and pressure", html)
        self.assertIn("data-syllabus-projects", html)
        self.assertIn("CBSE Class 8 Science – Force and pressure", html)
        self.assertIn("data-band-notes", self.client.get("/school/").content.decode())

    def test_school_band_without_tags_hides_syllabus_list(self):
        make_product(productname="Plain Model", audience="school", levels="class-5-7")
        html = self.client.get("/school/class-5-7/").content.decode()
        self.assertNotIn("data-syllabus-projects", html)


class TeacherPagesTests(TestCase):
    def test_for_teachers(self):
        r = self.client.get("/for-teachers/")
        self.assertEqual(r.status_code, 200)
        html = r.content.decode()
        self.assertIn('id="packages"', html)
        for t in SCHOOL_PACKAGES:
            self.assertIn(t["name"], html)
        self.assertGreaterEqual(html.count("Request quote"), 3)
        main = html.split("<main", 1)[-1]
        self.assertNotIn("₹", main)
        self.assertIn('data-wa-hi="https://wa.me/', html)
        self.assertIn("/policies/", html)
        self.assertTrue(any(b.get("@type") == "BreadcrumbList" for b in ld_blocks(html)))

    def test_science_exhibition_guide(self):
        make_product(productname="Volcano Model", audience="school", levels="class-5-7",
                     mainimgbasetxt="https://example.com/v.jpg")
        r = self.client.get("/science-exhibition-guide/")
        self.assertEqual(r.status_code, 200)
        html = r.content.decode()
        for step in ("Pick a topic", "Build", "Make the chart", "Explain to the judges"):
            self.assertIn(step, html)
        self.assertIn("Volcano Model", html)
        self.assertIn("/school/class-8-10/", html)


class GalleryTests(TestCase):
    def setUp(self):
        Homeimgs.objects.create(imgtitle="Slide1", imglink="https://example.com/slide1.png")
        make_product(productname="Real Photo Bot", mainimgbasetxt="https://example.com/real.jpg")
        make_product(productname="Placeholder Bot", mainimgbasetxt="https://example.com/promoimg.png")

    def test_albums_and_captions(self):
        r = self.client.get("/gallery/")
        html = r.content.decode()
        slugs = [c["slug"] for c in r.context["album_chips"]]
        self.assertIn("highlights", slugs)
        self.assertNotIn("sessions", slugs)  # no session photos yet
        # Projects and Workshops albums were removed from the gallery (2026-12-13).
        self.assertNotIn("projects", slugs)
        self.assertNotIn("workshops", slugs)
        self.assertNotIn("Real Photo Bot", html)
        self.assertNotIn("Placeholder Bot", html)
        self.assertIn('alt="HandMadeProjects highlight 1"', html)
        self.assertNotIn(">Slide1<", html)
        self.assertIn("data-gal-dialog", html)
        self.assertEqual(html.count('loading="eager"'), 1)

    def test_server_side_album_filter(self):
        r = self.client.get("/gallery/?album=highlights")
        albums = {it["album"] for it in r.context["gallery_items"]}
        self.assertEqual(albums, {"highlights"})
        self.assertNotIn("Real Photo Bot", r.content.decode())
        # Unknown / empty album falls back to all
        r = self.client.get("/gallery/?album=sessions")
        self.assertEqual(r.context["album"], "")

    def test_sessions_album_with_photos(self):
        w = make_workshop()
        make_session(w, photos="https://example.com/p1.jpg;https://example.com/p2.jpg")
        r = self.client.get("/gallery/?album=sessions")
        self.assertEqual(len(r.context["gallery_items"]), 2)
        self.assertIn("ABC College of Engineering", r.content.decode())
        self.assertIn(w.get_absolute_url(), r.content.decode())
