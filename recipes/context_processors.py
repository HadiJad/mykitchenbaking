"""
recipes/context_processors.py
Adds site-wide values to every template context:

- SITE_NAME      : brand shown in header / footer / titles
- SITE_LOGO_URL  : URL of the logo uploaded in the panel (or '' to
                   let the template fall back to the built-in icon)
- SITE_SETTINGS  : the SiteSettings row (promo video, ...)
- LANGUAGES_FULL : the 4 site languages for the switcher
"""
from django.conf import settings


SITE_NAME = 'My Kitchen Baking'
SITE_YOUTUBE = 'https://www.youtube.com/@MyKitchen.Baking'
SITE_TIKTOK = 'https://www.tiktok.com/@sweet_kitchen._'

# Header language menu: (code, label, flag ISO) in the required display order.
LANGUAGE_MENU = [
    ('en', 'English', 'gb'),
    ('de', 'Deutsch', 'de'),
    ('ar', 'العربية', 'sa'),
    ('fa', 'فارسی', 'ir'),
]


def site_info(request):
    logo_url = ''
    site_settings = None

    # Import here to avoid circular imports at startup.
    from .models import SiteSettings

    try:
        site_settings = SiteSettings.load()
        if site_settings.logo:
            logo_url = site_settings.logo.url
    except Exception:
        # DB not ready yet (e.g. first migrate) - just skip the logo.
        logo_url = ''
        site_settings = None

    return {
        'SITE_NAME': SITE_NAME,
        'SITE_YOUTUBE': SITE_YOUTUBE,
        'SITE_TIKTOK': SITE_TIKTOK,
        'SITE_LOGO_URL': logo_url,
        'SITE_SETTINGS': site_settings,
        'LANGUAGES_FULL': settings.LANGUAGES,
        'LANGUAGE_MENU': LANGUAGE_MENU,
        'ASSET_VERSION': getattr(settings, 'ASSET_VERSION', '1'),
    }
