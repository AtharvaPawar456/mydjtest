"""Task 22 content pages: guides, glossary, learning paths, calculators, templates,
challenges, policies, llms.txt, load_content and default_viva."""
import json
import re
from io import StringIO

from django.core.cache import cache
from django.core.management import call_command
from django.test import TestCase
from django.urls import resolve

from mainapp.content_defaults import default_viva
from mainapp.models import GlossaryTerm, Guide, LearningPath, SiteSettings
from mainapp.views.content import (
    battery_life,
    format_ohms,
    led_resistor,
    next_e12,
    reading_minutes,
    resistor_value,
    voltage_divider,
)

from .factories import make_product

LD_RE = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)


def json_ld(html):
    return [json.loads(block) for block in LD_RE.findall(html)]


def ld_types(html):
    return {b.get("@type") for b in json_ld(html)}


class LoadedContentMixin:
    @classmethod
    def setUpTestData(cls):
        call_command("load_content", stdout=StringIO())


class LoadContentTests(TestCase):
    def test_counts_and_idempotent(self):
        out = StringIO()
        call_command("load_content", stdout=out)
        counts = (Guide.objects.count(), GlossaryTerm.objects.count(), LearningPath.objects.count())
        self.assertEqual(counts[0], 3)
        self.assertGreaterEqual(counts[1], 40)
        self.assertEqual(counts[2], 3)
        call_command("load_content", stdout=out)
        self.assertEqual(counts, (Guide.objects.count(), GlossaryTerm.objects.count(), LearningPath.objects.count()))
        self.assertIn("(0 new)", out.getvalue().splitlines()[-1])

    def test_admin_rows_left_alone(self):
        GlossaryTerm.objects.create(term="Zener diode", slug="zener-diode", short="A diode used as a voltage reference.")
        call_command("load_content", "--only", "glossary", stdout=StringIO())
        self.assertTrue(GlossaryTerm.objects.filter(slug="zener-diode").exists())

    def test_guides_are_600_to_900_words(self):
        call_command("load_content", "--only", "guides", stdout=StringIO())
        for g in Guide.objects.all():
            words = len(re.sub(r"<[^>]+>", " ", g.body).split())
            self.assertTrue(600 <= words <= 900, f"{g.slug}: {words} words")
            self.assertEqual(g.reading_minutes, reading_minutes(g.body))

    def test_learning_path_steps_point_to_resolvable_urls(self):
        call_command("load_content", "--only", "paths", stdout=StringIO())
        for path in LearningPath.objects.all():
            self.assertGreaterEqual(len(path.step_list), 8)
            for step in path.step_list:
                self.assertTrue(step["url"].startswith("/"), step)
                resolve(step["url"].split("#")[0])  # raises Resolver404 if not a real route


class PagesTests(LoadedContentMixin, TestCase):
    PAGES = [
        "/guides/", "/glossary/", "/learning-paths/", "/tools/", "/project-report-templates/",
        "/challenges/", "/policies/", "/tools/resistor-colour-code/", "/tools/led-resistor/",
        "/tools/voltage-divider/", "/tools/battery-life/",
    ]

    def test_every_page_returns_200_and_json_ld_parses(self):
        pages = self.PAGES + [g.get_absolute_url() for g in Guide.objects.all()]
        pages += [p.get_absolute_url() for p in LearningPath.objects.all()]
        for url in pages:
            with self.subTest(url=url):
                r = self.client.get(url)
                self.assertEqual(r.status_code, 200)
                html = r.content.decode()
                blocks = json_ld(html)  # every block must be valid JSON
                self.assertIn("BreadcrumbList", {b.get("@type") for b in blocks})

    def test_unknown_slugs_404(self):
        for url in ("/guides/nope/", "/learning-paths/nope/", "/tools/nope/"):
            self.assertEqual(self.client.get(url).status_code, 404)

    def test_guide_article_schema_and_page_parts(self):
        g = Guide.objects.get(slug="how-to-choose-a-final-year-engineering-project")
        html = self.client.get(g.get_absolute_url()).content.decode()
        article = next(b for b in json_ld(html) if b.get("@type") == "Article")
        self.assertEqual(article["headline"], g.title)
        self.assertIn("dateModified", article)
        self.assertIn("min read", html)
        self.assertIn("Related guides", html)
        self.assertIn("wa.me/", html)
        for link in ("/productlist/", "/collections/", "/project-report-templates/", "/glossary/"):
            self.assertIn(f'href="{link}"', html)

    def test_viva_guide_links_to_viva_questions(self):
        html = self.client.get("/guides/how-to-prepare-for-your-project-viva/").content.decode()
        self.assertIn('id="viva-questions"', html)

    def test_glossary_anchors_letters_and_defined_terms(self):
        html = self.client.get("/glossary/").content.decode()
        termset = next(b for b in json_ld(html) if b.get("@type") == "DefinedTermSet")
        self.assertGreaterEqual(len(termset["hasDefinedTerm"]), 40)
        for slug in ("gpio", "pwm", "mqtt", "rag", "ohms-law"):
            self.assertIn(f'id="{slug}"', html)
        self.assertIn('href="#letter-G"', html)

    def test_report_templates_offer_small_downloads(self):
        html = self.client.get("/project-report-templates/").content.decode()
        for name in ("project-report-template.docx", "project-presentation-template.pptx"):
            self.assertIn(name, html)
        sizes = [int(s) for s in re.findall(r"Download \((\d+) KB\)", html)]
        self.assertEqual(len(sizes), 2)
        self.assertTrue(all(0 < s < 100 for s in sizes))

    def test_challenges_has_whatsapp_submission_and_no_winners(self):
        html = self.client.get("/challenges/").content.decode()
        self.assertIn("wa.me/", html)
        self.assertIn("under ₹500", html)
        self.assertNotIn("Past winners", html)

    def test_calculator_pages_load_their_script(self):
        html = self.client.get("/tools/led-resistor/").content.decode()
        self.assertIn("calc-led-resistor.js", html)
        self.assertNotIn("calc-led-resistor.js", self.client.get("/glossary/").content.decode())


