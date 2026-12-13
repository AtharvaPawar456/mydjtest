import logging
import re
from html import unescape
from urllib.parse import quote

from django.conf import settings
from django.db import Error as DjangoDbError
from django.shortcuts import render
from django.utils.html import strip_tags
from django.http import Http404
from ..models import ProductCategory
from ..product_categories_data import canonical_slug
from ..product_catalog import (
    get_product_model,
    get_product_or_404,
    find_product_by_id,
    list_products,
)
from ..project_documents import parse_documents
from ..product_media import (
    build_carousel_images,
    find_block_diagram_url,
    parse_media_list,
)
from ..audience_query import (
    P_OFFERING, P_SCALE, P_TECH, P_TYPE,
    catalog_facets,
    filter_context,
    parse_audience_params,
)
from ..product_catalog import SORTS, SORT_LABELS, parse_sort, sort_products
from .. import enquiry
from ._shared import isAjaxRequest, paginate, redirect_to_canonical

logger = logging.getLogger(__name__)

PRODUCTS_PER_PAGE = 24

# Option A — accepted WhatsApp prefill for project detail CTAs
PRODUCT_WHATSAPP_MSG_TEMPLATE = (
    "Hi HandMadeProjects,\n\n"
    "I'm following this guide:\n\n"
    "{project_name}\n"
    "{project_url}\n\n"
    "I'd like some mentoring help / have a doubt while building it."
)


def build_product_cta_contact_numbers(project_name: str, project_url: str) -> list[dict]:
    """Primary + alternate contacts with product-specific WhatsApp prefill (Option A)."""
    message = PRODUCT_WHATSAPP_MSG_TEMPLATE.format(
        project_name=project_name or "your project",
        project_url=project_url or "",
    )
    encoded = quote(message)
    return [
        {
            "display": settings.CONTACT_PHONE_DISPLAY,
            "tel": settings.CONTACT_PHONE_TEL,
            "whatsapp_url": (
                f"https://wa.me/{settings.CONTACT_WHATSAPP_NUMBER}?text={encoded}"
            ),
            "label": "Primary",
        },
        {
            "display": settings.CONTACT_PHONE_ALT_DISPLAY,
            "tel": settings.CONTACT_PHONE_ALT_TEL,
            "whatsapp_url": (
                f"https://wa.me/{settings.CONTACT_WHATSAPP_ALT_NUMBER}?text={encoded}"
            ),
            "label": "Alternate",
        },
    ]


def resolve_category(value: str):
    """Resolve ?productcat= to a ProductCategory row (canonical or legacy slug)."""
    raw = (value or "").strip()
    if not raw:
        return None
    slug = canonical_slug(raw)
    cat = ProductCategory.objects.filter(is_active=True, slug__iexact=slug).first()
    if cat:
        return cat
    for c in ProductCategory.objects.filter(is_active=True):
        if c.matches_query(raw) or c.matches_query(slug):
            return c
    return None


def getQuickFilters(category_slug_or_obj):
    """Hashtag sub-filters from ProductCategory.hashtags."""
    if not category_slug_or_obj:
        return []
    if isinstance(category_slug_or_obj, ProductCategory):
        return category_slug_or_obj.hashtag_list
    try:
        cat = resolve_category(str(category_slug_or_obj))
    except DjangoDbError as error:
        logger.warning("Quick filter lookup failed: %s", error)
        return []
    return cat.hashtag_list if cat else []


