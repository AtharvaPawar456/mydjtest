"""
schema.org CollectionPage + ItemList JSON-LD for listing pages (Task 15).

Usage in a template:
    {% load schema_tags %}
    {% itemlist_schema productList "product" "Engineering projects" %}
    {% category_itemlist_schema "software,hardware" "Engineering project categories" %}

Item URLs come from the model's get_absolute_url() when it has one, otherwise
from the same named URL patterns the templates use for their links, so the
schema follows any URL-structure change automatically.
"""
import json

from django import template
from django.urls import NoReverseMatch, reverse
from django.utils.safestring import mark_safe

register = template.Library()

# kind -> (name attribute, URL name, URL-args builder, image attribute or None)
_KINDS = {
    "product": (
        "productname",
        "productinfo",
        lambda o: [getattr(o, "category_slug", "") or "", o.pk],
        "display_image",
    ),
    "shop": ("bname", "viewshop", lambda o: [o.bname], "bmainimg"),
    "intern": ("name", "intern_profile", lambda o: [o.pk], None),
    "accessory": ("aptitle", "accessories_view", lambda o: [o.pk], "apimglink"),
    "aicontent": ("aititle", "aicontentview", lambda o: [o.pk], "aiimglink"),
    "video": ("videotitle", "video_player", lambda o: [o.pk], None),
}

# Same escaping as Django's json_script: keeps "</script>" etc. from ending the block.
_JSON_ESCAPES = {ord(">"): "\\u003E", ord("<"): "\\u003C", ord("&"): "\\u0026"}


def _absolute(request, path):
    if not path:
        return None
    if path.startswith("http://") or path.startswith("https://"):
        return path
    if request is None:
        return path
    return f"{request.scheme}://{request.get_host()}{path}"


def _item_path(obj, url_name, args_fn):
    get_abs = getattr(obj, "get_absolute_url", None)
    if callable(get_abs):
        try:
            return get_abs()
        except (NoReverseMatch, AttributeError, TypeError, ValueError):
            pass
    try:
        return reverse(url_name, args=args_fn(obj))
    except (NoReverseMatch, AttributeError, TypeError, ValueError):
        return None


def _render(request, page_name, elements):
    data = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": page_name,
        "url": _absolute(request, request.path) if request is not None else None,
        "mainEntity": {
            "@type": "ItemList",
            "numberOfItems": len(elements),
            "itemListElement": elements,
        },
    }
    if data["url"] is None:
        del data["url"]
    payload = json.dumps(data, ensure_ascii=False).translate(_JSON_ESCAPES)
    return mark_safe(f'<script type="application/ld+json">{payload}</script>')


@register.simple_tag(takes_context=True)
def itemlist_schema(context, objects, kind, page_name=""):
    """CollectionPage JSON-LD listing `objects` (typically the current page)."""
    if kind not in _KINDS or objects is None:
        return ""
    name_attr, url_name, args_fn, image_attr = _KINDS[kind]
    request = context.get("request")
    elements = []
    for obj in objects:
        name = str(getattr(obj, name_attr, "") or "").strip()
        url = _absolute(request, _item_path(obj, url_name, args_fn))
        if not name or not url:
            continue
        item = {
            "@type": "ListItem",
            "position": len(elements) + 1,
            "name": name,
            "url": url,
        }
        if image_attr:
            image = str(getattr(obj, image_attr, "") or "").strip()
            if image.startswith("/"):
                # site-relative (e.g. a static branded cover) -> absolute
                image = _absolute(request, image) or ""
            if image.startswith("http://") or image.startswith("https://"):
                item["image"] = image
        elements.append(item)
    if not elements:
        return ""
    return _render(request, page_name, elements)


@register.simple_tag(takes_context=True)
def category_itemlist_schema(context, slugs, page_name=""):
    """CollectionPage JSON-LD for a page that links to product categories."""
    from ..models import ProductCategory

    wanted = [s.strip() for s in str(slugs).split(",") if s.strip()]
    names = dict(
        ProductCategory.objects.filter(slug__in=wanted).values_list("slug", "name")
    )
    request = context.get("request")
    base = reverse("productlist")
    elements = []
    for slug in wanted:
        elements.append({
            "@type": "ListItem",
            "position": len(elements) + 1,
            "name": names.get(slug) or slug.replace("-", " ").title(),
            "url": _absolute(request, f"{base}?productcat={slug}"),
        })
    if not elements:
        return ""
    return _render(request, page_name, elements)
