"""
recipes/admin.py
Built-in Django admin (available under /django-admin/ for advanced
maintenance). The daily-content panel is the custom /panel/ area,
but everything here can also be used to manage content.
"""
from modeltranslation.admin import TranslationAdmin, TranslationStackedInline

from django.contrib import admin

from .models import Category, Recipe, SiteSettings


@admin.register(Category)
class CategoryAdmin(TranslationAdmin):
    list_display = ('name', 'slug', 'order')
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Recipe)
class RecipeAdmin(TranslationAdmin):
    list_display = ('title', 'category', 'is_published', 'created_at')
    list_filter = ('category', 'is_published', 'created_at')
    search_fields = ('title', 'hashtags', 'ingredients')
    date_hierarchy = 'created_at'
    fieldsets = (
        (None, {'fields': ('title', 'description', 'image', 'category', 'is_published')}),
        ('Content', {'fields': ('ingredients', 'steps')}),
        ('Video links', {'fields': ('video_youtube', 'video_tiktok', 'video_instagram', 'video_facebook')}),
        ('SEO', {'fields': ('hashtags',)}),
    )


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    list_display = ('logo', 'promo_video', 'updated_at')
