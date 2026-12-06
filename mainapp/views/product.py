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
from ..audience_query import filter_context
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
        products, audience_ctx = filter_context(request, products)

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
        productCtaContactNumbers = build_product_cta_contact_numbers(
            product.productname or "this project",
            projectAbsoluteUrl,
        )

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