def productlist(request):
    try:
        category_raw = request.GET.get("productcat", "").strip()
        searchQuery = request.GET.get("q", "").strip()
        if category_raw.lower() == "model-craft":
            # Model Craft is an image-only category (Task 23), not a product table.
            from django.shortcuts import redirect
            return redirect("model_craft", permanent=True)

        active_category = resolve_category(category_raw)
        category = (
            active_category.slug
            if active_category
            else (canonical_slug(category_raw) if category_raw else "")
        )

        # Unknown slug that doesn't map to a model → empty list
        if category and get_product_model(category) is None and not active_category:
            products = []
        else:
            products = list_products(
                category_slug=category or None,
                search_query=searchQuery,
            )

        # College / School audience filter (Task 16): facets are computed on the
        # category/search-scoped list, then the list is narrowed.
        f = parse_audience_params(request.GET)
        scoped = products
        products, audience_ctx = filter_context(request, scoped, f)
        active_sort = parse_sort(request.GET.get("sort"))
        products = sort_products(products, active_sort)

        productListcount = len(products)
        page_obj, base_qs = paginate(request, products, PRODUCTS_PER_PAGE)
        quickFilters = getQuickFilters(active_category or category)

        content = {
            "productList": page_obj,
            "page_obj": page_obj,
            "base_qs": base_qs,
            "productListcount": productListcount,
            "searchQuery": searchQuery,
            "quickFilters": quickFilters,
            "active_productcat": category,
            "category_display_name": (
                active_category.name if active_category else (category or "")
            ),
            "catalog_categories": ProductCategory.objects.filter(is_active=True),
            **audience_ctx,
            # Task 22: type / technology / kit-guide / size chips, sort, share list
            "catalog_facets": catalog_facets(scoped, f, request),
            "catalog_rows": CATALOG_ROWS,
            "sort_options": sort_options(request, active_sort),
            "active_sort": active_sort,
            "sort_label": SORT_LABELS[active_sort],
            "share_list_url": share_list_url(
                request, productListcount, audience_ctx.get("active_filters"),
                searchQuery, active_category.name if active_category else category,
            ),
        }

        template = (
            "ProductSection/_product_results.html"
            if isAjaxRequest(request)
            else "ProductSection/productlist.html"
        )
        return render(request, template, content)

    except DjangoDbError as error:
        logger.warning("Database error in productlist: %s", error)
        return render(
            request,
            "ProductSection/productlist.html",
            {"error": "The catalog is temporarily unavailable. Please try again shortly."},
            status=500,
        )


CATALOG_ROWS = [(P_TYPE, "Type"), (P_TECH, "Tech"), (P_OFFERING, "Offering"), (P_SCALE, "Size")]


def sort_options(request, active_sort: str) -> list[dict]:
    """PL-01 sort links: other params kept, page dropped; 'new' is the default (no param)."""
    out = []
    for slug, label in SORTS:
        qd = request.GET.copy()
        qd.pop("page", None)
        qd.pop("sort", None)
        if slug != "new":
            qd["sort"] = slug
        qs = qd.urlencode()
        out.append({"slug": slug, "label": label, "active": slug == active_sort,
                    "url": f"{request.path}?{qs}" if qs else request.path})
    return out


def share_list_url(request, count, chips, search_query="", category_name="") -> str:
    """PL-11: WhatsApp link sharing the current filtered list URL (page dropped)."""
    qd = request.GET.copy()
    qd.pop("page", None)
    qs = qd.urlencode()
    url = request.build_absolute_uri(request.path + (f"?{qs}" if qs else ""))
    bits = [c["label"] for c in (chips or [])]
    if category_name:
        bits.insert(0, category_name)
    if search_query:
        bits.append(f"“{search_query}”")
    title = f"{' · '.join(bits) + ' projects' if bits else 'Project list'} ({count})"
    return enquiry.whatsapp_url(kind="list", title=title, url=url, source="project-list")


def productinfo_category_redirect(request, category_slug):
    """/productinfo/<category>/ has no page of its own: send people to that category's list.
    Unknown categories stay a 404."""
    from django.shortcuts import redirect
    from django.urls import reverse

    slug = canonical_slug(category_slug)
    if slug == "model-craft":
        return redirect("model_craft", permanent=True)
    if not ProductCategory.objects.filter(slug=slug).exists():
        raise Http404("Unknown category")
    return redirect(f"{reverse('productlist')}?productcat={quote(slug)}", permanent=True)


