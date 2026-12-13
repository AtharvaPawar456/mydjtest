"""Task 16 backend: audience parsing, filtering, facets, landing pages, admin/forms."""
from django.contrib.auth.models import User
from django.core.cache import cache
from django.http import QueryDict
from django.test import RequestFactory, TestCase

from mainapp.audience_forms import AudienceAdminForm, read_audience_post
from mainapp.audience_query import (
    active_filter_chips,
    apply_audience_filter,
    audience_facets,
    build_segment_summary,
    clear_filters_url,
    parse_audience_params,
    parse_cost,
    segment_summary,
    toggle_url,
)
from mainapp.models import Project_Electrical, Project_Hardware, Project_Science, Project_Software
from mainapp.product_catalog import list_products


def make(Model, name, **kw):
    return Model.objects.create(productname=name, **kw)


class ParsingTests(TestCase):
    def test_parse_repeatable_and_comma_values_and_drop_unknown(self):
        f = parse_audience_params(QueryDict(
            "aud=college&level=be&level=diploma,bogus&branch=electrical&difficulty=advanced&maxcost=₹1,500"
        ))
        self.assertEqual(f.aud, "college")
        self.assertEqual(f.levels, ["be", "diploma"])
        self.assertEqual(f.branches, ["electrical"])
        self.assertEqual(f.difficulties, ["advanced"])
        self.assertEqual(f.maxcost, 1500)
        self.assertTrue(f.is_active)

    def test_unknown_audience_and_empty_query(self):
        f = parse_audience_params(QueryDict("aud=teachers"))
        self.assertEqual(f.aud, "")
        self.assertFalse(parse_audience_params(QueryDict("")).is_active)

    def test_parse_cost(self):
        self.assertEqual(parse_cost("₹1,299"), 1299)
        self.assertEqual(parse_cost("999-1500"), 999)
        self.assertIsNone(parse_cost("*"))


class FilterSemanticsTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.a = make(Project_Electrical, "A", audience="college", levels="be,final-year",
                     branches="electrical", difficulty="advanced", prodcost="1500")
        cls.b = make(Project_Hardware, "B", audience="college", levels="diploma",
                     branches="extc-ece,electrical", difficulty="beginner", prodcost="*")
        cls.c = make(Project_Software, "C", audience="college", levels="be", branches="computer-it")
        cls.s = make(Project_Science, "S", audience="school", levels="class-5-7",
                     project_types="working-model")

    def names(self, qs):
        return sorted(p.productname for p in apply_audience_filter(list_products(), parse_audience_params(QueryDict(qs))))

    def test_or_within_group(self):
        self.assertEqual(self.names("level=be&level=diploma"), ["A", "B", "C"])

    def test_and_across_groups(self):
        self.assertEqual(self.names("level=be&branch=electrical"), ["A"])
        self.assertEqual(self.names("aud=college&branch=electrical&difficulty=beginner"), ["B"])

    def test_audience(self):
        self.assertEqual(self.names("aud=school"), ["S"])
        self.assertEqual(self.names("aud=college"), ["A", "B", "C"])

    def test_maxcost_skips_unparsable_costs(self):
        self.assertEqual(self.names("maxcost=2000"), ["A"])
        self.assertEqual(self.names("maxcost=1000"), [])

    def test_facet_counts_ignore_own_group(self):
        rf = RequestFactory()
        req = rf.get("/productlist/", {"aud": "college", "branch": "electrical"})
        f = parse_audience_params(req.GET)
        facets = audience_facets(list_products(), f, req)
        branch = {i["slug"]: i for i in facets["branch"]}
        # Branch counts ignore the active branch filter (A, B electrical; C computer).
        self.assertEqual(branch["electrical"]["count"], 2)
        self.assertEqual(branch["computer-it"]["count"], 1)
        self.assertTrue(branch["electrical"]["active"])
        self.assertEqual(branch["civil"]["count"], 0)  # zero-count items still listed
        # Level counts respect the active branch filter.
        level = {i["slug"]: i["count"] for i in facets["level"]}
        self.assertEqual(level["be"], 1)
        self.assertEqual(level["diploma"], 1)
        # School-only group hidden for college.
        self.assertEqual(facets["ptype"], [])
        aud = {i["slug"]: i["count"] for i in facets["aud"]}
        self.assertEqual(aud, {"college": 2, "school": 0})


