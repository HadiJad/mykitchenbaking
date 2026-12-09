"""
recipes/translation.py
====================================================
Registers WHICH model fields are translated into the 4 site
languages (en / de / fa / ar).

For every field listed here django-modeltranslation creates the
columns title_en, title_de, title_fa, title_ar, ... and serves the
value of the visitor's active language automatically (with
fallback to Persian, see settings.MODELTRANSLATION_FALLBACK_LANGUAGES).

HOW TO ADD A NEW TRANSLATED FIELD LATER:
1. Add the field to the model (recipes/models.py).
2. Add its name to the lists below.
3. Run:  python manage.py makemigrations && python manage.py migrate
====================================================
"""
from modeltranslation.translator import TranslationOptions, register

from .models import Category, Recipe


@register(Recipe)
class RecipeTranslationOptions(TranslationOptions):
    fields = ('title', 'description', 'ingredients', 'steps', 'hashtags')


@register(Category)
class CategoryTranslationOptions(TranslationOptions):
    fields = ('name',)
