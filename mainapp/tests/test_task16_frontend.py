"""Task 16 frontend: audience switch, filter bar, badges, homepage bento, mega-menu."""
from django.core.cache import cache
from django.template.loader import render_to_string
from django.test import RequestFactory, TestCase

from . import factories


def _item(slug, label, count, active=False, url=None):
    return {"slug": slug, "label": label, "icon": "fa-solid fa-star", "count": count,
            "active": active, "url": url or f"?x={slug}"}


class _Filter:
    aud = "college"


def bar_context(**extra):
    ctx = {
        "audience_filter": _Filter(),
        "facets": {
            "aud": [_item("college", "College", 5, active=True), _item("school", "School", 0)],
            "level": [_item("diploma", "Diploma", 3, active=True), _item("pg", "Postgraduate (ME/MTech)", 0)],
            "branch": [_item("electrical", "Electrical (EE/EEE)", 2)],
            "ptype": [],
            "difficulty": [_item("beginner", "Beginner", 1)],
        },
        "active_filters": [{"label": "Diploma", "remove_url": "?"}],
        "clear_filters_url": "/productlist/",
        "result_count": 3,
    }
    ctx.update(extra)
    return ctx


class AudienceSwitchPartialTests(TestCase):
    def test_link_mode_renders_radio_links(self):
        html = render_to_string("systemsetup/_audience_switch.html", {
            "switch_items": [_item("college", "College", 5, active=True, url="?aud=college"),
                             _item("school", "School", 2, url="?aud=school")],
            "switch_mode": "link",
        })
        self.assertIn('role="radiogroup"', html)
        self.assertIn('href="?aud=school"', html)
        self.assertEqual(html.count('aria-checked="true"'), 1)
        self.assertIn("data-audience-pill", html)

    def test_local_mode_renders_buttons(self):
        html = render_to_string("systemsetup/_audience_switch.html", {
            "switch_items": [_item("college", "College student", 0, active=True),
                             _item("school", "School student", 0)],
            "switch_mode": "local",
        })
        self.assertIn('data-mode="local"', html)
        self.assertEqual(html.count('<button type="button"'), 2)
        self.assertNotIn("href=", html)


class FilterBarPartialTests(TestCase):
    def test_bar_renders_chips_counts_and_states(self):
        html = render_to_string("systemsetup/_audience_filter_bar.html",
                                bar_context(bar_in_results=True, productList=[1]))
        self.assertIn("data-audience-filter-bar", html)
        self.assertIn('aria-pressed="true"', html)            # active Diploma chip
        self.assertIn('aria-disabled="true"', html)           # zero-count PG chip: disabled, not hidden
        self.assertIn("ME/MTech", html)                       # short label on desktop row
        self.assertIn("Postgraduate (ME/MTech)", html)        # full label in the mobile sheet
        self.assertIn('id="audienceFilterSheet"', html)
        self.assertIn("Clear all", html)
        self.assertIn('data-result-count-label>3<', html)

    def test_school_rows_replace_branch_with_project_type(self):
        f = _Filter()
        f.aud = "school"
        ctx = bar_context(bar_in_results=True, audience_filter=f)
        ctx["facets"]["ptype"] = [_item("working-model", "Working model", 4)]
        html = render_to_string("systemsetup/_audience_filter_bar.html", ctx)
        self.assertIn('data-chip-row="ptype"', html)
        self.assertNotIn('data-chip-row="branch"', html)

    def test_page_level_include_is_skipped_when_results_render_it(self):
        """Landing pages include the bar at page level and inside the results
        partial; it must render exactly once."""
        page_level = render_to_string("systemsetup/_audience_filter_bar.html", bar_context(productList=[1]))
        self.assertNotIn("data-audience-filter-bar", page_level)
        empty_page = render_to_string("systemsetup/_audience_filter_bar.html", bar_context(productList=[]))
        self.assertIn("data-audience-filter-bar", empty_page)


class BadgeTests(TestCase):
    def test_college_badges(self):
        p = factories.make_product(levels="diploma,be,final-year", branches="electrical,extc-ece",
                                   audience="college", difficulty="beginner", est_time_hours="4-6 hrs")
        html = render_to_string("ProductSection/_audience_badges.html", {"product": p})
        self.assertIn("Diploma", html)
        self.assertIn("BE/BTech", html)
        self.assertNotIn("Final year", html)  # max 2 level chips …
        self.assertIn("+1", html)              # … plus a counter
        self.assertIn("Electrical", html)
        self.assertNotIn("EXTC", html)         # only the first branch
        self.assertIn("Difficulty: Beginner", html)
        self.assertIn("4-6 hrs", html)

    def test_school_badges(self):
        p = factories.make_product(audience="school", levels="class-5-7", project_types="working-model",
                                   branches="")
        html = render_to_string("ProductSection/_audience_badges.html", {"product": p})
        self.assertIn("Class 5–7", html)
        self.assertIn("Working model", html)
        self.assertIn("fa-school", html)

    def test_cards_on_productlist_show_badges(self):
        factories.make_product(levels="diploma", branches="electrical")
        response = self.client.get("/productlist/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "data-audience-badges")
        self.assertContains(response, "data-audience-filter-bar", count=1)

    def test_productinfo_suitable_for_line(self):
        p = factories.make_product(levels="diploma,be", branches="extc-ece,electrical")
        response = self.client.get(p.get_absolute_url())
        self.assertContains(response, "data-suitable-for")
        self.assertContains(response, "Suitable for:")
        self.assertContains(response, "EXTC/ECE")


class HomepageBentoTests(TestCase):
    def setUp(self):
        cache.clear()

    def test_home_has_switch_and_both_panels(self):
        factories.make_product(levels="diploma", branches="electrical")
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "data-audience-bento")
        self.assertContains(response, 'data-audience-panel="college"')
        self.assertContains(response, 'data-audience-panel="school"')
        self.assertContains(response, 'data-mode="local"')
        self.assertContains(response, 'role="radiogroup"')
        self.assertContains(response, "audience-filter.js")
        # school panel starts hidden + inert (college is the default)
        self.assertContains(response, 'aria-hidden="true" inert')


class MegaMenuTests(TestCase):
    def test_mega_menu_links_resolve(self):
        from ..templatetags.audience_tags import audience_nav
        cols = audience_nav()
        self.assertEqual([c["slug"] for c in cols], ["college", "school"])
        urls = [c["url"] for c in cols] + [l["url"] for c in cols for g in c["groups"] for l in g["links"]]
        self.assertGreater(len(urls), 15)
        for url in urls:
            self.assertTrue(url.startswith(("/college/", "/school/")), url)
            self.assertEqual(self.client.get(url).status_code, 200, url)

    def test_menu_rendered_in_header(self):
        response = self.client.get("/gallery/")
        self.assertContains(response, "data-mega-menu")
        self.assertContains(response, "data-projects-accordion")
        self.assertContains(response, 'aria-controls="projectsMegaMenu"')
