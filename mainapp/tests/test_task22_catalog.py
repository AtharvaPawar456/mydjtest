"""Task 22 — catalog (PL-01..11) and project detail (PD-*) features, markdown twins, QR posters."""
import io
import json
import re
from urllib.parse import unquote

from django.core.cache import cache
from django.core.management import call_command
from django.test import TestCase

from ..models import AccessoriesProd, Collection, Workshop
from ..templatetags.price_filters import price_display
from .factories import make_product

JSONLD_RE = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)


def jsonld_blocks(html):
    return [json.loads(m) for m in JSONLD_RE.findall(html)]


class CatalogFixture(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.esp = make_product(
            productname="ESP32 Weather Station", prodtags="esp32, iot, sensor",
            difficulty="intermediate", est_time_hours="10-12 hrs",
            audience="college", levels="be,final-year", branches="extc-ece",
        )
        cls.easy = make_product(
            productname="Arduino LED Blinker", prodtags="arduino, led",
            difficulty="beginner", est_time_hours="2 hrs",
            audience="college", levels="diploma", branches="electrical",
        )
        cls.soft = make_product(
            category_slug="software", productname="Django Attendance Portal", prodtags="python, django, web",
            difficulty="advanced", est_time_hours="40 hrs",
            audience="college", levels="final-year", branches="computer-it",
        )
        cls.kit = make_product(
            productname="ESP32 Smart Plug Kit", prodtags="esp32, relay",
            difficulty="advanced", offering="kit",
            audience="college", levels="final-year", branches="extc-ece,electrical",
        )
        cls.school = make_product(
            category_slug="science", productname="Volcano Working Model", prodtags="model",
            difficulty="beginner", est_time_hours="3 hrs", audience="school", levels="class-8-10",
            project_types="working-model",
        )

    def setUp(self):
        cache.clear()

    def names(self, response):
        return [p.productname for p in response.context["productList"]]


class ProductListTests(CatalogFixture):
    def test_sort_easy_puts_beginner_first(self):
        names = self.names(self.client.get("/productlist/?sort=easy"))
        self.assertEqual(names[:2], ["Arduino LED Blinker", "Volcano Working Model"])  # 2 h before 3 h
        self.assertEqual(set(names[-2:]), {"Django Attendance Portal", "ESP32 Smart Plug Kit"})

    def test_sort_price_puts_quote_kits_last(self):
        names = self.names(self.client.get("/productlist/?sort=price"))
        self.assertEqual(names[-1], "ESP32 Smart Plug Kit")
        names = self.names(self.client.get("/productlist/?sort=-price"))
        self.assertEqual(names[-1], "ESP32 Smart Plug Kit")

    def test_unknown_sort_falls_back_to_newest(self):
        r = self.client.get("/productlist/?sort=bogus")
        self.assertEqual(r.context["active_sort"], "new")

    def test_tech_type_offering_scale_filters(self):
        self.assertEqual(set(self.names(self.client.get("/productlist/?tech=esp32"))),
                         {"ESP32 Weather Station", "ESP32 Smart Plug Kit"})
        self.assertEqual(self.names(self.client.get("/productlist/?type=software")), ["Django Attendance Portal"])
        self.assertEqual(self.names(self.client.get("/productlist/?offering=kit")), ["ESP32 Smart Plug Kit"])
        self.assertNotIn("ESP32 Smart Plug Kit", self.names(self.client.get("/productlist/?offering=guide")))
        self.assertEqual(set(self.names(self.client.get("/productlist/?scale=major"))),
                         {"ESP32 Weather Station", "Django Attendance Portal", "ESP32 Smart Plug Kit"})
        self.assertEqual(self.names(self.client.get("/productlist/?scale=mini")), ["Arduino LED Blinker"])

    def test_filters_combine_with_audience_and_category(self):
        r = self.client.get("/productlist/?aud=college&tech=esp32&offering=guide&branch=extc-ece")
        self.assertEqual(self.names(r), ["ESP32 Weather Station"])
        r = self.client.get("/productlist/?productcat=software&tech=esp32")
        self.assertEqual(self.names(r), [])
        r = self.client.get("/productlist/?aud=school&tech=esp32")
        self.assertEqual(self.names(r), [])

    def test_result_count_chips_and_clear_all(self):
        r = self.client.get("/productlist/?tech=esp32&offering=kit&sort=easy")
        self.assertEqual(r.context["productListcount"], 1)
        labels = [c["label"] for c in r.context["active_filters"]]
        self.assertIn("ESP32 / ESP8266", labels)
        self.assertIn("Kit + guide", labels)
        self.assertContains(r, "Clear all")
        self.assertContains(r, "data-result-summary")
        # Removing one chip keeps the other filter and the sort.
        chip = next(c for c in r.context["active_filters"] if c["label"] == "Kit + guide")
        self.assertIn("tech=esp32", chip["remove_url"])
        self.assertIn("sort=easy", chip["remove_url"])
        self.assertNotIn("offering", chip["remove_url"])
        # Clear all drops filters but keeps the sort.
        self.assertNotIn("tech=", r.context["clear_filters_url"])
        self.assertIn("sort=easy", r.context["clear_filters_url"])

    def test_chip_rows_have_counts_and_keep_sort(self):
        r = self.client.get("/productlist/?sort=-price")
        tech = {i["slug"]: i for i in r.context["catalog_facets"]["tech"]}
        self.assertEqual(tech["esp32"]["count"], 2)
        self.assertIn("sort=-price", tech["esp32"]["url"])
        self.assertContains(r, "data-catalog-filters")
        sorts = {s["slug"]: s for s in r.context["sort_options"]}
        self.assertTrue(sorts["-price"]["active"])
        self.assertNotIn("sort=", sorts["new"]["url"])

    def test_sort_kept_across_pagination_and_ajax(self):
        for i in range(25):
            make_product(productname=f"Filler {i}", prodtags="arduino")
        r = self.client.get("/productlist/?sort=easy&tech=arduino")
        self.assertIn("sort=easy", r.context["base_qs"])
        self.assertContains(r, "sort=easy&amp;tech=arduino&page=2")
        r = self.client.get("/productlist/?sort=easy&tech=arduino&page=2", HTTP_X_REQUESTED_WITH="XMLHttpRequest")
        self.assertTemplateUsed(r, "ProductSection/_product_results.html")
        self.assertTemplateNotUsed(r, "ProductSection/productlist.html")

    def test_cards_show_facts_offering_badge_heart_and_alt(self):
        r = self.client.get("/productlist/")
        html = r.content.decode()
        self.assertIn("data-card-facts", html)
        self.assertIn('data-offering="kit"', html)
        self.assertIn("Guide only", html)
        self.assertIn("Kit + guide", html)
        self.assertIn("Ask for a quote", html)   # kit without a price note
        self.assertIn("Free guide", html)
        self.assertIn(f'data-ref="{self.esp.ref}"', html)
        self.assertIn("data-shortlist-btn", html)
        self.assertIn("ESP32 Weather Station — Hardware project photo", html)

    def test_share_list_on_whatsapp_has_filtered_url(self):
        r = self.client.get("/productlist/?tech=esp32&page=1")
        url = r.context["share_list_url"]
        self.assertTrue(url.startswith("https://wa.me/"))
        text = unquote(url)
        self.assertIn("/productlist/?tech=esp32", text)
        self.assertNotIn("page=1", text)
        self.assertIn("(2)", text)
        self.assertContains(r, "Share this list on WhatsApp")

    def test_audience_pages_still_render_shared_partial(self):
        r = self.client.get("/college/")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "data-card-facts")