class PolicyTests(TestCase):
    def test_policy_shows_site_settings_values_and_anchors(self):
        s = SiteSettings.current()
        s.delivery_time = "9–11 working days"
        s.support_days = 45
        s.workshop_reschedule = "A booked workshop can be rescheduled twice."
        s.save()
        html = self.client.get("/policies/").content.decode()
        for text in ("9–11 working days", "45 days of WhatsApp support", "rescheduled twice", s.refund_policy):
            self.assertIn(text, html)
        for anchor in ("refunds", "delivery", "support", "workshops", "payment", "integrity"):
            self.assertIn(f'id="{anchor}"', html)

    def test_defaults_match_decided_policy(self):
        html = self.client.get("/policies/").content.decode()
        self.assertIn("No refunds", html)
        self.assertIn("5–7 working days", html)
        self.assertIn("30 days of WhatsApp support", html)

    def test_privacy_and_terms_link_to_policies(self):
        for url in ("/privacy-policy/", "/terms-of-service/"):
            self.assertIn('href="/policies/"', self.client.get(url).content.decode())


class CalculatorMathTests(TestCase):
    def test_resistor_four_band(self):
        r = resistor_value(["yellow", "violet", "red", "gold"])
        self.assertEqual(r["ohms"], 4700)
        self.assertEqual(r["label"], "4.7 kΩ")
        self.assertEqual(r["tolerance"], 5)
        self.assertEqual(r["min_label"], "4.465 kΩ")

    def test_resistor_five_band_and_fractional_multipliers(self):
        self.assertEqual(resistor_value(["brown", "black", "black", "red", "brown"])["label"], "10 kΩ")
        self.assertEqual(resistor_value(["yellow", "violet", "gold", "gold"])["label"], "4.7 Ω")
        self.assertEqual(resistor_value(["brown", "black", "silver", "silver"])["label"], "0.1 Ω")
        self.assertEqual(resistor_value(["brown", "black", "green", "gold"])["label"], "1 MΩ")

    def test_resistor_rejects_bad_input(self):
        with self.assertRaises(ValueError):
            resistor_value(["red", "red", "gold"])
        with self.assertRaises(ValueError):
            resistor_value(["pink", "red", "red", "gold"])

    def test_format_and_e12(self):
        self.assertEqual(format_ohms(220), "220 Ω")
        self.assertEqual(format_ohms(2.2e6), "2.2 MΩ")
        self.assertEqual(next_e12(200), 220)
        self.assertEqual(next_e12(330), 330)
        self.assertEqual(next_e12(4.8), 5.6)

    def test_led_resistor(self):
        r = led_resistor(5, 2, 15)
        self.assertAlmostEqual(r["ohms"], 200)
        self.assertEqual(r["standard"], 220)
        self.assertAlmostEqual(r["actual_ma"], 13.64, places=2)
        self.assertEqual(r["rating"], "1/8 W")
        self.assertAlmostEqual(led_resistor(12, 3, 20, count=3)["ohms"], 150)
        with self.assertRaises(ValueError):
            led_resistor(3, 2, 20, count=2)

    def test_voltage_divider(self):
        r = voltage_divider(12, 30, 10)
        self.assertAlmostEqual(r["vout"], 3)
        self.assertAlmostEqual(r["ma"], 0.3)
        self.assertAlmostEqual(r["ratio"], 0.25)
        with self.assertRaises(ValueError):
            voltage_divider(5, 0, 10)

    def test_battery_life(self):
        r = battery_life(2000, 100, 80)
        self.assertEqual(r["hours"], 16)
        self.assertEqual((r["days"], r["rem_hours"]), (0, 16))
        r = battery_life(10000, 50, 100)
        self.assertEqual((r["hours"], r["days"], r["rem_hours"]), (200, 8, 8))
        with self.assertRaises(ValueError):
            battery_life(2000, 0)


