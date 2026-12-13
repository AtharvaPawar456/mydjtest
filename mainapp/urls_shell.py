"""Task 22 — Global shell (search suggest, shortlist, compare, language)."""
from django.urls import path

from .views import pwa as pwa_views
from .views import search as search_views

urlpatterns = [
    path('search/suggest/', search_views.search_suggest, name='search_suggest'),
    path('sw.js', pwa_views.service_worker, name='service_worker'),
    path('offline/', pwa_views.offline, name='offline'),
]