class CollectionTests(CatalogFixture):
    def test_rules_and_explicit_items(self):
        c = Collection.objects.create(slug="esp32-picks", title="ESP32 picks", intro="Hand-picked ESP32 builds.",
                                      tag_contains="tech:esp32", items=f"{self.easy.ref}")
        r = self.client.get("/collections/esp32-picks/")
        self.assertEqual(r.status_code, 200)
        names = self.names(r)
        self.assertEqual(names[0], "Arduino LED Blinker")  # explicit pick first
        self.assertEqual(set(names[1:]), {"ESP32 Weather Station", "ESP32 Smart Plug Kit"})
        self.assertContains(r, "Hand-picked ESP32 builds.")
        types = [b.get("@type") for b in jsonld_blocks(r.content.decode())]
        self.assertIn("CollectionPage", types)
        self.assertIn("BreadcrumbList", types)
        self.assertEqual(c.get_absolute_url(), "/collections/esp32-picks/")

    def test_rule_fields_and_limit(self):
        Collection.objects.create(slug="c1", title="C1", audience="college", level="final-year",
                                  branch="extc-ece", difficulty="advanced")
        self.assertEqual(self.names(self.client.get("/collections/c1/")), ["ESP32 Smart Plug Kit"])
        Collection.objects.create(slug="c2", title="C2", tag_contains="hours<=12", limit=2)
        self.assertEqual(len(self.names(self.client.get("/collections/c2/"))), 2)
        Collection.objects.create(slug="c3", title="C3", category="science", tag_contains="ptype:working-model")
        self.assertEqual(self.names(self.client.get("/collections/c3/")), ["Volcano Working Model"])

    def test_list_page_and_unpublished(self):
        Collection.objects.create(slug="esp", title="ESP list", tag_contains="tech:esp32")
        Collection.objects.create(slug="hidden", title="Hidden list", tag_contains="tech:esp32", is_published=False)
        r = self.client.get("/collections/")
        self.assertContains(r, "ESP list")
        self.assertContains(r, "2 projects")
        self.assertNotContains(r, "Hidden list")
        self.assertEqual(self.client.get("/collections/hidden/").status_code, 404)

    def test_year_titles_grouped_by_branch(self):
        r = self.client.get("/project-titles-2026-27/")
        self.assertEqual(r.status_code, 200)
        groups = {g["slug"]: [p.productname for p in g["items"]] for g in r.context["groups"]}
        self.assertEqual(set(groups["extc-ece"]), {"ESP32 Weather Station", "ESP32 Smart Plug Kit"})
        self.assertEqual(groups["computer-it"], ["Django Attendance Portal"])
        self.assertNotIn("Arduino LED Blinker", str(groups))
        self.assertContains(r, "2026-27")
        Collection.objects.create(slug="project-titles-2026-27", kind="year", title="Year list",
                                  audience="college", level="final-year", limit=0)
        r = self.client.get("/collections/project-titles-2026-27/")
        self.assertEqual(r.status_code, 301)
        self.assertEqual(r["Location"], "/project-titles-2026-27/")

    def test_load_collections_command(self):
        call_command("load_collections", "--min", "1", stdout=io.StringIO())
        self.assertTrue(Collection.objects.filter(slug="project-titles-2026-27", kind="year").exists())
        # Lists with fewer matches than --min are not published.
        call_command("load_collections", "--min", "50", stdout=io.StringIO())
        self.assertFalse(Collection.objects.filter(is_published=True).exists())


