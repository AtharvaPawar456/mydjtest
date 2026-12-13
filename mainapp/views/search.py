import hashlib

from django.core.cache import cache
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import render
from django.urls import NoReverseMatch
from django.views.decorators.http import require_GET

from ..models import (
    InternDetails,
    Businesswebinfo,
    TeamMember,
    AccessoriesProd,
    AicontentProd,
)
from ..product_catalog import ALL_PRODUCT_MODELS, list_products
from ..seo_text import smart_case

# GS-03: fixed "popular searches" chips (search page + empty search dropdown).
POPULAR_SEARCHES = [
    "ESP32", "Arduino", "IoT", "Final year", "Class 8 model", "Solar", "Robotics", "Workshop",
]

SUGGEST_MIN_CHARS = 2
SUGGEST_LIMIT = 5
SUGGEST_TTL = 300  # 5 minutes per query


def global_search(request):
    """
    Searches across products (all category tables), interns, shops, team,
    accessories and AI content.
    """
    q = request.GET.get("q", "").strip()

    results = {
        "products": [],
        "interns": [],
        "shops": [],
        "team": [],
        "accessories": [],
        "aicontent": [],
    }

    if q:
        products = []
        for Model in ALL_PRODUCT_MODELS:
            products.extend(
                list(
                    Model.objects.filter(
                        Q(productname__icontains=q)
                        | Q(prodtags__icontains=q)
                        | Q(highlighttitle__icontains=q)
                    )
                    # timestamp is needed for the sort below; leaving it out of
                    # only() cost one extra query per matched product.
                    .only("prodid", "productname", "mainimgbasetxt", "timestamp")
                    .order_by("-timestamp")[:12]
                )
            )
        products.sort(key=lambda p: p.timestamp, reverse=True)
        results["products"] = products[:12]

        results["interns"] = InternDetails.objects.filter(
            Q(name__icontains=q) | Q(role__icontains=q)
        ).only("internid", "name", "role", "photo_base64")[:12]

        results["shops"] = Businesswebinfo.objects.filter(
            Q(bname__icontains=q) | Q(bcat__icontains=q) | Q(btags__icontains=q),
            is_visible=True,
        ).only("bname", "bcat", "bmainimg")[:12]

        results["team"] = TeamMember.objects.filter(
            Q(name__icontains=q) | Q(role__icontains=q)
        ).only("devid", "name", "role", "photo_base64")[:12]

        results["accessories"] = AccessoriesProd.objects.filter(
            Q(aptitle__icontains=q) | Q(aptag__icontains=q)
        ).only("apid", "aptitle", "apimglink")[:12]

        results["aicontent"] = AicontentProd.objects.filter(
            Q(aititle__icontains=q) | Q(aitag__icontains=q)
        ).only("aiid", "aititle", "aiimglink")[:12]

    total_count = sum(len(v) for v in results.values())

    return render(
        request,
        "systemsetup/search_results.html",
        {
            "query": q,
            "results": results,
            "total_count": total_count,
            "popular_searches": POPULAR_SEARCHES,
        },
    )


def _suggestions(q: str) -> list[dict]:
    """Up to SUGGEST_LIMIT {title, url, kind} matches: projects, workshops, guides."""
    from ..models import Guide, Workshop

    ql = q.lower()
    projects = list_products(search_query=q)
    # Title hits first (prefix before substring); tag/description-only hits last.
    projects.sort(key=lambda p: (not (p.productname or "").lower().startswith(ql),
                                 ql not in (p.productname or "").lower()))
    project_items = [
        {"title": smart_case(p.productname), "url": p.get_absolute_url(), "kind": "project"}
        for p in projects[:SUGGEST_LIMIT]
    ]

    others = []
    try:
        for w in (Workshop.objects.filter(is_published=True)
                  .filter(Q(title__icontains=q) | Q(tagline__icontains=q))
                  .only("slug", "title")[:2]):
            others.append({"title": w.title, "url": w.get_absolute_url(), "kind": "workshop"})
    except Exception:  # table missing (fresh DB)
        pass
    try:
        for g in (Guide.objects.filter(is_published=True)
                  .filter(Q(title__icontains=q) | Q(summary__icontains=q))
                  .only("slug", "title")[:2]):
            try:
                url = g.get_absolute_url()
            except NoReverseMatch:  # guide pages not routed yet
                url = f"/guides/{g.slug}/"
            others.append({"title": g.title, "url": url, "kind": "guide"})
    except Exception:
        pass

    # Keep at least 3 project slots so the list stays project-first.
    n_projects = max(SUGGEST_LIMIT - len(others), 3)
    return (project_items[:n_projects] + others)[:SUGGEST_LIMIT]


@require_GET
def search_suggest(request):
    """GS-02: GET /search/suggest/?q= -> JSON [{title, url, kind}] (max 5, cached 5 min)."""
    q = " ".join((request.GET.get("q") or "").split())[:60]
    if len(q) < SUGGEST_MIN_CHARS:
        return JsonResponse([], safe=False)
    key = "hmp:suggest:" + hashlib.md5(q.lower().encode("utf-8")).hexdigest()
    data = cache.get(key)
    if data is None:
        data = _suggestions(q)
        cache.set(key, data, SUGGEST_TTL)
    response = JsonResponse(data, safe=False)
    response["Cache-Control"] = f"public, max-age={SUGGEST_TTL}"
    return response
