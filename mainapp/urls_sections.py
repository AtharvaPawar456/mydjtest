"""Task 22 — Audiences, workshops, services, gallery extras."""
from django.urls import path

from .views import audience as audience_views
from .views import workshops as workshop_views

urlpatterns = [
    path('science-exhibition-guide/', audience_views.science_exhibition_guide, name='science_exhibition_guide'),
    path('for-teachers/', audience_views.for_teachers, name='for_teachers'),
    path('workshops/<slug:slug>/brochure/', workshop_views.workshop_brochure, name='workshop_brochure'),
]