def productinfo(request, prod_id, category_slug=None, slug=None):
    try:
        if category_slug:
            product = get_product_or_404(category_slug, prod_id)
        else:
            # Legacy URL /productinfo/<id>/ — resolve across category tables
            product = find_product_by_id(prod_id)
            if product is None:
                raise Http404("Product not found")

        # Old /<category>/<id>/ and /<id>/ forms, stale slugs and legacy
        # category aliases all 301 to /productinfo/<category>/<id>-<slug>/.
        canonical_redirect = redirect_to_canonical(request, product)
        if canonical_redirect is not None:
            return canonical_redirect

        seoKeywords = set()

        def extractKeywords(text):
            if not text:
                return []
            # prodinfo is stored HTML: strip tags/entities first so the meta
            # keywords don't pick up fragments like "<li>" or "src=https://…".
            plain = unescape(strip_tags(text))
            return [
                word.lower()
                for word in re.findall(r"[A-Za-z0-9][A-Za-z0-9+#-]*", plain)
                if len(word) > 3
            ]

        galleryItems = parse_media_list(product.gallery)
        componentItems = parse_media_list(getattr(product, "components", None))
        productYTlinks = [
            link.strip()
            for link in (product.ytlinks or "").replace("\n", ";").split(";")
            if link.strip() and link.strip() != "*"
        ]
        productDocuments = parse_documents(getattr(product, "documents", None))
        carouselImages = build_carousel_images(product.display_image, galleryItems)
        blockDiagramUrl = find_block_diagram_url(
            galleryItems, mainimg=product.mainimgbasetxt
        )
        # Absolute URL for About .txt branding, share, and WhatsApp CTA prefill
        projectAbsoluteUrl = request.build_absolute_uri(product.get_absolute_url())
        productCtaContactNumbers = project_contact_numbers(product, projectAbsoluteUrl)

        seoKeywords.update(extractKeywords(product.productname))
        seoKeywords.update(extractKeywords(product.highlighttitle))
        seoKeywords.update(extractKeywords(product.prodinfo))
        if product.category_label:
            seoKeywords.add(product.category_label.lower())

        seoKeywords.update(
            [
                "engineering guide",
                "iot guide",
                "student project guide",
                "diy tutorial",
                "how to build",
                "step by step guide",
                "learning project",
                "hands on project",
            ]
        )

        content = {
            **detail_context(request, product, projectAbsoluteUrl, componentItems,
                             galleryItems, productDocuments, blockDiagramUrl, carouselImages),
            "product": product,
            "galleryItems": galleryItems,
            "componentItems": componentItems,
            "carouselImages": carouselImages,
            "blockDiagramUrl": blockDiagramUrl,
            "productYTlinks": productYTlinks,
            "productDocuments": productDocuments,
            "projectAbsoluteUrl": projectAbsoluteUrl,
            "productCtaContactNumbers": productCtaContactNumbers,
            "seoKeywords": ", ".join(sorted(seoKeywords)),
            "product_category_slug": product.category_slug,
        }
        return render(request, "ProductSection/productinfo.html", content)

    except Http404:
        raise
    except DjangoDbError as error:
        logger.warning("Database error in productinfo(%s): %s", prod_id, error)
        return render(
            request,
            "ProductSection/productinfo.html",
            {
                "error": "This project is temporarily unavailable. Please try again shortly."
            },
            status=500,
        )


# ---------------------------------------------------------------- Task 22 detail page ("menu card")

def project_audience_text(product) -> str:
    labels = product.level_labels[:2]
    if labels:
        return ", ".join(labels)
    return "School" if product.is_school else "College"


def project_contact_numbers(product, abs_url: str) -> list[dict]:
    """Primary + alternate WhatsApp CTAs (enquiry.py) with EN/HI/MR wa.me URLs for the language toggle."""
    kw = dict(kind="project", title=product.productname or "this project", url=abs_url,
              audience=project_audience_text(product), source="project-page")
    links = enquiry.whatsapp_links(**kw)
    texts = enquiry.whatsapp_messages_i18n(**kw)
    numbers = (settings.CONTACT_WHATSAPP_NUMBER, settings.CONTACT_WHATSAPP_ALT_NUMBER)
    for link, number in zip(links, numbers):
        for lang, text in texts.items():
            link[f"wa_{lang}"] = f"https://wa.me/{number}?text={quote(text)}"
    return links


_ABSTRACT_RE = re.compile(r"<h[1-6][^>]*>\s*(?:abstract|summary|overview|introduction)\s*:?\s*</h[1-6]>(.*?)(?=<h[1-6]|$)", re.I | re.S)
_PARA_RE = re.compile(r"<p[^>]*>(.*?)</p>", re.I | re.S)


def derived_abstract(html, limit: int = 300) -> str:
    """PD-02 fallback: the prodinfo 'Abstract' section, else its first real paragraph, else its start."""
    html = html or ""
    m = _ABSTRACT_RE.search(html)
    if m and plain_excerpt(m.group(1), limit):
        return plain_excerpt(m.group(1), limit)
    for para in _PARA_RE.findall(html):
        text = plain_excerpt(para, limit)
        if len(text) >= 80:
            return text
    return plain_excerpt(html, limit)


def plain_excerpt(html, limit: int = 300) -> str:
    text = re.sub(r"\s+", " ", unescape(strip_tags(html or ""))).strip()
    if text in ("", "*"):
        return ""
    if len(text) <= limit:
        return text
    cut = text[:limit].rsplit(" ", 1)[0].rstrip(",.;:—-")
    return cut + "…"


def _abs(request, url: str) -> str:
    if not url or url.startswith(("http://", "https://", "data:")):
        return url
    return request.build_absolute_uri(url)


