"""
recipes/models.py
====================================================
Data models of the project.

- Category    : grouping of recipes (cake, pastry, food, dessert...)
- Recipe      : a single recipe = image + translated text + SEO
                hashtags + optional social video links
- SiteSettings: single row of site-wide options (logo, promo video)

All content fields (title, description, ingredients, steps, hashtags)
are TRANSLATED into 4 languages by django-modeltranslation
(see recipes/translation.py). If the admin fills only one language,
other languages fall back automatically (Persian first, then English).
====================================================
"""
import uuid

from django.db import models
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _


class Category(models.Model):
    """A recipe group shown as filter chips on the home page."""

    name = models.CharField(_('Category name'), max_length=100, blank=True)
    slug = models.SlugField(_('Slug'), max_length=120, unique=True, blank=True)
    order = models.PositiveIntegerField(_('Display order'), default=0)

    class Meta:
        verbose_name = _('Category')
        verbose_name_plural = _('Categories')
        ordering = ['order', 'id']

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.name, allow_unicode=True)
            if not base:
                base = slugify(self.name_fa or '', allow_unicode=True)
            if not base:
                base = f'category-{uuid.uuid4().hex[:6]}'
            slug = base
            counter = 2
            while Category.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f'{base}-{counter}'
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Recipe(models.Model):
    """One recipe card: photo + how-to text + SEO hashtags."""

    category = models.ForeignKey(
        Category,
        verbose_name=_('Category'),
        related_name='recipes',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    title = models.CharField(_('Title'), max_length=200, blank=True)
    description = models.TextField(_('Short description'), blank=True, help_text=_('Shown on the card and used as SEO description.'))
    ingredients = models.TextField(_('Ingredients'), blank=True, help_text=_('One item per line.'))
    steps = models.TextField(_('Preparation steps'), blank=True, help_text=_('One step per line.'))
    hashtags = models.CharField(
        _('SEO hashtags'),
        max_length=500,
        blank=True,
        help_text=_('Comma separated, e.g.: cake, chocolate, dessert'),
    )
    image = models.ImageField(_('Photo'), upload_to='recipes/%Y/%m/')

    # --- Optional social video links (shown ONLY when filled) ---
    video_youtube = models.URLField(
        _('YouTube video link'), max_length=300, blank=True,
        help_text=_('e.g. https://www.youtube.com/watch?v=…'),
    )
    video_tiktok = models.URLField(
        _('TikTok video link'), max_length=300, blank=True,
        help_text=_('e.g. https://www.tiktok.com/@user/video/…'),
    )
    video_instagram = models.URLField(
        _('Instagram video link'), max_length=300, blank=True,
        help_text=_('e.g. https://www.instagram.com/reel/…'),
    )
    video_facebook = models.URLField(
        _('Facebook video link'), max_length=300, blank=True,
        help_text=_('e.g. https://www.facebook.com/watch/…'),
    )

    is_published = models.BooleanField(_('Published'), default=True)
    created_at = models.DateTimeField(_('Created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Updated at'), auto_now=True)

    class Meta:
        verbose_name = _('Recipe')
        verbose_name_plural = _('Recipes')
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    @property
    def keyword_list(self):
        """Hashtags as a clean list - used for <meta name="keywords">."""
        raw = (self.hashtags or '').replace('#', ' ')
        return [h.strip() for h in raw.replace(',', ' ').split() if h.strip()]

    @property
    def youtube_embed_url(self):
        """Embed URL when video_youtube is a real YouTube video link, else ''.

        Search-result URLs (…/results?search_query=…) are not videos, so they
        are excluded from Open Graph / structured data to keep SEO valid.
        """
        from .seo import youtube_embed

        url = youtube_embed(self.video_youtube)
        return url if 'youtube.com/embed/' in url else ''

    @property
    def video_links(self):
        """Only the video links the admin actually filled - in order.

        Used by the template so EMPTY links never appear to visitors.
        Returns a list of dicts: {'name', 'url', 'css'}.
        """
        links = []
        for name, field, css in (
            (_('YouTube'), 'video_youtube', 'youtube'),
            (_('TikTok'), 'video_tiktok', 'tiktok'),
            (_('Instagram'), 'video_instagram', 'instagram'),
            (_('Facebook'), 'video_facebook', 'facebook'),
        ):
            url = (getattr(self, field) or '').strip()
            if url:
                links.append({'name': str(name), 'url': url, 'css': css})
        return links


class SiteSettings(models.Model):
    """Site-wide options - exactly ONE row (edited from the panel).

    - logo        : site logo / favicon (replaceable from the panel)
    - promo_video : advertising video shown on the home page
    - promo_title / promo_text : translated promo section texts
    """

    logo = models.ImageField(
        _('Site logo'), upload_to='site/', blank=True, null=True,
        help_text=_('Recommended: square image, JPG or PNG, at least 256×256 px (max 2 MB).'),
    )
    promo_video = models.FileField(
        _('Promo video'), upload_to='promo/', blank=True, null=True,
        help_text=_('MP4 or WebM, max ~50 MB. Shown on the home page.'),
    )
    updated_at = models.DateTimeField(_('Last updated'), auto_now=True)

    class Meta:
        verbose_name = _('Site settings')
        verbose_name_plural = _('Site settings')

    def __str__(self):
        return _('Site settings')

    @classmethod
    def load(cls):
        """Return the single settings row, creating it if needed."""
        obj = cls.objects.first()
        if obj is None:
            obj = cls.objects.create()
        return obj
