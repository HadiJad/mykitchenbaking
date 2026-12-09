"""
recipes/templatetags/recipe_extras.py
Custom template filters.

- to_lines : split a multiline text into clean, non-empty lines
             (used for ingredients list & numbered steps).
- get_field: access a form field by a dynamically built name
             (used for the per-language tabs of the recipe form).
"""
from django import template

register = template.Library()


@register.filter
def to_lines(value):
    if not value:
        return []
    lines = []
    for raw in str(value).replace('\r', '\n').split('\n'):
        line = raw.strip()
        if line:
            lines.append(line)
    return lines


@register.filter
def get_field(form, field_name):
    try:
        return form[field_name]
    except KeyError:
        return None