def product_jsonld(request, product, abs_url: str, abstract: str) -> str:
    """TechArticle JSON-LD (SE-02). offers only when a real fixed price exists; free guides
    say isAccessibleForFree instead of inventing a price."""
    import json

    data = {
        "@context": "https://schema.org",
        "@type": "TechArticle",
        "headline": (product.productname or "")[:110],
        "description": abstract or (product.highlighttitle if product.highlighttitle != "*" else product.productname),
        "image": _abs(request, product.display_image),
        "author": {"@type": "Organization", "name": "HandMadeProjects"},
        "publisher": {"@type": "Organization", "name": "HandMadeProjects"},
        "mainEntityOfPage": abs_url,
        "about": product.category_label or "Engineering guide",
        "proficiencyLevel": product.get_difficulty_display(),
    }
    if product.timestamp:
        data["datePublished"] = product.timestamp.date().isoformat()
    if product.last_updated:
        data["dateModified"] = product.last_updated.date().isoformat()
    if product.price_value is not None:
        data["offers"] = {
            "@type": "Offer",
            "url": abs_url,
            "price": product.price_value,
            "priceCurrency": "INR",
            "availability": "https://schema.org/InStock",
            "seller": {"@type": "Organization", "name": "HandMadeProjects"},
        }
    elif not product.is_premium and product.offering != "kit":
        data["isAccessibleForFree"] = True
    return json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")


def detail_context(request, product, abs_url, componentItems, galleryItems, documents,
                   block_diagram_url, carousel) -> dict:
    from ..content_defaults import default_faq, default_viva
    from ..models import AccessoriesProd, SiteSettings
    from ..product_catalog import related_products

    try:
        site = SiteSettings.current()
    except DjangoDbError:
        site = SiteSettings()

    abstract = (product.abstract or "").strip()
    abstract_is_derived = not abstract
    if not abstract:
        abstract = derived_abstract(product.prodinfo) or plain_excerpt(product.highlighttitle)

    bom = product.bom_rows
    acc_ids = [r["accessory_id"] for r in bom if r["accessory_id"]]
    accessories = AccessoriesProd.objects.in_bulk(acc_ids) if acc_ids else {}
    for r in bom:
        acc = accessories.get(r["accessory_id"])
        r["accessory_url"] = acc.get_absolute_url() if acc else ""

    faq = product.faq_list or default_faq(product, site)
    viva = product.viva_list or default_viva(product)
    applications = product.application_list
    related = related_products(product)
    circuit = (product.circuit_diagram or "").strip()
    in_use = (product.in_use_photo or "").strip()

    show = {
        "summary": bool(abstract),
        "included": bool(product.included_list),
        "diagrams": bool(block_diagram_url or circuit or in_use or product.simulation_url),
        "components": bool(bom or componentItems),
        "applications": bool(applications),
        "documents": bool(documents),
        "gallery": bool(galleryItems),
        "details": bool(product.prodinfo and product.prodinfo != "*"),
        "viva": bool(viva),
        "faq": bool(faq),
        "delivery": True,
        "related": bool(related),
    }
    labels = [
        ("summary", "Quick answer"), ("included", "What's included"), ("diagrams", "Diagrams"),
        ("components", "Components"), ("applications", "Applications"), ("documents", "Documents"),
        ("gallery", "Gallery"), ("details", "About this project"), ("viva", "Viva questions"),
        ("faq", "FAQ"), ("delivery", "Delivery & support"), ("related", "Related projects"),
    ]
    toc = [{"id": k, "label": v} for k, v in labels if show[k]]

    hero = carousel[0]["display_src"] if carousel else product.display_image
    customise_url = enquiry.whatsapp_url(
        kind="customise", title=product.productname, url=abs_url,
        audience=project_audience_text(product), source="project-page",
    )
    from django.urls import reverse
    return {
        "show": show,
        "toc": toc,
        "abstract_text": abstract,
        "abstract_is_derived": abstract_is_derived,
        "bom": bom,
        "faq_items": faq,
        "viva_items": viva,
        "applications": applications,
        "related_products": related,
        "circuit_diagram": circuit,
        "in_use_photo": in_use,
        "hero_image": hero,
        "customise_url": customise_url,
        "site_policy": site,
        "product_jsonld": product_jsonld(request, product, abs_url, abstract),
        "markdown_url": reverse("project_markdown", args=[product.category_slug, product.prodid]),
        "poster_url": reverse("project_poster", args=[product.category_slug, product.prodid]),
    }
