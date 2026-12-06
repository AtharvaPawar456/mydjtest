"""
Responsive, lightweight images via the wsrv.nl image CDN (Task 15).

Project photos live full-size on raw.githubusercontent.com (0.5-2.7 MB each,
cached for only 5 minutes, no resizing). wsrv.nl fetches the original once,
resizes it, converts it to WebP and serves it from Cloudflare with a 1-year
cache, typically 20-60 KB per image.

Usage:
    {% load image_tags %}
    <img src="{{ url|img:640 }}"
         srcset="{{ url|img_srcset }}" sizes="(min-width: 1024px) 33vw, 100vw"
         onerror="{{ url|img_fallback }}">

Only absolute http(s) URLs are rewritten. data: URIs (legacy base64),
static files and relative URLs are returned unchanged, so every image keeps
working exactly as before.
"""
import re
from html import unescape
from urllib.parse import quote

from django import template
from django.utils.html import escape

register = template.Library()

WSRV_BASE = "https://wsrv.nl/"
DEFAULT_WIDTHS = (320, 640, 960)
QUALITY = 75


def _is_remote(url) -> bool:
    if not isinstance(url, str):
        return False
    url = url.strip()
    if not url.startswith(("http://", "https://")):
        return False
    # Already going through the CDN, or an SVG (vector, nothing to resize).
    if url.startswith(WSRV_BASE) or url.lower().split("?", 1)[0].endswith(".svg"):
        return False
    return True


def cdn_url(url, width=None) -> str:
    """wsrv.nl URL for a remote image, or the URL unchanged when it isn't remote."""
    if not _is_remote(url):
        return url or ""
    url = url.strip()
    params = f"?url={quote(url, safe='')}"
    if width:
        try:
            params += f"&w={int(width)}"
        except (TypeError, ValueError):
            pass
    # &we = never upscale beyond the original's size.
    return f"{WSRV_BASE}{params}&we&output=webp&q={QUALITY}"


@register.filter(name="img")
def img(url, width=640):
    """{{ url|img:400 }} -> resized WebP via wsrv.nl (non-remote URLs unchanged)."""
    return cdn_url(url, width)


@register.filter(name="img_srcset")
def img_srcset(url, widths=None):
    """
    {{ url|img_srcset }} or {{ url|img_srcset:"320,640,960" }} -> srcset string.
    Empty for non-remote URLs (so the plain src is used).
    """
    if not _is_remote(url):
        return ""
    if widths:
        try:
            ws = [int(w) for w in str(widths).split(",") if w.strip()]
        except ValueError:
            ws = list(DEFAULT_WIDTHS)
    else:
        ws = list(DEFAULT_WIDTHS)
    return ", ".join(f"{cdn_url(url, w)} {w}w" for w in ws)


_IMG_TAG_RE = re.compile(r"<img\b([^>]*?)(/?)>", re.IGNORECASE | re.DOTALL)
_SRC_RE = re.compile(r"""\ssrc\s*=\s*(["'])(.*?)\1""", re.IGNORECASE | re.DOTALL)


@register.filter(name="html_imgs")
def html_imgs(html):
    """
    For admin-authored rich-text HTML (product description, intern/team
    metadata, shop info): route each remote <img> through the CDN, lazy-load
    it, and fall back to the original if the CDN fails. Everything else in the
    HTML is returned untouched. Use before |safe:  {{ x|html_imgs|safe }}
    """
    if not html or "<img" not in str(html).lower():
        return html

    def fix(match):
        attrs, selfclose = match.group(1), match.group(2)
        m = _SRC_RE.search(attrs)
        if not m:
            return match.group(0)
        original = unescape(m.group(2)).strip()
        if not _is_remote(original):
            return match.group(0)
        new_src = (
            f' src="{escape(cdn_url(original, 960))}"'
            f' srcset="{escape(img_srcset(original, "480,960,1440"))}"'
            ' sizes="(min-width: 768px) 768px, 100vw"'
        )
        attrs = attrs[: m.start()] + new_src + attrs[m.end():]
        low = attrs.lower()
        if "loading=" not in low:
            attrs += ' loading="lazy"'
        if "decoding=" not in low:
            attrs += ' decoding="async"'
        if "onerror=" not in low:
            attrs += f' onerror="{img_fallback(original)}"'
        return f"<img{attrs}{selfclose}>"

    return _IMG_TAG_RE.sub(fix, str(html))


@register.filter(name="hero_slides_data")
def hero_slides_data(slides):
    """Compact list for json_script: o = original image URL, t = title, u = link."""
    return [
        {"o": s.get("src", ""), "t": s.get("title", ""), "u": s.get("url", "")}
        for s in (slides or [])
    ]


def _js_str(value: str) -> str:
    return value.strip().replace("\\", "\\\\").replace("'", "\\'")


@register.filter(name="img_fallback")
def img_fallback(url):
    """
    onerror handler: if the CDN fails, load the original image instead.
    Returns '' for non-remote URLs (nothing to fall back to).
    """
    if not _is_remote(url):
        return ""
    return escape(
        f"this.onerror=null;this.removeAttribute('srcset');this.src='{_js_str(url)}'"
    )


@register.filter(name="img_onerror")
def img_onerror(url, placeholder=""):
    """
    onerror handler with a final placeholder:
    CDN copy fails -> try the original URL -> if that fails too, show `placeholder`.
    Non-remote URLs go straight to the placeholder.
    """
    ph = _js_str(placeholder or "")
    if not _is_remote(url):
        return escape(f"this.onerror=null;this.src='{ph}'") if ph else ""
    if not ph:
        return img_fallback(url)
    return escape(
        "if(this.dataset.f){this.onerror=null;this.src='%s'}"
        "else{this.dataset.f=1;this.removeAttribute('srcset');this.src='%s'}"
        % (ph, _js_str(url))
    )
