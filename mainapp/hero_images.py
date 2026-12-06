"""
Image pools for the two homepage hero cards ("Software & AI projects" and
"IoT & hardware kits").

Each card cycles through REAL project photos instead of a static template
image. Pools are built from the catalog, cached for a few minutes, and
shuffled on every request so each page load shows a different set.

Placeholder images (task 8 used ``promoimg.png`` for projects that have no
real photo yet) are always excluded.
"""
from __future__ import annotations

import random

from django.core.cache import cache
from django.urls import NoReverseMatch, reverse

from .models import Project_Hardware, Project_Software
from .product_media import parse_media_list
from .seo_text import smart_case

CACHE_KEY = "hero_image_pools:v1"
CACHE_SECONDS = 10 * 60

HARDWARE_SLIDES = 25
SOFTWARE_SLIDES = 25
# At most this many photos from the same project per card, so the rotation
# shows a variety of projects rather than one project's whole gallery.
MAX_PER_PROJECT = 2

PLACEHOLDER_MARKERS = ("promoimg", "placeholder", "placehold.co")


def _is_real_photo(src: str | None) -> bool:
    if not src:
        return False
    src = src.strip()
    if not src.startswith(("http://", "https://")):
        return False
    low = src.lower()
    return not any(marker in low for marker in PLACEHOLDER_MARKERS)


def _product_url(product) -> str:
    getter = getattr(product, "get_absolute_url", None)
    if callable(getter):
        try:
            return getter()
        except NoReverseMatch:
            pass
    try:
        return reverse(
            "productinfo",
            kwargs={"category_slug": product.category_slug, "prod_id": product.prodid},
        )
    except NoReverseMatch:
        return reverse("productlist") + f"?productcat={product.category_slug}"


def _pool_for(Model, include_gallery: bool) -> list[dict]:
    """All real photos of a product table: [{src, title, url, key}]."""
    entries: list[dict] = []
    fields = ["prodid", "productname", "mainimgbasetxt"]
    if include_gallery:
        fields.append("gallery")
    for product in Model.objects.only(*fields):
        title = smart_case((product.productname or "").strip())
        url = _product_url(product)
        seen: set[str] = set()
        srcs = [product.mainimgbasetxt]
        if include_gallery:
            srcs += [
                item["src"]
                for item in parse_media_list(product.gallery)
                if item.get("is_image") and not item.get("is_video")
            ]
        for src in srcs:
            if not _is_real_photo(src):
                continue
            src = src.strip()
            if src in seen:
                continue
            seen.add(src)
            entries.append({"src": src, "title": title, "url": url, "key": product.prodid})
    return entries


def _build_pools() -> dict:
    return {
        "hardware": _pool_for(Project_Hardware, include_gallery=True),
        "software": _pool_for(Project_Software, include_gallery=True),
    }


def get_pools() -> dict:
    pools = cache.get(CACHE_KEY)
    if pools is None:
        pools = _build_pools()
        cache.set(CACHE_KEY, pools, CACHE_SECONDS)
    return pools


def _pick(entries: list[dict], limit: int, rng: random.Random) -> list[dict]:
    """Random selection, capped per project; the first slide is always a different project from the second."""
    shuffled = list(entries)
    rng.shuffle(shuffled)
    per_project: dict = {}
    picked: list[dict] = []
    for entry in shuffled:
        if per_project.get(entry["key"], 0) >= MAX_PER_PROJECT:
            continue
        per_project[entry["key"]] = per_project.get(entry["key"], 0) + 1
        picked.append(entry)
        if len(picked) >= limit:
            break
    return picked


def hero_slides(rng: random.Random | None = None) -> dict:
    """Fresh random selection for one page load: {'software': [...], 'hardware': [...]}."""
    rng = rng or random.Random()
    pools = get_pools()
    return {
        "software": _pick(pools.get("software", []), SOFTWARE_SLIDES, rng),
        "hardware": _pick(pools.get("hardware", []), HARDWARE_SLIDES, rng),
    }
