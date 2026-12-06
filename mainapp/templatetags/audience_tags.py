"""Template helpers for the College / School audience UI (Task 16)."""
from django import template
from django.urls import NoReverseMatch, reverse

from .. import audience_data as ad

register = template.Library()

DIFFICULTY_LEVEL = {"beginner": 1, "intermediate": 2, "advanced": 3}


@register.filter
def get_item(mapping, key):
    """{{ facets|get_item:'level' }} — dict lookup with a dynamic key."""
    if not mapping:
        return None
    try:
        return mapping.get(key)
    except AttributeError:
        return None


@register.simple_tag
def audience_chip_rows(aud):
    """Which facet rows the filter bar shows for an audience, as (key, title) pairs."""
    if aud == ad.AUDIENCE_SCHOOL:
        return [("level", "Class"), ("ptype", "Project type"), ("difficulty", "Difficulty")]
    return [("level", "Level"), ("branch", "Branch"), ("difficulty", "Difficulty")]


def _landing_url(audience, slug=None):
    """Landing-page URL (/college/, /college/<slug>/, /school/…); falls back to a
    filtered /productlist/ link if the landing routes aren't registered."""
    prefix = "college" if audience == ad.AUDIENCE_COLLEGE else "school"
    try:
        if slug:
            return reverse(prefix + "_segment", kwargs={"slug": slug})
        return reverse(prefix + "_hub")
    except NoReverseMatch:
        base = f"/{audience}/"
        return f"{base}{slug}/" if slug else base


@register.simple_tag
def landing_url(audience, slug=None):
    return _landing_url(audience, slug)


@register.simple_tag
def audience_nav():
    """Taxonomy for the Projects mega-menu: two columns with grouped links."""
    def links(aud, items):
        return [dict(item, url=_landing_url(aud, item["slug"])) for item in items]

    return [
        {
            "slug": ad.AUDIENCE_COLLEGE,
            "title": "College",
            "icon": "fa-solid fa-graduation-cap",
            "url": _landing_url(ad.AUDIENCE_COLLEGE),
            "groups": [
                {"title": "By level", "links": links(ad.AUDIENCE_COLLEGE, ad.COLLEGE_LEVELS)},
                {"title": "By branch", "links": links(ad.AUDIENCE_COLLEGE, ad.BRANCHES)},
            ],
        },
        {
            "slug": ad.AUDIENCE_SCHOOL,
            "title": "School",
            "icon": "fa-solid fa-school",
            "url": _landing_url(ad.AUDIENCE_SCHOOL),
            "groups": [
                {"title": "By class", "links": links(ad.AUDIENCE_SCHOOL, ad.SCHOOL_LEVELS)},
                {"title": "By project type", "links": links(ad.AUDIENCE_SCHOOL, ad.SCHOOL_PROJECT_TYPES)},
            ],
        },
    ]


@register.simple_tag
def difficulty_level(value):
    """beginner→1, intermediate→2, advanced→3 (0 if unknown)."""
    return DIFFICULTY_LEVEL.get((value or "").lower(), 0)


@register.filter
def slug_label(slug):
    return ad.label_for(slug)


@register.filter
def short_level_label(slug):
    """Compact chip text: 'Engineering (BE/BTech)' -> 'BE/BTech', 'Class 5–7 (Middle)' -> 'Class 5–7'."""
    short = {
        "diploma": "Diploma",
        "be": "BE/BTech",
        "final-year": "Final year",
        "pg": "ME/MTech",
    }
    if slug in short:
        return short[slug]
    label = ad.label_for(slug)
    return label.split(" (")[0]


@register.filter
def short_branch_label(slug):
    short = {
        "computer-it": "Computer/IT",
        "ai-ds": "AI & DS",
        "extc-ece": "EXTC/ECE",
        "electrical": "Electrical",
    }
    return short.get(slug, ad.label_for(slug))


@register.filter
def level_audience(slug):
    """'college' or 'school' for a level slug — used to show only the level
    chips that belong to the audience in effect (no class bands on college lists)."""
    from ..audience_data import SCHOOL_LEVEL_SLUGS
    return "school" if slug in SCHOOL_LEVEL_SLUGS else "college"
