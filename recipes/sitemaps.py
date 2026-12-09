"""
recipes/sitemaps.py
====================================================
XML sitemap entries for search engines:
- the home page
- every published recipe

The public scheme comes from settings.SITE_SCHEME (http by default), so the
sitemap always matches the URLs visitors actually use.
====================================================
"""
from django.conf import settings
from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from .models import Recipe

PUBLIC_PROTOCOL = getattr(settings, 'SITE_SCHEME', 'http')


class StaticViewSitemap(Sitemap):
    protocol = PUBLIC_PROTOCOL
    changefreq = 'daily'
    priority = 1.0

    def items(self):
        return ['home']

    def location(self, item):
        return reverse(item)


class RecipeSitemap(Sitemap):
    protocol = PUBLIC_PROTOCOL
    changefreq = 'weekly'
    priority = 0.8

    def items(self):
        return Recipe.objects.filter(is_published=True)

    def lastmod(self, obj):
        return obj.updated_at

    def location(self, obj):
        return reverse('recipe_detail', args=[obj.pk])
