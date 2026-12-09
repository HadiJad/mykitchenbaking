"""
recipes/views.py
====================================================
All views of the project:

PUBLIC SITE
- home          : recipe grid + search + category filter + pagination
- recipe_detail : one recipe (photo, ingredients, steps, hashtags, SEO)

LANGUAGE SWITCHING
- set_language  : GET /set-lang/<code>/?next=... sets the language
                  cookie for the WHOLE project and redirects back.

MANAGEMENT PANEL (/panel/, staff only)
- panel_dashboard : stats + recipe table + categories manager
- recipe_create / recipe_update / recipe_delete : content CRUD
- category_add / category_delete
- panel_settings  : site logo + promo video (SiteSettings)
====================================================
"""
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import HttpResponse, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.html import strip_tags
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils.translation import check_for_language, gettext_lazy as _
from django.views.decorators.http import require_POST

from .context_processors import SITE_NAME
from .forms import CategoryForm, RecipeForm, SiteSettingsForm
from .models import Category, Recipe, SiteSettings
from .seo import json_ld, text_lines, youtube_embed

# The searchable (translated) fields - used to build the search query.
_SEARCH_FIELDS = ('title', 'description', 'ingredients', 'hashtags')


def staff_required(view):
    """Allow only logged-in staff users into the panel."""
    return login_required(user_passes_test(lambda u: u.is_staff)(view))


# ----------------------------------------------------------------------
# PUBLIC SITE
# ----------------------------------------------------------------------
def home(request):
    recipes = Recipe.objects.filter(is_published=True)

    q = request.GET.get('q', '').strip()
    if q:
        query = Q()
        for field in _SEARCH_FIELDS:
            for lang_code, _name in settings.LANGUAGES:
                query |= Q(**{f'{field}_{lang_code}__icontains': q})
        recipes = recipes.filter(query)

    cat_slug = request.GET.get('cat', '').strip()
    active_category = None
    if cat_slug:
        active_category = get_object_or_404(Category, slug=cat_slug)
        recipes = recipes.filter(category=active_category)

    paginator = Paginator(recipes, 9)  # 9 cards per page (3 x 3 grid)
    page_obj = paginator.get_page(request.GET.get('page'))

    displayed = list(page_obj.object_list)
    home_ld = ''
    if displayed:
        home_ld = json_ld({
            '@context': 'https://schema.org',
            '@type': 'ItemList',
            'name': str(_('Latest recipes')),
            'itemListElement': [
                {
                    '@type': 'ListItem',
                    'position': position,
                    'url': request.build_absolute_uri(
                        reverse('recipe_detail', args=[recipe.pk])
                    ),
                    'name': recipe.title,
                }
                for position, recipe in enumerate(displayed, start=1)
            ],
        })

    context = {
        'page_obj': page_obj,
        'recipes': page_obj.object_list,
        'categories': Category.objects.all(),
        'q': q,
        'active_category': active_category,
        'home_ld': home_ld,
    }
    return render(request, 'home.html', context)


def recipe_detail(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk, is_published=True)
    related = (
        Recipe.objects.filter(is_published=True, category=recipe.category)
        .exclude(pk=recipe.pk)[:3]
    )

    recipe_url = request.build_absolute_uri()
    image_url = request.build_absolute_uri(recipe.image.url)
    recipe_obj = {
        '@type': 'Recipe',
        'name': recipe.title,
        'description': strip_tags(recipe.description or ''),
        'url': recipe_url,
        'mainEntityOfPage': recipe_url,
        'image': [image_url],
        'datePublished': recipe.created_at.isoformat(),
        'dateModified': recipe.updated_at.isoformat(),
        'author': {'@type': 'Organization', 'name': SITE_NAME},
        'publisher': {
            '@type': 'Organization',
            'name': SITE_NAME,
            'url': request.build_absolute_uri('/'),
        },
        'keywords': ', '.join(recipe.keyword_list),
    }
    if recipe.category:
        recipe_obj['recipeCategory'] = recipe.category.name

    ingredients = text_lines(recipe.ingredients)
    if ingredients:
        recipe_obj['recipeIngredient'] = ingredients

    steps = text_lines(recipe.steps)
    if steps:
        recipe_obj['recipeInstructions'] = [
            {'@type': 'HowToStep', 'position': position, 'text': line}
            for position, line in enumerate(steps, start=1)
        ]

    if recipe.video_youtube:
        recipe_obj['video'] = {
            '@type': 'VideoObject',
            'name': recipe.title,
            'description': strip_tags(recipe.description or recipe.title),
            'thumbnailUrl': [image_url],
            'uploadDate': recipe.created_at.isoformat(),
            'contentUrl': recipe.video_youtube,
            'embedUrl': youtube_embed(recipe.video_youtube),
        }

    breadcrumb_items = [
        {
            '@type': 'ListItem',
            'position': 1,
            'name': str(_('Home')),
            'item': request.build_absolute_uri('/'),
        },
    ]
    if recipe.category:
        breadcrumb_items.append({
            '@type': 'ListItem',
            'position': 2,
            'name': recipe.category.name,
            'item': request.build_absolute_uri(f'/?cat={recipe.category.slug}'),
        })
    breadcrumb_items.append({
        '@type': 'ListItem',
        'position': len(breadcrumb_items) + 1,
        'name': recipe.title,
        'item': recipe_url,
    })
    recipe_ld = json_ld({
        '@context': 'https://schema.org',
        '@graph': [
            recipe_obj,
            {'@type': 'BreadcrumbList', 'itemListElement': breadcrumb_items},
        ],
    })

    return render(request, 'detail.html', {
        'recipe': recipe,
        'related': related,
        'recipe_ld': recipe_ld,
    })


