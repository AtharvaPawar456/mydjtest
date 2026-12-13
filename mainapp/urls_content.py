"""Task 22 — Content pages (guides, glossary, learning paths, calculators, policies, llms.txt)."""
from django.urls import path

from .views import content

urlpatterns = [
    path('guides/', content.guide_list, name='guide_list'),
    path('guides/<slug:slug>/', content.guide_detail, name='guide_detail'),
    path('glossary/', content.glossary, name='glossary'),
    path('learning-paths/', content.learning_path_list, name='learning_path_list'),
    path('learning-paths/<slug:slug>/', content.learning_path_detail, name='learning_path_detail'),
    path('tools/', content.calculator_list, name='calculator_list'),
    path('tools/<slug:slug>/', content.calculator_detail, name='calculator_detail'),
    path('project-report-templates/', content.report_templates, name='report_templates'),
    path('challenges/', content.challenges, name='challenges'),
    path('policies/', content.policies, name='policies'),
    path('llms.txt', content.llms_txt, name='llms_txt'),
]
