import logging

from django.db import Error as DjangoDbError
from django.shortcuts import render, get_object_or_404
from django.http import Http404

from ..models import AccessoriesProd
from ._shared import paginate, redirect_to_canonical
from ._coming_soon import coming_soon_or_none
from ._sections import wa_cta

logger = logging.getLogger(__name__)

ACCESSORIES_PER_PAGE = 24


def accessoriesProjects(request):
    soon = coming_soon_or_none(request, "accessories")
    if soon is not None:
        return soon
    try:
        accessProd = AccessoriesProd.objects.all().order_by('-timestamp')
        page_obj, base_qs = paginate(request, accessProd, ACCESSORIES_PER_PAGE)
        return render(request, 'AccessoriesSection/accessprodlist.html', {'accessProd': page_obj, 'page_obj': page_obj, 'base_qs': base_qs})
    except DjangoDbError as error:
        logger.warning("Database error in accessoriesProjects: %s", error)
        return render(request, 'AccessoriesSection/accessprodlist.html', {'accessProd': [], 'error': "Accessories are temporarily unavailable. Please try again shortly."}, status=500)


STOCK_SCHEMA = {
    "in-stock": "https://schema.org/InStock",
    "on-order": "https://schema.org/BackOrder",
    "out": "https://schema.org/OutOfStock",
}


def stock_info(acc) -> dict:
    """SV-02 availability label for an accessory."""
    status = acc.stock_status or "on-order"
    days = acc.ships_in_days
    return {
        "status": status,
        "label": acc.get_stock_status_display(),
        "ships": (f"Usually ships in {days} day{'s' if days != 1 else ''}" if days and status != "out" else ""),
        "schema": STOCK_SCHEMA.get(status, "https://schema.org/BackOrder"),
    }


def used_in_projects(apid: int, limit: int = 12) -> list:
    """SV-01: projects whose BOM lists this accessory as acc:<id>."""
    from ..product_catalog import ALL_PRODUCT_MODELS

    out = []
    needle = f"acc:{apid}"
    for Model in ALL_PRODUCT_MODELS:
        for p in Model.objects.filter(bom__icontains=needle).only(
                "prodid", "productname", "mainimgbasetxt", "bom", "timestamp"):
            if any(r["accessory_id"] == apid for r in p.bom_rows):
                out.append(p)
    out.sort(key=lambda p: p.timestamp, reverse=True)
    return out[:limit]


def accessoriesView(request, apid, slug=None):
    try:
        accessProd = get_object_or_404(AccessoriesProd, apid=apid)
        canonical_redirect = redirect_to_canonical(request, accessProd)
        if canonical_redirect is not None:
            return canonical_redirect
        page = request.build_absolute_uri(accessProd.get_absolute_url())
        return render(request, 'AccessoriesSection/accessprodview.html', {
            'accessProd': accessProd,
            'used_in': used_in_projects(accessProd.apid),
            'stock': stock_info(accessProd),
            'wa': wa_cta(kind="accessory", title=accessProd.aptitle, url=page, source="accessory-page"),
        })
    except Http404:
        raise
    except DjangoDbError as error:
        logger.warning("Database error in accessoriesView(%s): %s", apid, error)
        return render(request, 'AccessoriesSection/accessprodview.html', {'error': "This item is temporarily unavailable. Please try again shortly."}, status=500)
