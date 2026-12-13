from django import template

register = template.Library()


@register.simple_tag(takes_context=True)
def nav_active(context, *url_names):
    """Returns a highlight class when the current view's url_name is one of url_names."""
    request = context.get('request')
    resolver_match = getattr(request, 'resolver_match', None)
    if not resolver_match or resolver_match.url_name not in url_names:
        return ''
    return 'text-brand-700 bg-slate-100 dark:bg-slate-800 dark:text-brand-400'


# GS-01: "By technology" group in the Projects mega-menu (short labels;
# slugs must exist in menu_card.TECHNOLOGIES — the /productlist/?tech= filter).
MENU_TECHNOLOGIES = [
    ("arduino", "Arduino", "fa-solid fa-microchip"),
    ("esp32", "ESP32", "fa-solid fa-wifi"),
    ("raspberry-pi", "Raspberry Pi", "fa-solid fa-server"),
    ("iot", "IoT", "fa-solid fa-tower-broadcast"),
    ("ml-ai", "AI / ML", "fa-solid fa-brain"),
    ("python", "Python", "fa-brands fa-python"),
    ("solar", "Solar", "fa-solid fa-solar-panel"),
    ("robotics", "Robotics", "fa-solid fa-robot"),
]


@register.simple_tag
def tech_nav():
    """[{slug, label, icon, url}] for the mega-menu's technology group."""
    from ..menu_card import TECH_LABELS

    return [
        {"slug": slug, "label": label, "icon": icon, "url": f"/productlist/?tech={slug}"}
        for slug, label, icon in MENU_TECHNOLOGIES
        if slug in TECH_LABELS
    ]


@register.simple_tag
def popular_searches():
    """GS-03 chips: [{label, url}]."""
    from urllib.parse import quote_plus

    from ..views.search import POPULAR_SEARCHES

    return [{"label": t, "url": "/search/?q=" + quote_plus(t)} for t in POPULAR_SEARCHES]


@register.simple_tag
def wa_general_i18n(which="primary"):
    """GS-07: {'en','hi','mr'} wa.me URLs for the general "I have a query" message.

    English keeps the site's default text (settings.CONTACT_WHATSAPP_DEFAULT_MESSAGE)
    so the default href is unchanged; Hindi/Marathi come from enquiry.py.
    """
    from urllib.parse import quote

    from django.conf import settings

    from ..enquiry import whatsapp_url

    number = settings.CONTACT_WHATSAPP_ALT_NUMBER if which == "alt" else settings.CONTACT_WHATSAPP_NUMBER
    return {
        "en": f"https://wa.me/{number}?text={quote(settings.CONTACT_WHATSAPP_DEFAULT_MESSAGE)}",
        "hi": whatsapp_url(number, kind="general", lang="hi"),
        "mr": whatsapp_url(number, kind="general", lang="mr"),
    }


# Task 24: "Browse by category" strip (/productlist/ and /model-craft/). Model Craft is an
# image-only category with its own page, so it is appended here rather than stored as a
# ProductCategory row.
CATEGORY_ICONS = {
    "software": "fa-solid fa-laptop-code",
    "hardware": "fa-solid fa-microchip",
    "electrical": "fa-solid fa-bolt",
    "mechanical": "fa-solid fa-gears",
    "simulation": "fa-solid fa-wave-square",
    "science": "fa-solid fa-flask",
    "craft": "fa-solid fa-palette",
}


@register.inclusion_tag("ProductSection/_category_strip.html")
def category_strip(active=""):
    from django.db import Error as DjangoDbError

    from ..models import ProductCategory

    try:
        cats = list(ProductCategory.objects.filter(is_active=True).order_by("sort_order", "name").only("slug", "name"))
    except DjangoDbError:
        cats = []
    items = [{"label": "All", "url": "/productlist/", "icon": "fa-solid fa-layer-group", "active": not active}]
    items += [{"label": c.name, "url": f"/productlist/?productcat={c.slug}", "icon": CATEGORY_ICONS.get(c.slug, "fa-solid fa-shapes"),
               "active": active == c.slug} for c in cats]
    items.append({"label": "Model Craft", "url": "/model-craft/", "icon": "fa-solid fa-cubes", "active": active == "model-craft",
                  "tag": "Images", "model_craft": True})
    return {"items": items}
