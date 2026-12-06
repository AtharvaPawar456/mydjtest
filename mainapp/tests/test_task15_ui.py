"""Task 15 steps 2 and 6: contact/price stragglers and listing-page JSON-LD."""
import json
import re

from django.conf import settings
from django.template import Context, Template
from django.template.loader import get_template
from django.test import RequestFactory, TestCase

from . import factories

LD_JSON_RE = re.compile(
    r'<script type="application/ld\+json">(.*?)</script>', re.S
)


def collection_pages(html):
    blocks = [json.loads(b) for b in LD_JSON_RE.findall(html)]
    return [b for b in blocks if b.get("@type") == "CollectionPage"]


class ItemListSchemaTests(TestCase):
    def get_collection(self, path):
        response = self.client.get(path)
        self.assertEqual(response.status_code, 200)
        pages = collection_pages(response.content.decode())
        self.assertEqual(len(pages), 1, f"expected one CollectionPage on {path}")
        return pages[0]

    def test_productlist_itemlist_is_valid_json_with_absolute_urls(self):
        factories.make_product(productname='Robot "Arm" </script> & co')
        page = self.get_collection("/productlist/")
        items = page["mainEntity"]["itemListElement"]
        self.assertEqual(page["mainEntity"]["@type"], "ItemList")
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["position"], 1)
        self.assertEqual(items[0]["name"], 'Robot "Arm" </script> & co')
        self.assertTrue(items[0]["url"].startswith("http://testserver/productinfo/"))
        self.assertEqual(items[0]["image"], "https://example.com/widget.jpg")

    def test_productlist_item_url_is_the_canonical_product_url(self):
        p = factories.make_product()
        response = self.client.get("/productlist/")
        item_url = collection_pages(response.content.decode())[0]["mainEntity"][
            "itemListElement"
        ][0]["url"]
        path = item_url.replace("http://testserver", "")
        self.assertIn(str(p.prodid), path)
        if hasattr(p, "get_absolute_url"):
            self.assertEqual(path, p.get_absolute_url())
        # The canonical URL must resolve to the product page (no redirect hop).
        self.assertEqual(self.client.get(path).status_code, 200)

    def test_allshops_itemlist(self):
        factories.make_shop()
        page = self.get_collection("/allshops/")
        items = page["mainEntity"]["itemListElement"]
        self.assertEqual(items[0]["name"], "Test-Shop")
        self.assertEqual(items[0]["url"], "http://testserver/shop/Test-Shop/")

    def test_other_listing_pages_emit_valid_itemlists(self):
        factories.make_intern()
        factories.make_accessory()
        factories.make_aicontent()
        factories.make_video()
        for path in ("/internship/", "/accessories/", "/aicontent/", "/youtube-projects/"):
            page = self.get_collection(path)
            self.assertGreaterEqual(page["mainEntity"]["numberOfItems"], 1, path)

    def test_audience_hubs_emit_valid_itemlists(self):
        # Task 16: the old category pages became the /college/ and /school/ hubs,
        # which list their projects (absolute slug URLs) instead of categories.
        p = factories.make_product(category_slug="hardware")
        type(p).objects.filter(pk=p.pk).update(audience="college", levels="be")
        page = self.get_collection("/college/")
        urls = [i["url"] for i in page["mainEntity"]["itemListElement"]]
        self.assertEqual(urls, [f"http://testserver{p.get_absolute_url()}"])
        self.assertEqual(collection_pages(self.client.get("/school/").content.decode()), [])

    def test_empty_listing_emits_no_schema(self):
        response = self.client.get("/allshops/")
        self.assertEqual(collection_pages(response.content.decode()), [])

    def test_tag_escapes_script_breaking_characters(self):
        request = RequestFactory().get("/x/")
        shop = factories.make_shop(bname='A<b>"&')
        html = Template(
            "{% load schema_tags %}{% itemlist_schema shops 'shop' 'T' %}"
        ).render(Context({"shops": [shop], "request": request}))
        self.assertNotIn("<b>", html)
        self.assertIn("u003Cb", html)  # "<" is emitted as the JSON escape backslash-u003C
        self.assertEqual(
            collection_pages(html)[0]["mainEntity"]["itemListElement"][0]["name"],
            'A<b>"&',
        )


class PriceAndContactStragglerTests(TestCase):
    def test_earn_task_amount_has_thousands_separator(self):
        factories.make_earn_task(eamount="15000")
        response = self.client.get("/earn-tasks/")
        self.assertContains(response, "₹15,000")

    def test_affiliate_tiers_have_thousands_separator(self):
        response = self.client.get("/affiliateinfo/")
        self.assertContains(response, "₹10,000 - ₹12,000")
        self.assertContains(response, "₹1,000 per project")

    def test_productinfo_has_no_hardcoded_phone_numbers(self):
        source = open(
            get_template("ProductSection/productinfo.html").origin.name, encoding="utf-8"
        ).read()
        self.assertNotIn("81692 39027", source)
        self.assertNotIn("93206 68111", source)

    def test_500_page_fallback_matches_settings(self):
        html = get_template("500.html").render({})
        self.assertIn(settings.CONTACT_PHONE_DISPLAY, html)
        self.assertIn(settings.CONTACT_PHONE_ALT_DISPLAY, html)
        self.assertIn(f'href="tel:{settings.CONTACT_PHONE_TEL}"', html)