class UrlHelperTests(TestCase):
    def setUp(self):
        self.req = RequestFactory().get("/productlist/", {"aud": "college", "level": "be", "page": "3", "q": "esp"})

    def test_toggle_adds_and_removes_and_drops_page(self):
        url = toggle_url(self.req, "level", "diploma")
        self.assertIn("level=be", url)
        self.assertIn("level=diploma", url)
        self.assertIn("q=esp", url)
        self.assertNotIn("page=", url)
        removed = toggle_url(self.req, "level", "be")
        self.assertNotIn("level=", removed)

    def test_switching_audience_clears_dependent_groups(self):
        url = toggle_url(self.req, "aud", "school", single=True)
        self.assertIn("aud=school", url)
        self.assertNotIn("level=", url)

    def test_chips_and_clear_url(self):
        f = parse_audience_params(self.req.GET)
        labels = [c["label"] for c in active_filter_chips(f, self.req)]
        self.assertEqual(labels, ["College student", "Engineering (BE/BTech)"])
        self.assertEqual(clear_filters_url(self.req), "/productlist/?q=esp")


class SegmentSummaryTests(TestCase):
    def setUp(self):
        cache.clear()

    def test_counts_and_real_thumbnails_preferred(self):
        make(Project_Hardware, "Real", audience="college", levels="be", branches="extc-ece",
             mainimgbasetxt="https://example.com/real.jpg")
        make(Project_Hardware, "Promo", audience="college", levels="be", branches="extc-ece",
             mainimgbasetxt="https://example.com/promoimg.png")
        s = build_segment_summary()
        self.assertEqual(s["college"]["count"], 2)
        be = next(x for x in s["college"]["levels"] if x["slug"] == "be")
        self.assertEqual(be["count"], 2)
        self.assertEqual([t["name"] for t in be["thumbs"]], ["Real"])
        self.assertEqual(s["school"]["count"], 0)
        # Every audience carries all group keys (templates loop over them).
        for aud in s.values():
            for key in ("levels", "branches", "ptypes"):
                self.assertIn(key, aud)

    def test_only_placeholders_still_returned(self):
        make(Project_Science, "P", audience="school", levels="class-1-4",
             mainimgbasetxt="https://example.com/promoimg.png")
        s = build_segment_summary()
        band = next(x for x in s["school"]["levels"] if x["slug"] == "class-1-4")
        self.assertEqual(len(band["thumbs"]), 1)

    def test_cached(self):
        first = segment_summary()
        make(Project_Software, "New", audience="college")
        self.assertEqual(segment_summary(), first)


class LandingPageTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.elec = make(Project_Electrical, "Inverter", audience="college", levels="be", branches="electrical")
        cls.sci = make(Project_Science, "Volcano", audience="school", levels="class-5-7",
                       project_types="working-model")

    def setUp(self):
        cache.clear()

    def test_hubs_render(self):
        r = self.client.get("/college/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual([p.productname for p in r.context["productList"]], ["Inverter"])
        self.assertContains(r, "Browse by branch")
        r = self.client.get("/school/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual([p.productname for p in r.context["productList"]], ["Volcano"])
        self.assertContains(r, "Browse by project type")

    def test_segments(self):
        r = self.client.get("/college/electrical/")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Electrical (EE/EEE) engineering projects for college students")
        self.assertEqual(r.context["result_count"], 1)
        r = self.client.get("/school/class-5-7/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.context["result_count"], 1)
        self.assertEqual(self.client.get("/school/working-model/").status_code, 200)
        # Task 25: the removed type now redirects to the school hub.
        r = self.client.get("/school/science-experiment/")
        self.assertEqual((r.status_code, r.url), (301, "/school/"))

    def test_unknown_or_wrong_audience_segment_404(self):
        self.assertEqual(self.client.get("/college/nope/").status_code, 404)
        self.assertEqual(self.client.get("/college/class-5-7/").status_code, 404)
        self.assertEqual(self.client.get("/school/electrical/").status_code, 404)

    def test_empty_segment_shows_helpful_state(self):
        r = self.client.get("/college/civil/")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "No projects here yet")
        self.assertContains(r, "Request this project")
        self.assertContains(r, "wa.me/")
        self.assertContains(r, "noindex")

    def test_audience_chips_point_to_hubs(self):
        r = self.client.get("/college/electrical/")
        aud = {i["slug"]: i for i in r.context["facets"]["aud"]}
        self.assertEqual(aud["school"]["url"], "/school/")
        self.assertTrue(aud["college"]["active"])
        branch = {i["slug"]: i for i in r.context["facets"]["branch"]}
        self.assertTrue(branch["electrical"]["active"])
        self.assertEqual(branch["electrical"]["url"], "/college/")

    def test_ajax_returns_results_partial(self):
        r = self.client.get("/college/", {"level": "be"}, HTTP_X_REQUESTED_WITH="XMLHttpRequest")
        self.assertEqual(r.status_code, 200)
        self.assertNotContains(r, "<html")

    def test_productlist_accepts_audience_params(self):
        r = self.client.get("/productlist/", {"aud": "school"})
        self.assertEqual([p.productname for p in r.context["productList"]], ["Volcano"])
        for key in ("audience_filter", "facets", "active_filters", "clear_filters_url", "result_count"):
            self.assertIn(key, r.context)
        self.assertEqual(r.context["result_count"], 1)

    def test_old_pages_redirect(self):
        r = self.client.get("/engineering-projects/?x=1")
        self.assertEqual((r.status_code, r.url), (301, "/college/?x=1"))
        r = self.client.get("/kids-projects/")
        self.assertEqual((r.status_code, r.url), (301, "/school/"))

    def test_sitemap_lists_hubs_and_nonempty_segments(self):
        body = self.client.get("/sitemap.xml").content.decode()
        for path in ("/college/", "/school/", "/college/electrical/", "/college/be/",
                     "/school/class-5-7/", "/school/working-model/"):
            self.assertIn(f"http://testserver{path}<", body, path)
        self.assertNotIn("/college/civil/", body)
        self.assertNotIn("/engineering-projects/", body)
        self.assertNotIn("/kids-projects/", body)
        self.assertNotIn("/school/science-experiment/", body)


class AdminAndFormTests(TestCase):
    def setUp(self):
        cache.clear()
        self.admin = User.objects.create_superuser("boss", "b@example.com", "pw-12345-x")
        self.client.login(username="boss", password="pw-12345-x")

    def test_read_audience_post_canonical_order_and_drops_unknown(self):
        q = QueryDict("audience=school&audience=college&levels=pg&levels=be&levels=zzz&branches=civil")
        self.assertEqual(read_audience_post(q), {
            "audience": "college,school", "levels": "be,pg", "branches": "civil", "project_types": "",
        })

    def test_admin_change_page_shows_checkbox_groups_with_current_values(self):
        p = make(Project_Hardware, "X", audience="college", levels="be", branches="extc-ece")
        r = self.client.get(f"/hpmadmin/mainapp/project_hardware/{p.pk}/change/")
        self.assertEqual(r.status_code, 200)
        form = r.context["adminform"].form
        self.assertIsInstance(form, AudienceAdminForm)
        self.assertEqual(form.initial["levels"], ["be"])
        self.assertEqual(form.initial["branches"], ["extc-ece"])
        self.assertContains(r, 'type="checkbox" name="branches" value="biomedical"')

    def test_admin_change_saves_checkbox_groups(self):
        p = make(Project_Hardware, "X")
        url = f"/hpmadmin/mainapp/project_hardware/{p.pk}/change/"
        page = self.client.get(url)
        form = page.context["adminform"].form
        data = {k: v for k, v in form.initial.items() if v is not None and not isinstance(v, (list, bool))}
        data.update({
            "productname": "X", "difficulty": "advanced",
            "audience": ["college"], "levels": ["final-year", "be"], "branches": ["biomedical"],
            "project_types": [],
        })
        for f in ("mainimgbasetxt", "prodtags", "prodcost", "highlighttitle", "prodinfo", "gallery",
                  "ytlinks", "components", "documents", "est_time_hours", "also_in_categories"):
            data.setdefault(f, getattr(p, f) or "*")
        r = self.client.post(url, data)
        self.assertEqual(r.status_code, 302, getattr(r, "context", None) and r.context["adminform"].form.errors)
        p.refresh_from_db()
        self.assertEqual((p.audience, p.levels, p.branches), ("college", "be,final-year", "biomedical"))

    def test_edit_product_form_saves_audience(self):
        p = make(Project_Hardware, "Y", audience="college")
        page = self.client.get(f"/edit-product/hardware/{p.pk}/")
        self.assertContains(page, 'name="audience_fields_present"')
        self.client.post(f"/edit-product/hardware/{p.pk}/", {
            "productname": "Y", "productcat": "hardware", "difficulty": "beginner",
            "audience_fields_present": "1", "audience": ["school"], "levels": ["class-8-10"],
            "project_types": ["simple-electronics"],
        })
        p.refresh_from_db()
        self.assertEqual((p.audience, p.levels, p.project_types), ("school", "class-8-10", "simple-electronics"))

    def test_edit_product_without_marker_keeps_tags(self):
        p = make(Project_Hardware, "Z", audience="college", levels="be")
        self.client.post(f"/edit-product/hardware/{p.pk}/", {"productname": "Z", "productcat": "hardware"})
        p.refresh_from_db()
        self.assertEqual((p.audience, p.levels), ("college", "be"))

    def test_add_product_saves_audience_and_defaults_to_college(self):
        self.client.post("/addproduct/", {"productname": "New1", "productcat": "hardware",
                                          "levels": ["diploma"], "branches": ["extc-ece"]})
        p = Project_Hardware.objects.get(productname="New1")
        self.assertEqual((p.audience, p.levels, p.branches), ("college", "diploma", "extc-ece"))
        self.client.post("/addproduct/", {"productname": "New2", "productcat": "science",
                                          "audience": ["school"], "levels": ["class-1-4"]})
        self.assertEqual(Project_Science.objects.get(productname="New2").audience, "school")