class CompareShortlistTests(CatalogFixture):
    def test_compare_two_projects(self):
        r = self.client.get(f"/compare/?ids={self.esp.ref},{self.soft.ref},junk,hardware:999999")
        self.assertEqual(r.status_code, 200)
        self.assertEqual([p.productname for p in r.context["products"]], ["ESP32 Weather Station", "Django Attendance Portal"])
        self.assertContains(r, "noindex")
        self.assertContains(r, "data-compare")
        self.assertContains(r, "Build time")
        self.assertContains(r, "Computer")

    def test_compare_caps_at_three_and_needs_two(self):
        ids = ",".join(p.ref for p in (self.esp, self.easy, self.soft, self.kit))
        self.assertEqual(len(self.client.get(f"/compare/?ids={ids}").context["products"]), 3)
        r = self.client.get(f"/compare/?ids={self.esp.ref}")
        self.assertTrue(r.context["too_few"])
        self.assertContains(r, "data-compare-empty")

    def test_shortlist_page_and_cards(self):
        r = self.client.get("/shortlist/")
        self.assertContains(r, "data-shortlist-page")
        self.assertContains(r, "noindex")
        r = self.client.get(f"/shortlist/cards/?ids={self.kit.ref},{self.esp.ref},bad:1")
        html = r.content.decode()
        self.assertEqual(html.count("data-project-card"), 2)
        self.assertIn(f"/compare/?ids={self.kit.ref},{self.esp.ref}", html)
        share = re.search(r'href="(https://wa\.me/[^"]+)"[^>]*data-share-shortlist', html).group(1)
        text = unquote(share.replace("&amp;", "&"))
        self.assertIn("ESP32 Smart Plug Kit", text)
        self.assertIn(self.esp.get_absolute_url(), text)

    def test_shortlist_cards_empty(self):
        r = self.client.get("/shortlist/cards/?ids=")
        self.assertEqual(r.status_code, 200)
        self.assertNotIn(b"data-project-card", r.content)


