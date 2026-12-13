from django.urls import include, path
from django.views.generic import RedirectView
from . import views
from . import seo_views

urlpatterns = [
    path('robots.txt', seo_views.robots_txt, name='robots_txt'),
    path('sitemap.xml', seo_views.sitemap_xml, name='sitemap_xml'),

    path('', views.welcome, name='welcome'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('edit_hero_images/', views.edit_hero_images, name='edit_hero_images'),
    path('contactus/', views.contactus, name='contactus'),
    path('aboutus/', views.aboutus, name='aboutus'),
    path('privacy-policy/', views.privacy_policy, name='privacy_policy'),
    path('terms-of-service/', views.terms_of_service, name='terms_of_service'),
    path('ourteam/', views.our_team, name='our_team'),
    path('ourteam/profile/', views.team_member_profile, name='team_member_profile'),
    path('internship/', views.internship_listing, name='internship_listing'),
    # Detail pages: canonical URL is <id>-<slug>/ (Task 15). The bare <id>/ form
    # shares the URL name so old reverse() calls still resolve; the view
    # 301-redirects it (and any stale slug) to the canonical URL.
    path('internship/profile/<int:intern_id>-<slug:slug>/', views.intern_profile, name='intern_profile'),
    path('internship/profile/<int:intern_id>/', views.intern_profile, name='intern_profile'),
    path('internship/opportunities/', views.internship_opportunities, name='internship_opportunities'),
    # College / School audience landing pages (Task 16)
    path('college/', views.college_hub, name='college_hub'),
    path('college/<slug:slug>/', views.college_segment, name='college_segment'),
    path('school/', views.school_hub, name='school_hub'),
    path('school/<slug:slug>/', views.school_segment, name='school_segment'),
    # Workshops for colleges & schools (Task 17)
    path('workshops/', views.workshop_list, name='workshop_list'),
    path('workshops/<slug:slug>/', views.workshop_detail, name='workshop_detail'),
    # Old category pages: permanent redirects. The old URL names stay
    # reversible so existing {% url %} links keep working (one 301 hop).
    path('engineering-projects/', RedirectView.as_view(url='/college/', permanent=True, query_string=True),
         name='engineering_projects_category'),
    path('kids-projects/', RedirectView.as_view(url='/school/', permanent=True, query_string=True),
         name='kids_projects'),
    path('youtube-projects/', views.youtube_projects, name='youtube_projects'),
    path('video-player/<int:video_id>/', views.video_player, name='video_player'),
    path('add-video/', views.add_video, name='add_video'),
    path('gallery/', views.gallery, name='gallery'),
    path('search/', views.global_search, name='global_search'),


    # Accessories
    path('accessories/', views.accessoriesProjects, name='accessories_projects'),
    path('accessoriesview/<int:apid>-<slug:slug>/', views.accessoriesView, name='accessories_view'),
    path('accessoriesview/<int:apid>/', views.accessoriesView, name='accessories_view'),

    # aicontent
    path('aicontent/', views.aicontentList, name='aicontentlist'),
    path('aicontent/<int:aiid>-<slug:slug>/', views.aicontentView, name='aicontentview'),
    path('aicontent/<int:aiid>/', views.aicontentView, name='aicontentview'),



    path('logout/', views.logoutView, name='logout'),

    # Legacy alias: /products used to 404 (real catalog is /productlist/)
    path(
        'products/',
        RedirectView.as_view(pattern_name='productlist', permanent=True),
        name='products_redirect',
    ),
    path(
        'products',
        RedirectView.as_view(pattern_name='productlist', permanent=True),
    ),
    path('productlist/', views.productlist, name='productlist'),
    # Canonical product page: /productinfo/<category>/<id>-<slug>/
    path(
        'productinfo/<slug:category_slug>/<int:prod_id>-<slug:slug>/',
        views.productinfo,
        name='productinfo',
    ),
    # Previous canonical form, same URL name -> 301 to the slugged URL
    path(
        'productinfo/<slug:category_slug>/<int:prod_id>/',
        views.productinfo,
        name='productinfo',
    ),
    # Legacy: /productinfo/<id>/ -> 301 to the canonical URL
    path('productinfo/<int:prod_id>/', views.productinfo, name='productinfo_legacy'),
    # Must stay after the legacy int route: a bare number is also a valid slug.
    # /productinfo/<category>/ (no id) -> that category's list
    path(
        'productinfo/<slug:category_slug>/',
        views.productinfo_category_redirect,
        name='productinfo_category',
    ),
    path(
        'edit-product/<slug:category_slug>/<int:prod_id>/',
        views.edit_product,
        name='edit_product',
    ),
    path('edit-product/<int:prod_id>/', views.edit_product, name='edit_product_legacy'),


    path('earn-tasks/', views.activeEarnTasksView, name='active_earn_tasks'),

    path('affiliateinfo/', views.affiliateinfo, name='affiliateinfo'),

    
    # Businesses
    path('allshops/', views.viewAllShop, name='viewallshop'),
    path('shop/<str:shopname>/', views.viewShop, name='viewshop'),
    

    # Admin --------------------------------------------
    path('analysis/', views.analysis, name='analysis'),
    
    path('addproduct/', views.addproduct, name='addproduct'),
    path('add-developer/', views.add_developer, name='add_developer'),
    path('add-intern/', views.add_intern, name='add_intern'),
    path('edit-developer/<int:member_id>/', views.edit_developer, name='edit_developer'),
    # path('getproductdetails/', views.getproductdetails, name='getproductdetails'),

    # Task 22 feature modules (one per area so parallel work doesn't collide)
    path('', include('mainapp.urls_shell')),
    path('', include('mainapp.urls_catalog')),
    path('', include('mainapp.urls_sections')),
    path('', include('mainapp.urls_content')),
]
