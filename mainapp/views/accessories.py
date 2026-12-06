import logging

from django.db import Error as DjangoDbError
from django.shortcuts import render, get_object_or_404
from django.http import Http404

from ..models import AccessoriesProd
from ._shared import paginate, redirect_to_canonical
from ._coming_soon import coming_soon_or_none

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


def accessoriesView(request, apid, slug=None):
    try:
        accessProd = get_object_or_404(AccessoriesProd, apid=apid)
        canonical_redirect = redirect_to_canonical(request, accessProd)
        if canonical_redirect is not None:
            return canonical_redirect
        return render(request, 'AccessoriesSection/accessprodview.html', {'accessProd': accessProd})
    except Http404:
        raise
    except DjangoDbError as error:
        logger.warning("Database error in accessoriesView(%s): %s", apid, error)
        return render(request, 'AccessoriesSection/accessprodview.html', {'error': "This item is temporarily unavailable. Please try again shortly."}, status=500)