class DetailPageTests(CatalogFixture):
    def get(self, p):
        r = self.client.get(p.get_absolute_url())
        self.assertEqual(r.status_code, 200)
        return r, r.content.decode()

    def test_quick_facts_updated_and_abstract_fallback(self):
        r, html = self.get(self.esp)
        self.assertIn("data-quick-facts", html)
        self.assertIn("10-12 hrs", html)
        self.assertIn("Guide only", html)
        self.assertIn("Free guide", html)
        self.assertIn("data-updated", html)
        self.assertIn("Quick answer", html)
        self.assertIn("Test info", html)  # derived from prodinfo
        self.assertTrue(r.context["abstract_is_derived"])

    def test_abstract_included_applications_bom(self):
        acc = AccessoriesProd.objects.create(aptitle="ESP32 DevKit")
        self.esp.abstract = "Logs temperature to the cloud."
        self.esp.applications = "Farms\nGreenhouses"
        self.esp.bom = f"1 | ESP32 board | Controller | ₹450 | acc:{acc.pk}\n2 | DHT22 | Sensor"
        self.esp.included = "source-code,report,support"
        self.esp.circuit_diagram = "https://example.com/circuit.png"
        self.esp.simulation_url = "https://wokwi.com/projects/1"
        self.esp.save()
        r, html = self.get(self.esp)
        self.assertIn("Logs temperature to the cloud.", html)
        self.assertIn("data-applications", html)
        self.assertIn("Greenhouses", html)
        self.assertIn("data-bom", html)
        self.assertIn(acc.get_absolute_url(), html)
        self.assertIn("DHT22", html)
        self.assertIn("Project report", html)
        self.assertNotIn("Ready hardware kit", html)
        self.assertIn("Circuit diagram", html)
        self.assertIn("circuit diagram", html)  # alt text
        self.assertIn("Try it in a simulator", html)
        ids = [t["id"] for t in r.context["toc"]]
        for expected in ("summary", "included", "diagrams", "components", "applications", "faq", "delivery"):
            self.assertIn(expected, ids)
            self.assertIn(f'id="{expected}"', html)
            self.assertIn(f'href="#{expected}"', html)

    def test_faq_fallback_and_override(self):
        r, html = self.get(self.esp)
        self.assertIn("Can you customise this project for my college?", html)
        self.assertIn("<details", html)
        self.assertNotIn("FAQPage", html)
        self.esp.faq = "Does it work offline? | Yes, it buffers readings."
        self.esp.save()
        r, html = self.get(self.esp)
        self.assertIn("Does it work offline?", html)
        self.assertNotIn("Can you customise this project for my college?", html)

    def test_viva_override(self):
        self.esp.viva_qa = "Why ESP32? | Built-in Wi-Fi."
        self.esp.save()
        r, html = self.get(self.esp)
        self.assertIn("Viva questions", html)
        self.assertIn("Built-in Wi-Fi.", html)

    def test_whatsapp_ctas_customise_i18n_and_policy(self):
        r, html = self.get(self.esp)
        self.assertIn("data-customise", html)
        customise = unquote(r.context["customise_url"])
        self.assertIn("I want this project with some changes:", customise)
        self.assertIn("ESP32 Weather Station", customise)
        primary = unquote(r.context["productCtaContactNumbers"][0]["whatsapp_url"])
        self.assertIn("I'm interested in this project:", primary)
        self.assertIn("(via project-page)", primary)
        self.assertIn('data-wa-hi="https://wa.me/', html)
        self.assertIn('data-wa-mr="https://wa.me/', html)
        self.assertIn('href="/policies/"', html)
        self.assertIn("30 days WhatsApp support", html)
        self.assertIn("5–7 working days", html)

    def test_kit_price_and_jsonld_offers(self):
        r, html = self.get(self.kit)
        self.assertIn("Ask for a quote", html)
        art = next(b for b in jsonld_blocks(html) if b.get("@type") == "TechArticle")
        self.assertNotIn("offers", art)
        self.assertNotIn("isAccessibleForFree", art)
        self.kit.is_premium = True
        self.kit.prodcost = "2,400"
        self.kit.save()
        r, html = self.get(self.kit)
        art = next(b for b in jsonld_blocks(html) if b.get("@type") == "TechArticle")
        self.assertEqual(art["offers"]["price"], 2400)
        self.assertEqual(art["offers"]["priceCurrency"], "INR")
        self.assertIn("₹2,400", html)

    def test_free_guide_jsonld_valid(self):
        r, html = self.get(self.esp)
        blocks = jsonld_blocks(html)
        art = next(b for b in blocks if b.get("@type") == "TechArticle")
        self.assertTrue(art["isAccessibleForFree"])
        self.assertNotIn("offers", art)
        self.assertIn("dateModified", art)
        self.assertEqual(sum(1 for b in blocks if b.get("@type") == "BreadcrumbList"), 1)

    def test_related_projects(self):
        r, html = self.get(self.esp)
        related = [p.productname for p in r.context["related_products"]]
        self.assertEqual(related[0], "ESP32 Smart Plug Kit")  # same category + audience + tech
        self.assertNotIn("ESP32 Weather Station", related)
        self.assertIn("data-related", html)

    def test_head_preload_markdown_alt_print_and_mobile_link(self):
        r, html = self.get(self.esp)
        self.assertIn('rel="preload" as="image"', html)
        self.assertIn(f'type="text/markdown" href="/md/hardware/{self.esp.prodid}/"', html)
        self.assertIn("@media print", html)
        self.assertIn("data-print-btn", html)
        self.assertIn(f"/poster/project/hardware/{self.esp.prodid}/", html)
        self.assertIn("ESP32 Weather Station — project photo", html)


