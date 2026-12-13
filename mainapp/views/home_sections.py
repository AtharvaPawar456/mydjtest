"""
Homepage "menu card" blocks (Task 22, HM-01..HM-07).

Every data-driven block (featured, testimonials, workshops held at, founder
video) returns an empty value when there is nothing real to show, and the
template hides the block. Nothing here invents counts, prices or names.
"""
from __future__ import annotations

import logging

from django.db import DatabaseError

from ._sections import wa_cta, youtube_id

logger = logging.getLogger(__name__)

FEATURED_MAX = 6
HELD_AT_MAX = 12


def intent_tiles(aicontent_live: bool) -> list[dict]:
    tiles = [
        {"key": "intent.final_year", "label": "Final-year project", "sub": "Major projects for BE/BTech & diploma",
         "url": "/productlist/?aud=college&scale=major", "icon": "fa-solid fa-trophy", "tone": "brand"},
        {"key": "intent.mini", "label": "Mini project", "sub": "Smaller builds for 2nd / 3rd year",
         "url": "/productlist/?aud=college&scale=mini", "icon": "fa-solid fa-screwdriver-wrench", "tone": "violet"},
        {"key": "intent.school", "label": "School model", "sub": "Working models & science projects by class",
         "url": "/school/", "icon": "fa-solid fa-school", "tone": "amber"},
        {"key": "intent.workshop", "label": "Workshop for my college", "sub": "40–60 min hands-on sessions on campus",
         "url": "/workshops/", "icon": "fa-solid fa-chalkboard-user", "tone": "emerald"},
        {"key": "intent.internship", "label": "Internship", "sub": "Open roles across tech & content tracks",
         "url": "/internship/opportunities/", "icon": "fa-solid fa-briefcase", "tone": "sky"},
    ]
    if aicontent_live:
        tiles.append({"key": "intent.business", "label": "AI content for my business",
                      "sub": "Posts, videos and copy made with AI tools", "url": "/aicontent/",
                      "icon": "fa-solid fa-wand-magic-sparkles", "tone": "rose"})
    else:
        tiles.append({"key": "intent.business", "label": "For my business / shop",
                      "sub": "Shop showcase pages on HandMadeProjects", "url": "/allshops/",
                      "icon": "fa-solid fa-store", "tone": "rose"})
    return tiles


def services_menu(request, aicontent_live: bool) -> list[dict]:
    """One card per service. Price chips use only true values: Free / Quote."""
    from ..models import WorkshopProgram

    try:
        program = WorkshopProgram.current()
        free_open, free_left = program.is_free_open, program.free_sessions_left
    except DatabaseError:
        free_open, free_left = False, 0
    page = request.build_absolute_uri("/")
    cards = [
        {"title": "Project guides", "desc": "Step-by-step guides with code, circuits and demos.",
         "price": "Free", "price_tone": "free", "cta": "Browse guides", "url": "/productlist/",
         "icon": "fa-solid fa-book-open"},
        {"title": "Kits & custom builds", "desc": "A ready kit or a project built to your changes.",
         "price": "Quote", "price_tone": "quote", "cta": "Ask on WhatsApp", "icon": "fa-solid fa-box-open",
         "wa": wa_cta(kind="service", title="Project kit / custom build", url=page, source="home-services")},
        {"title": "Workshops", "desc": "Hands-on sessions at your college or school.",
         "price": "Free" if free_open else "Quote", "price_tone": "free" if free_open else "quote",
         "note": f"{free_left} free sessions left" if free_open else "",
         "cta": "See workshops", "url": "/workshops/", "icon": "fa-solid fa-chalkboard-user"},
        {"title": "1:1 mentoring", "desc": "Doubt-solving and code reviews while you build.",
         "price": "Quote", "price_tone": "quote", "cta": "Ask on WhatsApp", "icon": "fa-solid fa-user-graduate",
         "wa": wa_cta(kind="service", title="1:1 project mentoring", url=page, source="home-services")},
        {"title": "School packages", "desc": "Class kits, lab setup and teacher training.",
         "price": "Quote", "price_tone": "quote", "cta": "See packages", "url": "/for-teachers/#packages",
         "icon": "fa-solid fa-school"},
    ]
    if aicontent_live:
        cards.append({"title": "AI content", "desc": "AI-made posts and videos for your business.",
                      "price": "Quote", "price_tone": "quote", "cta": "See samples", "url": "/aicontent/",
                      "icon": "fa-solid fa-wand-magic-sparkles"})
    return cards


