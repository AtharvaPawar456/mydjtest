"""Task 22 — Catalog extras (collections, year titles, compare, shortlist, QR posters, markdown twins)."""
from django.urls import path

from .views import catalog, model_craft as model_craft_views

urlpatterns = [
    path('collections/', catalog.collection_list, name='collection_list'),
    path('collections/<slug:slug>/', catalog.collection_detail, name='collection_detail'),
    path('project-titles-2026-27/', catalog.year_titles, name='year_titles'),
    path('model-craft/', model_craft_views.model_craft, name='model_craft'),
    path('compare/', catalog.compare, name='compare'),
    path('shortlist/', catalog.shortlist, name='shortlist'),
    path('shortlist/cards/', catalog.shortlist_cards, name='shortlist_cards'),
    path('md/<slug:category_slug>/<int:prod_id>/', catalog.project_markdown, name='project_markdown'),
    path('poster/project/<slug:category_slug>/<int:prod_id>/', catalog.project_poster, name='project_poster'),
    path('poster/workshop/<slug:slug>/', catalog.workshop_poster, name='workshop_poster'),
]
