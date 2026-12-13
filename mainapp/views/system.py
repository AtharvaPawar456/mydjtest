import random

from django.shortcuts import render, redirect
from django.contrib.auth import logout

from ..audience_data import AUDIENCES
from ..audience_query import segment_summary
from ..hero_images import hero_slides
from ..models import Homeimgs, ProductCategory
from ..product_catalog import get_product_model
from ._shared import randomSample
from . import home_sections


def _featured_category_cards():
    """
    One card per active catalog category, with a random project from that
    category's dedicated product table.

    Skip placeholder promo images: any mainimgbasetxt containing 'promoimg.png'
    is excluded so the homepage only features real project photos.
    """
    cards = []
    categories = ProductCategory.objects.filter(is_active=True).order_by(
        "sort_order", "name"
    )
    for cat in categories:
        Model = get_product_model(cat.slug)
        product = None
        if Model is not None:
            qs = (
                Model.objects.all()
                .only(
                    "prodid",
                    "productname",
                    "highlighttitle",
                    "mainimgbasetxt",
                )
                .exclude(mainimgbasetxt__icontains="promoimg.png")
            )
            # Prefer projects that have a real non-promo image
            with_img = qs.exclude(mainimgbasetxt__in=["", "*"])
            pool = list(with_img.values_list("prodid", flat=True))
            # Do not fall back to promo-only / missing-image rows for featured
            if pool:
                product = Model.objects.filter(prodid=random.choice(pool)).first()
        cards.append({"category": cat, "product": product})
    return cards


def _audience_home_context():
    """College / School switch + bento data for the homepage (Task 16)."""
    segments = segment_summary()
    ordered = [segments[a["slug"]] for a in AUDIENCES if a["slug"] in segments]
    switch_items = [
        {
            "slug": a["slug"],
            "label": a["label"],
            "icon": a["icon"],
            "url": f"/{a['slug']}/",
            "active": i == 0,
        }
        for i, a in enumerate(AUDIENCES)
    ]
    return {
        "audience_segments": segments,
        "audience_segment_list": ordered,
        "audience_switch_items": switch_items,
    }


def welcome(request):
    slides = hero_slides()
    return render(
        request,
        "systemsetup/welcome.html",
        {
            "featured_category_cards": _featured_category_cards(),
            "hero_software_slides": slides["software"],
            "hero_hardware_slides": slides["hardware"],
            **_audience_home_context(),
            **home_sections.home_context(request),
        },
    )


def dashboard(request):
    home_images = randomSample(Homeimgs.public_qs(), limit=10)
    return render(request, "systemsetup/herosection.html", {"home_images": home_images})


def gallery(request):
    from . import gallery_albums
    return render(request, "systemsetup/gallery.html", gallery_albums.gallery_context(request))


def contactus(request):
    return render(request, "systemsetup/contactus.html")


def aboutus(request):
    return render(request, "systemsetup/aboutus.html")


def logoutView(request):
    logout(request)
    return redirect("/")
