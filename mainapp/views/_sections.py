"""
Shared helpers for the Task 22 homepage / audience / workshop / gallery sections.

wa_cta(...) wraps enquiry.py so every WhatsApp button gets:
    url  – the English wa.me link (the href)
    en / hi / mr – full wa.me links for the language toggle (data-wa-* attributes)
Render with:  href="{{ c.url }}" {% include "sections/_wa_data.html" with c=c %}
"""
from __future__ import annotations

import re
from urllib.parse import quote

from django.conf import settings

from ..enquiry import whatsapp_links, whatsapp_messages_i18n

PUBLIC_SITE_URL = "https://www.handmadeprojects.in"
_LOCAL_HOSTS = {"127.0.0.1", "localhost", "testserver", "0.0.0.0"}


def wa_cta(kind: str = "general", title: str = "", url: str = "", audience: str = "",
           source: str = "", extra: str = "") -> dict:
    kwargs = {"kind": kind, "title": title, "url": url, "audience": audience,
              "source": source, "extra": extra}
    primary = whatsapp_links(**kwargs)[0]["whatsapp_url"]
    number = settings.CONTACT_WHATSAPP_NUMBER
    msgs = whatsapp_messages_i18n(**kwargs)
    out = {lang: f"https://wa.me/{number}?text={quote(text)}" for lang, text in msgs.items()}
    out["en"] = primary
    out["url"] = primary
    return out


def public_base(request) -> str:
    """Absolute site root for printed material: never a local dev host."""
    host = (request.get_host() or "").split(":")[0] if request else ""
    if not host or host in _LOCAL_HOSTS:
        return getattr(settings, "PUBLIC_SITE_URL", PUBLIC_SITE_URL)
    return f"{request.scheme}://{request.get_host()}"


def abs_url(request, path: str) -> str:
    if not path:
        return ""
    if path.startswith(("http://", "https://")):
        return path
    return request.build_absolute_uri(path) if request else path


_YT_ID = re.compile(r"(?:youtu\.be/|v=|/embed/|/shorts/|/live/)([A-Za-z0-9_-]{11})")


def youtube_id(url: str) -> str:
    m = _YT_ID.search(url or "")
    return m.group(1) if m else ""
