"""
Task 22 catalog extras: collections (PL-07), year titles (PL-08), compare (PL-09),
shortlist (PL-10), Markdown twins (SE-08) and printable QR posters.

Routed from mainapp/urls_catalog.py (not re-exported from views/__init__.py).
"""
from __future__ import annotations

import hashlib
import logging

from django.conf import settings
from django.core.cache import cache
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .. import enquiry
from ..audience_data import BRANCHES, label_for
from ..models import Collection, Workshop
from ..product_catalog import (
    collection_products,
    get_product_or_404,
    list_products,
    parse_refs,
    products_by_refs,
)

logger = logging.getLogger(__name__)

YEAR_SLUG = "project-titles-2026-27"
YEAR_LABEL = "2026-27"
MAX_COMPARE = 3
MAX_SHORTLIST = 20


# ---------------------------------------------------------------- collections

def collection_list(request):
    pool = list_products()
    rows = []
    year = None
    for c in Collection.objects.filter(is_published=True):
        items = collection_products(c, pool)
        if c.kind == "year":
            year = {"collection": c, "count": len(items)}
            continue
        if items:
            rows.append({"collection": c, "count": len(items), "thumbs": items[:3]})
    return render(request, "catalog/collection_list.html", {"rows": rows, "year": year})


def collection_detail(request, slug):
    c = get_object_or_404(Collection, slug=slug, is_published=True)
    if c.kind == "year":
        return redirect("year_titles", permanent=True)
    pool = list_products()
    items = collection_products(c, pool)
    others = [o for o in Collection.objects.filter(is_published=True, kind="curated").exclude(pk=c.pk)][:8]
    return render(request, "catalog/collection_detail.html", {
        "collection": c,
        "productList": items,
        "other_collections": others,
    })


def _year_collection():
    c = Collection.objects.filter(slug=YEAR_SLUG, is_published=True).first()
    if c is None:  # sensible default until load_collections has run
        c = Collection(slug=YEAR_SLUG, kind="year", title=f"Final-year project titles {YEAR_LABEL}",
                       audience="college", level="final-year", limit=0)
    return c


def year_titles(request):
    c = _year_collection()
    items = collection_products(c, list_products())
    groups = []
    for br in BRANCHES:
        members = [p for p in items if br["slug"] in p.branch_list]
        if members:
            groups.append({"slug": br["slug"], "label": br["label"], "items": members})
    other = [p for p in items if not p.branch_list]
    if other:
        groups.append({"slug": "other", "label": "Other branches", "items": other})
    return render(request, "catalog/year_titles.html", {
        "collection": c,
        "groups": groups,
        "total": len(items),
        "year_label": YEAR_LABEL,
        "updated": max((p.last_updated for p in items if p.last_updated), default=timezone.now()),
    })


# ---------------------------------------------------------------- compare + shortlist

def compare(request):
    refs = parse_refs(request.GET.get("ids", ""), limit=MAX_COMPARE)
    products = products_by_refs(refs)
    return render(request, "catalog/compare.html", {
        "products": products,
        "too_few": len(products) < 2,
        "max_compare": MAX_COMPARE,
    })


def shortlist(request):
    return render(request, "catalog/shortlist.html", {"max_shortlist": MAX_SHORTLIST})


def shortlist_share_url(request, products) -> str:
    lines = [f"• {p.productname} — {request.build_absolute_uri(p.get_absolute_url())}" for p in products]
    return enquiry.whatsapp_url(kind="list", title=f"My project shortlist ({len(products)})",
                                extra="\n".join(lines), source="shortlist")


def shortlist_cards(request):
    """Server-rendered cards for the refs stored in localStorage (?ids=cat:id,…)."""
    products = products_by_refs(parse_refs(request.GET.get("ids", ""), limit=MAX_SHORTLIST))
    refs = ",".join(p.ref for p in products[:MAX_COMPARE])
    return render(request, "catalog/_shortlist_cards.html", {
        "productList": products,
        "compare_url": f"/compare/?ids={refs}" if len(products) >= 2 else "",
        "share_url": shortlist_share_url(request, products) if products else "",
    })


# ---------------------------------------------------------------- Markdown twin (SE-08)

def _md_escape(text) -> str:
    return str(text or "").replace("\r", "").strip()