def robots_txt(request):
    """Dynamic robots.txt so the sitemap URL always matches the live domain."""
    lines = [
        'User-agent: *',
        'Allow: /',
        'Disallow: /panel/',
        'Disallow: /django-admin/',
        'Disallow: /set-lang/',
        '',
        f'Sitemap: {request.build_absolute_uri("/sitemap.xml")}',
    ]
    return HttpResponse('\n'.join(lines), content_type='text/plain; charset=utf-8')


# ----------------------------------------------------------------------
# LANGUAGE SWITCHING (cookie based -> works for every page of the site)
# ----------------------------------------------------------------------
def set_language(request, lang_code):
    if lang_code not in dict(settings.LANGUAGES):
        return HttpResponseBadRequest('Unknown language')

    next_url = request.GET.get('next') or request.META.get('HTTP_REFERER') or '/'
    if not url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        next_url = '/'

    response = redirect(next_url)
    response.set_cookie(settings.LANGUAGE_COOKIE_NAME, lang_code, max_age=365 * 86400)
    return response


# ----------------------------------------------------------------------
# MANAGEMENT PANEL
# ----------------------------------------------------------------------
@staff_required
def panel_dashboard(request):
    settings_obj = SiteSettings.load()
    context = {
        'recipes': Recipe.objects.select_related('category').order_by('-created_at'),
        'categories': Category.objects.all(),
        'category_form': CategoryForm(),
        'settings_obj': settings_obj,
        'total_recipes': Recipe.objects.count(),
        'published_recipes': Recipe.objects.filter(is_published=True).count(),
        'total_categories': Category.objects.count(),
    }
    return render(request, 'panel/dashboard.html', context)


@staff_required
def recipe_create(request):
    if request.method == 'POST':
        form = RecipeForm(request.POST, request.FILES)
        if form.is_valid():
            recipe = form.save()
            messages.success(request, _('The recipe "%s" was created successfully.') % recipe.title)
            return redirect('panel_dashboard')
        messages.error(request, _('Please fix the errors in the form.'))
    else:
        form = RecipeForm()
    return render(request, 'panel/recipe_form.html', {
        'form': form,
        'is_create': True,
    })


@staff_required
def recipe_update(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk)
    if request.method == 'POST':
        form = RecipeForm(request.POST, request.FILES, instance=recipe)
        if form.is_valid():
            form.save()
            messages.success(request, _('The recipe "%s" was updated successfully.') % recipe.title)
            return redirect('panel_dashboard')
        messages.error(request, _('Please fix the errors in the form.'))
    else:
        form = RecipeForm(instance=recipe)
    return render(request, 'panel/recipe_form.html', {
        'form': form,
        'recipe': recipe,
        'is_create': False,
    })


@staff_required
def recipe_delete(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk)
    if request.method == 'POST':
        title = recipe.title
        recipe.delete()
        messages.success(request, _('The recipe "%s" was deleted.') % title)
        return redirect('panel_dashboard')
    return render(request, 'panel/recipe_confirm_delete.html', {'recipe': recipe})


@staff_required
def category_add(request):
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, _('The category was added.'))
        else:
            messages.error(request, _('Please fix the errors in the form.'))
    return redirect('panel_dashboard')


@staff_required
@require_POST
def category_delete(request, pk):
    category = get_object_or_404(Category, pk=pk)
    name = category.name
    category.delete()
    messages.success(request, _('The category "%s" was deleted.') % name)
    return redirect('panel_dashboard')


@staff_required
def panel_settings(request):
    """Site logo + promo video - one single row (SiteSettings)."""
    settings_obj = SiteSettings.load()
    if request.method == 'POST':
        form = SiteSettingsForm(request.POST, request.FILES, instance=settings_obj)
        if form.is_valid():
            form.save()
            messages.success(request, _('The site settings were saved.'))
            return redirect('panel_settings')
        messages.error(request, _('Please fix the errors in the form.'))
    else:
        form = SiteSettingsForm(instance=settings_obj)
    return render(request, 'panel/settings.html', {
        'form': form,
        'settings_obj': settings_obj,
    })
