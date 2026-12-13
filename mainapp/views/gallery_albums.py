"""
/gallery/ albums (Task 22, F6): Sessions · Highlights.

The Projects and Workshops albums were removed at the owner's request (2026-12-13).

Server-side ?album= filtering; the template adds instant JS filtering and a
native <dialog> lightbox. Only real images: placeholder / promo project images
are skipped, and empty albums are not offered.
"""
from __future__ import annotations

from ..models import Homeimgs, WorkshopSession

ALBUMS = [
    {"slug": "sessions", "label": "Sessions", "icon": "fa-solid fa-users"},
    {"slug": "highlights", "label": "Highlights", "icon": "fa-solid fa-star"},
]
ALBUM_SLUGS = {a["slug"] for a in ALBUMS}


def _real(src) -> bool:
    s = (src or "").strip()
    return bool(s) and s != "*" and "promoimg.png" not in s.lower()


def session_items() -> list[dict]:
    out = []
    qs = WorkshopSession.objects.filter(is_published=True).select_related("workshop").order_by("-date")
    for s in qs:
        where = s.institution if s.show_institution else s.city
        caption = " · ".join(x for x in (s.display_title, where, s.date.strftime("%b %Y")) if x)
        url = s.workshop.get_absolute_url() if s.workshop_id and s.workshop.is_published else ""
        for photo in s.photo_list:
            out.append({"album": "sessions", "src": photo, "static": None,
                        "alt": f"{s.display_title} session" + (f" at {where}" if where else ""),
                        "caption": caption, "url": url})
    return out


def highlight_items() -> list[dict]:
    rows = list(Homeimgs.public_qs())
    # Titles are "Slide1".. — not captions. Numbered alt text, no visible caption.
    return [{"album": "highlights", "src": h.imglink, "static": None,
             "alt": f"HandMadeProjects highlight {i}", "caption": "", "url": ""}
            for i, h in enumerate(rows, start=1)]


def gallery_context(request) -> dict:
    album = (request.GET.get("album") or "").strip().lower()
    groups = {
        "sessions": session_items(),
        "highlights": highlight_items(),
    }
    if album not in ALBUM_SLUGS or not groups.get(album):
        album = ""
    total = sum(len(v) for v in groups.values())
    chips = [{"slug": "", "label": "All", "icon": "fa-solid fa-layer-group", "count": total,
              "url": "/gallery/", "active": album == ""}]
    for a in ALBUMS:
        n = len(groups[a["slug"]])
        if n:
            chips.append({**a, "count": n, "url": f"/gallery/?album={a['slug']}", "active": album == a["slug"]})
    if album:
        items = groups[album]
    else:
        items = [it for a in ALBUMS for it in groups[a["slug"]]]
    current = next((c for c in chips if c["active"]), chips[0])
    return {
        "album": album,
        "album_label": current["label"] if album else "",
        "album_chips": chips,
        "gallery_items": items,
        "gallery_total": total,
    }