def project_markdown(request, category_slug, prod_id):
    from ..content_defaults import default_faq
    from ..models import SiteSettings
    from .product import derived_abstract, plain_excerpt

    product = get_product_or_404(category_slug, prod_id)
    url = request.build_absolute_uri(product.get_absolute_url())
    abstract = (product.abstract or "").strip() or derived_abstract(product.prodinfo, 600) \
        or plain_excerpt(product.highlighttitle)
    out = [f"# {_md_escape(product.productname)}", ""]
    if product.highlighttitle and product.highlighttitle != "*":
        out += [f"> {_md_escape(product.highlighttitle)}", ""]
    from ..templatetags.price_filters import price_display
    facts = [
        ("Category", product.category_label),
        ("Difficulty", product.get_difficulty_display()),
        ("Build time", product.build_time_label),
        ("Price", price_display(product)),
        ("Offering", product.offering_label),
        ("Level", ", ".join(product.level_labels)),
        ("Branches", ", ".join(product.branch_labels)),
        ("Type", product.build_type_label),
        ("Updated", product.last_updated.strftime("%b %Y") if product.last_updated else ""),
    ]
    out += ["## Quick facts", ""] + [f"- **{k}:** {v}" for k, v in facts if v] + [""]
    if abstract:
        out += ["## Summary", "", abstract, ""]
    if product.included_list:
        out += ["## What's included", ""] + [f"- {i['label']}" for i in product.included_list] + [""]
    if product.bom_rows:
        out += ["## Components", "", "| Qty | Part | Purpose | Approx. price |", "|---|---|---|---|"]
        out += [f"| {r['qty']} | {r['part']} | {r['purpose']} | {r['price']} |" for r in product.bom_rows]
        out.append("")
    if product.application_list:
        out += ["## Applications", ""] + [f"- {a}" for a in product.application_list] + [""]
    try:
        site = SiteSettings.current()
    except Exception:  # pragma: no cover - DB not ready
        site = SiteSettings()
    faq = product.faq_list or default_faq(product, site)
    if faq:
        out += ["## FAQ", ""]
        for qa in faq:
            out += [f"**{qa['q']}**", "", qa["a"], ""]
    out += ["---", "", f"Canonical: {url}", f"WhatsApp: https://wa.me/{settings.CONTACT_WHATSAPP_NUMBER}", ""]
    resp = HttpResponse("\n".join(out), content_type="text/markdown; charset=utf-8")
    resp["Link"] = f'<{url}>; rel="canonical"'
    resp["X-Robots-Tag"] = "noindex"
    return resp


# ---------------------------------------------------------------- QR posters

def qr_svg(url: str) -> str:
    """Inline SVG QR code for `url`, cached (segno is pure Python)."""
    key = "qr-svg:" + hashlib.sha1(url.encode("utf-8")).hexdigest()
    svg = cache.get(key)
    if svg is None:
        import segno

        svg = segno.make(url, error="m").svg_inline(
            scale=10, border=2, dark="#0f172a", light="#ffffff", omitsize=True,
            svgclass="qr-code", title=None,
        )
        cache.set(key, svg, 60 * 60 * 24 * 30)
    return svg


def _poster_ctx(request, *, title, subtitle, image, facts, path, kind, item_title):
    url = request.build_absolute_uri(path)
    return {
        "poster_title": title,
        "poster_subtitle": subtitle,
        "poster_image": image,
        "poster_facts": [f for f in facts if f and f[1]][:3],
        "poster_url": url,
        "qr_svg": qr_svg(url),
        "item_path": path,
        "wa_url": enquiry.whatsapp_url(kind=kind, title=item_title, url=url, source="qr-poster"),
    }


def project_poster(request, category_slug, prod_id):
    from ..templatetags.price_filters import price_display

    p = get_product_or_404(category_slug, prod_id)
    ctx = _poster_ctx(
        request,
        title=p.productname,
        subtitle=p.highlighttitle if p.highlighttitle != "*" else "",
        image=p.display_image,
        facts=[("Difficulty", p.get_difficulty_display()), ("Build time", p.build_time_label),
               ("Price", price_display(p)), ("Level", ", ".join(label_for(s) for s in p.level_list[:2]))],
        path=p.get_absolute_url(),
        kind="project",
        item_title=p.productname,
    )
    ctx["back_url"] = p.get_absolute_url()
    return render(request, "catalog/poster.html", ctx)


def workshop_poster(request, slug):
    w = Workshop.objects.filter(slug=slug, is_published=True).first()
    if w is None:
        raise Http404("Workshop not found")
    thumb = w.thumb
    ctx = _poster_ctx(
        request,
        title=w.title,
        subtitle=w.tagline,
        image=(thumb["src"] if thumb else w.image),
        facts=[("Duration", w.duration_label), ("For", w.audience_label),
               ("Batch", w.batch_label), ("Mode", ", ".join(w.mode_labels))],
        path=w.get_absolute_url(),
        kind="workshop",
        item_title=w.title,
    )
    ctx["back_url"] = w.get_absolute_url()
    return render(request, "catalog/poster.html", ctx)