class MarkdownAndPosterTests(CatalogFixture):
    def test_markdown_twin(self):
        self.esp.applications = "Farms"
        self.esp.save()
        r = self.client.get(f"/md/hardware/{self.esp.prodid}/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r["Content-Type"], "text/markdown; charset=utf-8")
        text = r.content.decode()
        self.assertTrue(text.startswith("# ESP32 Weather Station"))
        for part in ("## Quick facts", "**Difficulty:** Intermediate", "## What's included",
                     "## Applications", "## FAQ", f"Canonical: http://testserver{self.esp.get_absolute_url()}"):
            self.assertIn(part, text)
        self.assertEqual(self.client.get("/md/hardware/999999/").status_code, 404)

    def test_project_poster_has_qr_svg(self):
        r = self.client.get(f"/poster/project/hardware/{self.esp.prodid}/")
        self.assertEqual(r.status_code, 200)
        html = r.content.decode()
        self.assertIn("<svg", html)
        self.assertIn('class="qr-code"', html)
        self.assertIn("Scan for the full guide", html)
        self.assertIn("@page", html)
        self.assertIn("noindex", html)

    def test_workshop_poster(self):
        Workshop.objects.create(slug="iot-101", title="IoT 101", tagline="Build a sensor node", duration_minutes=180)
        r = self.client.get("/poster/workshop/iot-101/")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'class="qr-code"')
        self.assertContains(r, "IoT 101")
        self.assertContains(r, "3 hours")
        self.assertEqual(self.client.get("/poster/workshop/nope/").status_code, 404)

    def test_price_display_rules(self):
        self.assertEqual(price_display(self.esp), "Free guide")
        self.assertEqual(price_display(self.kit), "Ask for a quote")
        self.kit.price_note = "₹2,400 with kit · ₹600 guide only"
        self.assertEqual(price_display(self.kit), "₹2,400 with kit · ₹600 guide only")
