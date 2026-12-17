"""
Site images and PDFs served from GitHub (hmp_assets) instead of Render (Task 27).

Render's free plan includes 5 GB of outbound bandwidth a month, and full-size
covers, workshop images and logos served from /static/ used it up. These files
now live in the hmp_assets repo under ``assets/site/<static path>`` and pages
load them from raw.githubusercontent.com (resized through wsrv.nl by the
``img`` filters), so Render serves no images at all.

``remote_assets.json`` (next to this file) lists every uploaded path, so the
app knows what exists without touching the network. It is rewritten by
``python manage.py sync_remote_assets``; generators (covers, brochures) write
straight into the hmp_assets checkout and then run that command.
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from urllib.parse import quote

from django.conf import settings

REMOTE_BASE = "https://raw.githubusercontent.com/AtharvaPawar456/hmp_assets/refs/heads/main/assets/site/"
MANIFEST = Path(__file__).resolve().parent / "remote_assets.json"

# Static folders / files that are hosted on GitHub instead of Render.
REMOTE_DIRS = ("mainapp/covers", "mainapp/img", "mainapp/brochures")


def hmp_assets_dir() -> Path:
    """Local checkout of the hmp_assets repo (default: a sibling of this project)."""
    configured = getattr(settings, "HMP_ASSETS_DIR", "") or ""
    if configured:
        return Path(configured)
    return Path(settings.BASE_DIR).parent / "hmp_assets"


def site_dir() -> Path:
    """Where static-path files go inside the hmp_assets checkout."""
    return hmp_assets_dir() / "assets" / "site"


@lru_cache(maxsize=1)
def uploaded() -> frozenset:
    try:
        return frozenset(json.loads(MANIFEST.read_text(encoding="utf-8")))
    except (OSError, ValueError):
        return frozenset()


def reload() -> None:
    uploaded.cache_clear()


def remote_url(path: str) -> str | None:
    """GitHub URL for a static-style path such as 'mainapp/img/logo-96.webp', or None."""
    path = (path or "").lstrip("/")
    if path in uploaded():
        return REMOTE_BASE + quote(path, safe="/-_.")
    return None


def site_image(path: str) -> str:
    """GitHub URL when uploaded, else the normal static URL (local fallback)."""
    from django.templatetags.static import static
    return remote_url(path) or static(path)


def is_remote_path(path: str) -> bool:
    return (path or "").lstrip("/") in uploaded()
