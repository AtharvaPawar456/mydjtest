"""
College / School landing pages (Task 16).

    /college/                 hub: levels + branches bento, then all college projects
    /college/<level|branch>/  segment, e.g. /college/electrical/, /college/diploma/
    /school/                  hub: class bands + project types, then all school projects
    /school/<band|type>/      segment, e.g. /school/class-5-7/, /school/working-model/

The grid is the same AJAX results partial as /productlist/, narrowed by the
preset audience (and segment) plus any extra filter params the visitor picks.
"""
import logging
from urllib.parse import quote

from django.conf import settings
from django.db import Error as DjangoDbError
from django.http import Http404
from django.shortcuts import redirect, render

from ..audience_data import AUDIENCES, RETIRED_SEGMENTS, label_for
from ..audience_query import (
    P_AUD,
    apply_audience_filter,
    audience_facets,
    active_filter_chips,
    parse_audience_params,
    resolve_segment,
    build_segment_summary,
)
from .. import audience_content
from ..product_catalog import list_products
from ._sections import wa_cta
from ._shared import isAjaxRequest, paginate

logger = logging.getLogger(__name__)

PRODUCTS_PER_PAGE = 24

HUB_COPY = {
    "college": {
        "title": "Engineering projects for college students",
        "h1": "Projects for college students",
        "lede": "Diploma, BE/BTech, final-year and postgraduate project guides — pick your level and branch.",
        "meta": (
            "Final-year, mini and major engineering project guides for Diploma, BE/BTech and ME/MTech "
            "students — Computer, AI & DS, EXTC, Electrical, Mechanical and more."
        ),
    },
    "school": {
        "title": "School science projects, working models and crafts",
        "h1": "Projects for school students",
        "lede": "Working models, crafts, simple electronics and coding — sorted by class.",
        "meta": (
            "School project ideas for Class 1–12: exhibition working models, craft, "
            "simple electronics and coding for kids, with step-by-step guides."
        ),
    },
}


def _segment_title(audience, seg):
    if audience == "college":
        if seg["group"] == "branch":
            return f"{seg['label']} engineering projects for college students"
        return f"{seg['label']} engineering projects"
    if seg["group"] == "level":
        return f"School projects for {seg['label']}"
    return f"{seg['label']} projects for school students"


def _whatsapp_request_url(segment_label):
    msg = f"Hi HandMadeProjects, I'm looking for a project for: {segment_label}. Can you help?"
    return f"https://wa.me/{settings.CONTACT_WHATSAPP_NUMBER}?text={quote(msg)}"


def _hub_facets(facets, audience, seg=None):
    """On landing pages the audience is fixed by the URL: point the audience
    chips at the other hub, and the segment's own chip back to the hub."""
    for item in facets.get(P_AUD, []):
        item["url"] = f"/{item['slug']}/"
        item["active"] = item["slug"] == audience
    if seg is not None:
        for item in facets.get(seg["group"], []):
            if item["slug"] == seg["slug"]:
                item["active"] = True
                item["url"] = f"/{audience}/"
    return facets


def _audience_page(request, audience, slug=None):
    seg = None
    if slug is not None:
        retired = RETIRED_SEGMENTS.get((audience, slug))
        if retired:
            return redirect(retired, permanent=True)
        seg = resolve_segment(audience, slug)
        if seg is None:
            raise Http404("Unknown segment")

    try:
        all_products = list_products()
    except DjangoDbError as error:
        logger.warning("Database error on %s landing page: %s", audience, error)
        return render(
            request,
            "audience/segment.html",
            {"error": "The catalog is temporarily unavailable. Please try again shortly.",
             "audience": audience, "copy": HUB_COPY[audience]},
            status=500,
        )

    f = parse_audience_params(request.GET)
    f.aud = audience
    if seg is not None:
        group_list = {"level": f.levels, "branch": f.branches, "ptype": f.ptypes}[seg["group"]]
        if seg["slug"] not in group_list:
            group_list.append(seg["slug"])

    filtered = apply_audience_filter(all_products, f)
    facets = _hub_facets(audience_facets(all_products, f, request), audience, seg)
    # The URL already says college/school (and the segment): don't offer them as removable chips.
    preset = {label_for(audience)} | ({seg["label"]} if seg else set())
    chips = [c for c in active_filter_chips(f, request) if c["label"] not in preset]

    page_obj, base_qs = paginate(request, filtered, PRODUCTS_PER_PAGE)
    summary = build_segment_summary(all_products)[audience]

    if seg is not None:
        heading = _segment_title(audience, seg)
        group_key = {"level": "levels", "branch": "branches", "ptype": "ptypes"}[seg["group"]]
        siblings = [s for s in summary.get(group_key, []) if s["slug"] != seg["slug"] and s["count"]]
        siblings.sort(key=lambda s: -s["count"])
    else:
        heading = HUB_COPY[audience]["h1"]
        siblings = []

    content = {
        "audience": audience,
        "audience_url": f"/{audience}/",
        "audience_info": next(a for a in AUDIENCES if a["slug"] == audience),
        "other_audience": next(a for a in AUDIENCES if a["slug"] != audience),
        "copy": HUB_COPY[audience],
        "segment": seg,
        "heading": heading,
        "page_title": heading if seg else HUB_COPY[audience]["title"],
        "summary": summary,
        "sibling_segments": siblings[:6],
        "request_project_url": _whatsapp_request_url(seg["label"] if seg else label_for(audience)),
        # Results partial (same names as /productlist/)
        "productList": page_obj,
        "page_obj": page_obj,
        "base_qs": base_qs,
        "productListcount": len(filtered),
        "searchQuery": "",
        # Task 16 contract
        "audience_filter": f,
        "facets": facets,
        "active_filters": chips,
        "clear_filters_url": request.path,
        "result_count": len(filtered),
    }
    if isAjaxRequest(request):
        return render(request, "ProductSection/_product_results.html", content)
    content.update(_segment_extras(request, audience, seg, filtered))
    template = "audience/segment.html" if seg else "audience/hub.html"
    return render(request, template, content)