class CalculatorNoJsTests(TestCase):
    """GET params are computed server-side so the forms work without JavaScript."""

    def get(self, url):
        return self.client.get(url).content.decode()

    def test_resistor_get(self):
        html = self.get("/tools/resistor-colour-code/?bands=5&d1=brown&d2=black&d3=black&m=red&t=brown")
        self.assertIn('<output id="out-value" form="calc-form">10 kΩ</output>', html)
        self.assertIn('<output id="out-tol">1</output>', html)

    def test_led_get_and_errors(self):
        html = self.get("/tools/led-resistor/?vs=9&vf=2&ma=20&n=2")
        self.assertIn('<output id="out-r">250 Ω</output>', html)
        self.assertIn('<output id="out-std">270 Ω</output>', html)
        html = self.get("/tools/led-resistor/?vs=3&vf=2&ma=20&n=2")
        self.assertIn("must be higher than the total LED forward voltage", html)
        self.assertIn('<div id="out-ok" hidden>', html)
        html = self.get("/tools/led-resistor/?vs=abc")
        self.assertIn("is not a number", html)

    def test_divider_and_battery_get(self):
        self.assertIn('<output id="out-vout">2.5</output>', self.get("/tools/voltage-divider/?vin=5&r1=10&r2=10"))
        self.assertIn('<output id="out-hours">25</output>', self.get("/tools/battery-life/?cap=2500&load=100&usable=100"))

    def test_defaults_show_worked_example(self):
        self.assertIn("4.7 kΩ", self.get("/tools/resistor-colour-code/"))
        self.assertIn('<output id="out-vout">3</output>', self.get("/tools/voltage-divider/"))


class DefaultVivaTests(TestCase):
    def qs(self, product):
        items = default_viva(product)
        self.assertTrue(8 <= len(items) <= 10, len(items))
        self.assertTrue(all(i["q"] and i["a"] for i in items))
        return " ".join(i["q"] for i in items)

    def test_esp32_iot_project(self):
        text = self.qs(make_product(productname="IoT Weather Station with ESP32 and MQTT", prodtags="esp32, iot"))
        self.assertIn("ESP32", text)
        self.assertIn("MQTT", text)
        self.assertIn("objective", text)
        self.assertIn("future scope", text)

    def test_ml_project(self):
        p = make_product(category_slug="software", productname="Plant Disease Detection using CNN",
                         prodtags="machine learning, python", highlighttitle="Deep learning on leaf images")
        self.assertIn("dataset", self.qs(p))

    def test_solar_mechanical_and_school(self):
        self.assertIn("solar panel", self.qs(make_product(category_slug="electrical", productname="Solar Charge Controller", prodtags="solar")))
        self.assertIn("materials", self.qs(make_product(category_slug="mechanical", productname="Pedal Operated Water Pump", prodtags="mechanism")))
        school = self.qs(make_product(category_slug="science", productname="Lemon Battery", prodtags="chemistry"))
        self.assertIn("scientific principle", school)
        self.assertNotIn("block diagram", school)

    def test_none_gives_general_questions(self):
        self.assertTrue(len(default_viva(None)) >= 6)


class LlmsTxtTests(LoadedContentMixin, TestCase):
    def setUp(self):
        cache.clear()

    def test_content_type_cache_and_links(self):
        p = make_product(productname="Smart Test Widget")
        r = self.client.get("/llms.txt")
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r["Content-Type"].startswith("text/plain"))
        self.assertIn("max-age=3600", r["Cache-Control"])
        body = r.content.decode()
        self.assertTrue(body.startswith("# HandMadeProjects\n\n> "))
        for path in ("/workshops/", "/guides/", "/policies/", "/tools/", "/collections/", "/glossary/",
                     "/tools/led-resistor/", "/guides/how-to-write-a-project-report/"):
            self.assertIn(f"http://testserver{path})", body)
        self.assertIn(f"[Smart Test Widget](http://testserver/md/{p.category_slug}/{p.prodid}/)", body)
        self.assertRegex(body, r"\n## Projects \(Markdown versions\)\n")

    def test_cached_for_an_hour(self):
        self.client.get("/llms.txt")
        make_product(productname="Added Later Widget")
        self.assertNotIn("Added Later Widget", self.client.get("/llms.txt").content.decode())
