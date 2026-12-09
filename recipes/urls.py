"""
recipes/urls.py
URL map of the public site and the management panel.
(Documentation: docs/DOCUMENTATION_FA.md - section "URLs")
"""
from django.urls import path

from . import views

urlpatterns = [
    # Public site
    path('', views.home, name='home'),
    path('recipe/<int:pk>/', views.recipe_detail, name='recipe_detail'),

    # Language switching (whole project)
    path('set-lang/<str:lang_code>/', views.set_language, name='set_language'),

    # Management panel
    path('panel/', views.panel_dashboard, name='panel_dashboard'),
    path('panel/recipes/new/', views.recipe_create, name='recipe_create'),
    path('panel/recipes/<int:pk>/edit/', views.recipe_update, name='recipe_update'),
    path('panel/recipes/<int:pk>/delete/', views.recipe_delete, name='recipe_delete'),
    path('panel/categories/add/', views.category_add, name='category_add'),
    path('panel/categories/<int:pk>/delete/', views.category_delete, name='category_delete'),
    path('panel/settings/', views.panel_settings, name='panel_settings'),
]