def featured_items(limit: int = FEATURED_MAX) -> list[dict]:
    """Admin-picked projects (featured=True) + workshops (featured=True)."""
    from ..models import Workshop
    from ..product_catalog import ALL_PRODUCT_MODELS, LISTING_DEFERRED_FIELDS

    projects = []
    for Model in ALL_PRODUCT_MODELS:
        projects.extend(Model.objects.filter(featured=True).defer(*LISTING_DEFERRED_FIELDS))
    projects.sort(key=lambda p: p.updated_at or p.timestamp, reverse=True)
    workshops = list(Workshop.objects.filter(featured=True, is_published=True).order_by("sort_order", "title"))

    items = []
    for p in projects:
        img = p.display_image
        items.append({"kind": "Project", "title": p.productname, "url": p.get_absolute_url(),
                      "image": img if img and img != "*" else "", "static_image": None,
                      "meta": p.category_label, "badge": p.price_label})
    for w in workshops:
        thumb = w.thumb
        items.append({"kind": "Workshop", "title": w.title, "url": w.get_absolute_url(), "image": "",
                      "static_image": thumb, "meta": f"{w.audience_label} · {w.duration_label}", "badge": ""})
    # Interleave so a few workshops still show when many projects are featured.
    if projects and workshops:
        p_items, w_items = items[:len(projects)], items[len(projects):]
        mixed = []
        while p_items or w_items:
            if p_items:
                mixed.append(p_items.pop(0))
            if w_items:
                mixed.append(w_items.pop(0))
        items = mixed
    return items[:limit]


def testimonials(limit: int = 3) -> list:
    from ..models import Testimonial
    return list(Testimonial.objects.filter(is_published=True).order_by("sort_order", "-created_at")[:limit])


def workshops_held_at(limit: int = HELD_AT_MAX) -> list[dict]:
    """Distinct institutions from published sessions that agreed to be named."""
    from django.utils import timezone
    from ..models import WorkshopSession

    seen, out = set(), []
    qs = (WorkshopSession.objects.filter(is_published=True, show_institution=True,
                                         date__lte=timezone.localdate())
          .exclude(institution="").order_by("-date").values_list("institution", "city"))
    for inst, city in qs:
        key = inst.strip().lower()
        if key and key not in seen:
            seen.add(key)
            out.append({"name": inst.strip(), "city": city})
        if len(out) >= limit:
            break
    return out


def founder_video(settings_obj) -> dict | None:
    vid = youtube_id(getattr(settings_obj, "founder_video_url", "") or "")
    if not vid:
        return None
    return {
        "id": vid,
        "thumb": f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg",
        "embed": f"https://www.youtube-nocookie.com/embed/{vid}?autoplay=1&rel=0",
        "watch": f"https://www.youtube.com/watch?v={vid}",
    }


def home_context(request) -> dict:
    from ..models import SiteSettings
    from ..site_stats import section_has_content

    try:
        ai_live = section_has_content("aicontent")
        ctx = {
            "intent_tiles": intent_tiles(ai_live),
            "service_cards": services_menu(request, ai_live),
            "featured_items": featured_items(),
            "home_testimonials": testimonials(),
            "held_at": workshops_held_at(),
            "founder_video": founder_video(SiteSettings.current()),
        }
    except DatabaseError as error:  # never break the homepage
        logger.warning("Homepage sections unavailable: %s", error)
        ctx = {"intent_tiles": intent_tiles(False), "service_cards": [], "featured_items": [],
               "home_testimonials": [], "held_at": [], "founder_video": None}
    return ctx
