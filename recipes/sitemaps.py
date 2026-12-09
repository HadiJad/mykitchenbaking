"""
recipes/sitemaps.py
====================================================
XML sitemap entries for search engines:
- the home page
- every published recipe

The project is served over HTTPS, so all sitemap URLs use the https scheme.
====================================================
"""
from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from .models import Recipe


class StaticViewSitemap(Sitemap):
    protocol = 'https'
    changefreq = 'daily'
    priority = 1.0

    def items(self):
        return ['home']

    def location(self, item):
        return reverse(item)


class RecipeSitemap(Sitemap):
    protocol = 'https'
    changefreq = 'weekly'
    priority = 0.8

    def items(self):
        return Recipe.objects.filter(is_published=True)

    def lastmod(self, obj):
        return obj.updated_at

    def location(self, obj):
        return reverse('recipe_detail', args=[obj.pk])