def _top_projects(products, limit=10):
    """Featured first, then projects with a real photo, then newest (list is newest-first)."""
    ranked = sorted(enumerate(products), key=lambda ip: (not ip[1].featured, ip[1].is_placeholder_image, ip[0]))
    return [p for _, p in ranked[:limit]]


def _segment_extras(request, audience, seg, filtered):
    """Task 22: branch intros (AU-01), grade-band notes (AU-02), mini/major split (AU-06)."""
    extra = {}
    if seg is None:
        if audience == "college":
            extra["scale_entries"] = [
                {"label": "Mini project", "icon": "fa-solid fa-screwdriver-wrench",
                 "line": "Smaller builds for 2nd / 3rd year — one clear function you can finish in a few weeks.",
                 "url": "/productlist/?aud=college&scale=mini"},
                {"label": "Major / final-year project", "icon": "fa-solid fa-trophy",
                 "line": "Bigger final-year builds — several modules, testing and a full report.",
                 "url": "/productlist/?aud=college&scale=major"},
            ]
        else:
            extra["band_notes"] = [
                {"slug": slug, "label": label_for(slug), **note}
                for slug, note in audience_content.SCHOOL_BAND_NOTES.items()
            ]
            extra["curriculum_note"] = audience_content.CURRICULUM_NOTE
        return extra

    if audience == "college" and seg["group"] == "branch":
        content = audience_content.BRANCH_CONTENT.get(seg["slug"])
        if content:
            extra["branch_intro"] = [p for p in content["intro"].split("\n\n") if p.strip()]
            extra["branch_faqs"] = [{"q": q, "a": a} for q, a in content["faqs"]]
        extra["top_projects"] = _top_projects(filtered)
    if audience == "school" and seg["group"] == "level":
        note = audience_content.SCHOOL_BAND_NOTES.get(seg["slug"])
        if note:
            extra["band_note"] = note
            extra["curriculum_note"] = audience_content.CURRICULUM_NOTE
        extra["syllabus_projects"] = [p for p in filtered if p.curriculum_list][:12]
    return extra


def _school_projects(limit=8):
    """School projects for the exhibition / teachers pages: real photos first."""
    items = [p for p in list_products() if "school" in p.audience_list]
    items.sort(key=lambda p: (not p.featured, p.is_placeholder_image))
    return items[:limit]


def science_exhibition_guide(request):
    page = request.build_absolute_uri(request.path)
    return render(request, "sections/science_exhibition_guide.html", {
        "steps": audience_content.EXHIBITION_STEPS,
        "school_projects": _school_projects(),
        "band_links": [{"slug": s, "label": label_for(s), "url": f"/school/{s}/"}
                       for s in audience_content.SCHOOL_BAND_NOTES],
        "help_cta": wa_cta(kind="service", title="Science exhibition project help", url=page,
                           audience="School", source="exhibition-guide"),
    })


def for_teachers(request):
    page = request.build_absolute_uri(request.path)
    offerings = []
    for o in audience_content.TEACHER_OFFERINGS:
        offerings.append({**o, "cta": wa_cta(kind="service", title=o["wa_title"], url=page,
                                             audience="School / teacher", source="for-teachers")})
    packages = []
    for t in audience_content.SCHOOL_PACKAGES:
        packages.append({**t, "cta": wa_cta(kind="service", title=f"{t['name']} school package — request a quote",
                                            url=page + "#packages", audience="School",
                                            source="for-teachers-packages")})
    return render(request, "sections/for_teachers.html", {
        "offerings": offerings,
        "packages": packages,
        "school_projects": _school_projects(6),
        "general_cta": wa_cta(kind="service", title="School / teacher enquiry", url=page,
                              audience="School / teacher", source="for-teachers"),
    })


def college_hub(request):
    return _audience_page(request, "college")


def school_hub(request):
    return _audience_page(request, "school")


def college_segment(request, slug):
    return _audience_page(request, "college", slug)


def school_segment(request, slug):
    return _audience_page(request, "school", slug)
