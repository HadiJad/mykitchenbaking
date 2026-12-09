"""
config/urls.py
Root URL configuration.
- ""            -> recipes app (public site + management panel)
- /django-admin/ -> built-in Django admin (advanced maintenance)
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.contrib.sitemaps.views import sitemap
from django.urls import include, path, re_path
from django.views.static import serve as static_serve

from recipes.sitemaps import RecipeSitemap, StaticViewSitemap
from recipes.views import robots_txt, video_sitemap

sitemaps = {
    'static': StaticViewSitemap,
    'recipes': RecipeSitemap,
}

urlpatterns = [
    path('django-admin/', admin.site.urls),

    # SEO endpoints
    path('sitemap.xml', sitemap, {'sitemaps': sitemaps}, name='sitemap'),
    path('video-sitemap.xml', video_sitemap, name='video_sitemap'),
    path('robots.txt', robots_txt, name='robots_txt'),

    # Panel login / logout (custom template)
    path('panel/login/', auth_views.LoginView.as_view(
        template_name='registration/login.html'), name='panel_login'),
    path('panel/logout/', auth_views.LogoutView.as_view(), name='panel_logout'),

    path('', include('recipes.urls')),
]

# Uploaded files (logo, recipe photos, promo videos). Served by Django in every
# mode because the project may live under /root, which Nginx (www-data) cannot
# read. Nginx simply proxies these requests to Gunicorn. Static files are
# handled by WhiteNoise (see MIDDLEWARE in settings.py).
urlpatterns += [
    re_path(r'^media/(?P<path>.*)$', static_serve,
            {'document_root': settings.MEDIA_ROOT}),
]

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
