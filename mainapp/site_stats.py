"""
Live site numbers and section visibility (Task 18).

- live_stats(): real counts from the DB (cached 10 min) with display strings
  rounded DOWN ("199" -> "190+"), so the site never overstates itself.
- section_has_content(name): whether an optional section (accessories,
  aicontent, youtube, earntasks) has anything real to show. Empty sections
  are hidden from nav/footer/sitemap and render a noindex "coming soon" page.
"""
from __future__ import annotations

from django.apps import apps
from django.core.cache import cache
from django.db import DatabaseError
from django.db.models.signals import post_delete, post_save

STATS_TTL = 600
SECTIONS_TTL = 60

SECTION_NAMES = ("accessories", "aicontent", "youtube", "earntasks")


def nice_floor(n: int) -> str:
    """Display a count without overstating it: 7 -> '7', 47 -> '40+', 199 -> '190+'."""
    n = int(n or 0)
    if n < 10:
        return str(n)
    if n < 1000:
        floor = (n // 10) * 10
        return f"{floor}+" if floor < n else str(n)
    floor = (n // 100) * 100
    return f"{floor:,}+" if floor < n else f"{n:,}"


def _count_sections() -> dict:
    from .models import AccessoriesProd, AicontentProd, YTvideos, EarnTask

    return {
        "accessories": AccessoriesProd.objects.exists(),
        "aicontent": AicontentProd.objects.exists(),
        "youtube": YTvideos.objects.exists(),
        # EarnTask has no end-date field: `estatus` is the source of truth.
        "earntasks": EarnTask.objects.filter(estatus__iexact="active").exists(),
    }


def live_sections() -> dict:
    data = cache.get("hmp:live_sections")
    if data is None:
        try:
            data = _count_sections()
        except DatabaseError:
            # Don't hide anything (or cache a guess) while the DB is unhappy.
            return {name: True for name in SECTION_NAMES}
        cache.set("hmp:live_sections", data, SECTIONS_TTL)
    return data


def section_has_content(name: str) -> bool:
    return bool(live_sections().get(name, True))


def _compute_stats() -> dict:
    from .audience_data import split_slugs, BRANCH_SLUGS, SCHOOL_LEVEL_SLUGS
    from .product_catalog import ALL_PRODUCT_MODELS

    projects = 0
    categories = 0
    branches, bands = set(), set()
    for Model in ALL_PRODUCT_MODELS:
        rows = list(Model.objects.values_list("branches", "levels"))
        if rows:
            categories += 1
        projects += len(rows)
        for br, lv in rows:
            branches.update(s for s in split_slugs(br) if s in BRANCH_SLUGS)
            bands.update(s for s in split_slugs(lv) if s in SCHOOL_LEVEL_SLUGS)

    workshops = 0
    try:
        Workshop = apps.get_model("mainapp", "Workshop")
    except LookupError:
        Workshop = None
    if Workshop is not None:
        try:
            qs = Workshop.objects.all()
            if any(f.name == "is_published" for f in Workshop._meta.fields):
                qs = qs.filter(is_published=True)
            workshops = qs.count()
        except Exception:  # table not migrated yet
            workshops = 0

    raw = {
        "projects": projects,
        "categories": categories,
        "branches": len(branches),
        "school_bands": len(bands),
        "workshops": workshops,
    }
    return {**raw, "display": {k: nice_floor(v) for k, v in raw.items()}}


def live_stats() -> dict:
    data = cache.get("hmp:live_stats")
    if data is None:
        data = _compute_stats()
        cache.set("hmp:live_stats", data, STATS_TTL)
    return data


def clear_caches() -> None:
    cache.delete_many(["hmp:live_stats", "hmp:live_sections"])


def _invalidate(sender, **kwargs):
    clear_caches()


def connect_cache_invalidation() -> None:
    """Called from MainappConfig.ready(): any content change refreshes the numbers."""
    from .models import AccessoriesProd, AicontentProd, EarnTask, YTvideos
    from .product_catalog import ALL_PRODUCT_MODELS

    models = [AccessoriesProd, AicontentProd, EarnTask, YTvideos, *ALL_PRODUCT_MODELS]
    try:
        models.append(apps.get_model("mainapp", "Workshop"))
    except LookupError:
        pass
    for model in models:
        uid = f"hmp-stats-{model._meta.label_lower}"
        post_save.connect(_invalidate, sender=model, dispatch_uid=uid + "-save")
        post_delete.connect(_invalidate, sender=model, dispatch_uid=uid + "-delete")
