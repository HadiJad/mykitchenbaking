"""
config/settings.py
====================================================
Main settings of the "SweetHouse" Django project.

IMPORTANT (for future maintenance):
- Languages / date behaviour -> LANGUAGES + LocaleMiddleware below.
- Where uploaded images live -> MEDIA_ROOT.
- Where collected static files live -> STATIC_ROOT.
- Optional per-server overrides -> config/local_settings.py (see bottom).
====================================================
"""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# ------------------------------------------------------------------
# Core
# ------------------------------------------------------------------
SECRET_KEY = 'django-insecure-sweethouse-change-me-in-production'
DEBUG = True
ALLOWED_HOSTS = ['*']

INSTALLED_APPS = [
    # django-modeltranslation MUST come before django.contrib.admin
    'modeltranslation',
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.sitemaps',
    'recipes.apps.RecipesConfig',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    # WhiteNoise = Django serves its own static files (CSS/JS/images) even
    # with DEBUG=False and with gzip compression. This GUARANTEES that the
    # site style always loads - even if the Nginx static location fails.
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    # LocaleMiddleware = makes the whole site switch language
    # based on the "django_language" cookie (set by /set-lang/<code>/).
    'django.middleware.locale.LocaleMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.template.context_processors.i18n',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'recipes.context_processors.site_info',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'

# ------------------------------------------------------------------
# Database (SQLite - no extra service needed on the server)
# ------------------------------------------------------------------
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# ------------------------------------------------------------------
# Auth
# ------------------------------------------------------------------
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LOGIN_URL = 'panel_login'
LOGIN_REDIRECT_URL = 'panel_dashboard'
LOGOUT_REDIRECT_URL = 'home'

# ------------------------------------------------------------------
# Public site scheme: HTTP (HTTPS is not forced any more)
# ------------------------------------------------------------------
# The site is now served over plain HTTP. This value is used for canonical
# URLs, Open Graph tags, the XML sitemaps and robots.txt so every URL stays
# consistent on http://. If you ever re-enable TLS, set SITE_SCHEME=https
# (environment variable) or change the default below.
SITE_SCHEME = os.environ.get('SITE_SCHEME', 'http')

# Do NOT tell Django to trust X-Forwarded-Proto=https: behind a proxy that
# sends "https" it would generate https:// canonical URLs even though the
# public site is HTTP. When HTTP is the public scheme, keep this disabled.
# SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
SECURE_SSL_REDIRECT = False

# Browser security / SEO hygiene. No HSTS is sent because the site is HTTP;
# HSTS would force browsers back to HTTPS and break an HTTP-only setup.
SECURE_HSTS_SECONDS = 0
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = 'strict-origin-when-cross-origin'
X_FRAME_OPTIONS = 'DENY'
SESSION_COOKIE_HTTPONLY = True

# Optional: Google Search Console verification token. Set the environment
# variable GOOGLE_SITE_VERIFICATION (or paste the token here) and the
# <meta name="google-site-verification"> tag is rendered automatically.
GOOGLE_SITE_VERIFICATION = os.environ.get('GOOGLE_SITE_VERIFICATION', '')

# ------------------------------------------------------------------
# Internationalisation - 4 languages
# ------------------------------------------------------------------
LANGUAGE_CODE = 'en'
LANGUAGES = [
    ('en', 'English'),
    ('de', 'Deutsch'),
    ('fa', 'فارسی'),
    ('ar', 'العربية'),
]

# django-modeltranslation: content can be filled in any language.
# If a language field is left empty by the admin, the site falls back
# to Persian first, then to English (so visitors NEVER see blank text).
# TIP: fill ALL 4 languages in the panel so every visitor sees their own.
MODELTRANSLATION_DEFAULT_LANGUAGE = 'fa'
MODELTRANSLATION_FALLBACK_LANGUAGES = {'default': ('fa', 'en')}

USE_I18N = True
USE_TZ = True
TIME_ZONE = 'UTC'

LOCALE_PATHS = [BASE_DIR / 'locale']

# ------------------------------------------------------------------
# Static & media files
# ------------------------------------------------------------------
STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATIC_ROOT = BASE_DIR / 'staticfiles'

# WhiteNoise: pre-compress static files and give them far-future cache
# headers. With this middleware the CSS/JS are ALWAYS served, even when
# DEBUG=False and even if the Nginx /static/ location is missing.
WHITENOISE_USE_FINDERS = True
WHITENOISE_AUTOREFRESH = DEBUG  # cheap for development, fast for production
WHITENOISE_COMPRESS_LEVEL = 9

# Bump this version whenever style.css / app.js change: it is appended
# to the asset URLs (?v=...) so browsers fetch the new files instead of
# an old cached copy (very common cause of "style does not load").
ASSET_VERSION = '3.6'

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# ------------------------------------------------------------------
# Per-server overrides (created automatically by install.sh).
# Anything defined in config/local_settings.py silently overrides
# the values above (DEBUG, SECRET_KEY, ALLOWED_HOSTS, ...).
# ------------------------------------------------------------------
try:
    from .local_settings import *  # noqa: F401,F403
except ImportError:
    pass
