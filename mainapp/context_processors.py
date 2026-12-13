from urllib.parse import quote

from django.conf import settings


def contact_info(request):
    """
    Site contact numbers for every template.

    Primary:
      contact_phone_display / contact_phone_tel / contact_whatsapp_url
    Alternate:
      contact_phone_alt_display / contact_phone_alt_tel / contact_whatsapp_alt_url
    Both (for loops):
      contact_numbers — list of dicts with display, tel, whatsapp_url, label
    """
    whatsapp_message = quote(settings.CONTACT_WHATSAPP_DEFAULT_MESSAGE)
    primary = {
        "display": settings.CONTACT_PHONE_DISPLAY,
        "tel": settings.CONTACT_PHONE_TEL,
        "whatsapp_url": (
            f"https://wa.me/{settings.CONTACT_WHATSAPP_NUMBER}?text={whatsapp_message}"
        ),
        "label": "Primary",
    }
    alternate = {
        "display": settings.CONTACT_PHONE_ALT_DISPLAY,
        "tel": settings.CONTACT_PHONE_ALT_TEL,
        "whatsapp_url": (
            f"https://wa.me/{settings.CONTACT_WHATSAPP_ALT_NUMBER}?text={whatsapp_message}"
        ),
        "label": "Alternate",
    }
    return {
        "contact_phone_display": primary["display"],
        "contact_phone_tel": primary["tel"],
        "contact_whatsapp_url": primary["whatsapp_url"],
        "contact_phone_alt_display": alternate["display"],
        "contact_phone_alt_tel": alternate["tel"],
        "contact_whatsapp_alt_url": alternate["whatsapp_url"],
        "contact_numbers": [primary, alternate],
    }


def site_admin(request):
    """`is_site_admin` for templates — shows owner-only controls (add/edit links)."""
    from .views._shared import is_site_admin

    return {"is_site_admin": is_site_admin(getattr(request, "user", None))}


def seo_context(request):
    """
    Task 18: page number for paginated <title>s, search-engine verification /
    GA4 ids, and lazily computed live stats + section visibility (only hit the
    DB/cache when a template actually reads them).
    """
    from django.utils.functional import SimpleLazyObject
    from .site_stats import live_sections, live_stats

    try:
        page = int(request.GET.get("page") or 0)
    except (TypeError, ValueError, AttributeError):
        page = 0
    return {
        "seo_page": page if page > 1 else "",
        "google_site_verification": getattr(settings, "GOOGLE_SITE_VERIFICATION", ""),
        "bing_site_verification": getattr(settings, "BING_SITE_VERIFICATION", ""),
        "ga4_measurement_id": getattr(settings, "GA4_MEASUREMENT_ID", ""),
        "live_sections": SimpleLazyObject(live_sections),
        "site_stats": SimpleLazyObject(live_stats),
    }


def task22_context(request):
    """Task 22: site settings (policy numbers, office hours) + live announcements, lazily."""
    from django.utils.functional import SimpleLazyObject

    def _settings():
        from .models import SiteSettings
        try:
            return SiteSettings.current()
        except Exception:  # DB not ready (migrations) — use unsaved defaults
            return SiteSettings()

    def _announcements():
        from .models import SiteAnnouncement
        try:
            return list(SiteAnnouncement.live()[:6])
        except Exception:
            return []

    return {
        "site_settings": SimpleLazyObject(_settings),
        "site_announcements": SimpleLazyObject(_announcements),
    }
