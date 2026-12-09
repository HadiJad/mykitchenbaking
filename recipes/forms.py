"""
recipes/forms.py
Forms of the custom management panel (/panel/).

The 4 site languages each get their own form field
(title_fa, title_en, title_de, title_ar, ...). The template renders
them inside language tabs; empty languages fall back to Persian, then
English (see settings.MODELTRANSLATION_FALLBACK_LANGUAGES).

Video link fields (YouTube / TikTok / Instagram / Facebook) are
optional URL fields - the site shows ONLY the ones that are filled.
"""
from django import forms
from django.utils.translation import gettext_lazy as _

from .models import Category, Recipe, SiteSettings

LANGS = ('fa', 'en', 'de', 'ar')
TRANSLATED_NAMES = ('title', 'description', 'ingredients', 'steps', 'hashtags')

VIDEO_FIELDS = ('video_youtube', 'video_tiktok', 'video_instagram', 'video_facebook')

INPUT_CLASS = {'class': 'input'}


def translated_fields(prefix):
    return tuple(f'{prefix}_{lang}' for lang in LANGS)


class RecipeForm(forms.ModelForm):
    class Meta:
        model = Recipe
        fields = (
            translated_fields('title')
            + translated_fields('description')
            + translated_fields('ingredients')
            + translated_fields('steps')
            + translated_fields('hashtags')
            + VIDEO_FIELDS
            + ('image', 'category', 'is_published')
        )
        widgets = {
            'image': forms.ClearableFileInput(attrs={'class': 'input'}),
            'category': forms.Select(attrs={'class': 'input'}),
            'is_published': forms.CheckboxInput(attrs={'class': 'checkbox'}),
            **{f: forms.URLInput(attrs={'class': 'input', 'dir': 'ltr'}) for f in VIDEO_FIELDS},
        }
        labels = {
            'is_published': _('Published (visible on the site)'),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name in TRANSLATED_NAMES:
            for lang in LANGS:
                field = self.fields[f'{name}_{lang}']
                if isinstance(field.widget, forms.Textarea):
                    field.widget.attrs.update({'class': 'input', 'rows': 6})
                else:
                    field.widget.attrs.update(INPUT_CLASS)
        # Persian is the fallback language - mark it visually as required hint
        self.fields['title_fa'].label_suffix = ''

    def clean(self):
        cleaned = super().clean()
        if not any(cleaned.get(f'title_{lang}') for lang in LANGS):
            self.add_error('title_fa', _('Please enter the title in at least one language.'))
        return cleaned


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = translated_fields('name') + ('order',)
        widgets = {
            'order': forms.NumberInput(attrs={'class': 'input input--small'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for lang in LANGS:
            self.fields[f'name_{lang}'].widget.attrs.update(INPUT_CLASS)


class SiteSettingsForm(forms.ModelForm):
    """Logo + promo video, edited from  /panel/settings/."""

    class Meta:
        model = SiteSettings
        fields = ('logo', 'promo_video')
        widgets = {
            'logo': forms.ClearableFileInput(attrs={'class': 'input'}),
            'promo_video': forms.ClearableFileInput(attrs={'class': 'input'}),
        }
